#!/usr/bin/env python3
"""Regression checks for walkable room routing and phone-friendly CCTV switching."""
from pathlib import Path
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")

def body(name: str) -> str:
    start = source.find(f"func {name}(")
    if start < 0:
        raise AssertionError(f"Missing function: {name}")
    end = source.find("\nfunc ", start + 6)
    return source[start:] if end < 0 else source[start:end]

checks = {
    "quest interactions expose contextual prompts": "_interaction_hint_text()" in body("_draw_interaction_hint") and "E — ПОДНЯТЬ КАНИСТРУ" in body("_interaction_hint_text") and "E — ИЗУЧИТЬ ИГРУШКИ И ДОКУМЕНТЫ" in body("_interaction_hint_text"),
    "two-stage investigation prompts name the actual searchable prop": "E — ИЗУЧИТЬ: " in body("_interaction_hint_text") and "_investigation_hotspot_label(room, objective_stage[objective_index])" in body("_interaction_hint_text"),
    "roof investigation has a physical radio prop": '"name":"radio"' in body("_draw_world_props") and 'target = "radio"' in body("_trigger_room_prop_action"),
    "nearby building exits expose their destination": "_nearby_room_exit()" in body("_interaction_hint_text") and "E — ДВЕРЬ:" in body("_interaction_hint_text"),
    "route guidance uses the real shortest room path": "_find_room_path(room, map_destination_room)" in body("_draw_navigation_guidance"),
    "route guidance highlights the next physical door": "_player_route_door_x(room, next_room)" in body("_draw_navigation_guidance"),
    "route guidance names the next room": '"ДАЛЕЕ: " + ROOM_NAMES[next_room]' in body("_draw_navigation_guidance"),
    "door anchors include the daytime city": "16: {4: 30.0, 17: 88.0, 18: 170.0}" in body("_player_route_door_x"),
    "door anchors include the investigation wing": "14: {5: 30.0, 12: 90.0, 13: 180.0, 15: 270.0}" in body("_player_route_door_x"),
    "route guidance is drawn in the playable room": "_draw_navigation_guidance()" in body("_draw_room"),
    "mobile and keyboard sprint controls exist": '"БЕГ", Vector2(88, 132), "run"' in source and "Input.is_key_pressed(KEY_SHIFT)" in body("_tick_game"),
    "sprinting trades stamina and noise for speed": "1.55 if player_is_running else 1.0" in body("_tick_game") and "0.16 if player_is_running else 0.0" in body("_tick_game") and "player_step_run.wav" in body("_player_footstep_file"),
    "player animation switches to the run cycle": '"run" if player_is_running' in body("_draw_player"),
    "CCTV still covers fifteen real interior feeds": "var feeds := [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]" in body("_camera_room_for_channel"),
    "mobile camera touch selects a direct channel": "pointer_position.y <= 36.0" in body("_unhandled_input") and "int(pointer_position.x / segment_width) + 1" in body("_unhandled_input") and "pointer_position = event.position * 0.5" in body("_unhandled_input"),
    "CCTV has fifteen visible direct-selection targets": "for channel_index in range(15)" in body("_draw_camera_feed"),
    "keyboard camera navigation remains available": "KEY_PAGEUP" in body("_unhandled_input") and "KEY_PAGEDOWN" in body("_unhandled_input"),
    "camera feed shows the full room name": 'ROOM_NAMES[view_room] + "  |  ОБЗОР ВСЕЙ ЛОКАЦИИ"' in body("_draw_camera_feed"),
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " — " + name)
if failed:
    raise SystemExit(1)
print(f"Validated {len(checks)} navigation/CCTV contracts.")
