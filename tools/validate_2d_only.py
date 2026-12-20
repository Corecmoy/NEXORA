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
require('_load_full_release_animation_texture(base_path)' in game
        and 'var legacy_frame_path: String = base_path + ".svg"' in game
        and 'texture = _load_sprite_texture(base_path)' in game,
        "runtime must prioritize release PNG animation frames and retain safe SVG fallback")
require("func _load_character_animation_library" in game and "range(24)" in game,
        "24-frame character animation loader is missing")
require("not (full_release_room_background_textures[room] is Texture2D)" in game,
        "procedural location art must not overlay a supplied full-room PNG plate")

# Six characters are now served by the release PNG animation library.
release_root = project / "art" / "release_import_full"
release_characters = ("bublik", "miss_murr", "madam_saldo", "ping", "hopper", "ivan")
release_actions = (
    "idle", "walk", "run", "turn", "glance", "attack", "jumpscare", "search",
    "stagger", "collapse", "door_handle", "use_item", "pick_up", "flinch", "talk", "breathing",
)
release_png_count = 0
for name in release_characters:
    char_root = release_root / "characters" / name
    char_pngs = list(char_root.rglob("*.png")) if char_root.is_dir() else []
    release_png_count += len(char_pngs)
    require(len(char_pngs) >= 700,
            f"release PNG animation library is incomplete for {name}: {len(char_pngs)} frames")
    for action in release_actions:
        path = char_root / action / f"{name}_{action}_000.png"
        require(path.is_file(), f"missing release {name} animation frame: {path.relative_to(project)}")
    for direction in ("idle_back", "idle_right", "walk_back", "walk_right"):
        path = char_root / direction / f"{name}_{direction}_000.png"
        require(path.is_file(), f"missing release {name} directional frame: {path.relative_to(project)}")
require(release_png_count >= 4400,
        f"expected at least 4,400 release character PNG frames, found {release_png_count}")

# Old SVGs for the six replaced characters and the 22 replaced room plates must not be packaged.
for relative in ("art/mascot_sprites", "art/player_sprites", "art/room_backgrounds"):
    folder = project / relative
    remaining = list(folder.glob("*.svg")) + list(folder.glob("*.svg.import")) if folder.is_dir() else []
    require(not remaining, f"replaced legacy SVGs remain in {relative}: {len(remaining)} files")

# The four human characters retain their authored SVG animation libraries.
actions = ("idle", "walk", "run", "turn", "investigate", "attack", "jumpscare",
           "locker_search", "damaged", "death", "door_open", "door_close",
           "interact", "item_pickup", "use_tool", "hurt", "talk", "vocalize", "mechanical")
action_names = "|".join(actions)
source_pattern = re.compile(rf"^.+_({action_names})_(\d{{2}})$")
view_pattern = re.compile(rf"^.+_({action_names})_(\d{{2}})_(front|back|side)$")
human_root = project / "art" / "human_sprites"
require(human_root.is_dir(), "legacy human sprite directory is missing")
source_frames = []
direction_frames = []
if human_root.is_dir():
    for path in human_root.glob("*.svg"):
        if source_pattern.match(path.stem):
            source_frames.append(path)
        elif view_pattern.match(path.stem):
            direction_frames.append(path)
require(len(source_frames) == 1632,
        f"expected 1,632 legacy human temporal poses, found {len(source_frames)}")
require(len(direction_frames) == 4896,
        f"expected 4,896 legacy human front/rear/side frames, found {len(direction_frames)}")
for name in ("asya", "boris", "arkady", "cafe_owner"):
    for stem in (name + "_idle", name + "_walk_a", name + "_walk_b"):
        for suffix in ("", "_front", "_back", "_side"):
            path = human_root / f"{stem}{suffix}.svg"
            require(path.is_file() and path.stat().st_size >= 500,
                    f"missing human SVG: {path.relative_to(project)}")

rooms = ("office", "corridor", "workshop", "restroom", "public_park", "generator_shed",
         "reception", "archive", "security_room", "cafeteria", "locker_room", "infirmary",
         "loading_bay", "storage", "service_tunnel", "roof", "city_street", "ivan_home",
         "mayak_cafe", "parts_storage", "springlock_room", "old_hopper_store")
background_root = release_root / "backgrounds" / "logic_320x180"
for room in rooms:
    path = background_root / f"{room}.png"
    require(path.is_file() and path.stat().st_size >= 1000,
            f"missing release room plate: {path.relative_to(project)}")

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
print(f"      {release_png_count} release character PNG frames,")
print(f"      {len(source_frames)} legacy human poses × 3 directions = {len(direction_frames)} human frame assets,")
print(f"      {len(item_frames)} item frames, {len(world_prop_dirs)} world prop families and {len(world_prop_frames)} prop frames and all {len(rooms)} release room plates.")
