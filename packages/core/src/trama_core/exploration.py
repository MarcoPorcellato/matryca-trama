"""Immutable, bounded view values for Trama's internal Atlas exploration."""

from dataclasses import dataclass
from math import asin, cos, floor, pi, sin

MAX_PAGES = 1_200
MAX_REFERENCES = 3_600
MAX_COMMUNITY_PASSES = 12
BASE_LAYOUT_BOUND = 3_360
MAX_LAYOUT_BOUND = 4_200
NODE_RING_SPACING = 70
COMMUNITY_GAP = 80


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
class ExplorationCommunity:
    """Topology-derived presentation metadata for a view-only community."""

    id: str
    label: str
    page_ids: tuple[str, ...]
    hub_page_id: str
    center_x: int
    center_y: int
    reference_count: int

    def __post_init__(self) -> None:
        _identifier(self.id)
        if type(self.label) is not str or not self.label:
            raise ValueError("a visible community label is required")
        if type(self.page_ids) is not tuple or not self.page_ids:
            raise ValueError("a community requires immutable member identities")
        for page_id in self.page_ids:
            _identifier(page_id)
        if tuple(sorted(self.page_ids)) != self.page_ids or len(set(self.page_ids)) != len(self.page_ids):
            raise ValueError("community member identities must be unique and ordered")
        _identifier(self.hub_page_id)
        if self.hub_page_id not in self.page_ids:
            raise ValueError("community hub must be one of its pages")
        if (
            type(self.center_x) is not int
            or type(self.center_y) is not int
            or abs(self.center_x) > BASE_LAYOUT_BOUND
            or abs(self.center_y) > BASE_LAYOUT_BOUND
        ):
            raise ValueError("community centre is outside the fixed layout bounds")
        if type(self.reference_count) is not int or not 0 <= self.reference_count <= MAX_REFERENCES:
            raise ValueError("community reference count is outside the fixed bounds")

    @property
    def size(self) -> int:
        return len(self.page_ids)


@dataclass(frozen=True, slots=True)
class ExplorationPosition:
    """A deterministic finite integer point in the bounded base layout."""

    page_id: str
    x: int
    y: int
    community_id: str

    def __post_init__(self) -> None:
        _identifier(self.page_id)
        _identifier(self.community_id)
        if (
            type(self.x) is not int
            or type(self.y) is not int
            or abs(self.x) > BASE_LAYOUT_BOUND
            or abs(self.y) > BASE_LAYOUT_BOUND
        ):
            raise ValueError("layout coordinates are outside the fixed bounds")


@dataclass(frozen=True, slots=True)
class ExplorationView:
    """The full journal-excluded Atlas plus its community layout."""

    pages: tuple[ExplorationPage, ...]
    references: tuple[ExplorationReference, ...]
    positions: tuple[ExplorationPosition, ...]
    communities: tuple[ExplorationCommunity, ...]

    def __post_init__(self) -> None:
        ExplorationGraph(self.pages, self.references)
        if not all(
            type(value) is tuple
            for value in (self.pages, self.references, self.positions, self.communities)
        ):
            raise ValueError("immutable view collections are required")
        if any(not isinstance(point, ExplorationPosition) for point in self.positions):
            raise ValueError("invalid exploration position")
        if any(not isinstance(group, ExplorationCommunity) for group in self.communities):
            raise ValueError("invalid exploration community")
        page_ids = tuple(page.id for page in self.pages)
        if len(set(page_ids)) != len(page_ids) or any(page.is_journal for page in self.pages):
            raise ValueError("Atlas pages must be unique and exclude journals")
        if tuple(point.page_id for point in self.positions) != page_ids:
            raise ValueError("layout positions must match page order")
        if len({(point.x, point.y) for point in self.positions}) != len(self.positions):
            raise ValueError("layout positions must be unique")
        visible = set(page_ids)
        if any(
            reference.source_id not in visible or reference.target_id not in visible
            for reference in self.references
        ):
            raise ValueError("Atlas references must have visible endpoints")

        community_ids = tuple(group.id for group in self.communities)
        if len(set(community_ids)) != len(community_ids):
            raise ValueError("community identities must be unique")
        member_to_community: dict[str, str] = {}
        community_members: dict[str, set[str]] = {}
        for group in self.communities:
            if any(page_id not in visible for page_id in group.page_ids):
                raise ValueError("community members must belong to the Atlas")
            community_members[group.id] = set(group.page_ids)
            for page_id in group.page_ids:
                if page_id in member_to_community:
                    raise ValueError("Atlas pages must belong to exactly one community")
                member_to_community[page_id] = group.id
        if set(member_to_community) != visible:
            raise ValueError("communities must cover the complete Atlas")
        if tuple(point.community_id for point in self.positions) != tuple(
            member_to_community[page_id] for page_id in page_ids
        ):
            raise ValueError("layout community identities must match page membership")

        position_by_page = {point.page_id: point for point in self.positions}
        for group in self.communities:
            hub = position_by_page[group.hub_page_id]
            if (group.center_x, group.center_y) != (hub.x, hub.y):
                raise ValueError("community centre must match its hub position")
            internal_references = sum(
                reference.source_id in community_members[group.id]
                and reference.target_id in community_members[group.id]
                for reference in self.references
            )
            if group.reference_count != internal_references:
                raise ValueError("community reference count must match Atlas references")


