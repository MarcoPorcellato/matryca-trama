"""Scenario selection stays explicit at the offline build boundary."""

import json
import re
import unittest

from apps.synthetic_demo import build


def embedded_view(document):
    match = re.search(r'<script type="application/json" id="demo-data">(.*?)</script>', document)
    if match is None:
        raise AssertionError("embedded view missing")
    return json.loads(match.group(1))


class ScaleBuildTests(unittest.TestCase):
    def test_default_is_the_existing_demo(self):
        self.assertEqual(build.render_document(), build.render_document("demo"))
        self.assertNotIn("scale", embedded_view(build.render_document()))

    def test_unknown_scenario_is_rejected(self):
        with self.assertRaises(ValueError):
            build.render_document("unknown")

    def test_scale_view_is_injected_as_data(self):
        from apps.synthetic_demo.scale_scenario import scale_view

        view = embedded_view(build.render_document("scale"))
        self.assertEqual(view, scale_view())
        self.assertEqual(view["sourceNodeCount"], 1200)
        self.assertEqual(view["journalCount"], 120)
        self.assertEqual(len(view["nodes"]), 1080)
        self.assertTrue(all(not node["journal"] for node in view["nodes"]))


if __name__ == "__main__":
    unittest.main()
