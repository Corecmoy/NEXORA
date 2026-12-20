from pathlib import Path
import sys

root = Path(sys.argv[1])
small = root / "art/release_import/NEXORA_ASSETS"
full = root / "art/release_import_full"
if not small.is_dir() or not full.is_dir():
    raise SystemExit("One of the release art folders is missing.")

required_companion = [
    "CHARACTERS/BORIS/boris_front.png",
    "CHARACTERS/ARKADY/arkady_front.png",
    "UI/MENU/menu_background.png",
]
missing = [p for p in required_companion if not (small / p).is_file()]
if missing:
    raise SystemExit("Missing Boris/Arkady/menu assets: " + ", ".join(missing))

rooms = [
    "office", "corridor", "workshop", "restroom", "public_park", "generator_shed",
    "reception", "archive", "security_room", "cafeteria", "locker_room", "infirmary",
    "loading_bay", "storage", "service_tunnel", "roof", "city_street", "ivan_home",
    "mayak_cafe", "parts_storage", "springlock_room", "old_hopper_store",
]
backgrounds = full / "backgrounds/logic_320x180"
missing_bg = [name for name in rooms if not (backgrounds / (name + ".png")).is_file()]
if missing_bg:
    raise SystemExit("Missing full-resolution 2D room plates: " + ", ".join(missing_bg))

characters = ["bublik", "miss_murr", "madam_saldo", "ping", "hopper", "ivan"]
missing_chars = []
for name in characters:
    for folder, filename in [
        ("idle", f"{name}_idle_000.png"),
        ("walk", f"{name}_walk_000.png"),
        ("run", f"{name}_run_000.png"),
        ("walk_right", f"{name}_walk_right_000.png"),
    ]:
        if not (full / "characters" / name / folder / filename).is_file():
            missing_chars.append(f"{name}/{folder}/{filename}")
if missing_chars:
    raise SystemExit("Missing character animation frames: " + ", ".join(missing_chars))

for relative in [
    "objects/door/door_closed.png",
    "objects/monitor/monitor_on.png",
    "objects/generator/generator_running.png",
    "inventory/flashlight/flashlight_off.png",
    "inventory/oilcan/oilcan_normal.png",
    "inventory/notebook/notebook_normal.png",
    "effects/footstep_dust/footstep_dust_000.png",
]:
    if not (full / relative).is_file():
        raise SystemExit("Missing object/inventory/effect art: " + relative)

source_art = root / "art/room_backgrounds"
missing_original = [name for name in rooms if not (source_art / (name + ".svg")).is_file()]
if missing_original:
    raise SystemExit("Original fallback room plates were lost: " + ", ".join(missing_original))

script = (root / "scripts/pixel_game.gd").read_text(encoding="utf-8")
for marker in [
    "_load_full_release_animation_texture",
    "_load_full_release_object_texture",
    "_load_full_release_inventory_icon",
    "release_import_full/backgrounds/logic_320x180",
]:
    if marker not in script:
        raise SystemExit("Runtime full-release integration marker missing: " + marker)

small_pngs = sum(1 for p in small.rglob("*.png") if p.is_file())
full_pngs = sum(1 for p in full.rglob("*.png") if p.is_file())
if small_pngs < 442 or full_pngs < 12000:
    raise SystemExit(f"Unexpected art count: companion={small_pngs}, full={full_pngs}")
print(f"Validated 22 room backgrounds, six full animation libraries, Boris/Arkady, {full_pngs} full-pack PNGs, and {small_pngs} companion PNGs.")
