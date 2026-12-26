#!/usr/bin/env python3
"""Validate the visual asset contract for the native 2D PERERABOTKA build."""
from pathlib import Path
from PIL import Image
import hashlib
import sys

ROOMS = [
    "office", "corridor", "workshop", "restroom", "public_park", "generator_shed",
    "reception", "archive", "security_room", "cafeteria", "locker_room", "infirmary",
    "loading_bay", "storage", "service_tunnel", "roof", "city_street", "ivan_home",
    "mayak_cafe", "parts_storage", "springlock_room", "old_hopper_store",
]
CHARACTERS = ["bublik", "miss_murr", "madam_saldo", "ping", "hopper", "ivan"]
REQUIRED_ACTIONS = ["idle", "walk", "run", "walk_right"]


def fail(message: str) -> None:
    raise SystemExit("VISUAL VALIDATION FAILED: " + message)


def main(root: Path) -> None:
    art = root / "art" / "release_import_full"
    backgrounds = art / "backgrounds" / "logic_320x180"
    if not backgrounds.is_dir():
        fail(f"missing release room backgrounds: {backgrounds}")

    hashes = {}
    for room_id, room in enumerate(ROOMS):
        path = backgrounds / f"{room}.png"
        if not path.is_file():
            fail(f"missing room background for ID {room_id}: {path.name}")
        try:
            with Image.open(path) as image:
                if image.size != (320, 180):
                    fail(f"{path.name} has size {image.size}, expected 320x180")
                image.verify()
        except Exception as exc:
            fail(f"invalid room image {path.name}: {exc}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest in hashes:
            fail(f"duplicate room plates: {hashes[digest]} and {path.name}")
        hashes[digest] = path.name

    for character in CHARACTERS:
        for action in REQUIRED_ACTIONS:
            folder = art / "characters" / character / action
            frames = sorted(folder.glob(f"{character}_{action}_*.png")) if folder.is_dir() else []
            if not frames:
                fail(f"{character} is missing required animation {action}")
            indices = []
            for frame in frames:
                suffix = frame.stem.rsplit("_", 1)[-1]
                if not suffix.isdigit():
                    fail(f"unexpected frame filename: {frame.relative_to(root)}")
                indices.append(int(suffix))
                try:
                    with Image.open(frame) as image:
                        if image.size != (112, 128):
                            fail(f"{frame.name} has size {image.size}, expected 112x128")
                        image.verify()
                except Exception as exc:
                    fail(f"invalid animation frame {frame.name}: {exc}")
            if indices != list(range(len(indices))):
                fail(f"non-contiguous {character}/{action} frame sequence: {indices[:8]}")

    script_path = root / "scripts" / "pixel_game.gd"
    if not script_path.is_file():
        fail("scripts/pixel_game.gd is missing")
    script = script_path.read_text(encoding="utf-8")
    required_markers = [
        "var full_release_character := _full_release_character_name(base_path)",
        "safe_release_fallback := _load_full_release_frame(full_release_character, \"idle\", 0)",
        "var is_legacy_human := base_path.contains(\"/human_sprites/\")",
        "var available_width := maxf(8.0, minf(max_width, float(W - safe_x - 4)))",
        "for character in word:",
        "gallery_description_label.size = Vector2(123, 68)",
        "gallery_motion.position = Vector2(163, 123)",
    ]
    for marker in required_markers:
        if marker not in script:
            fail(f"runtime visual fix missing: {marker}")
    if "draw_rect(Rect2(0, 128, W, 52), Color(\"#393a35\"))" in script:
        fail("legacy procedural floor still overlays release room art")

    total_pngs = sum(1 for path in art.rglob("*.png") if path.is_file())
    if total_pngs < 4800:
        fail(f"full release art pack is incomplete: only {total_pngs} PNG files")

    print(
        f"Visual validation passed: {len(ROOMS)} unique 320x180 rooms, "
        f"{len(CHARACTERS)} full release characters, {total_pngs} PNG assets, "
        "single-source sprite fallbacks and bounded UI text."
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: validate_visual_consistency.py PROJECT_DIR")
    main(Path(sys.argv[1]))