def _topology_adjacency(
    pages: tuple[ExplorationPage, ...], references: tuple[ExplorationReference, ...]
) -> dict[str, set[str]]:
    """Project references to a weak, simple graph for topology-only analysis."""

    adjacency = {page.id: set() for page in pages}
    for reference in references:
        if reference.source_id == reference.target_id:
            continue
        adjacency[reference.source_id].add(reference.target_id)
        adjacency[reference.target_id].add(reference.source_id)
    return adjacency


def _modularity_communities(adjacency: dict[str, set[str]]) -> tuple[tuple[str, ...], ...]:
    """Run bounded deterministic local moves on the Atlas topology."""

    page_ids = tuple(sorted(adjacency, key=lambda page_id: (-len(adjacency[page_id]), page_id)))
    edge_count = sum(len(neighbors) for neighbors in adjacency.values()) // 2
    if not page_ids:
        return ()
    assignment = {page_id: index for index, page_id in enumerate(page_ids)}
    members = {index: {page_id} for index, page_id in enumerate(page_ids)}
    totals = {index: len(adjacency[page_id]) for index, page_id in enumerate(page_ids)}
    representatives = {index: page_id for index, page_id in enumerate(page_ids)}
    if edge_count:
        for _ in range(MAX_COMMUNITY_PASSES):
            moved = False
            for page_id in page_ids:
                degree = len(adjacency[page_id])
                if not degree:
                    continue
                old_id = assignment[page_id]
                old_members = members[old_id]
                old_members.discard(page_id)
                totals[old_id] -= degree
                if old_members:
                    if representatives[old_id] == page_id:
                        representatives[old_id] = min(old_members)
                else:
                    del members[old_id]
                    del totals[old_id]
                    del representatives[old_id]

                links_by_community: dict[int, int] = {}
                for neighbor in adjacency[page_id]:
                    candidate_id = assignment[neighbor]
                    links_by_community[candidate_id] = links_by_community.get(candidate_id, 0) + 1
                links_by_community.setdefault(old_id, 0)
                old_score = 2 * edge_count * links_by_community[old_id] - degree * totals.get(old_id, 0)
                best_score = old_score
                best_ids: list[int] = []
                for candidate_id, links in links_by_community.items():
                    if candidate_id == old_id:
                        continue
                    score = 2 * edge_count * links - degree * totals[candidate_id]
                    if score > best_score:
                        best_score = score
                        best_ids = [candidate_id]
                    elif score == best_score and score > old_score:
                        best_ids.append(candidate_id)
                if best_ids:
                    destination = min(
                        best_ids,
                        key=lambda candidate: representatives[candidate],
                    )
                else:
                    destination = old_id
                if destination not in members:
                    members[destination] = set()
                    totals[destination] = 0
                    representatives[destination] = page_id
                members[destination].add(page_id)
                totals[destination] += degree
                representatives[destination] = min(representatives[destination], page_id)
                assignment[page_id] = destination
                if destination != old_id:
                    moved = True
            if not moved:
                break
    return tuple(
        tuple(sorted(group))
        for group in sorted(members.values(), key=lambda group: (-len(group), min(group)))
    )


