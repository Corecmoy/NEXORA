#!/usr/bin/env python3
"""Generate compact Defold atlases from PERERABOTKA's original SVG art sources."""
from __future__ import annotations
import importlib.util
import json
import subprocess
import sys
import struct
import shutil
from pathlib import Path
import cairosvg

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "defold"
ASSETS = OUT / "assets"
SVG = OUT / "_generated_svg"
ROOM_NAMES = [
    "office", "corridor", "workshop", "restroom", "public_park", "generator_shed",
    "reception", "archive", "security_room", "cafeteria", "locker_room", "infirmary",
    "loading_bay", "storage", "service_tunnel", "roof", "city_street", "ivan_home",
    "mayak_cafe", "parts_storage", "springlock_room", "old_hopper_store"
]
MASCOTS = ["bublik", "miss_murr", "madam_saldo", "ping", "hopper"]
HUMANS = ["asya", "boris", "cafe_owner", "arkady"]
ITEMS = ["flashlight", "tablet", "keyring", "notebook", "canister", "medicine",
         "drink", "toolbox", "cassette", "badge", "fuse", "springlock_tool"]
PROPS: list[str] = []

def run_generator(filename: str, *args: Path) -> None:
    subprocess.run([sys.executable, str(ROOT / "tools" / filename), *map(str, args)], check=True)

def render(source: Path, destination: Path, width: int, height: int) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    cairosvg.svg2png(url=str(source), write_to=str(destination), output_width=width, output_height=height)


# Keep SVG detail and the full source colour range. Sprites are rasterized at
# their declared runtime frame sizes (all >= 64x64); room plates are rendered
# directly at 960x540. No palette reduction, downsampling or pixelation pass.
ROOM_RUNTIME_SIZE = (960, 540)


def render_sprite_svg(svg: str, destination: Path, width: int, height: int) -> None:
    """Rasterize an authored SVG directly at its atlas frame resolution."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    cairosvg.svg2png(
        bytestring=svg.encode("utf-8"),
        write_to=str(destination),
        output_width=width,
        output_height=height,
    )


def render_sprite_file(source: Path, destination: Path, width: int, height: int) -> None:
    """Rasterize an authored SVG at full requested resolution with alpha intact."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    cairosvg.svg2png(
        url=str(source),
        write_to=str(destination),
        output_width=width,
        output_height=height,
    )


