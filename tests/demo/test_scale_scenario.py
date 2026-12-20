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
        self.assertEqual(FIXTURE_VERSION, "m1-scale-v3")
        self.assertEqual(FIXTURE_SEED, 20261115)
        self.assertEqual(len(first.pages), 1200)
        self.assertEqual(sum(not page.materialized for page in first.pages), 120)
        self.assertEqual(sum(page.is_journal for page in first.pages), 120)
        self.assertEqual(sum(not page.materialized and page.is_journal for page in first.pages), 0)
        self.assertEqual(len(first.references), 2463)
        self.assertLessEqual(len(first.references), 3600)
        self.assertEqual(len({page.id for page in first.pages}), 1200)
        self.assertTrue(all(page.id.startswith("m1v3-p") for page in first.pages))

        journal_ids = {page.id for page in first.pages if page.is_journal}
        atlas_references = [
            reference
            for reference in first.references
            if reference.source_id not in journal_ids and reference.target_id not in journal_ids
        ]
        directed_pairs = {
            (reference.source_id, reference.target_id) for reference in atlas_references
        }
        self.assertEqual(len(atlas_references), 2343)
        self.assertEqual(
            sum(
                (target, source) in directed_pairs
                for source, target in directed_pairs
                if source != target
            )
            // 2,
            24,
        )
        self.assertEqual(
            sum(reference.source_id == reference.target_id for reference in atlas_references), 12
        )

    def test_scale_projection_excludes_journals_before_layout_and_retains_missing(self):
        view = scale_view()

        self.assertTrue(view["synthetic"])
        self.assertTrue(view["scale"])
        self.assertEqual(view["fixtureVersion"], "m1-scale-v3")
        self.assertEqual(view["layoutVersion"], "m1-link-layers-v1")
        self.assertEqual(view["fixtureSeed"], 20261115)
        self.assertEqual(view["sourceNodeCount"], 1200)
        self.assertEqual(view["sourceReferenceCount"], 2463)
        self.assertEqual(view["journalCount"], 120)
        self.assertEqual(view["atlasNodeCount"], 1080)
        self.assertEqual(view["atlasReferenceCount"], 2343)
        self.assertEqual(len(view["nodes"]), 1080)
        self.assertEqual(len(view["edges"]), 2343)
        self.assertEqual(sum(not node["materialized"] for node in view["nodes"]), 120)
        self.assertTrue(all(not node["journal"] for node in view["nodes"]))
        self.assertEqual(view["sourceReferenceCount"] - view["atlasReferenceCount"], 120)
        visible_ids = {node["id"] for node in view["nodes"]}
        self.assertTrue(
            all(edge["from"] in visible_ids and edge["to"] in visible_ids for edge in view["edges"])
        )

    def test_scale_projection_exposes_complete_topology_community_metadata(self):
        view = scale_view()
        nodes = {node["id"]: node for node in view["nodes"]}
        communities = view["communities"]
        self.assertEqual(sum(group["size"] for group in communities), 1080)
        self.assertGreater(len(communities), 1)
        community_sizes = {group["size"] for group in communities}
        self.assertGreater(len(community_sizes), 1)
        self.assertLess(min(community_sizes), max(community_sizes))
        self.assertEqual(len({group["id"] for group in communities}), len(communities))
        self.assertEqual(len({group["label"] for group in communities}), len(communities))
        self.assertTrue(all(group["label"].startswith("Community ") for group in communities))
        degrees = [node["degree"] for node in nodes.values()]
        self.assertGreaterEqual(len(set(degrees)), 10)
        self.assertGreaterEqual(max(degrees), 50)
        self.assertEqual(sum(degree == 0 for degree in degrees), 20)
        self.assertEqual(sum(degree == 1 for degree in degrees), 60)
        for group in communities:
            members = [node for node in nodes.values() if node["communityId"] == group["id"]]
            self.assertEqual(len(members), group["size"])
            self.assertEqual({node["communityLabel"] for node in members}, {group["label"]})
            self.assertEqual({node["communitySize"] for node in members}, {group["size"]})
            self.assertEqual([node["id"] for node in members if node["hub"]], [group["hubId"]])
            self.assertEqual(nodes[group["hubId"]]["x"], group["centerX"])
            self.assertEqual(nodes[group["hubId"]]["y"], group["centerY"])
            self.assertEqual(
                sum(edge["from"] in {node["id"] for node in members}
                    and edge["to"] in {node["id"] for node in members}
                    for edge in view["edges"]),
                group["referenceCount"],
            )
        for factor in (0.8, 1, 1.25):
            boxes = []
            for group in communities:
                members = [node for node in nodes.values() if node["communityId"] == group["id"]]
                xs = [node["x"] + (factor - 1) * group["centerX"] for node in members]
                ys = [node["y"] + (factor - 1) * group["centerY"] for node in members]
                self.assertTrue(all(abs(value) <= 4200 for value in xs + ys))
                boxes.append((min(xs), min(ys), max(xs), max(ys)))
            for index, left in enumerate(boxes):
                for right in boxes[index + 1 :]:
                    with self.subTest(spacing=factor, left=index):
                        self.assertTrue(
                            left[2] < right[0] or right[2] < left[0]
                            or left[3] < right[1] or right[3] < left[1],
                            "community point bounding boxes must remain separated",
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
