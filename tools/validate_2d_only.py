#!/usr/bin/env python3
"""Release gate: prove the Android entry point is the complete native 2D pixel game."""
from pathlib import Path
import re
import sys

project = Path(sys.argv[1]).resolve()
repo = Path(__file__).resolve().parents[1]
errors = []

def require(condition, message):
    if not condition:
        errors.append(message)

config_path = project / "project.godot"
scene_path = project / "scenes" / "pererabotka_2d.tscn"
game_path = project / "scripts" / "pixel_game.gd"
require(config_path.is_file(), "project.godot is missing")
require(scene_path.is_file(), "native 2D scene is missing")
require(game_path.is_file(), "pixel_game.gd is missing")

if config_path.is_file():
    config = config_path.read_text(encoding="utf-8")
    require('run/main_scene="res://scenes/pererabotka_2d.tscn"' in config,
            "Android main scene is not the native 2D scene")
if scene_path.is_file():
    scene = scene_path.read_text(encoding="utf-8")
    require('[node name="PERERABOTKA" type="Node2D"]' in scene,
            "active scene root is not Node2D")
    require("res://scripts/pixel_game.gd" in scene,
            "active scene does not load pixel_game.gd")

game = game_path.read_text(encoding="utf-8") if game_path.is_file() else ""
require(game.startswith("extends Node2D"), "pixel_game.gd is not a Node2D game")
require(not (project / "models").exists(), "unused 3D model directory is still packaged")
for legacy_dir in ("materials", "shaders", "environment", "addons"):
    require(not (project / legacy_dir).exists(), f"unused 3D resource directory is still packaged: {legacy_dir}")
if (project / "scripts").is_dir():
    extra_scripts = [path.name for path in (project / "scripts").iterdir() if path.name != "pixel_game.gd"]
    require(not extra_scripts, f"legacy scripts remain beside pixel_game.gd: {extra_scripts}")
if (project / "scenes").is_dir():
    extra_scenes = [path.name for path in (project / "scenes").iterdir() if path.name != "pererabotka_2d.tscn"]
    require(not extra_scenes, f"legacy scenes remain beside the 2D entry point: {extra_scenes}")
for path in project.rglob("*"):
    if path.is_file() and path.suffix.lower() in (".glb", ".blend"):
        errors.append(f"3D model asset is still packaged: {path.relative_to(project)}")
for token in ("Node3D", "Sprite3D", "MeshInstance3D", "CharacterBody3D", ".glb", "Blender"):
    require(token not in game, f"active 2D source contains forbidden 3D dependency: {token}")
for token in ("const W := 320", "const H := 180",
              "DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST",
              "func _draw_room_lighting()", "func _draw_character_gallery_art()"):
    require(token in game, f"2D rendering contract is missing: {token}")
require('for extension in [".svg", ".png"]:' in game,
        "runtime must prefer authored SVG frames and use PNG only as fallback")
require("func _load_character_animation_library" in game and "range(90)" in game,
        "90-frame character animation loader is missing")

actions = ("idle", "walk", "run", "turn", "investigate", "attack", "jumpscare",
           "locker_search", "damaged", "death", "door_open", "door_close",
           "interact", "item_pickup", "use_tool", "hurt", "talk", "vocalize", "mechanical", "look_camera", "track_player", "listen", "smash_prop", "yank_cable", "collapse")
action_names = "|".join(actions)
source_pattern = re.compile(rf"^.+_({action_names})_(\d{{2}})$")
view_pattern = re.compile(rf"^.+_({action_names})_(\d{{2}})_(front|back|side)$")
character_roots = (
    project / "art" / "mascot_sprites",
    project / "art" / "player_sprites",
    project / "art" / "human_sprites",
)
source_frames = []
direction_frames = []
for folder in character_roots:
    require(folder.is_dir(), f"character sprite directory missing: {folder.relative_to(project)}")
    if not folder.is_dir():
        continue
    for path in folder.glob("*.svg"):
        if source_pattern.match(path.stem):
            source_frames.append(path)
        elif view_pattern.match(path.stem):
            direction_frames.append(path)
