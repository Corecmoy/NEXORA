#!/usr/bin/env python3
"""Regression checks for fresh-run isolation and the unskippable mobile ending."""
from pathlib import Path
import re
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")

def body(name: str) -> str:
    match = re.search(r"(?m)^func " + re.escape(name) + r"\([^\n]*\)(?:\s*->\s*[^\n]+)?:\n", source)
    if not match:
        return ""
    following = re.search(r"(?m)^func ", source[match.end():])
    end = match.end() + following.start() if following else len(source)
    return source[match.end():end]

new_game = body("_start_new_game")
interact = body("_interact")
process = body("_process")
labels = body("_update_labels")
checks = {
    "new game resets the chapter and day/night route": all(x in new_game for x in ("night = 1", "room = 0", "day_mode = false", "day_quest_done = false", "commute_active = false")),
    "new game clears every persistent investigation flag": all(x in new_game for x in ("home_letter_read = false", "cafe_clue_heard = false", "spare_parts_taken = false", "old_store_searched = false", "evidence_collected = false", "bathroom_body_found = false", "park_clue_collected = false")),
    "new game clears notes and investigation counters": all(x in new_game for x in ("readable_notes.clear()", "selected_note_index = 0", "clues = 0", "tasks_done = 0", "location_objectives = [false")),
    "new game clears Springlock and commute failure states": all(x in new_game for x in ("springlock_stage = 0", "springlock_death_armed = false", "springlock_inside = false", "commute_scare_stage = 0", "sleep_transition_timer = 0.0")),
    "new game clears modal, ending and death states": all(x in new_game for x in ("story_active = false", "intro_active = false", "finale_active = false", "newspaper_ending_active = false", "dead = false", "won = false", "paused = false")),
    "new game writes a clean save before starting the prologue": new_game.find("_save_progress()") < new_game.find("_start_game()"),
    "newspaper ending cannot be advanced by direct touch interaction": interact.find("if newspaper_ending_active:") >= 0 and interact.find("if newspaper_ending_active:") < interact.find("if dead or won:"),
    "mobile touch controls are hidden during all non-interactive cinematic scenes": "cinematic_input_locked := intro_active or story_active or finale_active or newspaper_ending_active or boris_call_stage == 2" in process,
    "mobile interact control is shown only for actionable modals": "boris_call_stage == 1" in process and "paused or dead" in process,
    "cinematic prompts no longer falsely invite skipping": "ЭКСКУРСИЯ ПРОДОЛЖАЕТСЯ" in labels and "ЗАПИСЬ ВОСПРОИЗВОДИТСЯ" in labels and "СЦЕНА ПРОДОЛЖАЕТСЯ..." in body("_draw_intro_sequence") and "E / КАСАНИЕ — ПРОДОЛЖИТЬ" not in body("_draw_intro_sequence"),
    "mobile touch controls are hidden on the final newspaper": "not cinematic_input_locked" in process and "newspaper_ending_active" in process,
    "final newspaper has a clear first-part end card prompt": "КОНЕЦ ПЕРВОЙ ЧАСТИ" in labels and "СИГНАЛ НЕ ОТСЛЕЖЕН" in labels,
}
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + " — " + name)
if not all(checks.values()):
    raise SystemExit("Fresh-run and ending regression validation failed.")
print(f"Validated {len(checks)} fresh-run and mobile-ending contracts.")
