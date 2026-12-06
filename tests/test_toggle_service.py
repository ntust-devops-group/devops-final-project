
import json
import tempfile
import unittest

from pathlib import Path

from src.toggle_service import (
    get_all_toggles,
    is_enabled
)

from src.app_demo import render_demo


class TestToggleService(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.config_path = (
            Path(self.temp_dir.name)
            / "feature_toggles.json"
        )

    def write_config(
        self,
        quick_offer=False,
        instant_search=False
    ):
        data = {
            "environment": "test",
            "toggles": {
                "quick_offer": {
                    "enabled": quick_offer
                },
                "instant_search_suggest": {
                    "enabled": instant_search
                }
            }
        }

        self.config_path.write_text(
            json.dumps(data),
            encoding="utf-8"
        )

    # T01: Enabled feature
    def test_01_enabled_feature(self):
        self.write_config(quick_offer=True)

        self.assertTrue(
            is_enabled(
                "quick_offer",
                self.config_path
            )
        )

    # T02: Disabled feature
    def test_02_disabled_feature(self):
        self.write_config()

        self.assertFalse(
            is_enabled(
                "quick_offer",
                self.config_path
            )
        )

    # T03: Retrieve all toggle states
    def test_03_get_all_toggles(self):
        self.write_config(
            quick_offer=True,
            instant_search=False
        )

        self.assertEqual(
            get_all_toggles(self.config_path),
            {
                "quick_offer": True,
                "instant_search_suggest": False
            }
        )

    # T04: Unknown feature
    def test_04_unknown_feature(self):
        self.write_config()

        self.assertFalse(
            is_enabled(
                "unknown_feature",
                self.config_path
            )
        )

    # T05: Missing configuration file
    def test_05_missing_config(self):
        self.assertEqual(
            get_all_toggles(self.config_path),
            {}
        )

        self.assertFalse(
            is_enabled(
                "quick_offer",
                self.config_path
            )
        )

    # T06: Invalid JSON
    def test_06_invalid_json(self):
        self.config_path.write_text(
            "{invalid json",
            encoding="utf-8"
        )

        self.assertEqual(
            get_all_toggles(self.config_path),
            {}
        )

    # T07: Invalid configuration structure
    def test_07_invalid_structure(self):
        invalid_configs = [
            [],
            {},
            {"toggles": []},
            {"toggles": {"quick_offer": True}},
            {"toggles": {"quick_offer": {}}}
        ]

        for config in invalid_configs:
            with self.subTest(config=config):
                self.config_path.write_text(
                    json.dumps(config),
                    encoding="utf-8"
                )

                self.assertEqual(
                    get_all_toggles(
                        self.config_path
                    ),
                    {}
                )

    # T08: Invalid boolean values
    def test_08_invalid_boolean(self):
        for invalid in ("true", "false", 1, 0, None):
            with self.subTest(value=invalid):
                self.write_config(
                    quick_offer=invalid,
                    instant_search=True
                )

                self.assertEqual(
                    get_all_toggles(
                        self.config_path
                    ),
                    {}
                )

                self.assertFalse(
                    is_enabled(
                        "quick_offer",
                        self.config_path
                    )
                )

    # T09: Runtime configuration changes
    def test_09_runtime_config_changes(self):
        self.write_config(quick_offer=False)

        self.assertFalse(
            is_enabled(
                "quick_offer",
                self.config_path
            )
        )

        self.write_config(quick_offer=True)

        self.assertTrue(
            is_enabled(
                "quick_offer",
                self.config_path
            )
        )

    # T10: Demo with disabled features
    def test_10_demo_disabled_features(self):
        self.write_config()

        output = render_demo(self.config_path)

        self.assertIn(
            "Quick offer is disabled",
            output
        )

        self.assertIn(
            "Instant suggestions are disabled",
            output
        )

    # T11: Demo with enabled features
    def test_11_demo_enabled_features(self):
        self.write_config(
            quick_offer=True,
            instant_search=True
        )

        output = render_demo(self.config_path)

        self.assertIn(
            "One-click price offer is available",
            output
        )

        self.assertIn(
            "Real-time search suggestions are available",
            output
        )

    # T12: Independent feature states
    def test_12_independent_feature_states(self):
        self.write_config(
            quick_offer=True,
            instant_search=False
        )

        output = render_demo(self.config_path)

        self.assertIn(
            "One-click price offer is available",
            output
        )

        self.assertIn(
            "Instant suggestions are disabled",
            output
        )


if __name__ == "__main__":
    unittest.main()
