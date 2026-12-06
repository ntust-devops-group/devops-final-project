"""Issue #22: end-to-end checks from config validation to runtime toggles."""

import json
import tempfile
import unittest
from pathlib import Path

from scripts.validate_toggles import validate_toggle_file
from src.toggle_service import get_all_toggles, is_enabled


PROJECT_ROOT = Path(__file__).resolve().parents[1]
QUICK = "quick_offer"
SEARCH = "instant_search_suggest"


class TestE2EDemoFlow(unittest.TestCase):
    def setUp(self):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        self.config_path = Path(temp_dir.name) / "feature_toggles.json"

    def write_config(self, quick=False, search=False):
        data = {
            "environment": "production",
            "toggles": {
                QUICK: {
                    "enabled": quick,
                    "owner": "qa",
                    "description": "Quick offer feature",
                },
                SEARCH: {
                    "enabled": search,
                    "owner": "qa",
                    "description": "Instant search suggestion feature",
                },
            },
        }
        self.config_path.write_text(
            json.dumps(data, indent=2), encoding="utf-8"
        )
        return data

    def assert_valid_flow(self, quick, search):
        """Validate the JSON, then read it through the actual runtime service."""
        self.write_config(quick=quick, search=search)
        self.assertTrue(validate_toggle_file(str(self.config_path)))
        self.assertEqual(
            get_all_toggles(self.config_path),
            {QUICK: quick, SEARCH: search},
        )
        for feature, expected in ((QUICK, quick), (SEARCH, search)):
            with self.subTest(feature=feature):
                self.assertIs(is_enabled(feature, self.config_path), expected)
        self.assertFalse(is_enabled("unknown_feature", self.config_path))

    def test_01_default_safe_mode(self):
        self.assert_valid_flow(quick=False, search=False)

    def test_02_quick_offer_only(self):
        self.assert_valid_flow(quick=True, search=False)

    def test_03_instant_search_only(self):
        self.assert_valid_flow(quick=False, search=True)

    def test_04_both_features_enabled(self):
        self.assert_valid_flow(quick=True, search=True)

    def test_05_actual_production_config_is_safe(self):
        production_path = PROJECT_ROOT / "config" / "feature_toggles.json"
        self.assertTrue(validate_toggle_file(str(production_path)))
        config = json.loads(production_path.read_text(encoding="utf-8"))
        self.assertEqual(config["environment"], "production")
        runtime_states = get_all_toggles(production_path)
        self.assertTrue(runtime_states)
        for feature in (QUICK, SEARCH):
            with self.subTest(feature=feature):
                self.assertIn(feature, runtime_states)
                self.assertIs(runtime_states[feature], False)
                self.assertFalse(is_enabled(feature, production_path))
        self.assertTrue(all(value is False for value in runtime_states.values()))

    def test_06_invalid_enabled_type_fails_closed(self):
        data = self.write_config()
        data["toggles"][QUICK]["enabled"] = "true"
        self.config_path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaises(TypeError):
            validate_toggle_file(str(self.config_path))
        self.assertEqual(get_all_toggles(self.config_path), {})
        self.assertFalse(is_enabled(QUICK, self.config_path))

    def test_07_missing_required_field_rejected(self):
        data = self.write_config()
        del data["toggles"][QUICK]["owner"]
        self.config_path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaises(ValueError):
            validate_toggle_file(str(self.config_path))

    def test_08_missing_config_fails_closed(self):
        with self.assertRaises(FileNotFoundError):
            validate_toggle_file(str(self.config_path))
        self.assertEqual(get_all_toggles(self.config_path), {})
        self.assertFalse(is_enabled(QUICK, self.config_path))

    def test_09_malformed_json_fails_closed(self):
        self.config_path.write_text("{invalid json", encoding="utf-8")
        with self.assertRaises(json.JSONDecodeError):
            validate_toggle_file(str(self.config_path))
        self.assertEqual(get_all_toggles(self.config_path), {})
        self.assertFalse(is_enabled(SEARCH, self.config_path))

    def test_10_empty_toggles_rejected(self):
        self.config_path.write_text(
            json.dumps({"environment": "production", "toggles": {}}),
            encoding="utf-8",
        )
        with self.assertRaises(ValueError):
            validate_toggle_file(str(self.config_path))
        self.assertEqual(get_all_toggles(self.config_path), {})


if __name__ == "__main__":
    unittest.main()
