#!/usr/bin/env python3
"""Guard the rule that the remaining night time is readable only on Ivan's wristwatch."""
from pathlib import Path
import re
import sys

source = Path(sys.argv[1]).read_text(encoding="utf-8")

def section(name, next_name):
    start = source.find(name)
    if start < 0:
        raise SystemExit(f"FAIL: missing {name}")
    end = source.find(next_name, start + len(name))
    if end < 0:
        end = len(source)
    return source[start:end]

labels = section("func _update_labels()", "func _draw()")
watch = section("func _draw_wristwatch()", "func _draw_finale_scene()")
draw = section("func _draw()", "func _draw_room_foreground()")
input_code = section("func _unhandled_input(", "func _start_new_game")

checks = {
    "night timer is calculated on the wristwatch": "NIGHT_LENGTH - night_clock" in watch,
    "watch formats minutes and seconds": '"%02d:%02d" % [minutes, seconds]' in watch,
    "watch overlay requires the watch to be opened": "if watch_open and started" in draw,
    "keyboard shortcut toggles the watch": "event.keycode == KEY_Q" in input_code and "watch_open = not watch_open" in input_code,
    "touchscreen has a dedicated watch control": '_make_touch_button("⌚"' in source,
    "ordinary status text does not print the remaining time": not any(re.search(r"(?:remaining|%02d:%02d|до 06:00)", line, re.I) for line in labels.splitlines() if "status_label.text" in line),
    "ordinary status text contains no clock-like time formatting": not any(re.search(r"\b(?:time|clock|remaining)\b", line, re.I) for line in labels.splitlines() if "status_label.text" in line),
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + name)
if failed:
    raise SystemExit(f"{len(failed)} wristwatch-only validation check(s) failed")
print("Wristwatch-only time display validated.")
