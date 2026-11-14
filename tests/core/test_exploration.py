"""Immutable bounded Atlas view values and deterministic layout."""

import math
import unittest

from trama_core.exploration import (
    ExplorationGraph,
    ExplorationPage,
    ExplorationPosition,
    ExplorationReference,
    ExplorationView,
    build_view,
)


class ExplorationTests(unittest.TestCase):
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
        self.assertEqual(
            tuple((point.page_id, point.x, point.y) for point in view.positions),
            (("page-a", 0, 0), ("page-b", 180, 0)),
        )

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
        self.assertEqual(len(first.positions), 1200)
        self.assertEqual(len({(point.x, point.y) for point in first.positions}), 1200)
        self.assertTrue(
            all(math.isfinite(point.x) and math.isfinite(point.y) for point in first.positions)
        )
        self.assertTrue(all(0 <= point.x <= 7020 for point in first.positions))
        self.assertTrue(all(0 <= point.y <= 4200 for point in first.positions))

    def test_graph_rejects_more_than_the_admitted_view_bound(self):
        pages = tuple(
            ExplorationPage(f"page-{index:04d}", True, False)
            for index in range(1201)
        )
        with self.assertRaises(ValueError):
            ExplorationGraph(pages, ())

    def test_direct_view_rejects_invalid_page_reference_and_position_types(self):
        page = ExplorationPage("page-a", True, False)
        position = ExplorationPosition("page-a", 0, 0)
        invalid_parts = (
            ((object(),), (), ()),
            ((page,), (object(),), (position,)),
            ((page,), (), (object(),)),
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
            ExplorationPosition(page.id, 0, 0) for page in oversized_pages
        )
        with self.assertRaises(ValueError):
            ExplorationView(oversized_pages, (), repeated_positions)

        pages = tuple(ExplorationPage(f"page-{index:02d}", True, False) for index in range(61))
        references = tuple(
            ExplorationReference(source.id, target.id)
            for source in pages
            for target in pages
            if source.id != target.id
        )[:3601]
        positions = tuple(ExplorationPosition(page.id, 0, 0) for page in pages)
        with self.assertRaises(ValueError):
            ExplorationView(pages, references, positions)

    def test_direct_view_rejects_duplicate_references(self):
        pages = (
            ExplorationPage("page-a", True, False),
            ExplorationPage("page-b", True, False),
        )
        edge = ExplorationReference("page-a", "page-b")
        positions = (
            ExplorationPosition("page-a", 0, 0),
            ExplorationPosition("page-b", 180, 0),
        )
        with self.assertRaises(ValueError):
            ExplorationView(pages, (edge, edge), positions)


if __name__ == "__main__":
    unittest.main()
