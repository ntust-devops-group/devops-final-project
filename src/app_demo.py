
import argparse
import json
import tempfile

from pathlib import Path
from typing import Optional

from src.toggle_service import get_all_toggles


def render_demo(
    config_path: Optional[Path] = None
) -> str:
    """Demonstrate runtime feature toggle behavior."""

    toggles = get_all_toggles(config_path)

    lines = [
        "=== NTUST Exchange Feature Demo ===",
        "",
        "[Feature Toggle Status]"
    ]

    for name, enabled in sorted(toggles.items()):
        status = "ENABLED" if enabled else "DISABLED"
        lines.append(f"{name}: {status}")

    lines.append("")
    lines.append("[Quick Offer]")

    if toggles.get("quick_offer", False):
        lines.append(
            "One-click price offer is available."
        )
    else:
        lines.append(
            "Quick offer is disabled. "
            "Use the standard offer process."
        )

    lines.append("")
    lines.append("[Instant Search Suggestions]")

    if toggles.get("instant_search_suggest", False):
        lines.append(
            "Real-time search suggestions are available."
        )
    else:
        lines.append(
            "Instant suggestions are disabled. "
            "Use standard search."
        )

    lines.append("")
    lines.append("=== Demo Completed ===")

    return "\n".join(lines)


def compare_demo():
    """Compare ON and OFF using temporary configs."""

    with tempfile.TemporaryDirectory() as temp_dir:
        config_path = (
            Path(temp_dir) / "feature_toggles.json"
        )

        for enabled in (False, True):

            data = {
                "environment": "demo",
                "toggles": {
                    "quick_offer": {
                        "enabled": enabled
                    },
                    "instant_search_suggest": {
                        "enabled": enabled
                    }
                }
            }

            config_path.write_text(
                json.dumps(data),
                encoding="utf-8"
            )

            status = "ON" if enabled else "OFF"

            print(f"\n--- DEMO: FEATURES {status} ---")
            print(render_demo(config_path))


def main():
    parser = argparse.ArgumentParser(
        description="Runtime Feature Toggle Demo"
    )

    group = parser.add_mutually_exclusive_group()

    group.add_argument(
        "--config",
        type=Path,
        help="Use an alternative configuration file"
    )

    group.add_argument(
        "--compare",
        action="store_true",
        help="Compare enabled and disabled features"
    )

    args = parser.parse_args()

    if args.compare:
        compare_demo()
    else:
        print(render_demo(args.config))


if __name__ == "__main__":
    main()
