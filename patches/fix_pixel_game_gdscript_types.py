#!/usr/bin/env python3
"""Apply explicit GDScript types required by Godot 4.4's strict inference."""
from pathlib import Path
import sys

project = Path(sys.argv[1])
target = project / "scripts" / "pixel_game.gd"
source = target.read_text(encoding="utf-8")

replacements = {
    'var base_path := "res://art/mascot_sprites/" + sprite_name':
        'var base_path: String = "res://art/mascot_sprites/" + sprite_name',
    'var pose_path := base_path + "_" + pose':
        'var pose_path: String = base_path + "_" + pose',
    'var frame_path := base_path + "_" + action_name + "_" + str(frame_index).pad_zeros(2)':
        'var frame_path: String = base_path + "_" + action_name + "_" + str(frame_index).pad_zeros(2)',
    'var texture_path := base_path + extension':
        'var texture_path: String = base_path + extension',
    'var frame_path := base_path + "_" + animation_name + "_" + str(frame_index).pad_zeros(2)':
        'var frame_path: String = base_path + "_" + animation_name + "_" + str(frame_index).pad_zeros(2)',
    'var path := "res://art/item_sprites/" + item_name + "/" + action_name + "_" + str(frame_index).pad_zeros(2) + ".svg"':
        'var path: String = "res://art/item_sprites/" + item_name + "/" + action_name + "_" + str(frame_index).pad_zeros(2) + ".svg"',
    'var prop_path := "res://art/world_props/" + prop_name + ".svg"':
        'var prop_path: String = "res://art/world_props/" + prop_name + ".svg"',
    'var direct_interact := event is InputEventKey and event.pressed and not event.echo and event.keycode in [KEY_E, KEY_ENTER, KEY_KP_ENTER, KEY_SPACE]':
        'var direct_interact: bool = event is InputEventKey and event.pressed and not event.echo and event.keycode in [KEY_E, KEY_ENTER, KEY_KP_ENTER, KEY_SPACE]',
    'var hearing_gain := [0.48, 0.35, 0.58, 0.62, 0.42][index]':
        'var hearing_gain: float = [0.48, 0.35, 0.58, 0.62, 0.42][index]',
    'var current := room == id':
        'var current: bool = room == id',
    'var destination := map_destination_room == id':
        'var destination: bool = map_destination_room == id',
    'var quest_target := day_mode and not day_quest_done and _day_quest_target_room() == id':
        'var quest_target: bool = day_mode and not day_quest_done and _day_quest_target_room() == id',
}
for old, new in replacements.items():
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one occurrence of {old!r}; found {count}")
    source = source.replace(old, new, 1)

# Also make the lazily resolved world-prop frame path explicit.
old = 'var frame_path := "res://art/world_props/" + prop_name + "/" + action_name + "_" + str(frame_index).pad_zeros(2) + ".svg"'
new = 'var frame_path: String = "res://art/world_props/" + prop_name + "/" + action_name + "_" + str(frame_index).pad_zeros(2) + ".svg"'
if source.count(old) != 1:
    raise SystemExit("Expected exactly one world-prop frame_path declaration.")
source = source.replace(old, new, 1)

target.write_text(source, encoding="utf-8")
print(f"Applied {len(replacements) + 1} explicit GDScript type annotations to {target}.")
