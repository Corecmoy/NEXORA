from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
validator = root / "tools" / "validate_project.py"
validator.parent.mkdir(parents=True, exist_ok=True)

# The shipped game is native 2D pixel art. The archive's original validator
# belongs to the retired 3D prototype and must not require Blender/GLB assets.
validator_source = r'''#!/usr/bin/env python3
"""Validate the complete native 2D PERERABOTKA content pack."""
from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
errors = []

def require(condition, message):
    if not condition:
        errors.append(message)

game_path = ROOT / "scripts" / "pixel_game.gd"
require(game_path.is_file(), "scripts/pixel_game.gd is missing")
game = game_path.read_text(encoding="utf-8") if game_path.is_file() else ""

require(game.startswith("extends Node2D"), "native gameplay is not a Node2D scene")
for token in ("const W := 320", "const H := 180", "func _draw()", "func _update_enemies(", "func _interact() -> void:"):
    require(token in game, f"core 2D gameplay feature missing: {token}")
for token in ("Node3D", "CharacterBody3D", "Sprite3D", "MeshInstance3D", ".glb"):
    require(token not in game, f"retired 3D dependency remains in active game script: {token}")

story_path = ROOT / "data" / "story.json"
require(story_path.is_file(), "data/story.json is missing")
if story_path.is_file():
    try:
        story = json.loads(story_path.read_text(encoding="utf-8"))
        chapters = story.get("chapters", [])
        require(len(chapters) >= 12, "story pack must contain prologue, six nights and five day chapters")
        ids = [chapter.get("id") for chapter in chapters]
        require(len(ids) == len(set(ids)), "story chapter IDs are duplicated")
        require(all(chapter.get("lines") for chapter in chapters), "a story chapter has no dialogue lines")
        dialogue_lines = [line for chapter in chapters for line in chapter.get("lines", [])]
        require(all(line.get("speaker") and line.get("text") for line in dialogue_lines),
                "story dialogue has a missing speaker or text")
    except (ValueError, TypeError) as exc:
        errors.append(f"story manifest is invalid: {exc}")

# Five mascots have 23 actions and five human characters have 17 actions;
# each action has 90 temporal poses and front/rear/side directional art.
actions = ("idle", "walk", "run", "turn", "investigate", "attack", "jumpscare",
           "locker_search", "damaged", "death", "door_open", "door_close",
           "interact", "item_pickup", "use_tool", "hurt", "talk", "vocalize", "mechanical",
           "look_camera", "track_player", "listen", "smash_prop", "yank_cable", "collapse")
action_pattern = re.compile(r"^.+_(" + "|".join(actions) + r")_(\d{2})$")
character_roots = (
    ROOT / "art" / "mascot_sprites",
    ROOT / "art" / "player_sprites",
    ROOT / "art" / "human_sprites",
)
source_frames = []
direction_frames = []
for folder in character_roots:
    require(folder.is_dir(), f"character sprite directory missing: {folder.relative_to(ROOT)}")
    if not folder.is_dir():
        continue
    for path in folder.glob("*.svg"):
        stem = path.stem
        match = action_pattern.match(stem)
        if match:
            source_frames.append(path)
        elif re.match(r"^.+_(" + "|".join(actions) + r")_(\d{2})_(front|back|side)$", stem):
            direction_frames.append(path)
require(len(source_frames) == 18000, f"expected 18,000 authored temporal character poses, found {len(source_frames)}")
require(len(direction_frames) == 54000, f"expected 54,000 directional character frame assets, found {len(direction_frames)}")

room_root = ROOT / "art" / "room_backgrounds"
rooms = ("office", "corridor", "workshop", "restroom", "public_park", "generator_shed",
         "reception", "archive", "security_room", "cafeteria", "locker_room", "infirmary",
         "loading_bay", "storage", "service_tunnel", "roof", "city_street", "ivan_home",
         "mayak_cafe", "parts_storage", "springlock_room", "old_hopper_store")
for room in rooms:
    path = room_root / f"{room}.svg"
    require(path.is_file() and path.stat().st_size > 1000, f"missing detailed room art: {room}")

item_frames = list((ROOT / "art" / "item_sprites").glob("*/*.svg"))
require(len(item_frames) == 768, f"expected 768 item animation frames, found {len(item_frames)}")
world_prop_root = ROOT / "art" / "world_props"
world_prop_dirs = [path for path in world_prop_root.iterdir() if path.is_dir()] if world_prop_root.is_dir() else []
world_prop_frames = list(world_prop_root.glob("*/*.svg")) if world_prop_root.is_dir() else []
require(len(world_prop_dirs) >= 90, f"expected at least 90 animated world prop families, found {len(world_prop_dirs)}")
require(len(world_prop_frames) >= 500, f"expected at least 500 animated world prop frames, found {len(world_prop_frames)}")

audio_root = ROOT / "audio"
require(audio_root.is_dir(), "audio directory is missing")
require(len(list(audio_root.glob("*.wav"))) >= 100, "generated audio pack is incomplete")

if errors:
    print("2D CONTENT VALIDATION FAILED")
    for error in errors:
        print(" - " + error)
    raise SystemExit(1)

print(f"2D CONTENT VALIDATION OK — {len(chapters)} chapters, {len(dialogue_lines)} dialogue lines,")
print(f"{len(source_frames)} temporal character poses, {len(direction_frames)} directional frames,")
print(f"{len(item_frames)} item frames, {len(world_prop_dirs)} world prop families and {len(world_prop_frames)} prop frames, {len(rooms)} rooms and {len(list(audio_root.glob('*.wav')))} WAV assets.")
'''

validator.write_text(validator_source, encoding="utf-8")
print("Replaced retired 3D project validator with a complete 2D pixel-game content validator.")
