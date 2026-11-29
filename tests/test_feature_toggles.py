
import json
import tempfile
import unittest
from pathlib import Path

from scripts.validate_toggles import validate_toggle_file


class TestFeatureToggles(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.config_path = Path(self.temp_dir.name) / "feature_toggles.json"

    def make_config(self, quick=False, search=False):
        return {
            "environment": "production",
            "toggles": {
                "quick_offer": {
                    "enabled": quick,
                    "owner": "QA",
                    "description": "Quick Offer feature"
                },
                "instant_search_suggest": {
                    "enabled": search,
                    "owner": "QA",
                    "description": "Search suggestions"
                }
            }
        }

    def write_config(self, data):
        self.config_path.write_text(
            json.dumps(data),
            encoding="utf-8"
        )

    def check_state(self, feature, expected, config):
        self.write_config(config)
        self.assertTrue(validate_toggle_file(str(self.config_path)))

        saved = json.loads(
            self.config_path.read_text(encoding="utf-8")
        )
        self.assertIs(
            saved["toggles"][feature]["enabled"],
            expected
        )

    def test_01_quick_offer_on(self):
        self.check_state(
            "quick_offer", True,
            self.make_config(quick=True)
        )

    def test_02_quick_offer_off(self):
        self.check_state(
            "quick_offer", False,
            self.make_config(quick=False)
        )

    def test_03_instant_search_on(self):
        self.check_state(
            "instant_search_suggest", True,
            self.make_config(search=True)
        )

    def test_04_instant_search_off(self):
        self.check_state(
            "instant_search_suggest", False,
            self.make_config(search=False)
        )

    def test_05_invalid_enabled_type(self):
        config = self.make_config()
        config["toggles"]["quick_offer"]["enabled"] = "true"
        self.write_config(config)

        with self.assertRaises(TypeError):
            validate_toggle_file(str(self.config_path))

    def test_06_missing_required_field(self):
        config = self.make_config()
        del config["toggles"]["quick_offer"]["owner"]
        self.write_config(config)

        with self.assertRaises(ValueError):
            validate_toggle_file(str(self.config_path))

    def test_07_missing_config_file(self):
        with self.assertRaises(FileNotFoundError):
            validate_toggle_file(str(self.config_path))

    def test_08_empty_toggles(self):
        self.write_config({
            "environment": "production",
            "toggles": {}
        })

        with self.assertRaises(ValueError):
            validate_toggle_file(str(self.config_path))

    def test_09_invalid_json(self):
        self.config_path.write_text(
            "{invalid json",
            encoding="utf-8"
        )

        with self.assertRaises(json.JSONDecodeError):
            validate_toggle_file(str(self.config_path))


if __name__ == "__main__":
    unittest.main()
