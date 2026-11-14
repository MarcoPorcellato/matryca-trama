"""Immutable, bounded view values for Trama's internal Atlas exploration."""

from dataclasses import dataclass
from math import ceil, sqrt

MAX_PAGES = 1_200
MAX_REFERENCES = 3_600
MAX_COMMUNITY_PASSES = 12
BASE_LAYOUT_BOUND = 3_360
MAX_LAYOUT_BOUND = 4_200
NODE_LAYER_SPACING = 70
COMMUNITY_GAP = 80
_LayoutAdjacency = dict[str, set[str]] | dict[str, dict[str, int]]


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


def _connected_layers(
    root: str, nodes: set[str], adjacency: _LayoutAdjacency
) -> list[list[str]]:
    """Return deterministic BFS layers without recursion or graph-wide pairs."""

    queue = [root]
    depth = {root: 0}
    cursor = 0
    while cursor < len(queue):
        page_id = queue[cursor]
        cursor += 1
        neighbors = adjacency[page_id]
        neighbor_ids = neighbors.keys() if isinstance(neighbors, dict) else neighbors
        for neighbor in sorted(neighbor_ids):
            if neighbor in nodes and neighbor not in depth:
                depth[neighbor] = depth[page_id] + 1
                queue.append(neighbor)
    layers = [[] for _ in range(max(depth.values(), default=-1) + 1)]
    for page_id in queue:
        layers[depth[page_id]].append(page_id)
    return layers


def _barycenter_score(
    page_id: str,
    adjacent_layer: set[str],
    ranks: dict[str, int],
    adjacency: _LayoutAdjacency,
) -> tuple[float, str]:
    neighbors = adjacency[page_id]
    items = (
        neighbors.items()
        if isinstance(neighbors, dict)
        else ((item, 1) for item in neighbors)
    )
    adjacent = tuple(
        (neighbor, weight) for neighbor, weight in items if neighbor in adjacent_layer
    )
    total = sum(weight for _, weight in adjacent)
    barycenter = (
        sum(ranks[neighbor] * weight for neighbor, weight in adjacent) / total
        if total
        else float(ranks[page_id])
    )
    return barycenter, page_id


def _ordered_layers(
    layers: list[list[str]], adjacency: _LayoutAdjacency
) -> list[list[str]]:
    """Apply two bounded, stable barycenter passes to adjacent BFS layers."""

    ordered = [sorted(layer) for layer in layers]
    if len(ordered) < 3:
        return ordered
    for _ in range(2):
        ranks = {
            page_id: rank
            for layer in ordered
            for rank, page_id in enumerate(layer)
        }
        for depth in range(1, len(ordered)):
            previous = set(ordered[depth - 1])
            ordered[depth].sort(
                key=lambda page_id: _barycenter_score(
                    page_id, previous, ranks, adjacency
                )
            )
            ranks.update({page_id: rank for rank, page_id in enumerate(ordered[depth])})
        ranks.update(
            {
                page_id: rank
                for layer in ordered
                for rank, page_id in enumerate(layer)
            }
        )
        for depth in range(len(ordered) - 2, 0, -1):
            following = set(ordered[depth + 1])
            ordered[depth].sort(
                key=lambda page_id: _barycenter_score(
                    page_id, following, ranks, adjacency
                )
            )
            ranks.update({page_id: rank for rank, page_id in enumerate(ordered[depth])})
    return ordered


