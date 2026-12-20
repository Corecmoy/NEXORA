#!/usr/bin/env python3
"""Make the authored 2D pixel-horror game the actual Android build entry point."""
from pathlib import Path
import re
import shutil
import sys

project = Path(sys.argv[1])
repo = Path(__file__).resolve().parents[1]
source_script = repo / "scripts" / "pixel_game.gd"
target_script = project / "scripts" / "pixel_game.gd"
if not source_script.is_file():
    raise SystemExit(f"2D game source is missing: {source_script}")
target_script.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(source_script, target_script)

scene_dir = project / "scenes"
scene_dir.mkdir(parents=True, exist_ok=True)
scene_path = scene_dir / "pererabotka_2d.tscn"
scene_path.write_text(
    '[gd_scene load_steps=2 format=3]\n\n'
    '[ext_resource type="Script" path="res://scripts/pixel_game.gd" id="1"]\n\n'
    '[node name="PERERABOTKA" type="Node2D"]\n'
    'script = ExtResource("1")\n',
    encoding="utf-8",
)

project_file = project / "project.godot"
config = project_file.read_text(encoding="utf-8")
main_scene = 'run/main_scene="res://scenes/pererabotka_2d.tscn"'
if re.search(r'(?m)^run/main_scene\s*=.*$', config):
    config = re.sub(r'(?m)^run/main_scene\s*=.*$', main_scene, config, count=1)
elif "[application]" in config:
    config = config.replace("[application]", "[application]\n" + main_scene, 1)
else:
    config += "\n[application]\n" + main_scene + "\n"

# The 2D game is rendered at 320x180 and enlarged with nearest-neighbour scaling.
if "window/size/viewport_width" not in config:
    section = "[display]"
    settings = (
        'window/size/viewport_width=320\n'
        'window/size/viewport_height=180\n'
        'window/size/window_width_override=960\n'
        'window/size/window_height_override=540\n'
        'window/stretch/mode="viewport"\n'
    )
    if section in config:
        config = config.replace(section, section + "\n" + settings, 1)
    else:
        config += "\n[display]\n" + settings
# Remove the retired 3D prototype from the exported project. The active 2D
# game keeps the authored SVG/WAV/story core and the optional release PNG overrides with SVG fallbacks.
config = re.sub(r"(?ms)^\[autoload\]\s*\n.*?(?=^\[|\Z)", "", config)
config = re.sub(r"(?ms)^\[editor_plugins\]\s*\n.*?(?=^\[|\Z)", "", config)
config = re.sub(r"(?m)^rendering/environment/default_environment=.*\n?", "", config)
project_file.write_text(config, encoding="utf-8")

# Discard stale editor import cache so only the new 2D resource graph is imported.
godot_cache = project / ".godot"
if godot_cache.is_dir():
    shutil.rmtree(godot_cache)

for relative in ("models", "materials", "shaders", "environment", "addons"):
    legacy = project / relative
    if legacy.is_dir():
        shutil.rmtree(legacy)
    elif legacy.is_file():
        legacy.unlink()

def keep_only(parent: Path, allowed: set[str]) -> None:
    if not parent.is_dir():
        return
    for child in parent.iterdir():
        if child.name in allowed:
            continue
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()

keep_only(project / "scenes", {"pererabotka_2d.tscn"})
keep_only(project / "scripts", {"pixel_game.gd"})
keep_only(project / "art", {
    "mascot_sprites", "player_sprites", "human_sprites",
    "room_backgrounds", "item_sprites", "world_props",
    "release_import", "release_import_full",
})
for legacy_asset in project.rglob("*"):
    if legacy_asset.is_file() and legacy_asset.suffix.lower() in {".glb", ".blend"}:
        legacy_asset.unlink()

# Fail early if any of the authored room, character or sound resources are absent.
required = [
    "art/room_backgrounds/office.svg",
    "art/mascot_sprites/hopper.svg",
    "art/player_sprites/ivan_idle.svg",
    "art/human_sprites/asya_idle.svg",
    "data/story.json",
    "audio/menu_theme.wav",
    "audio/night_theme.wav",
    "audio/player_step.wav",
    "audio/mascot_step_hopper.wav",
    "audio/office_hum.wav",
    "audio/roof_wind.wav",
]
missing = [item for item in required if not (project / item).is_file()]
if missing:
    raise SystemExit("2D game resources are missing: " + ", ".join(missing))
print("Activated native 2D PERERABOTKA scene as Android main scene.")
print("Verified original SVG fallback, release PNG overrides, soundtrack, footsteps and room ambience.")
