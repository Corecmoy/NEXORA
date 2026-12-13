#!/usr/bin/env python3
"""Static regression checks for the random office-cleanup side objective."""
from pathlib import Path
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")
required = {
    "random per-shift scheduling": "cleanup_event_due = randf_range(48.0, 118.0) if randf() < 0.72 else -1.0",
    "occasional skip chance": "randf() < 0.72",
    "event activation": "cleanup_active = true",
    "two-or-three mess piles": "cleanup_spots_total = 2 if randf() < 0.62 else 3",
    "visible office litter": "func _draw_office_cleanup() -> void:",
    "interaction cleanup": "func _clean_nearest_office_spot() -> bool:",
    "time limit": "cleanup_deadline = 78.0",
    "missed-task consequence": "power = maxf(0.0, power - 8.0)",
    "completion reward": "power = minf(100.0, power + 2.0)",
    "task counter": "tasks_done += 1",
    "save persistence": '"cleanup_active": cleanup_active',
    "mobile/keyboard prompt": "УБОРКА: НАЖМИТЕ E У МУСОРА",
}
errors = [label for label, token in required.items() if token not in source]
if "func _tick_office_cleanup(delta: float) -> void:" not in source:
    errors.append("event timer update")
if "_tick_office_cleanup(delta)" not in source:
    errors.append("event timer connected to gameplay loop")
if "if room == 0 and cleanup_active:" not in source:
    errors.append("office interaction routing")
if "cleanup_spots_total - _cleanup_remaining()" not in source:
    errors.append("live cleanup progress display")
if errors:
    print("FAILED: " + ", ".join(errors))
    raise SystemExit(1)
print(f"Validated {len(required) + 4} office-cleanup gameplay requirements.")
