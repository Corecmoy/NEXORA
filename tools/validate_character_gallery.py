#!/usr/bin/env python3
"""Static regression checks for the native 2D main-menu character archive.

The menu uses a compact menu_specs table rather than one Button variable per
entry. Sprite drawing also assigns directional textures to a local view before
drawing; validate that data flow instead of requiring a brittle literal call.
"""
from pathlib import Path
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")

checks = {
    "main menu exposes character archive": (
        '["ПЕРСОНАЖИ", _open_character_gallery]' in source
        and "menu_button.pressed.connect(menu_specs[i][1])" in source
        and "for i in range(menu_specs.size()):" in source
    ) or (
        'gallery_button.text = "ПЕРСОНАЖИ"' in source
        and "gallery_button.pressed.connect(_open_character_gallery)" in source
    ),
    "archive can open and close": "func _open_character_gallery()" in source and "func _close_character_gallery()" in source,
    "nine story characters are selectable": (
        "for i in range(9):" in source
        and '["ИВАН", "АСЯ", "БОРИС", "Б. ХОППЕР", "БУЛЬБИК", "МИСС МУРР", "МАДАМ САЛЬДО", "ПИНГ", "ХОЗЯЙКА КАФЕ"]' in source
    ),
    "each profile has a description": "var descriptions := [" in source and "gallery_description_label.text = descriptions[gallery_selected]" in source,
    "mascots use their actual sprite assets": (
        "var mascot_view: Texture2D = mascot_sprite_textures[idx]" in source
        and "draw_texture_rect(mascot_view," in source
    ),
    "mascot archive preview has idle and signature motion": (
        "func _draw_mascot_animation_overlay(index: int" in source
        and "var blink_period :=" in source
        and "var sniff :=" in source
        and "var ear_twitch :=" in source
    ),
    "Ivan uses his animated player sprite": (
        "var player_view: Texture2D = player_sprite_textures[0]" in source
        and "draw_texture_rect(player_view," in source
    ),
    "human NPC profiles have an animated preview including the cafe owner": (
        "gallery_selected == 8" in source
        and "human_animation_index := 0 if gallery_selected == 1 else (1 if gallery_selected == 2 else 2)" in source
        and "human_sprite_textures[human_offset + pose]" in source
        and "var breath := sin(t * (1.35 if gallery_selected == 1 else (0.9 if gallery_selected == 2 else 0.72)))" in source
        and "draw_set_transform(Vector2(x, y + breath)" in source
    ),
    "archive is rendered only while menu is active": "if gallery_open:" in source and "_draw_character_gallery_art()" in source,
    "archive panel is layered over menu": "gallery_panel.visible = true" in source and "menu_panel.visible = false" in source,
}

failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " - " + name)
if failed:
    raise SystemExit(f"{len(failed)} character archive checks failed")
print(f"All {len(checks)} character archive checks passed.")
