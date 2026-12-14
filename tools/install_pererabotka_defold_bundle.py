#!/usr/bin/env python3
"""Install the prepared Pererabotka graphics bundle into the Defold project.

Usage:
  python tools/install_pererabotka_defold_bundle.py /path/to/pererabotka_defold_import_bundle.zip

The ZIP already contains Defold-relative paths. PNG files are copied byte-for-byte.
No build or tests are run by this installer.
"""
from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ATLAS_FILES = (
    "defold/assets/rooms.atlas",
    "defold/assets/characters.atlas",
    "defold/assets/mascot_actions.atlas",
    "defold/assets/human_actions.atlas",
    "defold/assets/player_side.atlas",
    "defold/assets/player_back.atlas",
    "defold/assets/props.atlas",
    "defold/assets/items.atlas",
    "defold/assets/effects.atlas",
    "defold/assets/branding.atlas",
)
GUI_FILE = ROOT / "defold/main/main.gui"
EFFECTS_TEXTURE = '''textures {
  name: "effects"
  texture: "/assets/effects.atlas"
}
'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path, help="Prepared Defold import ZIP")
    args = parser.parse_args()
    if not args.bundle.is_file():
        parser.error(f"Bundle not found: {args.bundle}")

    with zipfile.ZipFile(args.bundle) as archive:
        bad = archive.testzip()
        if bad:
            raise SystemExit(f"Corrupt ZIP member: {bad}")
        names = set(archive.namelist())
        missing = [name for name in ATLAS_FILES if name not in names]
        if missing:
            raise SystemExit("Bundle missing atlas files: " + ", ".join(missing))

        # Prevent ZIP path traversal; only extract project-relative bundle members.
        for member in archive.infolist():
            if member.is_dir():
                continue
            target = (ROOT / member.filename).resolve()
            if ROOT.resolve() not in target.parents:
                raise SystemExit(f"Unsafe archive path: {member.filename}")
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(member) as src, target.open("wb") as dst:
                while chunk := src.read(1024 * 1024):
                    dst.write(chunk)

    gui = GUI_FILE.read_text(encoding="utf-8")
    if 'name: "effects"' not in gui:
        GUI_FILE.write_text(gui.rstrip() + "\n" + EFFECTS_TEXTURE, encoding="utf-8")

    # Verify that every image path declared by each atlas now exists in the project.
    missing_images: list[str] = []
    for relative in ATLAS_FILES:
        atlas = ROOT / relative
        text = atlas.read_text(encoding="utf-8")
        for image_path in re.findall(r'\bimage:\s*"([^"]+)"', text):
            disk_path = ROOT / "defold" / image_path.lstrip("/")
            if not disk_path.is_file():
                missing_images.append(f"{relative}: {image_path}")
    if missing_images:
        raise SystemExit("Missing atlas images:\n" + "\n".join(missing_images[:100]))

    print("Graphics bundle installed.")
    print(f"Atlases checked: {len(ATLAS_FILES)}")
    print("PNG files were copied without resizing or re-encoding.")
    print("No build or tests were run.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