def render_room_pixel_art(source: Path, destination: Path) -> None:
    """Render the editable vector room composition directly to a 960x540 plate."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    cairosvg.svg2png(
        url=str(source),
        write_to=str(destination),
        output_width=ROOM_RUNTIME_SIZE[0],
        output_height=ROOM_RUNTIME_SIZE[1],
    )

def atlas_header() -> str:
    return "margin: 0\nextrude_borders: 2\ninner_padding: 2\n"

def atlas_images(paths: list[str]) -> str:
    return "".join(f'images {{ image: "{p}" }}\n' for p in paths)

def animation(name: str, paths: list[str], fps: int, playback: str) -> str:
    imgs = "".join(f'  images {{ image: "{p}" }}\n' for p in paths)
    return (f'animations {{\n  id: "{name}"\n{imgs}'
            f'  fps: {fps}\n  playback: {playback}\n}}\n')

def lua_literal(value) -> str:
    if isinstance(value, str):
        escaped = (value.replace("\\", "\\\\").replace('"', '\\"')
                   .replace("\r", "\\r").replace("\n", "\\n").replace("\t", "\\t"))
        return '"' + escaped + '"'
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "nil"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, list):
        return "{ " + ", ".join(lua_literal(item) for item in value) + " }"
    if isinstance(value, dict):
        return "{ " + ", ".join("[" + lua_literal(str(key)) + "] = " + lua_literal(item) for key, item in value.items()) + " }"
    raise TypeError(f"Unsupported JSON value for Lua module: {type(value).__name__}")

def write_atlas(path: Path, images: list[str], animations: list[str] | None = None) -> None:
    text = atlas_header() + atlas_images(images) + "".join(animations or [])
    path.write_text(text, encoding="utf-8")

def import_animation_generator():
    path = ROOT / "tools" / "generate_mascot_animation_frames.py"
    spec = importlib.util.spec_from_file_location("pererabotka_anim_frames", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def import_directional_generator():
    path = ROOT / "tools" / "generate_directional_sprite_variants.py"
    spec = importlib.util.spec_from_file_location("pererabotka_directional_views", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


# Prefer the user's imported PERERABOTKA character animation pack for the
# five in-game mascots and Ivan. Unlisted story characters stay on the
# existing project art; unknown archive characters are never pulled in.
IMPORTED_CHARACTER_ACTIONS = {
    "investigate": "search",
    "locker_search": "search",
    "damaged": "flinch",
    "death": "collapse",
    "door_open": "door_handle",
    "door_close": "door_handle",
    "interact": "use_item",
    "item_pickup": "pick_up",
    "hurt": "flinch",
    "vocalize": "talk",
    "mechanical": "type",
    "peek": "look_left",
    "listen": "listen_close",
    "blink": "blinking",
    "reach": "point",
    "pull": "push",
    "stumble": "stagger",
    "recoil": "flinch",
    "crawl": "crouch_walk",
    "sit": "sit_down",
    "stand": "stand_up",
    "hide": "crouch",
    "alert": "point",
    "patrol": "walk",
    "turn_back": "turn",
    "lean": "stagger",
    "breathe": "breathing",
}


def imported_character_frames(name: str, action: str) -> list[str]:
    source_action = IMPORTED_CHARACTER_ACTIONS.get(action, action)
    folder = ROOT / "defold" / "assets" / "graphics_pack" / "imported" / "characters" / name / source_action
    if not folder.is_dir():
        return []
    frames = sorted(folder.glob(f"{name}_{source_action}_*.png"))
    return [
        f"/assets/graphics_pack/imported/characters/{name}/{source_action}/{frame.name}"
        for frame in frames
    ]

def main() -> None:
    room_svg = SVG / "rooms"
    mascot_svg = SVG / "mascots"
    player_svg = SVG / "player"
    human_svg = SVG / "humans"
    item_svg = SVG / "item_sprites"
    prop_svg = SVG / "world_props"
    for folder in (room_svg, mascot_svg, player_svg, human_svg, item_svg, prop_svg):
        folder.mkdir(parents=True, exist_ok=True)

    run_generator("generate_pererabotka_room_art.py", room_svg)
    run_generator("generate_pixel_mascot_art.py", mascot_svg)
    run_generator("generate_ivan_pixel_sprites.py", player_svg)
    run_generator("generate_human_pixel_sprites.py", human_svg)
    run_generator("generate_item_and_world_art.py", SVG)
    run_generator("validate_item_animation_frames.py", item_svg)
    # Keep the complete high-resolution vector source library editable and reproducible.
    run_generator("generate_mascot_animation_frames.py", mascot_svg, player_svg, human_svg)
    run_generator("validate_mascot_animation_frames.py", mascot_svg, player_svg, human_svg)
    world_library_svg = SVG / "world_prop_library"
    run_generator("generate_world_asset_library.py", world_library_svg)
    run_generator("validate_world_asset_library.py", world_library_svg)
    world_library_manifest = json.loads((world_library_svg / "manifest.json").read_text(encoding="utf-8"))
    world_prop_source_frame_count = world_library_manifest["frame_count"]
    PROPS = list(world_library_manifest["props"].keys())
    size_map = {"small": [56, 42], "medium": [84, 63], "large": [112, 84]}
    prop_sizes = {name: size_map[entry["size"]] for name, entry in world_library_manifest["props"].items()}
    (OUT / "data" / "props.lua").write_text("return " + lua_literal(prop_sizes) + "\n", encoding="utf-8")

    icon_svg = SVG / "branding" / "pererabotka_icon.svg"
    icon_png = ASSETS / "branding" / "pererabotka_icon.png"
    icon_svg.parent.mkdir(parents=True, exist_ok=True)
    run_generator("generate_pererabotka_app_icon.py", icon_svg)
    render_sprite_file(icon_svg, icon_png, 128, 128)
    write_atlas(
        ASSETS / "branding.atlas",
        [],
        [animation("pererabotka_icon", ["/assets/branding/pererabotka_icon.png"], 1, "PLAYBACK_NONE")],
    )

    room_images = []
    imported_room_root = ASSETS / "graphics_pack" / "imported" / "backgrounds" / "export_960x540"
    for name in ROOM_NAMES:
        src = room_svg / f"{name}.svg"
        dst = ASSETS / "rooms" / f"{name}.png"
        if not src.is_file():
            raise SystemExit(f"Missing generated room plate: {src}")
        imported_room = imported_room_root / f"{name}.png"
        if imported_room.is_file():
            header = imported_room.read_bytes()
            if header[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", header[16:24]) != (960, 540):
                raise SystemExit(f"Imported room background must be an original 960x540 PNG: {imported_room}")
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(imported_room, dst)
            print(f"Using supplied graphics-pack background: {name}")
        else:
            render_room_pixel_art(src, dst)
        room_images.append(f"/assets/rooms/{name}.png")

    char_animations: list[str] = []
    mascot_action_animations: list[str] = []
    human_action_animations: list[str] = []
    character_frame_count = 0
    mascot_action_frame_count = 0
    human_action_frame_count = 0
    anim_module = import_animation_generator()
    base_specs = []
    for name in MASCOTS:
        base_specs.append((name, "mascot", mascot_svg / f"{name}.svg"))
    base_specs.append(("ivan", "player", player_svg / "ivan_idle.svg"))
    for name in HUMANS:
        base_specs.append((name, "human", human_svg / f"{name}_idle.svg"))

    for name, kind, base in base_specs:
        if not base.is_file():
            raise SystemExit(f"Missing generated character sprite: {base}")
        _attrs, x, y, w, h, body = anim_module.root_data(base.read_text(encoding="utf-8"))
        actions = anim_module.MASCOT_ACTIONS if kind == "mascot" else anim_module.HUMAN_ACTIONS
        for action in ("idle", "walk"):
            frame_paths = imported_character_frames(name, action)
            if not frame_paths:
                frame_paths = []
                for frame_index in range(60):
                    source_frame = round(frame_index * (anim_module.FRAMES - 1) / 59)
                    svg = anim_module.frame_svg(name, kind, action, source_frame, body, x, y, w, h)
                    dst = ASSETS / "characters" / f"{name}_{action}_{frame_index:02}.png"
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    render_sprite_svg(svg, dst, 64, 96)
                    frame_paths.append(f"/assets/characters/{name}_{action}_{frame_index:02}.png")
                    character_frame_count += 1
            else:
                character_frame_count += len(frame_paths)
                print(f"Using imported character animation: {name}/{action} ({len(frame_paths)} frames)")
            fps = 6 if action == "idle" else 12
            char_animations.append(animation(f"{name}_{action}", frame_paths, fps, "PLAYBACK_LOOP_FORWARD"))

        target_animations = mascot_action_animations if kind == "mascot" else human_action_animations
        for action in actions:
            frame_paths = imported_character_frames(name, action)
            if not frame_paths:
                frame_paths = []
                runtime_count = 60 if action in ("idle", "walk", "run", "turn", "look_left", "look_right", "blink", "breathe", "head_turn", "glance", "flinch", "listen_close") else 24
                for frame_index in range(runtime_count):
                    source_frame = round(frame_index * (anim_module.FRAMES - 1) / max(1, runtime_count - 1))
                    svg = anim_module.frame_svg(name, kind, action, source_frame, body, x, y, w, h)
                    dst = ASSETS / ("mascot_actions" if kind == "mascot" else "human_actions") / f"{name}_{action}_{frame_index:02}.png"
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    render_sprite_svg(svg, dst, 64, 96)
                    frame_paths.append(f"/assets/{'mascot_actions' if kind == 'mascot' else 'human_actions'}/{name}_{action}_{frame_index:02}.png")
                    if kind == "mascot":
                        mascot_action_frame_count += 1
                    else:
                        human_action_frame_count += 1
            else:
                if kind == "mascot":
                    mascot_action_frame_count += len(frame_paths)
                else:
                    human_action_frame_count += len(frame_paths)
                if name in MASCOTS or name == "ivan":
                    print(f"Using imported character action: {name}/{action} ({len(frame_paths)} frames)")
            if action in ("idle", "breathe", "locker_search", "vocalize", "mechanical", "talk", "listen_close"):
                fps, playback = 6, "PLAYBACK_LOOP_FORWARD"
            elif action in ("walk", "run"):
                fps, playback = 12, "PLAYBACK_LOOP_FORWARD"
            elif action == "jumpscare":
                # 24 frames at 21 fps finish in ~1.14 s, matching the 1.15 s scare window.
                fps, playback = 21, "PLAYBACK_ONCE_FORWARD"
            else:
                fps, playback = 12, "PLAYBACK_ONCE_FORWARD"
            target_animations.append(animation(f"{name}_{action}", frame_paths, fps, playback))

    # Give Ivan real profile and rear silhouettes instead of mirroring the
    # frontal sprite for every movement direction. Keep this in two small atlases
    # so the phone only samples 24 frames per action and does not inflate the
    # already large full-body action atlases.
    directional_module = import_directional_generator()
    _attrs, ivan_x, ivan_y, ivan_w, ivan_h, ivan_body = anim_module.root_data(
        (player_svg / "ivan_idle.svg").read_text(encoding="utf-8")
    )
    directional_frame_count = 0
    for direction in ("side", "back"):
        direction_animations = []
        for action in ("idle", "walk", "run"):
            frame_paths = []
            for frame_index in range(24):
                source_frame = round(frame_index * (anim_module.FRAMES - 1) / 23)
                front_svg = anim_module.frame_svg(
                    "ivan", "player", action, source_frame,
                    ivan_body, ivan_x, ivan_y, ivan_w, ivan_h
                )
                view_svg = directional_module.variant(
                    front_svg, direction, f"ivan_{action}_{frame_index:02d}"
                )
                dst = ASSETS / f"player_{direction}" / f"ivan_{action}_{frame_index:02d}.png"
                dst.parent.mkdir(parents=True, exist_ok=True)
                render_sprite_svg(view_svg, dst, 64, 96)
                frame_paths.append(f"/assets/player_{direction}/ivan_{action}_{frame_index:02d}.png")
                directional_frame_count += 1
            fps = 6 if action == "idle" else 12
            playback = "PLAYBACK_LOOP_FORWARD"
            direction_animations.append(animation(f"ivan_{action}", frame_paths, fps, playback))
        write_atlas(ASSETS / f"player_{direction}.atlas", [], direction_animations)

    item_images = []
    item_animations: list[str] = []
    item_animation_frame_count = 0
    item_actions = ("idle", "pickup", "use", "inspect", "drop", "damaged", "open", "close")
    for name in ITEMS:
        for action in item_actions:
            frame_paths = []
            for frame in range(24):
                src = item_svg / name / f"{action}_{frame:02}.svg"
                dst = ASSETS / "items" / f"{name}_{action}_{frame:02}.png"
                if not src.is_file():
                    raise SystemExit(f"Missing item animation frame: {src}")
                render_sprite_file(src, dst, 72, 96)
                frame_path = f"/assets/items/{name}_{action}_{frame:02}.png"
                item_images.append(frame_path)
                frame_paths.append(frame_path)
                item_animation_frame_count += 1
            fps = 6 if action in ("idle", "inspect") else 12
            playback = "PLAYBACK_LOOP_FORWARD" if action in ("idle", "inspect") else "PLAYBACK_ONCE_FORWARD"
            item_animations.append(animation(f"{name}_{action}", frame_paths, fps, playback))

    prop_images = []
    for name in PROPS:
        src = world_library_svg / name / "idle_00.svg"
        dst = ASSETS / "props" / f"{name}.png"
        if not src.is_file():
            raise SystemExit(f"Missing generated world prop frame: {src}")
        render_sprite_file(src, dst, 128, 96)
        prop_images.append(f"/assets/props/{name}.png")

    # The opening sequence requests the "street_car" flipbook from the props
    # texture. Keep its loop frames in that atlas instead of exposing only the
    # static car_sedan thumbnail.
    prop_animations: list[str] = []
    car_loop_count = world_library_manifest["props"].get("car_sedan", {}).get("actions", {}).get("loop", 0)
    if car_loop_count < 2:
        raise SystemExit("Missing car_sedan loop frames for the opening sequence")
    car_frames = []
    for frame_index in range(24):
        source_frame = round(frame_index * (car_loop_count - 1) / 23)
        src = world_library_svg / "car_sedan" / f"loop_{source_frame:02d}.svg"
        dst = ASSETS / "props" / f"car_sedan_loop_{frame_index:02d}.png"
        if not src.is_file():
            raise SystemExit(f"Missing car animation frame: {src}")
        render_sprite_file(src, dst, 128, 96)
        frame_path = f"/assets/props/car_sedan_loop_{frame_index:02d}.png"
        prop_images.append(frame_path)
        car_frames.append(frame_path)
    prop_animations.append(animation("street_car", car_frames, 12, "PLAYBACK_LOOP_FORWARD"))

    write_atlas(ASSETS / "rooms.atlas", room_images)
    write_atlas(ASSETS / "characters.atlas", [], char_animations)
    write_atlas(ASSETS / "mascot_actions.atlas", [], mascot_action_animations)
    write_atlas(ASSETS / "human_actions.atlas", [], human_action_animations)
    write_atlas(ASSETS / "items.atlas", [], item_animations)
    write_atlas(ASSETS / "props.atlas", prop_images, prop_animations)

    story_json = OUT / "data" / "story.json"
    if not story_json.is_file():
        raise SystemExit(f"Missing original story chapter data: {story_json}")
    story_data = json.loads(story_json.read_text(encoding="utf-8"))
    story_lua = OUT / "data" / "story.lua"
    story_lua.write_text("return " + lua_literal(story_data) + "\n", encoding="utf-8")

    manifest = {
        "engine": "Defold 1.14.2",
        "room_count": len(room_images),
        "character_count": len(base_specs),
        "character_pose_count": character_frame_count,
        "mascot_action_frame_count": mascot_action_frame_count,
        "human_action_frame_count": human_action_frame_count,
        "mascot_action_group_count": len(mascot_action_animations),
        "human_action_group_count": len(human_action_animations),
        "item_icon_count": len(ITEMS),
        "item_animation_frame_count": item_animation_frame_count,
        "item_animation_group_count": len(item_animations),
        "item_atlas_frame_count": len(item_images),
        "world_prop_count": len(prop_images),
        "story_chapter_count": len(story_data.get("chapters", [])),
        "room_logical_size": [640, 360],
        "character_frame_size": [64, 96],
        "sprite_pixel_divisor": 1,
        "sprite_palette_size": None,
        "room_source_size": [320, 180],
        "room_effective_pixel_size": list(ROOM_RUNTIME_SIZE),
        "room_runtime_size": list(ROOM_RUNTIME_SIZE),
        "room_palette_size": None,
        "character_source_frame_count": (len(MASCOTS) * len(anim_module.MASCOT_ACTIONS) + (1 + len(HUMANS)) * len(anim_module.HUMAN_ACTIONS)) * anim_module.FRAMES,
        "mascot_source_frames_per_character": len(anim_module.MASCOT_ACTIONS) * anim_module.FRAMES,
        "human_source_frames_per_character": len(anim_module.HUMAN_ACTIONS) * anim_module.FRAMES,
        "mascot_action_count": len(anim_module.MASCOT_ACTIONS),
        "human_action_count": len(anim_module.HUMAN_ACTIONS),
        "source_frames_per_action": anim_module.FRAMES,
        "world_prop_source_frame_count": world_prop_source_frame_count,
        "total_source_frame_count": ((len(MASCOTS) * len(anim_module.MASCOT_ACTIONS) + (1 + len(HUMANS)) * len(anim_module.HUMAN_ACTIONS)) * anim_module.FRAMES) + world_prop_source_frame_count + item_animation_frame_count + character_frame_count,
        "room_atlas": "assets/rooms.atlas",
        "character_atlas": "assets/characters.atlas",
        "mascot_action_atlas": "assets/mascot_actions.atlas",
        "human_action_atlas": "assets/human_actions.atlas",
        "item_atlas": "assets/items.atlas",
        "prop_atlas": "assets/props.atlas",
        "player_side_atlas": "assets/player_side.atlas",
        "player_back_atlas": "assets/player_back.atlas",
        "branding_atlas": "assets/branding.atlas",
        "player_directional_frame_count": directional_frame_count,
        "branding_icon": "assets/branding/pererabotka_icon.png",
        "notes": f"Art is rasterized directly from editable SVG sources without palette quantization, downsampling or automatic pixelation. Room plates render at 960x540; character, item and prop frames retain their declared atlas resolutions and transparency. All ten characters have {anim_module.FRAMES}-frame source animation sets ({len(anim_module.MASCOT_ACTIONS)} mascot actions and {len(anim_module.HUMAN_ACTIONS)} human actions; {len(MASCOTS) * len(anim_module.MASCOT_ACTIONS) * anim_module.FRAMES:,} mascot frames and {(1 + len(HUMANS)) * len(anim_module.HUMAN_ACTIONS) * anim_module.FRAMES:,} human/player frames). Runtime atlases use 60 frames for core movement and eye actions and 24 sampled frames for one-shot actions. The item atlas contains {item_animation_frame_count:,} interaction source frames. The world-prop source library contains {world_prop_source_frame_count:,} frames and is not preloaded into phone texture memory. Ivan also receives {directional_frame_count:,} runtime profile/rear frames across idle, walk and run, split into separate mobile atlases."
    }
    (OUT / "migration" / "asset_manifest.json").parent.mkdir(parents=True, exist_ok=True)
    (OUT / "migration" / "asset_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