def _member_component_positions(
    root: str, nodes: set[str], adjacency: dict[str, set[str]]
) -> dict[str, tuple[float, float]]:
    """Place one connected member fragment in folded rectangular BFS bands."""

    layers = _ordered_layers(_connected_layers(root, nodes, adjacency), adjacency)
    band_sizes: list[tuple[int, int]] = []
    for layer in layers:
        columns = max(1, ceil(sqrt(len(layer))))
        rows = (len(layer) + columns - 1) // columns
        band_sizes.append((columns * NODE_LAYER_SPACING, rows * NODE_LAYER_SPACING))
    target_width = max(
        max((width for width, _ in band_sizes), default=NODE_LAYER_SPACING),
        ceil(sqrt(sum(width * height for width, height in band_sizes))),
    )
    rows_of_bands: list[list[int]] = []
    row_width = 0
    for index, (width, _) in enumerate(band_sizes):
        if rows_of_bands and row_width + width > target_width:
            rows_of_bands.append([])
            row_width = 0
        if not rows_of_bands:
            rows_of_bands.append([])
        rows_of_bands[-1].append(index)
        row_width += width

    positions: dict[str, tuple[float, float]] = {}
    previous_row_top = -NODE_LAYER_SPACING / 2
    previous_row_height = 0
    previous_last_center = 0.0
    for row_index, band_indices in enumerate(rows_of_bands):
        row_height = max(band_sizes[index][1] for index in band_indices)
        row_top = previous_row_top + previous_row_height
        direction = 1 if row_index % 2 == 0 else -1
        if row_index == 0:
            first_index = band_indices[0]
            band_left = -band_sizes[first_index][0] / 2
        else:
            first_width = band_sizes[band_indices[0]][0]
            band_left = previous_last_center - first_width / 2
        previous_band_left: float | None = None
        previous_band_width = 0
        for offset, band_index in enumerate(band_indices):
            layer = layers[band_index]
            width = band_sizes[band_index][0]
            if offset:
                band_left = (
                    previous_band_left + previous_band_width
                    if direction > 0
                    else previous_band_left - width
                )
            band_top = row_top
            columns = width // NODE_LAYER_SPACING
            for index, page_id in enumerate(layer):
                slot_row, slot_column = divmod(index, columns)
                if slot_row % 2:
                    slot_column = columns - 1 - slot_column
                if direction < 0:
                    slot_column = columns - 1 - slot_column
                positions[page_id] = (
                    band_left + NODE_LAYER_SPACING / 2 + slot_column * NODE_LAYER_SPACING,
                    band_top + NODE_LAYER_SPACING / 2 + slot_row * NODE_LAYER_SPACING,
                )
            previous_last_center = band_left + width / 2
            previous_band_left = band_left
            previous_band_width = width
        previous_row_top = row_top
        previous_row_height = row_height
    return positions


def _member_positions(
    group: tuple[str, ...], hub_page_id: str, adjacency: dict[str, set[str]]
) -> dict[str, tuple[float, float]]:
    """Place the hub-rooted fragment and shelf-pack any disconnected fragments."""

    remaining = set(group)
    member_roots = sorted(
        (page_id for page_id in group if page_id != hub_page_id),
        key=lambda page_id: (-len(adjacency[page_id] & remaining), page_id),
    )
    next_root = 0
    fragments: list[tuple[str, dict[str, tuple[float, float]], tuple[int, int, int, int]]] = []
    while remaining:
        if hub_page_id in remaining:
            root = hub_page_id
        else:
            while member_roots[next_root] not in remaining:
                next_root += 1
            root = member_roots[next_root]
            next_root += 1
        layers = _connected_layers(root, remaining, adjacency)
        members = {page_id for layer in layers for page_id in layer}
        remaining.difference_update(members)
        points = _member_component_positions(root, members, adjacency)
        min_x = min(x for x, _ in points.values())
        max_x = max(x for x, _ in points.values())
        min_y = min(y for _, y in points.values())
        max_y = max(y for _, y in points.values())
        left = ceil(max(0.0, -min_x)) + NODE_LAYER_SPACING // 2
        right = ceil(max(0.0, max_x)) + NODE_LAYER_SPACING // 2
        top = ceil(max(0.0, -min_y)) + NODE_LAYER_SPACING // 2
        bottom = ceil(max(0.0, max_y)) + NODE_LAYER_SPACING // 2
        fragments.append((root, points, (left, right, top, bottom)))

    hub_fragment = next(fragment for fragment in fragments if fragment[0] == hub_page_id)
    other_fragments = sorted(
        (fragment for fragment in fragments if fragment[0] != hub_page_id),
        key=lambda fragment: (-len(fragment[1]), fragment[0]),
    )
    ordered = [hub_fragment, *other_fragments]
    sizes = [
        (bounds[0] + bounds[1], bounds[2] + bounds[3])
        for _, _, bounds in ordered
    ]
    target_width = max(
        max((width for width, _ in sizes), default=NODE_LAYER_SPACING),
        ceil(sqrt(sum(width * height for width, height in sizes))),
    )
    placements: list[tuple[float, float]] = [(0.0, 0.0)] * len(ordered)
    first_left, _, first_top, _ = ordered[0][2]
    cursor_x = -first_left + sizes[0][0]
    row_top = -first_top
    row_height = sizes[0][1]
    for index in range(1, len(ordered)):
        width, height = sizes[index]
        if cursor_x + width > -first_left + target_width:
            row_top += row_height
            cursor_x = -first_left
            row_height = 0
        left, _, top, _ = ordered[index][2]
        placements[index] = (cursor_x + left, row_top + top)
        cursor_x += width
        row_height = max(row_height, height)
    result: dict[str, tuple[float, float]] = {}
    for (root, points, _), (offset_x, offset_y) in zip(ordered, placements):
        for page_id, (x, y) in points.items():
            result[page_id] = (x + offset_x, y + offset_y)
    return result


