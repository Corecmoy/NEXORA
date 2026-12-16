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
    "Boris does not refer to himself as a separate missing worker": "не смог вытащить остальных работников тогда" in nightly and "не смог вытащить Бориса тогда" not in nightly,
    "H-01 warning explains the required Springlock safety procedure": "двойной щелчок каждого фиксатора" in nightly and "не делай резких движений" in nightly,
    "every night shift automatically starts a Boris call": '_start_boris_call(night, false)' in body("_advance_story"),
    "a second story call can arrive during each night": "night_clock >= 185.0" in body("_tick_game") and "_start_boris_call(night, true)" in body("_tick_game"),
    "incoming call visibly rings on the watch": "boris_call_stage == 1" in body("_draw_wristwatch") and "ВХОДЯЩИЙ ЗВОНОК" in body("_draw_boris_call_overlay"),
    "ring repeats until answered": "boris_ring_clock >= 1.65" in body("_process") and ' _play_sound("camera_switch.wav")' in body("_process"),
    "touch watch, interaction and Q answer incoming calls": "_toggle_wristwatch()" in body("_unhandled_input") and "b.pressed.connect(_toggle_wristwatch)" in source and "if boris_call_stage == 1:" in body("_interact"),
    "Boris dialogue advances automatically, not on player input": "boris_line_clock += delta" in body("_process") and "_advance_boris_call()" in body("_process") and "_advance_boris_call()" not in body("_interact"),
    "watch call panel displays Boris dialogue and progress": "boris_call_lines[boris_call_index]" in body("_draw_boris_call_overlay") and "НОЧЬ %d" in body("_draw_boris_call_overlay"),
    "call dialogue cannot be manually skipped": "boris_call_stage == 2" in body("_unhandled_input") and "get_viewport().set_input_as_handled()" in body("_unhandled_input") and "_advance_boris_call()" not in body("_unhandled_input"),
    "calls close cleanly after final line": "boris_call_stage = 0" in body("_advance_boris_call") and "watch_open = false" in body("_advance_boris_call"),
    "new game resets call state": "boris_call_stage = 0" in body("_start_new_game") and "boris_midcall_sent = false" in body("_start_new_game"),
    "call overlay uses readable wrapped text beside Boris’s animated portrait": "_pixel_text(boris_call_lines[boris_call_index], 60, 153" in body("_draw_boris_call_overlay") and "218.0, 3" in body("_draw_boris_call_overlay") and "_draw_dialogue_portrait(\"БОРИС\"" in body("_draw_boris_call_overlay") and "max_width: float = 300.0" in body("_pixel_text"),
    "story dialogue advances automatically at a readable pace": "story_line_clock += delta" in body("_process") and "story_line_duration" in body("_advance_story"),
    "intro, story, finale and newspaper ignore skip input": "if intro_active or story_active or finale_active or newspaper_ending_active or boris_call_stage == 2:" in body("_unhandled_input"),
    "touch interaction cannot skip cinematic dialogue": "boris_call_stage == 2 or intro_active or story_active or finale_active" in body("_interact"),
    "opening cutscene advances only from its timer": "intro_clock >= phase_lengths[intro_phase]" in body("_process") and "_advance_intro()" not in body("_unhandled_input"),
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " — " + name)
if failed:
    raise SystemExit(1)
print(f"Validated {len(checks)} Boris-call gameplay contracts.")
