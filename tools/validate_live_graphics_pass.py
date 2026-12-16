#!/usr/bin/env python3
"""Guard the live native-2D graphics layers that must actually render in-game."""
from pathlib import Path
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")

def body(name: str) -> str:
    start = source.find(f"func {name}(")
    if start < 0:
        raise SystemExit(f"FAIL — missing function {name}")
    end = source.find("\\nfunc ", start + 6)
    return source[start:end] if end >= 0 else source[start:]

room = body("_draw_room")
props = body("_draw_world_props")
mascot = body("_draw_mascot_animation_overlay")
lighting = body("_draw_room_lighting")
player = body("_draw_player")

checks = {
    "room architecture detail pass is called by the live renderer": "_draw_room_details()" in room,
    "surface wear pass is called by the live renderer": "_draw_surface_wear()" in room,
    "architecture and wear render below foreground props": room.find("_draw_room_details()") < room.find("_draw_world_props()") and room.find("_draw_surface_wear()") < room.find("_draw_world_props()"),
    "ground props receive contact shadows": "wall_mounted" in props and "shadow_width" in props and 'Color("#05090a", 0.30)' in props,
    "metallic props receive restrained edge glints": '["filing_cabinet", "locker", "electrical_panel", "generator", "toolbox", "mechanical_arm"]' in props,
    "mascot pupils track nearby player and camera observation": "gaze.x" in mascot and "camera_mode" in mascot and "MASCOT_CHASE" in mascot,
    "mascot neck and limb joints have visible anatomy details": "Neck ring" in mascot and "shoulder" in mascot and "elbow" in mascot and "knee" in mascot,
    "joint highlights respond to the walking gait": "var gait :=" in mascot and "arm_swing" in mascot and "leg_swing" in mascot,
    "room lighting uses independent practical fixtures": "fixture_xs" in lighting and "lamp_color" in lighting,
    "flashlight beam and dust motes render in the room": "draw_colored_polygon(beam" in lighting and "mote_x" in lighting,
    "player animation selects directional views and moving poses": "player_front_textures" in player and "player_back_textures" in player and "player_is_running" in player,
}
failed = [name for name, passed in checks.items() if not passed]
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + " — " + name)
if failed:
    raise SystemExit(f"{len(failed)} live graphics contract(s) failed")
print(f"Validated {len(checks)} live graphics integration contracts.")
