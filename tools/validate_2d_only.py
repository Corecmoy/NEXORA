#!/usr/bin/env python3
"""Release gate: prove the exported Android entry point is a complete 2D pixel-art game."""
from pathlib import Path
import sys

project = Path(sys.argv[1]).resolve()
repo = Path(__file__).resolve().parents[1]
errors = []

config_path = project / "project.godot"
scene_path = project / "scenes" / "pererabotka_2d.tscn"
game_path = project / "scripts" / "pixel_game.gd"

if not config_path.is_file():
    errors.append("project.godot is missing")
else:
    config = config_path.read_text(encoding="utf-8")
    if 'run/main_scene="res://scenes/pererabotka_2d.tscn"' not in config:
        errors.append("Android main scene is not the native 2D scene")

if not scene_path.is_file():
    errors.append("native 2D scene is missing")
else:
    scene = scene_path.read_text(encoding="utf-8")
    if '[node name="PERERABOTKA" type="Node2D"]' not in scene:
        errors.append("active scene root is not Node2D")
    if 'res://scripts/pixel_game.gd' not in scene:
        errors.append("active scene does not load pixel_game.gd")

if not game_path.is_file():
    errors.append("pixel_game.gd is missing")
else:
    game = game_path.read_text(encoding="utf-8")
    if not game.startswith("extends Node2D"):
        errors.append("pixel_game.gd is not a Node2D game")
    for token in ("Node3D", "Sprite3D", "MeshInstance3D", "CharacterBody3D", ".glb", "Blender"):
        if token in game:
            errors.append(f"active 2D game source contains forbidden 3D/Blender token: {token}")
    for token in ("const W := 320", "const H := 180",
                  "DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST",
                  "func _draw_room_lighting()", "func _draw_character_gallery_art()"):
        if token not in game:
            errors.append(f"2D rendering contract is missing: {token}")

mascot_root = project / "art" / "mascot_sprites"
mascots = ("bublik", "miss_murr", "madam_saldo", "ping", "hopper")
poses = ("", "_walk_a", "_walk_b")
views = ("front", "back", "side")

# All five mascot designs must have their generated transparent PNG pose atlas.
mascot_png_suffixes = (
    "", "_front", "_back", "_side",
    "_walk_a", "_walk_a_front", "_walk_a_back", "_walk_a_side",
    "_walk_b", "_walk_b_front", "_walk_b_back", "_walk_b_side",
)
for name in mascots:
    for suffix in mascot_png_suffixes:
        target = mascot_root / f"{name}{suffix}.png"
        if not target.is_file() or target.stat().st_size < 100:
            errors.append(f"missing generated mascot PNG: {target.relative_to(project)}")
if "func _load_sprite_texture" not in game or 'for extension in [".png", ".svg"]:' not in game:
    errors.append("runtime does not prefer generated transparent character PNGs")
for name in mascots:
    for pose in poses:
        stem = name + pose
        base = mascot_root / f"{stem}.svg"
        if not base.is_file() or base.stat().st_size < 500:
            errors.append(f"missing or invalid mascot sprite: {base.relative_to(project)}")
            continue
        for view in views:
            target = mascot_root / f"{stem}_{view}.svg"
            if not target.is_file() or target.stat().st_size < 500:
                errors.append(f"missing {view} sprite: {target.relative_to(project)}")

for person in ("ivan",):
    root = project / "art" / "player_sprites"
    for pose in ("idle", "walk_a", "walk_b"):
        base = root / f"{person}_{pose}.svg"
        if not base.is_file() or base.stat().st_size < 500:
            errors.append(f"missing player pose: {base.relative_to(project)}")
        for view in views:
            target = root / f"{person}_{pose}_{view}.svg"
            if not target.is_file() or target.stat().st_size < 500:
                errors.append(f"missing player {view} pose: {target.relative_to(project)}")

# The imported 4x3 AI-assisted Ivan atlas is the preferred runtime art; SVG remains
# a deterministic fallback. Check all twelve directional/animation PNG frames.
player_pngs = (
    "ivan_idle.png", "ivan_idle_front.png", "ivan_idle_back.png", "ivan_idle_side.png",
    "ivan_walk_a.png", "ivan_walk_b.png",
    "ivan_walk_a_front.png", "ivan_walk_b_front.png",
    "ivan_walk_a_back.png", "ivan_walk_b_back.png",
    "ivan_walk_a_side.png", "ivan_walk_b_side.png",
)
for filename in player_pngs:
    target = project / "art" / "player_sprites" / filename
    if not target.is_file() or target.stat().st_size < 100:
        errors.append(f"missing AI-assisted Ivan sprite frame: {target.relative_to(project)}")
if "for extension in [\".png\", \".svg\"]:" not in game:
    errors.append("runtime does not prefer compact transparent Ivan PNGs over SVG fallback")

for person in ("asya", "boris"):
    root = project / "art" / "human_sprites"
    for pose in ("idle", "walk_a", "walk_b"):
        base = root / f"{person}_{pose}.svg"
        if not base.is_file() or base.stat().st_size < 500:
            errors.append(f"missing human pose: {base.relative_to(project)}")
        for view in views:
            target = root / f"{person}_{pose}_{view}.svg"
            if not target.is_file() or target.stat().st_size < 500:
                errors.append(f"missing human {view} pose: {target.relative_to(project)}")

rooms = ("office", "corridor", "workshop", "restroom", "public_park", "generator_shed",
         "reception", "archive", "security_room", "cafeteria", "locker_room", "infirmary",
         "loading_bay", "storage", "service_tunnel", "roof", "city_street", "ivan_home",
         "mayak_cafe", "parts_storage", "springlock_room", "old_hopper_store")
room_root = project / "art" / "room_backgrounds"
for name in rooms:
    target = room_root / f"{name}.svg"
    if not target.is_file() or target.stat().st_size < 7000:
        errors.append(f"missing detailed room plate: {target.relative_to(project)}")

# The active source toolchain must not reintroduce a Blender/GLB dependency.
for root in (repo / "tools", repo / "patches"):
    if not root.exists():
        continue
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() in (".blend", ".glb") or "blender" in path.parts:
            errors.append(f"3D asset pipeline remains in source tree: {path.relative_to(repo)}")

if errors:
    for error in errors:
        print("FAIL:", error)
    raise SystemExit(f"2D-only release validation failed with {len(errors)} issue(s).")

print("PASS: native Node2D entry point, 320x180 nearest-neighbour rendering,")
print("      5 mascots × 12 generated PNG frames, 3 poses × 4 views, Ivan/Asya/Boris directional poses,")
print("      all 22 room plates, 12 imported Ivan PNG frames, and no Blender/GLB source pipeline.")
