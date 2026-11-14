"""Versioned fictional 1.2k-page fixture and its Atlas browser projection."""

from random import Random

from trama_core.exploration import (
    ExplorationGraph,
    ExplorationPage,
    ExplorationReference,
    build_view,
)

FIXTURE_VERSION = "m1-scale-v2"
FIXTURE_SEED = 20261114
SOURCE_PAGE_COUNT = 1200
JOURNAL_PAGE_COUNT = 120
MISSING_PAGE_COUNT = 120

# These sizes shape only the generated edges. The core sees opaque page IDs and
# topology; no fixture block identity is carried into the view.
_MAIN_BLOCK_SIZES = (
    15,
    19,
    20,
    23,
    26,
    38,
    41,
    44,
    47,
    50,
    53,
    55,
    58,
    61,
    64,
    67,
    70,
    73,
    76,
    80,
)
_TINY_BLOCK_SIZES = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 9, 9, 9, 9, 9)
_CROSS_LINKS = (
    (0, 1, 3),
    (1, 2, 1),
    (3, 4, 2),
    (4, 5, 1),
    (6, 7, 1),
    (7, 9, 3),
    (10, 11, 1),
    (11, 13, 2),
    (14, 15, 1),
    (15, 18, 2),
    (18, 19, 2),
)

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
    return f"m1v2-p{index:04d}"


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


def _append_skip_two_cycle(
    references: list[ExplorationReference], page_ids: tuple[str, ...]
) -> None:
    for index, page_id in enumerate(page_ids):
        references.append(
            ExplorationReference(page_id, page_ids[(index + 2) % len(page_ids)])
        )


def _main_block_references(
    block_index: int, page_ids: tuple[str, ...]
) -> list[ExplorationReference]:
    """Return one of four bounded topologies for a generator-only block."""

    references: list[ExplorationReference] = []
    if block_index % 4 == 0:
        _append_cycle(references, page_ids)
        _append_skip_two_cycle(references, page_ids)
    elif block_index % 4 == 1:
        _append_cycle(references, page_ids)
        hub_index = (block_index * 7) % len(page_ids)
        hub_id = page_ids[hub_index]
        adjacent = {
            page_ids[(hub_index - 1) % len(page_ids)],
            page_ids[(hub_index + 1) % len(page_ids)],
        }
        references.extend(
            ExplorationReference(hub_id, target_id)
            for target_id in page_ids
            if target_id != hub_id and target_id not in adjacent
        )
    elif block_index % 4 == 2:
        midpoint = len(page_ids) // 2
        left = page_ids[:midpoint]
        right = page_ids[midpoint:]
        for lobe in (left, right):
            _append_cycle(references, lobe)
            _append_skip_two_cycle(references, lobe)
        references.append(ExplorationReference(left[-1], right[0]))
    else:
        _append_cycle(references, page_ids)
        references.extend(
            ExplorationReference(page_ids[index], page_ids[(index + 2) % len(page_ids)])
            for index in range(0, (len(page_ids) // 2) * 2, 2)
        )
    return references


def generate_fixture() -> ExplorationGraph:
    """Build the same 1,200 fictional identities and references on every run."""

    random = Random(FIXTURE_SEED)
    all_page_ids = [_page_id(index) for index in range(SOURCE_PAGE_COUNT)]
    random.shuffle(all_page_ids)
    atlas_page_ids = all_page_ids[: SOURCE_PAGE_COUNT - JOURNAL_PAGE_COUNT]
    journal_page_ids = all_page_ids[SOURCE_PAGE_COUNT - JOURNAL_PAGE_COUNT :]
    missing_page_ids = set(random.sample(atlas_page_ids, MISSING_PAGE_COUNT))

    block_sizes = _MAIN_BLOCK_SIZES + _TINY_BLOCK_SIZES
    blocks: list[tuple[str, ...]] = []
    offset = 0
    for size in block_sizes:
        blocks.append(tuple(atlas_page_ids[offset : offset + size]))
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
    for block_index, page_ids in enumerate(blocks[: len(_MAIN_BLOCK_SIZES)]):
        references.extend(_main_block_references(block_index, page_ids))
    for page_ids in blocks[len(_MAIN_BLOCK_SIZES) :]:
        references.extend(
            ExplorationReference(left, right)
            for left, right in zip(page_ids, page_ids[1:])
        )

    for left_index, right_index, count in _CROSS_LINKS:
        for link_index in range(count):
            references.append(
                ExplorationReference(
                    blocks[left_index][link_index],
                    blocks[right_index][-1 - link_index],
                )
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
