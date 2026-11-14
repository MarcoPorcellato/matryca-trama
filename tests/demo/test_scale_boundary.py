"""Exact import admission for the fictional scale composition."""
import unittest
from scripts.validate_synthetic_demo import app_violations


class ScaleBoundaryTests(unittest.TestCase):
    def test_other_application_modules_cannot_import_exploration(self):
        for filename in ('presentation.py', 'scenario.py', 'build.py', 'preview.py', '__main__.py'):
            with self.subTest(filename=filename):
                self.assertTrue(app_violations('from trama_core.exploration import build_view', filename))

    def test_scale_composition_admits_only_selected_core_module(self):
        self.assertEqual(app_violations('from trama_core.exploration import atlas\nimport random\n', 'scale_scenario.py'), [])

    def test_scale_composition_rejects_source_clients_and_other_core_modules(self):
        for source in ('import trama_plumber_client', 'import trama_core.graph_gateway', 'import pathlib', 'import os'):
            with self.subTest(source=source):
                self.assertTrue(app_violations(source, 'scale_scenario.py'))
