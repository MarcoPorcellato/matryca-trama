"""Immutable bounded Atlas view values and deterministic layout."""

import math
import unittest

from trama_core.exploration import (
    BASE_LAYOUT_BOUND,
    ExplorationCommunity,
    ExplorationGraph,
    ExplorationPage,
    ExplorationPosition,
    ExplorationReference,
    ExplorationView,
    _coarsen_communities,
    _member_positions,
    _topology_adjacency,
    build_view,
)


class ExplorationTests(unittest.TestCase):
    @staticmethod
    def _community_members(view):
        return {frozenset(community.page_ids) for community in view.communities}

    @staticmethod
    def _modularity(view, labels):
        pairs = {
            tuple(sorted((edge.source_id, edge.target_id)))
            for edge in view.references
            if edge.source_id != edge.target_id
        }
        if not pairs:
            return 0.0
        degree = {page.id: 0 for page in view.pages}
        for left, right in pairs:
            degree[left] += 1
            degree[right] += 1
        total_edges = len(pairs)
        members = {}
        for page in view.pages:
            members.setdefault(labels[page.id], set()).add(page.id)
        score = 0.0
        for group in members.values():
            internal_edges = sum(left in group and right in group for left, right in pairs)
            total_degree = sum(degree[page_id] for page_id in group)
            score += internal_edges / total_edges - (total_degree / (2 * total_edges)) ** 2
        return score

    @staticmethod
    def _partition_modularity(adjacency, groups):
        pairs = {
            tuple(sorted((page_id, neighbor)))
            for page_id, neighbors in adjacency.items()
            for neighbor in neighbors
            if page_id != neighbor
        }
        if not pairs:
            return 0.0
        degree = {page_id: len(neighbors) for page_id, neighbors in adjacency.items()}
        members = [set(group) for group in groups]
        total_edges = len(pairs)
        return sum(
            sum(left in group and right in group for left, right in pairs) / total_edges
            - (sum(degree[page_id] for page_id in group) / (2 * total_edges)) ** 2
            for group in members
        )

    def test_view_excludes_journals_before_layout_and_keeps_missing_pages(self):
        graph = ExplorationGraph(
            pages=(
                ExplorationPage("page-a", True, False),
                ExplorationPage("journal-a", True, True),
                ExplorationPage("page-b", False, False),
            ),
            references=(
                ExplorationReference("page-a", "page-b"),
                ExplorationReference("page-a", "journal-a"),
                ExplorationReference("journal-a", "page-b"),
            ),
        )

        view = build_view(graph)

        self.assertEqual(tuple(page.id for page in view.pages), ("page-a", "page-b"))
        self.assertFalse(view.pages[1].materialized)
        self.assertEqual(
            tuple((edge.source_id, edge.target_id) for edge in view.references),
            (("page-a", "page-b"),),
        )
        self.assertEqual(tuple(point.page_id for point in view.positions), ("page-a", "page-b"))
        self.assertEqual(self._community_members(view), {frozenset(("page-a", "page-b"))})
        self.assertEqual(tuple(point.community_id for point in view.positions), ("community-0001",) * 2)
        self.assertEqual(view.communities[0].hub_page_id, "page-a")
        self.assertEqual(view.communities[0].reference_count, 1)

    def test_communities_follow_reference_topology_not_connected_components_or_page_order(self):
        left = ("a1", "a2", "a3", "a4")
        right = ("b1", "b2", "b3", "b4")
        pages = tuple(ExplorationPage(page_id, True, False) for page_id in ("b3", "a1", "b1", "a3", "a2", "b2", "a4", "b4"))
        references = tuple(
            ExplorationReference(group[index], group[other])
            for group in (left, right)
            for index in range(len(group))
            for other in range(index + 1, len(group))
        ) + (ExplorationReference("a1", "b1"),)
        first = build_view(ExplorationGraph(pages, references))
        reordered = build_view(ExplorationGraph(tuple(reversed(pages)), tuple(reversed(references))))

        expected = {frozenset(left), frozenset(right)}
        self.assertEqual(self._community_members(first), expected)
        self.assertEqual(self._community_members(reordered), expected)
        self.assertEqual(len(first.communities), 2)  # The bridge makes one connected component.
        self.assertEqual(tuple(group.size for group in first.communities), (4, 4))
        self.assertEqual(tuple(group.reference_count for group in first.communities), (6, 6))
        self.assertEqual({group.hub_page_id for group in first.communities}, {"a1", "b1"})
        self.assertEqual(
            {point.page_id: point.community_id for point in first.positions},
            {point.page_id: point.community_id for point in reordered.positions},
        )
        self.assertEqual(
            {point.page_id: (point.x, point.y, point.community_id) for point in first.positions},
            {point.page_id: (point.x, point.y, point.community_id) for point in reordered.positions},
        )
        self.assertEqual(
            tuple(
                (group.id, group.label, group.page_ids, group.hub_page_id,
                 group.center_x, group.center_y, group.reference_count)
                for group in first.communities
            ),
            tuple(
                (group.id, group.label, group.page_ids, group.hub_page_id,
                 group.center_x, group.center_y, group.reference_count)
                for group in reordered.communities
            ),
        )

    def test_empty_and_all_journal_graphs_produce_empty_valid_views(self):
        empty = build_view(ExplorationGraph((), ()))
        all_journal = build_view(
            ExplorationGraph(
                (ExplorationPage("journal-a", True, True), ExplorationPage("journal-b", False, True)),
                (ExplorationReference("journal-a", "journal-b"),),
            )
        )

        for view in (empty, all_journal):
            self.assertEqual(view.pages, ())
            self.assertEqual(view.references, ())
            self.assertEqual(view.positions, ())
            self.assertEqual(view.communities, ())

    def test_direct_view_rejects_malformed_community_partition_and_metadata(self):
        pages = (ExplorationPage("a", True, False), ExplorationPage("b", True, False))
        references = (ExplorationReference("a", "b"),)
        point_a = ExplorationPosition("a", 0, 0, "community-0001")
        point_b = ExplorationPosition("b", 70, 0, "community-0001")
        valid_community = ExplorationCommunity(
            "community-0001", "Community 1", ("a", "b"), "a", 0, 0, 1
        )

        invalid_views = (
            (pages, references, (point_a, point_b), ()),
            (
                pages,
                references,
                (point_a, ExplorationPosition("b", 70, 0, "community-0002")),
                (
                    ExplorationCommunity("community-0001", "Community 1", ("a",), "a", 0, 0, 0),
                    ExplorationCommunity("community-0002", "Community 2", ("a", "b"), "b", 70, 0, 1),
                ),
            ),
            (
                pages,
                references,
                (point_a, ExplorationPosition("b", 70, 0, "community-0001")),
                (
                    ExplorationCommunity("community-0001", "Community 1", ("a",), "a", 0, 0, 0),
                    ExplorationCommunity("community-0002", "Community 2", ("b",), "b", 70, 0, 0),
                ),
            ),
            (
                pages,
                references,
                (point_a, point_b),
                (ExplorationCommunity("community-0001", "Community 1", ("a", "b"), "a", 1, 0, 1),),
            ),
            (
                pages,
                references,
                (point_a, point_b),
                (ExplorationCommunity("community-0001", "Community 1", ("a", "b"), "a", 0, 0, 0),),
            ),
        )
        for parts in invalid_views:
            with self.subTest(parts=parts), self.assertRaises(ValueError):
                ExplorationView(*parts)

        self.assertEqual(valid_community.reference_count, 1)

    def test_position_and_community_centres_reject_nonfinite_or_out_of_bounds_values(self):
        for coordinate in (math.nan, math.inf, BASE_LAYOUT_BOUND + 1):
            with self.subTest(coordinate=coordinate), self.assertRaises(ValueError):
                ExplorationPosition("page-a", coordinate, 0, "community-0001")
            with self.subTest(center=coordinate), self.assertRaises(ValueError):
                ExplorationCommunity(
                    "community-0001", "Community 1", ("page-a",), "page-a", coordinate, 0, 0
                )

    def test_positive_gain_coarsening_improves_modularity_without_crossing_components(self):
        pages = tuple(
            ExplorationPage(page_id, True, False)
            for page_id in ("a2", "z1", "a1", "z3", "a3", "z2", "isolated")
        )
        references = (
            ExplorationReference("a1", "a2"),
            ExplorationReference("a1", "a3"),
            ExplorationReference("a2", "a3"),
            ExplorationReference("z1", "z2"),
            ExplorationReference("z1", "z3"),
            ExplorationReference("z2", "z3"),
            ExplorationReference("a1", "z1"),
        )
        adjacency = _topology_adjacency(pages, references)
        singletons = tuple((page.id,) for page in pages)
        merged = _coarsen_communities(singletons, adjacency)

        self.assertGreaterEqual(
            self._partition_modularity(adjacency, merged),
            self._partition_modularity(adjacency, singletons),
        )
        self.assertEqual(
            {frozenset(group) for group in merged},
            {frozenset(("a1", "a2", "a3")), frozenset(("z1", "z2", "z3")), frozenset(("isolated",))},
        )
        reordered_adjacency = _topology_adjacency(tuple(reversed(pages)), tuple(reversed(references)))
        reordered_merge = _coarsen_communities(
            tuple((page.id,) for page in reversed(pages)), reordered_adjacency
        )
        self.assertEqual(
            {frozenset(group) for group in merged},
            {frozenset(group) for group in reordered_merge},
        )

    def test_reciprocal_and_self_references_do_not_change_topology_partition(self):
        pages = tuple(
            ExplorationPage(page_id, True, False)
            for page_id in ("a1", "b1", "a2", "b2", "a3", "b3")
        )
        simple_references = tuple(
            ExplorationReference(group[index], group[other])
            for group in (("a1", "a2", "a3"), ("b1", "b2", "b3"))
            for index in range(3)
            for other in range(index + 1, 3)
        )
        augmented_references = simple_references + (
            ExplorationReference("a2", "a1"),
            ExplorationReference("a1", "a1"),
        )
        simple_view = build_view(ExplorationGraph(pages, simple_references))
        augmented_view = build_view(ExplorationGraph(pages, augmented_references))

        self.assertEqual(self._community_members(simple_view), self._community_members(augmented_view))
        self.assertEqual(augmented_view.references, augmented_references)
        self.assertEqual(sum(group.reference_count for group in augmented_view.communities), len(augmented_references))

    def test_graph_rejects_duplicate_ids_dangling_or_duplicate_references(self):
        page = ExplorationPage("page-a", True, False)
        cases = (
            ((page, page), ()),
            ((page,), (ExplorationReference("page-a", "absent"),)),
            (
                (page, ExplorationPage("page-b", True, False)),
                (
                    ExplorationReference("page-a", "page-b"),
                    ExplorationReference("page-a", "page-b"),
                ),
            ),
        )
        for pages, references in cases:
            with self.subTest(pages=pages, references=references):
                with self.assertRaises(ValueError):
                    ExplorationGraph(pages, references)

    def test_graph_requires_immutable_collections_and_boolean_markers(self):
        page = ExplorationPage("page-a", True, False)
        with self.assertRaises(ValueError):
            ExplorationGraph([page], ())
        with self.assertRaises(ValueError):
            ExplorationPage("page-a", 1, False)

    def test_layout_is_repeatable_and_has_finite_bounded_coordinates(self):
        pages = tuple(
            ExplorationPage(f"page-{index:04d}", True, False)
            for index in range(1200)
        )
        graph = ExplorationGraph(pages, ())

        first = build_view(graph)
        second = build_view(graph)

        self.assertEqual(first.positions, second.positions)
        self.assertEqual(first.communities, second.communities)
        self.assertEqual(len(first.positions), 1200)
        self.assertEqual(len({(point.x, point.y) for point in first.positions}), 1200)
        self.assertTrue(
            all(math.isfinite(point.x) and math.isfinite(point.y) for point in first.positions)
        )
        self.assertTrue(all(-3360 <= point.x <= 3360 for point in first.positions))
        self.assertTrue(all(-3360 <= point.y <= 3360 for point in first.positions))
        self.assertEqual(len(first.communities), 1200)

    def test_layout_places_reference_corridors_in_bounded_bfs_bands(self):
        pages = tuple(ExplorationPage(f"corridor-{index:02d}", True, False) for index in range(12))
        references = tuple(
            ExplorationReference(pages[index].id, pages[index + 1].id)
            for index in range(len(pages) - 1)
        )

        view = build_view(ExplorationGraph(pages, references))
        positions = {point.page_id: (point.x, point.y) for point in view.positions}
        community_by_page = {
            page_id: community
            for community in view.communities
            for page_id in community.page_ids
        }
        edge_lengths = tuple(
            math.dist(positions[edge.source_id], positions[edge.target_id])
            for edge in view.references
            if community_by_page[edge.source_id] == community_by_page[edge.target_id]
        )
        hub_distances = {
            round(math.dist(positions[page_id], positions[community.hub_page_id]), 1)
            for community in view.communities
            for page_id in community.page_ids
        }

        self.assertGreater(len({point[0] for point in positions.values()}), 1)
        self.assertGreater(len({point[1] for point in positions.values()}), 1)
        self.assertLessEqual(max(edge_lengths), 100)
        self.assertGreater(len(hub_distances), 2)

    def test_member_layout_shelf_packs_disconnected_fragments_around_the_hub(self):
        group = ("hub", "leaf", "pair-a", "pair-b", "island")
        adjacency = {
            "hub": {"leaf"},
            "leaf": {"hub"},
            "pair-a": {"pair-b"},
            "pair-b": {"pair-a"},
            "island": set(),
        }

        positions = _member_positions(group, "hub", adjacency)

        self.assertEqual(set(positions), set(group))
        self.assertEqual(positions["hub"], (0, 0))
        self.assertEqual(len(set(positions.values())), len(group))
        self.assertNotEqual(positions["pair-a"], positions["island"])

    def test_layout_handles_maximum_chain_and_hub_shapes_with_unique_bounded_points(self):
        pages = tuple(ExplorationPage(f"shape-{index:04d}", True, False) for index in range(1200))
        chain = ExplorationGraph(
            pages,
            tuple(
                ExplorationReference(pages[index].id, pages[index + 1].id)
                for index in range(len(pages) - 1)
            ),
        )
        hub = ExplorationGraph(
            pages,
            tuple(ExplorationReference(pages[0].id, page.id) for page in pages[1:]),
        )

        for graph in (chain, hub):
            with self.subTest(references=len(graph.references)):
                view = build_view(graph)
                points = {(point.x, point.y) for point in view.positions}
                x_extent = max(x for x, _ in points) - min(x for x, _ in points)
                y_extent = max(y for _, y in points) - min(y for _, y in points)
                self.assertEqual(len(points), len(pages))
                self.assertTrue(
                    all(
                        abs(x) <= BASE_LAYOUT_BOUND and abs(y) <= BASE_LAYOUT_BOUND
                        for x, y in points
                    )
                )
                self.assertTrue(all(type(x) is int and type(y) is int for x, y in points))
                self.assertGreater(len({x for x, _ in points}), 1)
                self.assertGreater(len({y for _, y in points}), 1)
                self.assertLess(max(x_extent, y_extent) / min(x_extent, y_extent), 2)

    def test_graph_rejects_more_than_the_admitted_view_bound(self):
        pages = tuple(
            ExplorationPage(f"page-{index:04d}", True, False)
            for index in range(1201)
        )
        with self.assertRaises(ValueError):
            ExplorationGraph(pages, ())

    def test_direct_view_rejects_invalid_page_reference_and_position_types(self):
        page = ExplorationPage("page-a", True, False)
        position = ExplorationPosition("page-a", 0, 0, "community-0001")
        community = ExplorationCommunity("community-0001", "Community 1", ("page-a",), "page-a", 0, 0, 0)
        invalid_parts = (
            ((object(),), (), (), (community,)),
            ((page,), (object(),), (position,), (community,)),
            ((page,), (), (object(),), (community,)),
        )
        for parts in invalid_parts:
            with self.subTest(parts=parts), self.assertRaises(ValueError):
                ExplorationView(*parts)

    def test_direct_view_revalidates_page_and_reference_bounds(self):
        oversized_pages = tuple(
            ExplorationPage(f"page-{index:04d}", True, False)
            for index in range(1201)
        )
        repeated_positions = tuple(
            ExplorationPosition(page.id, 0, 0, "community-0001") for page in oversized_pages
        )
        with self.assertRaises(ValueError):
            ExplorationView(oversized_pages, (), repeated_positions, ())

        pages = tuple(ExplorationPage(f"page-{index:02d}", True, False) for index in range(61))
        references = tuple(
            ExplorationReference(source.id, target.id)
            for source in pages
            for target in pages
            if source.id != target.id
        )[:3601]
        positions = tuple(ExplorationPosition(page.id, 0, 0, "community-0001") for page in pages)
        with self.assertRaises(ValueError):
            ExplorationView(pages, references, positions, ())

    def test_direct_view_rejects_duplicate_references(self):
        pages = (
            ExplorationPage("page-a", True, False),
            ExplorationPage("page-b", True, False),
        )
        edge = ExplorationReference("page-a", "page-b")
        positions = (
            ExplorationPosition("page-a", 0, 0, "community-0001"),
            ExplorationPosition("page-b", 180, 0, "community-0001"),
        )
        community = ExplorationCommunity(
            "community-0001", "Community 1", ("page-a", "page-b"), "page-a", 0, 0, 1
        )
        with self.assertRaises(ValueError):
            ExplorationView(pages, (edge, edge), positions, (community,))

    def test_scale_community_modularity_and_cross_references_improve_on_the_old_grid(self):
        from apps.synthetic_demo.scale_scenario import generate_fixture

        view = build_view(generate_fixture())
        labels = {
            page_id: community.id
            for community in view.communities
            for page_id in community.page_ids
        }
        page_order = {page.id: index for index, page in enumerate(view.pages)}
        grid_labels = {page.id: page_order[page.id] // 40 for page in view.pages}
        self.assertGreater(self._modularity(view, labels), self._modularity(view, grid_labels))

        pairs = {
            tuple(sorted((edge.source_id, edge.target_id)))
            for edge in view.references
            if edge.source_id != edge.target_id
        }
        detected_crossings = sum(labels[left] != labels[right] for left, right in pairs)
        grid_crossings = sum(grid_labels[left] != grid_labels[right] for left, right in pairs)
        self.assertLess(detected_crossings, grid_crossings)


if __name__ == "__main__":
    unittest.main()
