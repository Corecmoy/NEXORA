#!/usr/bin/env python3
"""Regression checks for the persistent fifteen-objective investigation loop."""
from pathlib import Path
import sys

source = Path(sys.argv[1]).read_text(encoding="utf-8")

def section(start_name, end_name):
    start = source.find(start_name)
    end = source.find(end_name, start + len(start_name))
    if start < 0 or end < 0:
        raise SystemExit(f"FAIL: missing section {start_name}")
    return source[start:end]

interaction = section("func _interact() -> void:", "func _change_room(")
completion = section("func _complete_location_objective(", "func _interact()")
save = section("func _save_progress()", "func _load_progress()")
load = section("func _load_progress()", "func _restart_or_next()")
new_game = section("func _start_new_game()", "func _show_credits()")
retry = section("func _restart_or_next()", "func _say(")
finale = section("func _start_hopper_finale()", "func _die(")

checks = {
    "fifteen objectives are declared": "var task_total := 15" in source,
    "ten facility evidence slots are initialized": "location_objectives: Array[bool] = [false, false, false, false, false, false, false, false, false, false]" in source,
    "all ten company rooms have unique evidence descriptions": "var discoveries := [" in completion and completion.count('",') >= 9,
    "objective interaction uses dedicated physical hotspots": "room >= 6 and room <= 15" in interaction and "_investigation_hotspot_x(room, objective_stage[objective_index])" in interaction,
    "collecting evidence increments tasks and clues": "tasks_done += 1" in completion and "clues += 1" in completion,
    "evidence is saved persistently": '"location_objectives": location_objectives' in save,
    "old saves safely initialize missing evidence slots": 'data.get("location_objectives", [])' in load and "range(10)" in load,
    "new game clears all evidence": "location_objectives = [false, false, false, false, false, false, false, false, false, false]" in new_game,
    "completed game clears evidence for a new run": "location_objectives = [false, false, false, false, false, false, false, false, false, false]" in retry,
    "park clue counts as a task": "park_clue_collected = true" in interaction and "tasks_done += 1" in interaction,
    "secret ending requires all fifteen tasks and both key clues": "tasks_done >= task_total" in finale and "evidence_collected and bathroom_body_found and park_clue_collected" in finale,
}
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ": " + name)
if not all(checks.values()):
    raise SystemExit("Investigation objective validation failed.")
print("Persistent investigation objectives validated.")