def _coarsen_communities(
    groups: tuple[tuple[str, ...], ...], adjacency: dict[str, set[str]]
) -> tuple[tuple[str, ...], ...]:
    """Merge adjacent groups by strict positive modularity gain, incrementally."""

    initial_count = len(groups)
    edge_count = sum(len(neighbors) for neighbors in adjacency.values()) // 2
    if initial_count <= 1 or edge_count == 0:
        return groups

    members = {index: set(group) for index, group in enumerate(groups)}
    totals = {
        index: sum(len(adjacency[page_id]) for page_id in group)
        for index, group in enumerate(groups)
    }
    representatives = {index: min(group) for index, group in enumerate(groups)}
    owner = {page_id: index for index, group in enumerate(groups) for page_id in group}
    neighbors: dict[int, dict[int, int]] = {index: {} for index in range(initial_count)}
    for left in sorted(adjacency):
        for right in sorted(adjacency[left]):
            if left >= right:
                continue
            left_group = owner[left]
            right_group = owner[right]
            if left_group == right_group:
                continue
            neighbors[left_group][right_group] = neighbors[left_group].get(right_group, 0) + 1
            neighbors[right_group][left_group] = neighbors[right_group].get(left_group, 0) + 1

    active = set(range(initial_count))
    merges = 0
    next_group_id = initial_count
    while merges < initial_count - 1:
        best_gain = 0
        best_pair: tuple[str, str] | None = None
        best_ids: tuple[int, int] | None = None
        for left in sorted(active):
            for right in sorted(neighbors[left]):
                if left >= right:
                    continue
                cross_edges = neighbors[left][right]
                gain = 2 * edge_count * cross_edges - totals[left] * totals[right]
                pair_key = tuple(sorted((representatives[left], representatives[right])))
                if gain > best_gain or (
                    gain == best_gain and gain > 0 and (best_pair is None or pair_key < best_pair)
                ):
                    best_gain = gain
                    best_pair = pair_key
                    best_ids = (left, right)
        if best_ids is None:
            break
        left, right = best_ids

        merged_id = next_group_id
        next_group_id += 1
        merged_members = members[left] | members[right]
        merged_total = totals[left] + totals[right]
        adjacent = sorted(
            (set(neighbors[left]) | set(neighbors[right])) - {left, right},
            key=lambda candidate: representatives[candidate],
        )
        merged_neighbors: dict[int, int] = {}
        for candidate in adjacent:
            edge_total = neighbors[left].get(candidate, 0) + neighbors[right].get(candidate, 0)
            if edge_total:
                merged_neighbors[candidate] = edge_total
                neighbors[candidate].pop(left, None)
                neighbors[candidate].pop(right, None)
                neighbors[candidate][merged_id] = edge_total

        active.discard(left)
        active.discard(right)
        del members[left], members[right]
        del totals[left], totals[right]
        del representatives[left], representatives[right]
        del neighbors[left], neighbors[right]
        active.add(merged_id)
        members[merged_id] = merged_members
        totals[merged_id] = merged_total
        representatives[merged_id] = min(merged_members)
        neighbors[merged_id] = merged_neighbors
        merges += 1

    return tuple(
        tuple(sorted(members[group_id]))
        for group_id in sorted(active, key=lambda item: (-len(members[item]), min(members[item])))
    )


def _member_radius(size: int) -> int:
    remaining = size - 1
    ring = 1
    while remaining > 0:
        remaining -= max(1, floor(2 * pi * ring))
        ring += 1
    return (ring - 1) * NODE_RING_SPACING


def _ring_capacity(center_radius: int, member_radius: int) -> int:
    minimum_distance = 2 * member_radius + COMMUNITY_GAP
    if center_radius <= 0 or minimum_distance >= 2 * center_radius:
        return 1
    minimum_angle = 2 * asin(minimum_distance / (2 * center_radius))
    return max(1, floor(2 * pi / minimum_angle))


