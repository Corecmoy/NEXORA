#!/usr/bin/env python3
"""Build the native low-resolution 2D pixel gameplay entry scene, including story, saves, sound, map, CCTV and six shifts."""
from pathlib import Path
import sys

def main(project: Path) -> None:
    scene = project / "scenes" / "pixel_game.tscn"
    scene.parent.mkdir(parents=True, exist_ok=True)
    scene.write_text('''[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scripts/pixel_game.gd" id="1"]

[node name="PERERABOTKA_PIXEL" type="Node2D"]
script = ExtResource("1")
''', encoding="utf-8")
    config = project / "project.godot"
    text = config.read_text(encoding="utf-8")
    text = text.replace('run/main_scene="res://scenes/main.tscn"', 'run/main_scene="res://scenes/pixel_game.tscn"')
    text = text.replace('PixelArtStyle="*res://scripts/pixel_art_style.gd"', '')
    text = text.replace('config/description="HOPPER Inc. — оригинальная 3D-игра в жанре корпоративного хоррора."', 'config/description="HOPPER Inc. — пиксельный хоррор о ночных сменах и пяти маскотах."')
    text = text.replace('window/size/viewport_width=1280', 'window/size/viewport_width=320')
    text = text.replace('window/size/viewport_height=720', 'window/size/viewport_height=180')
    text = text.replace('window/size/window_width_override=1280', 'window/size/window_width_override=1280')
    text = text.replace('window/size/window_height_override=720', 'window/size/window_height_override=720')
    if 'textures/default_filters/use_nearest_mipmap_filter=false' not in text:
        text += '\n[rendering]\ntextures/default_filters/use_nearest_mipmap_filter=false\n'
    config.write_text(text, encoding="utf-8")
    print("Native 2D pixel scene set as Android main scene.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: pererabotka_native_pixel_game.py PROJECT_DIR")
    main(Path(sys.argv[1]))