def _group_bounds(points: dict[str, tuple[float, float]]) -> tuple[int, int, int, int]:
    """Return an asymmetric 1.25-inflated member bbox with a fixed clearance."""

    min_x = min(x for x, _ in points.values())
    max_x = max(x for x, _ in points.values())
    min_y = min(y for _, y in points.values())
    max_y = max(y for _, y in points.values())
    return (
        ceil(max(0.0, -min_x) * 1.25) + COMMUNITY_GAP,
        ceil(max(0.0, max_x) * 1.25) + COMMUNITY_GAP,
        ceil(max(0.0, -min_y) * 1.25) + COMMUNITY_GAP,
        ceil(max(0.0, max_y) * 1.25) + COMMUNITY_GAP,
    )


def _quotient_adjacency(
    groups: tuple[tuple[str, ...], ...],
    owner: dict[str, str],
    adjacency: dict[str, set[str]],
) -> dict[str, dict[str, int]]:
    quotient = {min(group): {} for group in groups}
    for page_id, neighbors in adjacency.items():
        for neighbor in neighbors:
            if page_id < neighbor:
                left = owner[page_id]
                right = owner[neighbor]
                if left != right:
                    quotient[left][right] = quotient[left].get(right, 0) + 1
                    quotient[right][left] = quotient[right].get(left, 0) + 1
    return quotient


def _quotient_layer_bands(
    layer: list[str], bounds: dict[str, tuple[int, int, int, int]]
) -> tuple[list[list[str]], list[int], list[int], int, int]:
    """Make width-aware columns and height-aware peer stacks for one BFS layer."""

    area = sum(
        (bounds[key][0] + bounds[key][1]) * (bounds[key][2] + bounds[key][3])
        for key in layer
    )
    max_height = max(bounds[key][2] + bounds[key][3] for key in layer)
    target_height = max(max_height, ceil(sqrt(area)))
    columns: list[list[str]] = []
    heights: list[int] = []
    widths: list[int] = []
    for key in layer:
        height = bounds[key][2] + bounds[key][3]
        width = bounds[key][0] + bounds[key][1]
        if columns and heights[-1] + height > target_height:
            columns.append([])
            heights.append(0)
            widths.append(0)
        if not columns:
            columns.append([])
            heights.append(0)
            widths.append(0)
        columns[-1].append(key)
        heights[-1] += height
        widths[-1] = max(widths[-1], width)
    return columns, widths, heights, sum(widths), max(heights, default=0)


