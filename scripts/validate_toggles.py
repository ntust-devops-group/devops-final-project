import json
from pathlib import Path

REQUIRED_KEYS = {"enabled", "owner", "description"}

def validate_toggle_file(file_path: str = "config/feature_toggles.json") -> bool:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Config not found: {file_path}")

    data = json.loads(path.read_text(encoding="utf-8"))
    toggles = data.get("toggles", {})
    if not toggles:
        raise ValueError("No feature toggles defined")

    for name, cfg in toggles.items():
        missing = REQUIRED_KEYS - set(cfg.keys())
        if missing:
            raise ValueError(f"Toggle '{name}' missing required keys: {missing}")
        if not isinstance(cfg["enabled"], bool):
            raise TypeError(f"Toggle '{name}' field 'enabled' must be boolean")
    return True

if __name__ == "__main__":
    validate_toggle_file()
    print("Feature toggle configuration validated successfully.")
