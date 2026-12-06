
import io
import json
import tempfile
import unittest

from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import release_check


class TestReleaseReadiness(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.root = Path(self.temp_dir.name)
        self.config_path = (
            self.root / "config" / "feature_toggles.json"
        )

        root_patcher = patch.object(
            release_check, "ROOT_DIR", self.root
        )
        root_patcher.start()
        self.addCleanup(root_patcher.stop)

    def create_required_files(self):
        """Create temporary release deliverables."""
        for rel_path in release_check.REQUIRED_FILES:
            file_path = self.root / rel_path
            file_path.parent.mkdir(
                parents=True, exist_ok=True
            )
            file_path.touch()

    def write_config(
        self,
        environment="production",
        quick_offer=False,
        instant_search=False
    ):
        """Create a temporary feature toggle config."""
        self.config_path.parent.mkdir(
            parents=True, exist_ok=True
        )

        data = {
            "environment": environment,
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

    # T01: All required files exist
    def test_01_all_required_files_exist(self):
        self.create_required_files()

        result = release_check.check_required_files()

        self.assertEqual(result, [])

    # T02: A required file is missing
    def test_02_missing_required_file(self):
        self.create_required_files()

        missing_file = "docs/DEMO_RUNBOOK.md"
        (self.root / missing_file).unlink()

        result = release_check.check_required_files()

        self.assertEqual(result, [missing_file])

    # T03: Safe production defaults
    def test_03_safe_production_defaults(self):
        self.write_config()

        errors = (
            release_check.check_safe_production_defaults(
                self.config_path
            )
        )

        self.assertEqual(errors, [])

    # T04: Invalid production environment
    def test_04_invalid_environment(self):
        self.write_config(environment="development")

        errors = (
            release_check.check_safe_production_defaults(
                self.config_path
            )
        )

        self.assertEqual(len(errors), 1)
        self.assertIn(
            "Expected environment 'production'",
            errors[0]
        )

    # T05: Enabled production toggle
    def test_05_enabled_production_toggle(self):
        self.write_config(quick_offer=True)

        errors = (
            release_check.check_safe_production_defaults(
                self.config_path
            )
        )

        self.assertEqual(len(errors), 1)
        self.assertIn("quick_offer", errors[0])

    # T06: Invalid boolean values
    def test_06_invalid_boolean_value(self):
        for invalid_value in ("false", 0, None):
            with self.subTest(value=invalid_value):
                self.write_config(
                    quick_offer=invalid_value
                )

                errors = (
                    release_check.check_safe_production_defaults(
                        self.config_path
                    )
                )

                self.assertEqual(len(errors), 1)
                self.assertIn("quick_offer", errors[0])

    # T07: Successful release readiness check
    def test_07_release_check_success(self):
        self.create_required_files()
        self.write_config()

        output = io.StringIO()

        with patch.object(
            release_check, "validate_toggle_file"
        ) as validator:
            with redirect_stdout(output):
                exit_code = release_check.main()

            validator.assert_called_once_with(
                str(self.config_path)
            )

        self.assertEqual(exit_code, 0)
        self.assertIn(
            "Release Readiness Check Passed",
            output.getvalue()
        )

    # T08: Release check fails with missing files
    def test_08_release_check_missing_files(self):
        self.create_required_files()

        (self.root / "docs/DEMO_RUNBOOK.md").unlink()

        output = io.StringIO()

        with patch.object(
            release_check, "validate_toggle_file"
        ) as validator:
            with redirect_stdout(output):
                exit_code = release_check.main()

            validator.assert_not_called()

        self.assertEqual(exit_code, 1)
        self.assertIn(
            "[FAIL] Missing required deliverables",
            output.getvalue()
        )

    # T09: Release check fails with unsafe defaults
    def test_09_release_check_unsafe_defaults(self):
        self.create_required_files()
        self.write_config(quick_offer=True)

        output = io.StringIO()

        with patch.object(
            release_check, "validate_toggle_file"
        ) as validator:
            with redirect_stdout(output):
                exit_code = release_check.main()

            validator.assert_called_once_with(
                str(self.config_path)
            )

        self.assertEqual(exit_code, 1)
        self.assertIn("[FAIL]", output.getvalue())
        self.assertIn("quick_offer", output.getvalue())


if __name__ == "__main__":
    unittest.main()
