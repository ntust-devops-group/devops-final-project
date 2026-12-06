
import json
from pathlib import Path
from typing import Optional


ROOT_DIR = Path(__file__).resolve().parents[1]

CONFIG_PATH = (
    ROOT_DIR / "config" / "feature_toggles.json"
)


def get_all_toggles(
    config_path: Optional[Path] = None
) -> dict[str, bool]:
    """Load all feature toggle states from JSON."""

    path = (
        Path(config_path)
        if config_path is not None
        else CONFIG_PATH
    )

    try:
        data = json.loads(
            path.read_text(encoding="utf-8")
        )
    except (OSError, ValueError):
        return {}

    if not isinstance(data, dict):
        return {}

    toggles = data.get("toggles")

    if not isinstance(toggles, dict):
        return {}

    result = {}

    for feature_name, config in toggles.items():

        if not isinstance(config, dict):
            return {}

        enabled = config.get("enabled")

        if type(enabled) is not bool:
            return {}

        result[feature_name] = enabled

    return result


def is_enabled(
    feature_name: str,
    config_path: Optional[Path] = None
) -> bool:
    """Check whether a feature is enabled."""

    toggles = get_all_toggles(config_path)

    return toggles.get(feature_name, False)