def _community_centers(groups: tuple[tuple[str, ...], ...]) -> dict[str, tuple[int, int]]:
    """Pack community centres on concentric rings within the base envelope."""

    ordered = sorted(groups, key=lambda group: (-len(group), min(group)))
    result: dict[str, tuple[int, int]] = {}
    if len(ordered) == 1:
        return {page_id: (0, 0) for page_id in ordered[0]}
    offset = 0
    ring_index = 0
    previous_radius: int | None = None
    previous_member_radius = 0
    while offset < len(ordered):
        current_member_radius = _member_radius(len(ordered[offset]))
        if previous_radius is None:
            center_radius = BASE_LAYOUT_BOUND - current_member_radius
        else:
            center_radius = previous_radius - previous_member_radius - current_member_radius - COMMUNITY_GAP
        if center_radius < current_member_radius:
            center_radius = current_member_radius
        capacity = _ring_capacity(center_radius, current_member_radius)
        count = min(capacity, len(ordered) - offset)
        phase = (pi / count) if ring_index % 2 and count > 1 else 0.0
        for index in range(count):
            group = ordered[offset + index]
            angle = phase + 2 * pi * index / count
            center_x = round(center_radius * cos(angle))
            center_y = round(center_radius * sin(angle))
            for page_id in group:
                result[page_id] = (center_x, center_y)
        offset += count
        previous_radius = center_radius
        previous_member_radius = current_member_radius
        ring_index += 1
    return result


def _member_positions(
    group: tuple[str, ...],
    hub_page_id: str,
    adjacency: dict[str, set[str]],
    center: tuple[int, int],
) -> dict[str, tuple[int, int]]:
    ordered = sorted(
        (page_id for page_id in group if page_id != hub_page_id),
        key=lambda page_id: (-len(adjacency[page_id]), page_id),
    )
    positions = {hub_page_id: center}
    offset = 0
    ring = 1
    while offset < len(ordered):
        count = min(max(1, floor(2 * pi * ring)), len(ordered) - offset)
        phase = pi / count if ring % 2 and count > 1 else 0.0
        radius = ring * NODE_RING_SPACING
        for index in range(count):
            page_id = ordered[offset + index]
            angle = phase + 2 * pi * index / count
            positions[page_id] = (
                center[0] + round(radius * cos(angle)),
                center[1] + round(radius * sin(angle)),
            )
        offset += count
        ring += 1
    return positions


def build_view(graph: ExplorationGraph) -> ExplorationView:
    """Project the full Atlas, detect topology communities, and place them.

    Journal exclusion precedes both community detection and layout. Detection
    uses up to twelve deterministic local-moving passes followed by positive-
    gain adjacent-group merges on a simple undirected projection. This bounded
    heuristic does not claim a globally optimal partition. Original directed
    references and their order remain unchanged in the view. Layout is bounded
    and independent of renderer physics.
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
    adjacency = _topology_adjacency(pages, references)
    groups = _coarsen_communities(_modularity_communities(adjacency), adjacency)
    centers = _community_centers(groups)
    degree = {page_id: len(neighbors) for page_id, neighbors in adjacency.items()}
    ordered_groups = sorted(groups, key=lambda group: (-len(group), min(group)))
    communities: list[ExplorationCommunity] = []
    position_by_page: dict[str, ExplorationPosition] = {}
    for index, group in enumerate(ordered_groups, start=1):
        community_id = f"community-{index:04d}"
        hub_page_id = min(group, key=lambda page_id: (-degree[page_id], page_id))
        center_x, center_y = centers[hub_page_id]
        members = set(group)
        reference_count = sum(
            reference.source_id in members and reference.target_id in members
            for reference in references
        )
        communities.append(
            ExplorationCommunity(
                community_id,
                f"Community {index}",
                tuple(sorted(group)),
                hub_page_id,
                center_x,
                center_y,
                reference_count,
            )
        )
        for page_id, (x, y) in _member_positions(group, hub_page_id, adjacency, (center_x, center_y)).items():
            position_by_page[page_id] = ExplorationPosition(page_id, x, y, community_id)
    positions = tuple(position_by_page[page.id] for page in pages)
    return ExplorationView(pages, references, positions, tuple(communities))