def _quotient_component_positions(
    root: str,
    nodes: set[str],
    adjacency: dict[str, dict[str, int]],
    bounds: dict[str, tuple[int, int, int, int]],
) -> dict[str, tuple[float, float]]:
    layers = _ordered_layers(_connected_layers(root, nodes, adjacency), adjacency)
    band_data = [_quotient_layer_bands(layer, bounds) for layer in layers]
    band_sizes = [(item[3], item[4]) for item in band_data]
    target_width = max(
        max((width for width, _ in band_sizes), default=COMMUNITY_GAP * 2),
        ceil(sqrt(sum(width * height for width, height in band_sizes))),
    )
    rows_of_bands: list[list[int]] = []
    row_width = 0
    for index, (width, _) in enumerate(band_sizes):
        if rows_of_bands and row_width + width > target_width:
            rows_of_bands.append([])
            row_width = 0
        if not rows_of_bands:
            rows_of_bands.append([])
        rows_of_bands[-1].append(index)
        row_width += width

    positions: dict[str, tuple[float, float]] = {}
    root_bounds = bounds[root]
    previous_row_top = -root_bounds[2]
    previous_row_height = 0
    previous_last_center = 0.0
    for row_index, band_indices in enumerate(rows_of_bands):
        row_height = max(band_sizes[index][1] for index in band_indices)
        row_top = previous_row_top + previous_row_height
        direction = 1 if row_index % 2 == 0 else -1
        first_width = band_sizes[band_indices[0]][0]
        if row_index == 0:
            band_left = -root_bounds[0]
        else:
            band_left = previous_last_center - first_width / 2
        previous_band_left: float | None = None
        previous_band_width = 0
        for offset, band_index in enumerate(band_indices):
            columns, widths, heights, band_width, band_height = band_data[band_index]
            if offset:
                band_left = (
                    previous_band_left + previous_band_width
                    if direction > 0
                    else previous_band_left - band_width
                )
            band_top = row_top
            column_left = band_left
            for column, column_width, column_height in zip(columns, widths, heights):
                stack_top = band_top + (band_height - column_height) / 2
                for key in column:
                    left, right, top, bottom = bounds[key]
                    positions[key] = (
                        column_left + (column_width - left - right) / 2 + left,
                        stack_top + top,
                    )
                    stack_top += top + bottom
                column_left += column_width
            previous_last_center = band_left + band_width / 2
            previous_band_left = band_left
            previous_band_width = band_width
        previous_row_top = row_top
        previous_row_height = row_height
    return positions


def _component_box(
    positions: dict[str, tuple[float, float]],
    bounds: dict[str, tuple[int, int, int, int]],
    keys: set[str],
) -> tuple[float, float, float, float]:
    min_x = min(positions[key][0] - bounds[key][0] for key in keys)
    max_x = max(positions[key][0] + bounds[key][1] for key in keys)
    min_y = min(positions[key][1] - bounds[key][2] for key in keys)
    max_y = max(positions[key][1] + bounds[key][3] for key in keys)
    return min_x, max_x, min_y, max_y


def _shelf_pack_components(
    components: list[
        tuple[
            str,
            set[str],
            dict[str, tuple[float, float]],
            tuple[float, float, float, float],
        ]
    ]
) -> dict[str, tuple[float, float]]:
    """Pack disconnected quotient components by their actual inflated boxes."""

    if not components:
        return {}
    padding = COMMUNITY_GAP
    sizes = [
        (box[1] - box[0] + 2 * padding, box[3] - box[2] + 2 * padding)
        for _, _, _, box in components
    ]
    target_width = max(
        max(width for width, _ in sizes),
        ceil(sqrt(sum(width * height for width, height in sizes))),
    )
    ordered = sorted(
        enumerate(components),
        key=lambda item: (-(sizes[item[0]][0] * sizes[item[0]][1]), item[1][0]),
    )
    result: dict[str, tuple[float, float]] = {}
    cursor_x = 0.0
    row_top = 0.0
    row_height = 0.0
    row_width = 0.0
    for index, (key, component_keys, anchors, box) in ordered:
        width, height = sizes[index]
        if row_width and row_width + width > target_width:
            row_top += row_height
            cursor_x = 0.0
            row_width = 0.0
            row_height = 0.0
        offset_x = cursor_x + padding - box[0]
        offset_y = row_top + padding - box[2]
        for group_key in component_keys:
            anchor_x, anchor_y = anchors[group_key]
            result[group_key] = (anchor_x + offset_x, anchor_y + offset_y)
        cursor_x += width
        row_width += width
        row_height = max(row_height, height)
    return result


