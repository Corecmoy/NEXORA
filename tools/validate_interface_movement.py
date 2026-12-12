#!/usr/bin/env python3
"""Ensure modal full-screen interfaces prevent accidental player movement."""
from pathlib import Path
import sys

source = Path(sys.argv[1]).read_text(encoding="utf-8")
start = source.find("func _tick_game(delta: float) -> void:")
end = source.find("func _hopper_is_observed()", start)
if start < 0 or end < 0:
    raise SystemExit("FAIL: could not isolate _tick_game")
tick = source[start:end]
checks = {
    "map, inventory and wristwatch lock movement": "watch_open or map_open or inventory_open" in tick,
    "camera and locker continue to lock movement": "camera_mode or in_locker" in tick,
    "movement axis is cleared while locked": "player_move_axis = 0.0 if movement_locked else axis" in tick,
    "night clock still advances while an overlay is open": "night_clock += delta" in tick,
    "enemy simulation still advances while an overlay is open": "_update_enemies(delta)" in tick,
}
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ": " + name)
if not all(checks.values()):
    raise SystemExit("Interface movement validation failed.")
print("Modal interface movement validated.")
