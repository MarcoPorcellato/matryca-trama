"""Immutable, bounded view values for Trama's internal Atlas exploration."""

from dataclasses import dataclass

MAX_PAGES = 1_200
MAX_REFERENCES = 3_600
LAYOUT_COLUMNS = 40
LAYOUT_X_SPACING = 180
LAYOUT_Y_SPACING = 140
MAX_LAYOUT_X = (LAYOUT_COLUMNS - 1) * LAYOUT_X_SPACING
MAX_LAYOUT_Y = ((MAX_PAGES - 1) // LAYOUT_COLUMNS) * LAYOUT_Y_SPACING


def _identifier(value: str) -> None:
    if type(value) is not str or not value:
        raise ValueError("a nonempty opaque identifier is required")


@dataclass(frozen=True, slots=True)
class ExplorationPage:
    """One internal page identity and fictional view-only markers."""

    id: str
    materialized: bool
    is_journal: bool

    def __post_init__(self) -> None:
        _identifier(self.id)
        if type(self.materialized) is not bool or type(self.is_journal) is not bool:
            raise ValueError("page markers must be booleans")


@dataclass(frozen=True, slots=True)
class ExplorationReference:
    """A reference between explicit internal page identities."""

    source_id: str
    target_id: str

    def __post_init__(self) -> None:
        _identifier(self.source_id)
        _identifier(self.target_id)


@dataclass(frozen=True, slots=True)
class ExplorationGraph:
    """A bounded immutable graph, independent of any producer wire format."""

    pages: tuple[ExplorationPage, ...]
    references: tuple[ExplorationReference, ...]

    def __post_init__(self) -> None:
        if type(self.pages) is not tuple or type(self.references) is not tuple:
            raise ValueError("immutable graph collections are required")
        if len(self.pages) > MAX_PAGES or len(self.references) > MAX_REFERENCES:
            raise ValueError("exploration graph exceeds its fixed bounds")
        identifiers: set[str] = set()
        for page in self.pages:
            if not isinstance(page, ExplorationPage) or page.id in identifiers:
                raise ValueError("duplicate or invalid page identity")
            identifiers.add(page.id)
        seen: set[tuple[str, str]] = set()
        for reference in self.references:
            if not isinstance(reference, ExplorationReference):
                raise ValueError("invalid exploration reference")
            pair = (reference.source_id, reference.target_id)
            if (
                reference.source_id not in identifiers
                or reference.target_id not in identifiers
                or pair in seen
            ):
                raise ValueError("dangling or duplicate exploration reference")
            seen.add(pair)


@dataclass(frozen=True, slots=True)
class ExplorationPosition:
    """A deterministic finite integer point in the bounded layout grid."""

    page_id: str
    x: int
    y: int

    def __post_init__(self) -> None:
        _identifier(self.page_id)
        if (
            type(self.x) is not int
            or type(self.y) is not int
            or not 0 <= self.x <= MAX_LAYOUT_X
            or not 0 <= self.y <= MAX_LAYOUT_Y
        ):
            raise ValueError("layout coordinates are outside the fixed grid")


@dataclass(frozen=True, slots=True)
class ExplorationView:
    """The Atlas projection, with journal pages removed before positioning."""

    pages: tuple[ExplorationPage, ...]
    references: tuple[ExplorationReference, ...]
    positions: tuple[ExplorationPosition, ...]

    def __post_init__(self) -> None:
        ExplorationGraph(self.pages, self.references)
        if not all(type(value) is tuple for value in (self.pages, self.references, self.positions)):
            raise ValueError("immutable view collections are required")
        if any(not isinstance(point, ExplorationPosition) for point in self.positions):
            raise ValueError("invalid exploration position")
        page_ids = tuple(page.id for page in self.pages)
        if len(set(page_ids)) != len(page_ids) or any(page.is_journal for page in self.pages):
            raise ValueError("Atlas pages must be unique and exclude journals")
        if tuple(point.page_id for point in self.positions) != page_ids:
            raise ValueError("layout positions must match page order")
        visible = set(page_ids)
        if any(
            reference.source_id not in visible or reference.target_id not in visible
            for reference in self.references
        ):
            raise ValueError("Atlas references must have visible endpoints")


def build_view(graph: ExplorationGraph) -> ExplorationView:
    """Project a bounded graph into Atlas, then place pages on a stable grid.

    Journal exclusion is applied before layout. Missing-page markers remain in
    the view as explicit identities. Work is linear in pages plus references;
    the layout has no force simulation, random state, or all-pairs calculation.
    """

    if not isinstance(graph, ExplorationGraph):
        raise ValueError("an immutable exploration graph is required")
    pages = tuple(page for page in graph.pages if not page.is_journal)
    visible = {page.id for page in pages}
    references = tuple(
        reference
        for reference in graph.references
        if reference.source_id in visible and reference.target_id in visible
    )
    positions = tuple(
        ExplorationPosition(
            page.id,
            (index % LAYOUT_COLUMNS) * LAYOUT_X_SPACING,
            (index // LAYOUT_COLUMNS) * LAYOUT_Y_SPACING,
        )
        for index, page in enumerate(pages)
    )
    return ExplorationView(pages, references, positions)
