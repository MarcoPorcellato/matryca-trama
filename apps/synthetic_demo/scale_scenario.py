"""Versioned fictional 1.2k-page fixture and its Atlas browser projection."""

from random import Random

from trama_core.exploration import (
    ExplorationGraph,
    ExplorationPage,
    ExplorationReference,
    build_view,
)

FIXTURE_VERSION = "m1-scale-v3"
LAYOUT_VERSION = "m1-link-layers-v1"
FIXTURE_SEED = 20261115
SOURCE_PAGE_COUNT = 1200
JOURNAL_PAGE_COUNT = 120
MISSING_PAGE_COUNT = 120

# These sizes shape only generated topology. The core sees opaque page IDs and
# references; fixture block identity never reaches its analysis input.
_CORE_BLOCK_SIZES = (28, 34, 40, 46, 52, 58, 64, 70, 76, 82, 88, 94, 108)
_HUB_BLOCK_INDICES = frozenset((3, 7, 10, 12))
_DENSER_BLOCK_INDICES = frozenset((2, 8))
_BARBELL_BLOCK_INDICES = frozenset((4, 9))
_BACKBONE_CORRIDOR_LENGTHS = tuple(range(2, 14))
_SECONDARY_CORRIDOR_PAIRS = (
    (0, 4),
    (2, 7),
    (1, 6),
    (4, 9),
    (5, 11),
    (8, 12),
    (3, 10),
)
_DIRECT_SHORTCUTS = ((0, 5, 2), (3, 8, 2), (7, 12, 2))
_ISOLATE_PAGE_COUNT = 20
_ISOLATED_PAIR_COUNT = 30
_RECIPROCAL_REFERENCE_COUNT = 24
_SELF_REFERENCE_COUNT = 12

_TOPICS = (
    "Ideas",
    "Research",
    "Reading",
    "Café",
    "Überblick",
    "Connections",
    "Garden",
    "Studio",
    "Questions",
    "Field notes",
    "日々",
    "Planning",
)
_ENDINGS = (
    "for later",
    "and patterns",
    "in practice",
    "from Tuesday",
    "with care",
    "to revisit",
)


def _page_id(index: int) -> str:
    return f"m1v3-p{index:04d}"


def _titles_by_id(materialized_ids: set[str]) -> dict[str, str]:
    """Return sparse fictional annotations keyed by opaque fixture identity."""

    titles: dict[str, str] = {}
    for page_id in sorted(materialized_ids):
        index = int(page_id.rsplit("p", 1)[1])
        topic = _TOPICS[(index * 7 + FIXTURE_SEED) % len(_TOPICS)]
        ending = _ENDINGS[(index * 5 + FIXTURE_SEED) % len(_ENDINGS)]
        titles[page_id] = f"{topic} {ending} · {index + 1:04d}"
    return titles


def _append_cycle(
    references: list[ExplorationReference], page_ids: tuple[str, ...]
) -> None:
    for index, page_id in enumerate(page_ids):
        references.append(
            ExplorationReference(page_id, page_ids[(index + 1) % len(page_ids)])
        )


def _append_skip_cycle(
    references: list[ExplorationReference], page_ids: tuple[str, ...], skip: int
) -> None:
    for index, page_id in enumerate(page_ids):
        references.append(
            ExplorationReference(page_id, page_ids[(index + skip) % len(page_ids)])
        )


def _core_block_references(
    block_index: int, page_ids: tuple[str, ...]
) -> list[ExplorationReference]:
    """Build varied dense structures without exporting planted membership."""

    references: list[ExplorationReference] = []
    if block_index in _BARBELL_BLOCK_INDICES:
        midpoint = len(page_ids) // 2
        left = page_ids[:midpoint]
        right = page_ids[midpoint:]
        for lobe in (left, right):
            _append_cycle(references, lobe)
            _append_skip_cycle(references, lobe, 2)
        references.extend(
            (
                ExplorationReference(left[-1], right[0]),
                ExplorationReference(right[-1], left[0]),
            )
        )
    else:
        _append_cycle(references, page_ids)
        _append_skip_cycle(references, page_ids, 2)
        if block_index in _DENSER_BLOCK_INDICES:
            _append_skip_cycle(references, page_ids, 3)

    if block_index in _HUB_BLOCK_INDICES:
        hub_index = (block_index * 7) % len(page_ids)
        hub_id = page_ids[hub_index]
        nearby = {
            page_ids[(hub_index + offset) % len(page_ids)]
            for offset in (-2, -1, 1, 2)
        }
        references.extend(
            ExplorationReference(hub_id, target_id)
            for target_id in page_ids
            if target_id != hub_id and target_id not in nearby
        )
    return references


def _append_corridor(
    references: list[ExplorationReference],
    left_id: str,
    path_ids: tuple[str, ...],
    right_id: str,
    corridor_index: int,
) -> None:
    chain = (left_id, *path_ids, right_id)
    for edge_index, (source_id, target_id) in enumerate(zip(chain, chain[1:])):
        if (corridor_index + edge_index) % 2:
            source_id, target_id = target_id, source_id
        references.append(ExplorationReference(source_id, target_id))


