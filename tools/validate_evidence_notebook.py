#!/usr/bin/env python3
"""Static contracts for the persistent in-game evidence notebook."""
from pathlib import Path
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")


def body(name: str) -> str:
    start = source.find(f"func {name}(")
    if start < 0:
        raise AssertionError(f"Missing function: {name}")
    end = source.find("\nfunc ", start + 6)
    return source[start:] if end < 0 else source[start:end]


save = body("_save_progress")
load = body("_load_progress")
draw = body("_draw_inventory")
pointer = body("_handle_inventory_pointer")
inputs = body("_unhandled_input")
interact = body("_interact")
task = body("_location_task_step")
checks = {
    "fifth inventory tab opens notebook": '"ЗАПИСКИ"' in draw and "range(5)" in draw,
    "collected notes have stable unique ids": "func _add_readable_note" in source and 'existing.get("id"' in body("_add_readable_note"),
    "notebook shows selected note title and body": 'selected.get("title"' in draw and 'selected.get("body"' in draw,
    "touch selects a note row": "selected_note_index = clampi(row_index" in pointer,
    "keyboard changes selected note": "KEY_UP, KEY_DOWN" in inputs and "selected_note_index = clampi" in inputs,
    "mirror clue is archived": '"restroom_mirror"' in interact,
    "park evidence is archived": '"park_tracks"' in interact,
    "night-three body clue is archived": '"body_badge"' in interact,
    "investigation stages archive written records": '"room_%d_stage1"' in task and '"room_%d_stage2"' in task,
    "notes persist in save file": '"readable_notes": readable_notes' in save,
    "notes restore from old-compatible save": 'data.get("readable_notes", [])' in load,
    "selected note index is safely clamped": "selected_note_index = clampi" in load,
    "legacy saves default to empty notebook": 'data.get("readable_notes", [])' in load,
}
failed = [name for name, passed in checks.items() if not passed]
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + " — " + name)
if failed:
    raise SystemExit(1)
print(f"Validated {len(checks)} evidence-notebook gameplay contracts.")