require(len(source_frames) == 18000,
        f"expected 18,000 temporal character poses, found {len(source_frames)}")
require(len(direction_frames) == 54000,
        f"expected 54,000 front/rear/side character frames, found {len(direction_frames)}")

# Verify base portraits and the three legacy-compatible poses used by menus and fallbacks.
mascots = ("bublik", "miss_murr", "madam_saldo", "ping", "hopper")
for name in mascots:
    for stem in (name, name + "_walk_a", name + "_walk_b"):
        for suffix in ("", "_front", "_back", "_side"):
            path = project / "art" / "mascot_sprites" / f"{stem}{suffix}.svg"
            require(path.is_file() and path.stat().st_size >= 500,
                    f"missing mascot SVG: {path.relative_to(project)}")
for name in ("ivan",):
    for stem in (name + "_idle", name + "_walk_a", name + "_walk_b"):
        for suffix in ("", "_front", "_back", "_side"):
            path = project / "art" / "player_sprites" / f"{stem}{suffix}.svg"
            require(path.is_file() and path.stat().st_size >= 500,
                    f"missing player SVG: {path.relative_to(project)}")
for name in ("asya", "boris"):
    for stem in (name + "_idle", name + "_walk_a", name + "_walk_b"):
        for suffix in ("", "_front", "_back", "_side"):
            path = project / "art" / "human_sprites" / f"{stem}{suffix}.svg"
            require(path.is_file() and path.stat().st_size >= 500,
                    f"missing human SVG: {path.relative_to(project)}")

rooms = ("office", "corridor", "workshop", "restroom", "public_park", "generator_shed",
         "reception", "archive", "security_room", "cafeteria", "locker_room", "infirmary",
         "loading_bay", "storage", "service_tunnel", "roof", "city_street", "ivan_home",
         "mayak_cafe", "parts_storage", "springlock_room", "old_hopper_store")
for room in rooms:
    path = project / "art" / "room_backgrounds" / f"{room}.svg"
    require(path.is_file() and path.stat().st_size >= 7000,
            f"missing detailed room plate: {path.relative_to(project)}")

item_frames = list((project / "art" / "item_sprites").glob("*/*.svg"))
require(len(item_frames) == 768, f"expected 768 item frames, found {len(item_frames)}")
world_prop_root = project / "art" / "world_props"
world_prop_dirs = [path for path in world_prop_root.iterdir() if path.is_dir()] if world_prop_root.is_dir() else []
world_prop_frames = list(world_prop_root.glob("*/*.svg")) if world_prop_root.is_dir() else []
require(len(world_prop_dirs) >= 90, f"expected at least 90 animated world prop families, found {len(world_prop_dirs)}")
require(len(world_prop_frames) >= 500, f"expected at least 500 animated world prop frames, found {len(world_prop_frames)}")

# The source pipeline itself must not reintroduce a Blender/GLB dependency.
for root in (repo / "tools", repo / "patches"):
    if not root.exists():
        continue
    for path in root.rglob("*"):
        if path.is_file() and (path.suffix.lower() in (".blend", ".glb") or "blender" in path.parts):
            errors.append(f"3D source pipeline remains: {path.relative_to(repo)}")

if errors:
    for error in errors:
        print("FAIL:", error)
    raise SystemExit(f"2D-only release validation failed with {len(errors)} issue(s).")

print("PASS: Node2D Android entry point, 320x180 nearest-neighbour rendering,")
print("      18,000 authored temporal poses × 3 directions = 54,000 character frame assets,")
print(f"      {len(item_frames)} item frames, {len(world_prop_dirs)} world prop families and {len(world_prop_frames)} prop frames and all {len(rooms)} room plates.")
