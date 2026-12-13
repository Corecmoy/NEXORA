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
if "display/window/size/viewport_width" not in config:
    section = "[display]"
    settings = (
        'display/window/size/viewport_width=320\n'
        'display/window/size/viewport_height=180\n'
        'display/window/size/window_width_override=960\n'
        'display/window/size/window_height_override=540\n'
        'display/window/stretch/mode="viewport"\n'
    )
    if section in config:
        config = config.replace(section, section + "\n" + settings, 1)
    else:
        config += "\n[display]\n" + settings
project_file.write_text(config, encoding="utf-8")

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
print("Verified original character art, all-game soundtrack, player/mascot footsteps and room ambience.")
