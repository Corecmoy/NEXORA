#!/usr/bin/env python3
"""Validate the complete 24-frame source animation set for every inventory item."""
from pathlib import Path
import sys

ITEMS = (
    "flashlight", "tablet", "keyring", "notebook", "canister", "medicine",
    "drink", "toolbox", "cassette", "badge", "fuse", "springlock_tool",
)
ACTIONS = ("idle", "pickup", "use", "inspect", "drop", "damaged", "open", "close")
FRAMES = 24


def main() -> None:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("art/items")
    checked = 0
    for item in ITEMS:
        folder = root / item
        for action in ACTIONS:
            signatures = set()
            for frame in range(FRAMES):
                path = folder / f"{action}_{frame:02d}.svg"
                if not path.is_file():
                    raise SystemExit(f"Missing item animation frame: {path}")
                signatures.add(path.read_text(encoding="utf-8"))
                checked += 1
            if len(signatures) < 16:
                raise SystemExit(f"{item}/{action}: only {len(signatures)} distinct frames")
    if checked != 2304:
        raise SystemExit(f"Expected 2304 item frames, checked {checked}")
    print(f"Validated {checked} distinct-source item animation frames across {len(ITEMS) * len(ACTIONS)} actions")


if __name__ == "__main__":
    main()
