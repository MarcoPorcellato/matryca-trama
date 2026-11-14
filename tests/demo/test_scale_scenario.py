"""Behavior of the versioned fictional M1 scale fixture and Atlas projection."""

import unittest

from apps.synthetic_demo.scale_scenario import (
    FIXTURE_SEED,
    FIXTURE_VERSION,
    generate_fixture,
    map_fixture,
    scale_view,
)


class ScaleScenarioTests(unittest.TestCase):
    def test_generator_is_reproducible_and_covers_source_statuses(self):
        first = generate_fixture()
        second = generate_fixture()

        self.assertEqual(first, second)
        self.assertEqual(FIXTURE_VERSION, "m1-scale-v1")
        self.assertEqual(FIXTURE_SEED, 20261114)
        self.assertEqual(len(first.pages), 1200)
        self.assertEqual(sum(not page.materialized for page in first.pages), 120)
        self.assertEqual(sum(page.is_journal for page in first.pages), 120)
        self.assertEqual(len(first.references), 2376)
        self.assertEqual(len({page.id for page in first.pages}), 1200)

    def test_scale_projection_excludes_journals_before_layout_and_retains_missing(self):
        view = scale_view()

        self.assertTrue(view["synthetic"])
        self.assertTrue(view["scale"])
        self.assertEqual(view["fixtureVersion"], "m1-scale-v1")
        self.assertEqual(view["fixtureSeed"], 20261114)
        self.assertEqual(view["sourceNodeCount"], 1200)
        self.assertEqual(view["sourceReferenceCount"], 2376)
        self.assertEqual(view["journalCount"], 120)
        self.assertEqual(view["atlasNodeCount"], 1080)
        self.assertEqual(view["atlasReferenceCount"], 2112)
        self.assertEqual(len(view["nodes"]), 1080)
        self.assertEqual(len(view["edges"]), 2112)
        self.assertEqual(sum(not node["materialized"] for node in view["nodes"]), 120)
        self.assertTrue(all(not node["journal"] for node in view["nodes"]))
        visible_ids = {node["id"] for node in view["nodes"]}
        self.assertTrue(
            all(edge["from"] in visible_ids and edge["to"] in visible_ids for edge in view["edges"])
        )

    def test_scale_titles_are_optional_and_fallback_uses_explicit_identity(self):
        graph = generate_fixture()
        view = map_fixture(graph)
        nodes = {node["id"]: node for node in view["nodes"]}
        titled = [node for node in nodes.values() if node["label"] != node["id"]]
        missing = [node for node in nodes.values() if not node["materialized"]]

        self.assertGreater(len(titled), 900)
        self.assertTrue(any(any(ord(character) > 127 for character in node["label"]) for node in titled))
        self.assertEqual(len(missing), 120)
        self.assertTrue(all(node["label"] == node["id"] for node in missing))
        self.assertTrue(all(node["description"] is None for node in nodes.values()))
        self.assertTrue(all(node["spaces"] == [] for node in nodes.values()))


if __name__ == "__main__":
    unittest.main()
