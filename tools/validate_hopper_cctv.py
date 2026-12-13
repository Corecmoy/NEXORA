#!/usr/bin/env python3
"""Regression checks for Hopper's direct-view and remote-CCTV observation rules."""
from pathlib import Path
import sys

source = Path(sys.argv[1]).read_text(encoding="utf-8")
start = source.find("func _hopper_is_observed() -> bool:")
end = source.find("func _mascot_route_waypoints(", start)
if start < 0 or end < 0:
    raise SystemExit("FAIL: Hopper observation function is missing")
observed = source[start:end]

checks = {
    "CCTV observation is checked before Ivan's current room": observed.find("if camera_mode:") < observed.find("if enemy_room[4] != room"),
    "remote CCTV observation checks the selected camera room": "return power > 0.5 and _camera_room_for_channel(camera_channel) == enemy_room[4]" in observed,
    "unpowered cameras cannot freeze Hopper": "power > 0.5" in observed,
    "direct observation still requires Hopper in Ivan's room": "if enemy_room[4] != room or in_locker:" in observed,
    "direct observation still checks facing direction and distance": "var in_front :=" in observed and "absf(dx) < 126.0" in observed,
    "the enemy update uses the observation result to stop Hopper": "if i == 4 and _hopper_is_observed():" in source and "hopper_was_watched = true" in source,
}
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ": " + name)
if not all(checks.values()):
    raise SystemExit("Hopper observation validation failed.")
print("Hopper remote CCTV observation validated.")
