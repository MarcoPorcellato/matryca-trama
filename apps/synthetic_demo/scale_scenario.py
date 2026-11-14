"""Versioned fictional 1.2k-page fixture and its Atlas browser projection."""

from random import Random

from trama_core.exploration import (
    ExplorationGraph,
    ExplorationPage,
    ExplorationReference,
    build_view,
)

FIXTURE_VERSION = "m1-scale-v1"
FIXTURE_SEED = 20261114
GROUP_COUNT = 24
PAGES_PER_GROUP = 50
JOURNAL_SLOTS = range(45, 50)
MISSING_SLOTS = range(40, 45)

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


def _page_id(group: int, slot: int) -> str:
    return f"m1v1-g{group:02d}-p{slot:02d}"


def _titles_by_id() -> dict[str, str]:
    """Return sparse fictional annotations keyed by explicit fixture identity."""

    titles: dict[str, str] = {}
    for group in range(GROUP_COUNT):
        for slot in range(PAGES_PER_GROUP):
            if slot in MISSING_SLOTS:
                continue
            topic = _TOPICS[(group * 7 + slot * 3 + FIXTURE_SEED) % len(_TOPICS)]
            ending = _ENDINGS[(group + slot * 5 + FIXTURE_SEED) % len(_ENDINGS)]
            titles[_page_id(group, slot)] = f"{topic} {ending} · {group + 1:02d}.{slot + 1:02d}"
    return titles


def generate_fixture() -> ExplorationGraph:
    """Build the same 1,200 fictional identities and references on every run."""

    pages = tuple(
        ExplorationPage(
            _page_id(group, slot),
            slot not in MISSING_SLOTS,
            slot in JOURNAL_SLOTS,
        )
        for group in range(GROUP_COUNT)
        for slot in range(PAGES_PER_GROUP)
    )
    random = Random(FIXTURE_SEED)
    hubs = tuple(random.randrange(40) for _ in range(GROUP_COUNT))
    references: list[ExplorationReference] = []
    for group, hub in enumerate(hubs):
        for slot in range(PAGES_PER_GROUP):
            references.append(
                ExplorationReference(
                    _page_id(group, slot),
                    _page_id(group, (slot + 1) % PAGES_PER_GROUP),
                )
            )
        successor = (hub + 1) % PAGES_PER_GROUP
        for slot in range(PAGES_PER_GROUP):
            if slot not in (hub, successor):
                references.append(
                    ExplorationReference(_page_id(group, hub), _page_id(group, slot))
                )
    for group, hub in enumerate(hubs):
        next_group = (group + 1) % GROUP_COUNT
        references.append(
            ExplorationReference(_page_id(group, hub), _page_id(next_group, hubs[next_group]))
        )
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
    titles = _titles_by_id()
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
