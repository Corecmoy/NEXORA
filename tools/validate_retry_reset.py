#!/usr/bin/env python3
"""Guard against carrying lethal state and stale mascot positions into a retry."""
from pathlib import Path
import sys

source = Path(sys.argv[1]).read_text(encoding="utf-8")
start = source.find("func _restart_or_next() -> void:")
end = source.find("func _say(", start)
if start < 0 or end < 0:
    raise SystemExit("FAIL: could not isolate retry handler")
retry = source[start:end]
checks = {
    "retry resets night clock": "night_clock = 0.0" in retry,
    "retry restores power and generator": "power = 100.0" in retry and "generator_on = false" in retry,
    "retry clears accumulated threat": "threat = 0.0" in retry,
    "retry closes all modal interfaces": all(x in retry for x in ("camera_mode = false", "map_open = false", "inventory_open = false", "watch_open = false")),
    "retry exits locker and pause": "in_locker = false" in retry and "paused = false" in retry,
    "retry restores authored mascot patrol starts": "var route_starts := [1, 2, 4, 5, 1]" in retry,
    "retry resets each mascot position and cooldown": "enemy_x[i] =" in retry and "enemy_cooldown[i] =" in retry,
    "retry persists the clean state": "_save_progress()" in retry,
}
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ": " + name)
if not all(checks.values()):
    raise SystemExit("Retry reset validation failed.")
print("Retry state reset validated.")
