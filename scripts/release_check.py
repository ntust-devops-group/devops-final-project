import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.validate_toggles import validate_toggle_file


REQUIRED_FILES = [
    "config/feature_toggles.json",
    "scripts/validate_toggles.py",
    "scripts/release_check.py",
    "tests/test_feature_toggles.py",
    ".github/workflows/ci.yml",
    "docs/DEMO_RUNBOOK.md",
]


def check_required_files() -> list[str]:
    missing = []
    for rel_path in REQUIRED_FILES:
        if not (ROOT_DIR / rel_path).is_file():
            missing.append(rel_path)
    return missing


def check_safe_production_defaults(config_path: Path) -> list[str]:
    data = json.loads(config_path.read_text(encoding="utf-8"))
    errors = []
    if data.get("environment") != "production":
        errors.append(
            f"Expected environment 'production', got '{data.get('environment')}'"
        )
    for name, cfg in data.get("toggles", {}).items():
        if cfg.get("enabled") is not False:
            errors.append(f"Toggle '{name}' must default to False before release")
    return errors


def main() -> int:
    print("=== Running Pre-Release Readiness Check ===")
    missing = check_required_files()
    if missing:
        print(f"[FAIL] Missing required deliverables: {', '.join(missing)}")
        return 1
    print("[PASS] All required deliverables exist.")

    config_path = ROOT_DIR / "config" / "feature_toggles.json"
    validate_toggle_file(str(config_path))
    print("[PASS] Feature toggle schema validation succeeded.")

    default_errors = check_safe_production_defaults(config_path)
    if default_errors:
        for err in default_errors:
            print(f"[FAIL] {err}")
        return 1
    print("[PASS] All production feature toggles default safely to False.")

    print("=== Release Readiness Check Passed (Exit 0) ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())