def generate_fixture() -> ExplorationGraph:
    """Build the same 1,200 fictional identities and references on every run."""

    random = Random(FIXTURE_SEED)
    all_page_ids = [_page_id(index) for index in range(SOURCE_PAGE_COUNT)]
    random.shuffle(all_page_ids)
    atlas_page_ids = all_page_ids[: SOURCE_PAGE_COUNT - JOURNAL_PAGE_COUNT]
    journal_page_ids = all_page_ids[SOURCE_PAGE_COUNT - JOURNAL_PAGE_COUNT :]
    missing_page_ids = set(random.sample(atlas_page_ids, MISSING_PAGE_COUNT))

    core_page_count = sum(_CORE_BLOCK_SIZES)
    corridor_page_count = sum(_BACKBONE_CORRIDOR_LENGTHS) + 10 * len(
        _SECONDARY_CORRIDOR_PAIRS
    )
    core_page_ids = tuple(atlas_page_ids[:core_page_count])
    corridor_page_ids = tuple(
        atlas_page_ids[core_page_count : core_page_count + corridor_page_count]
    )
    disconnected_page_ids = tuple(atlas_page_ids[core_page_count + corridor_page_count :])

    core_blocks: list[tuple[str, ...]] = []
    offset = 0
    for size in _CORE_BLOCK_SIZES:
        core_blocks.append(core_page_ids[offset : offset + size])
        offset += size

    pages = tuple(
        ExplorationPage(
            page_id,
            page_id not in missing_page_ids,
            page_id in journal_page_ids,
        )
        for page_id in sorted(all_page_ids)
    )
    references: list[ExplorationReference] = []
    for block_index, page_ids in enumerate(core_blocks):
        references.extend(_core_block_references(block_index, page_ids))

    corridor_specs = [
        (index, index + 1, length)
        for index, length in enumerate(_BACKBONE_CORRIDOR_LENGTHS)
    ] + [
        (left_index, right_index, 10)
        for left_index, right_index in _SECONDARY_CORRIDOR_PAIRS
    ]
    corridor_offset = 0
    for corridor_index, (left_index, right_index, length) in enumerate(corridor_specs):
        path_ids = corridor_page_ids[corridor_offset : corridor_offset + length]
        corridor_offset += length
        left_block = core_blocks[left_index]
        right_block = core_blocks[right_index]
        left_id = left_block[(corridor_index * 11) % len(left_block)]
        right_id = right_block[-((corridor_index * 7) % len(right_block)) - 1]
        _append_corridor(references, left_id, path_ids, right_id, corridor_index)

    for left_index, right_index, count in _DIRECT_SHORTCUTS:
        for link_index in range(count):
            source_id = core_blocks[left_index][link_index]
            target_id = core_blocks[right_index][-1 - link_index]
            if link_index % 2:
                source_id, target_id = target_id, source_id
            references.append(ExplorationReference(source_id, target_id))

    reciprocal_sources = random.sample(references, _RECIPROCAL_REFERENCE_COUNT)
    references.extend(
        ExplorationReference(reference.target_id, reference.source_id)
        for reference in reciprocal_sources
    )
    references.extend(
        ExplorationReference(page_id, page_id)
        for page_id in random.sample(core_page_ids, _SELF_REFERENCE_COUNT)
    )

    pair_ids = disconnected_page_ids[
        _ISOLATE_PAGE_COUNT : _ISOLATE_PAGE_COUNT + 2 * _ISOLATED_PAIR_COUNT
    ]
    references.extend(
        ExplorationReference(pair_ids[index], pair_ids[index + 1])
        for index in range(0, len(pair_ids), 2)
    )

    for index, journal_id in enumerate(journal_page_ids):
        target_id = atlas_page_ids[(index * 37 + 11) % len(atlas_page_ids)]
        references.append(ExplorationReference(journal_id, target_id))

    return ExplorationGraph(pages, tuple(references))


def map_fixture(graph: ExplorationGraph) -> dict[str, object]:
    """Map the internal view to the existing fictional browser-node shape."""

    view = build_view(graph)
    positions = {point.page_id: point for point in view.positions}
    community_by_id = {community.id: community for community in view.communities}
    degree = {page.id: 0 for page in view.pages}
    for reference in view.references:
        degree[reference.source_id] += 1
        degree[reference.target_id] += 1
    materialized_ids = {page.id for page in view.pages if page.materialized}
    titles = _titles_by_id(materialized_ids)
    nodes = []
    for page in view.pages:
        point = positions[page.id]
        community = community_by_id[point.community_id]
        nodes.append(
            {
                "id": page.id,
                "label": titles.get(page.id, page.id),
                "category": "note",
                "spaces": [],
                "description": None,
                "degree": degree[page.id],
                "x": point.x,
                "y": point.y,
                "materialized": page.materialized,
                "journal": page.is_journal,
                "communityId": community.id,
                "communityLabel": community.label,
                "communitySize": community.size,
                "hub": community.hub_page_id == page.id,
            }
        )
    return {
        "layoutVersion": LAYOUT_VERSION,
        "nodes": nodes,
        "edges": [
            {"id": f"e{index:04d}", "from": edge.source_id, "to": edge.target_id}
            for index, edge in enumerate(view.references)
        ],
        "communities": [
            {
                "id": community.id,
                "label": community.label,
                "size": community.size,
                "hubId": community.hub_page_id,
                "centerX": community.center_x,
                "centerY": community.center_y,
                "referenceCount": community.reference_count,
            }
            for community in view.communities
        ],
    }


def scale_view() -> dict[str, object]:
    """Return the isolated scale scenario with separate source and Atlas counts."""

    graph = generate_fixture()
    projected = map_fixture(graph)
    journal_count = sum(page.is_journal for page in graph.pages)
    return {
        "synthetic": True,
        "scale": True,
        "fixtureVersion": FIXTURE_VERSION,
        "fixtureSeed": FIXTURE_SEED,
        "sourceNodeCount": len(graph.pages),
        "sourceReferenceCount": len(graph.references),
        "journalCount": journal_count,
        "atlasNodeCount": len(projected["nodes"]),
        "atlasReferenceCount": len(projected["edges"]),
        **projected,
    }
