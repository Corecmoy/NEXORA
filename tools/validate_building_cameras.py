#!/usr/bin/env python3
"""Regression checks for the building map and full-room CCTV coverage."""
from pathlib import Path
import re
import sys

source = Path(sys.argv[1]).read_text(encoding="utf-8")

def section(start_name: str, next_name: str) -> str:
    start = source.find(start_name)
    if start < 0:
        raise SystemExit(f"FAIL: missing {start_name}")
    end = source.find(next_name, start + len(start_name))
    return source[start:end if end >= 0 else len(source)]

camera = section("func _camera_room_for_channel(", "func _unhandled_input(")
feed = section("func _draw_camera_feed(", "func _draw_park(")
map_code = section("func _draw_map(", "func _draw_inventory(")
interact = section("func _interact(", "func _change_room(")
roof = interact[interact.find("        15:\\n"):interact.find("        5:\\n")]

feed_match = re.search(r"var feeds := \[([^]]+)\]", camera)
feed_ids = [value.strip() for value in feed_match.group(1).split(",")] if feed_match else []

checks = {
    "CCTV has exactly fifteen company camera channels": feed_ids == ["0", "1", "2", "3", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15"],
    "public park is excluded from company CCTV": "public park is excluded" in camera.lower() and "4" not in feed_ids,
    "CCTV draws the full room background plate": "_draw_room_plate(view_room)" in feed,
    "CCTV draws room foreground props": "_draw_room_foreground()" in feed,
    "CCTV displays every mascot in the selected room": "if enemy_room[enemy] == view_room" in feed,
    "CCTV displays Ivan only in the selected room": "if room == view_room and not in_locker" in feed,
    "map contains all fifteen company rooms": "var room_ids := [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]" in map_code,
    "public park is shown outside the company boundary": "Public park is a separate outdoor destination" in map_code and 'ПАРК / ВНЕ' in map_code,
    "rooftop exits return through the service tunnel, not the public park": "if player_x < 55.0 or player_x > 250.0:" in roof and "_change_room(14)" in roof and "_change_room(4)" not in roof,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + name)
if failed:
    raise SystemExit(f"{len(failed)} building/CCTV validation check(s) failed")
print("Building map and CCTV coverage validated.")
