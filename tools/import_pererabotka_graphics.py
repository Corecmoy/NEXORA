#!/usr/bin/env python3
"""Import the PERERABOTKA graphics pack without modifying source PNG files.

Usage:
  python tools/import_pererabotka_graphics.py /path/to/pererabotka_graphics_pack.zip

The script copies approved assets into defold/assets/graphics_pack/imported/.
It excludes only unconfirmed character IDs: maria, stepan, olga, viktor.
It preserves each PNG's original bytes and relative path. It does not edit runtime
references, resize images, build the game, or run tests.
"""
from __future__ import annotations

import argparse
import json
import shutil
import zipfile
from pathlib import Path

EXCLUDED_CHARACTERS = {"maria", "stepan", "olga", "viktor"}
ALLOWED_CHARACTER_IDS = {
    "ivan", "bublik", "miss_murr", "madam_saldo", "ping", "hopper"
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("--destination", type=Path,
                        default=Path("defold/assets/graphics_pack/imported"))
    args = parser.parse_args()

    if not args.archive.is_file():
        raise SystemExit(f"Archive not found: {args.archive}")

    with zipfile.ZipFile(args.archive) as zf:
        manifest = json.loads(zf.read("manifest.json"))
        approved = []
        for item in manifest:
            category = item.get("category")
            subject = item.get("subject")
            if category == "characters":
                if subject in EXCLUDED_CHARACTERS:
                    continue
                if subject not in ALLOWED_CHARACTER_IDS:
                    continue
            approved.append(item)

        destination = args.destination
        destination.mkdir(parents=True, exist_ok=True)
        for item in approved:
            rel = Path(item["path"])
            # Reject paths that could escape the destination.
            if rel.is_absolute() or ".." in rel.parts:
                raise SystemExit(f"Unsafe archive path: {rel}")
            target = destination / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(item["path"]) as src, target.open("wb") as dst:
                shutil.copyfileobj(src, dst)

        (destination / "manifest.filtered.json").write_text(
            json.dumps(approved, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"Imported {len(approved)} listed assets to {destination}")
        print("PNG bytes, dimensions, and filenames are preserved.")
        print("Runtime references were not changed; verify IDs before wiring assets.")


if __name__ == "__main__":
    main()