def _layout_groups(
    groups: tuple[tuple[str, ...], ...],
    adjacency: dict[str, set[str]],
    hubs: dict[str, str],
) -> tuple[dict[str, tuple[int, int]], dict[str, tuple[int, int]]]:
    """Place members and groups from Atlas links, then normalize once globally."""

    group_by_key = {min(group): group for group in groups}
    owner = {page_id: key for key, group in group_by_key.items() for page_id in group}
    members = {
        key: _member_positions(group, hubs[key], adjacency)
        for key, group in group_by_key.items()
    }
    bounds = {key: _group_bounds(points) for key, points in members.items()}
    quotient = _quotient_adjacency(groups, owner, adjacency)

    remaining = set(group_by_key)
    component_roots = sorted(
        group_by_key,
        key=lambda key: (-sum(quotient[key].values()), key),
    )
    next_root = 0
    components: list[
        tuple[
            str,
            set[str],
            dict[str, tuple[float, float]],
            tuple[float, float, float, float],
        ]
    ] = []
    while remaining:
        while component_roots[next_root] not in remaining:
            next_root += 1
        root = component_roots[next_root]
        next_root += 1
        layers = _connected_layers(root, remaining, quotient)
        component_keys = {key for layer in layers for key in layer}
        remaining.difference_update(component_keys)
        anchors = _quotient_component_positions(root, component_keys, quotient, bounds)
        box = _component_box(anchors, bounds, component_keys)
        components.append((min(component_keys), component_keys, anchors, box))

    anchors = _shelf_pack_components(components)
    raw_positions = {
        page_id: (anchors[key][0] + x, anchors[key][1] + y)
        for key, points in members.items()
        for page_id, (x, y) in points.items()
    }
    min_x = min((x for x, _ in raw_positions.values()), default=0.0)
    max_x = max((x for x, _ in raw_positions.values()), default=0.0)
    min_y = min((y for _, y in raw_positions.values()), default=0.0)
    max_y = max((y for _, y in raw_positions.values()), default=0.0)
    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2
    extent = max((max_x - min_x) / 2, (max_y - min_y) / 2)
    scale = min(1.0, BASE_LAYOUT_BOUND / extent) if extent else 1.0
    normalized = {
        page_id: (round((x - center_x) * scale), round((y - center_y) * scale))
        for page_id, (x, y) in raw_positions.items()
    }
    if len(set(normalized.values())) != len(normalized):
        raise ValueError("bounded link layout cannot preserve unique integer positions")
    if any(
        abs(x) > BASE_LAYOUT_BOUND or abs(y) > BASE_LAYOUT_BOUND
        for x, y in normalized.values()
    ):
        raise ValueError("bounded link layout exceeds the fixed coordinate envelope")
    centers = {key: normalized[hub_page_id] for key, hub_page_id in hubs.items()}
    return normalized, centers


def build_view(graph: ExplorationGraph) -> ExplorationView:
    """Project the full Atlas, detect topology communities, and place them.

    Journal exclusion precedes both community detection and layout. Detection
    uses bounded deterministic local moves and positive-gain adjacent-group
    merges on a simple undirected projection. Layout follows the weighted
    community quotient and induced member links with bounded BFS bands. Original
    directed references, page order, and the detected partition remain intact.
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
    degree = {page_id: len(neighbors) for page_id, neighbors in adjacency.items()}
    ordered_groups = sorted(groups, key=lambda group: (-len(group), min(group)))
    hubs = {
        min(group): min(group, key=lambda page_id: (-degree[page_id], page_id))
        for group in ordered_groups
    }
    page_positions, centers = _layout_groups(groups, adjacency, hubs)
    communities: list[ExplorationCommunity] = []
    position_by_page: dict[str, ExplorationPosition] = {}
    for index, group in enumerate(ordered_groups, start=1):
        key = min(group)
        community_id = f"community-{index:04d}"
        hub_page_id = hubs[key]
        center_x, center_y = centers[key]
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
        for page_id in group:
            x, y = page_positions[page_id]
            position_by_page[page_id] = ExplorationPosition(page_id, x, y, community_id)
    positions = tuple(position_by_page[page.id] for page in pages)
    return ExplorationView(pages, references, positions, tuple(communities))
