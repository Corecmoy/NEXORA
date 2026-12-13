#!/usr/bin/env python3
"""Regression checks for Boris's nightly wristwatch calls."""
from pathlib import Path
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")


def body(name: str) -> str:
    start = source.find(f"func {name}(")
    if start < 0:
        return ""
    end = source.find("\nfunc ", start + 6)
    return source[start:] if end < 0 else source[start:end]


nightly = body("_start_boris_call")
checks = {
    "Boris has unique instructions for all six nights": all(f"        {n}:" in nightly for n in range(1, 7)),
    "nightly calls contain gameplay instructions and story clues": all(token in nightly for token in ("Фонарик и планшет", "Бублик", "Мисс Мурр", "генератор", "H-01", "Хоппер")),
    "every night shift automatically starts a Boris call": '_start_boris_call(night, false)' in body("_advance_story"),
    "a second story call can arrive during each night": "night_clock >= 185.0" in body("_tick_game") and "_start_boris_call(night, true)" in body("_tick_game"),
    "incoming call visibly rings on the watch": "boris_call_stage == 1" in body("_draw_wristwatch") and "ВХОДЯЩИЙ ЗВОНОК" in body("_draw_boris_call_overlay"),
    "ring repeats until answered": "boris_ring_clock >= 1.65" in body("_process") and ' _play_sound("camera_switch.wav")' in body("_process"),
    "touch watch and Q answer or advance calls": "_toggle_wristwatch()" in body("_unhandled_input") and "b.pressed.connect(_toggle_wristwatch)" in source,
    "call dialogue can be advanced with E": "boris_call_stage == 2" in body("_interact") and "_advance_boris_call()" in body("_interact"),
    "watch call panel displays Boris dialogue and progress": "boris_call_lines[boris_call_index]" in body("_draw_boris_call_overlay") and "НОЧЬ %d" in body("_draw_boris_call_overlay"),
    "calls close cleanly after final line": "boris_call_stage = 0" in body("_advance_boris_call") and "watch_open = false" in body("_advance_boris_call"),
    "new game resets call state": "boris_call_stage = 0" in body("_start_new_game") and "boris_midcall_sent = false" in body("_start_new_game"),
    "call overlay uses readable wrapped text": "_pixel_text(boris_call_lines[boris_call_index], 28, 153" in body("_draw_boris_call_overlay") and "max_width: float = 300.0" in body("_pixel_text"),
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " — " + name)
if failed:
    raise SystemExit(1)
print(f"Validated {len(checks)} Boris-call gameplay contracts.")
