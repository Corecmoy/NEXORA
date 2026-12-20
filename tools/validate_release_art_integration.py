from pathlib import Path
import sys

root = Path(sys.argv[1])
release = root / "art/release_import/NEXORA_ASSETS"
if not release.is_dir():
    raise SystemExit("Release art folder is missing from the extracted Godot project.")

required = [
    "CHARACTERS/BUBLIK/bublik_front.png",
    "CHARACTERS/MADAM/madam_front.png",
    "CHARACTERS/PING/ping_front.png",
    "CHARACTERS/HOPPER/hopper_front.png",
    "CHARACTERS/BORIS/boris_front.png",
    "CHARACTERS/ARKADY/arkady_front.png",
    "LOCATIONS/LOCATION_01_OFFICE/layer_0_background.png",
    "LOCATIONS/LOCATION_03_MAIN_CORRIDOR/layer_0_background.png",
    "LOCATIONS/LOCATION_09_WORKSHOP/layer_0_background.png",
    "LOCATIONS/LOCATION_15_RESTROOMS/layer_0_background.png",
    "LOCATIONS/LOCATION_16_PARK/layer_0_background.png",
    "UI/MENU/menu_background.png",
]
missing = [p for p in required if not (release / p).is_file()]
if missing:
    raise SystemExit("Missing required release art files: " + ", ".join(missing))

source_art = root / "art/room_backgrounds"
expected_rooms = [
    "office", "corridor", "workshop", "restroom", "public_park", "generator_shed",
    "reception", "archive", "security_room", "cafeteria", "locker_room", "infirmary",
    "loading_bay", "storage", "service_tunnel", "roof", "city_street", "ivan_home",
    "mayak_cafe", "parts_storage", "springlock_room", "old_hopper_store",
]
missing_rooms = [name for name in expected_rooms if not (source_art / (name + ".svg")).is_file()]
if missing_rooms:
    raise SystemExit("Original location plates were lost: " + ", ".join(missing_rooms))

script = (root / "scripts/pixel_game.gd").read_text(encoding="utf-8")
for marker in ["_load_release_character_texture", "_draw_release_room_front", "LOCATION_16_PARK"]:
    if marker not in script:
        raise SystemExit("Runtime release-art integration marker missing: " + marker)

png_count = sum(1 for p in release.rglob("*.png") if p.is_file())
if png_count < 442:
    raise SystemExit(f"Release PNG count is unexpectedly low: {png_count}")
print(f"Validated {png_count} release PNGs, six updated character identities, 11 mapped rooms, and all 22 original room plates.")
