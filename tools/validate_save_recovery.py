#!/usr/bin/env python3
"""Regression checks for tolerant loading of older or partially damaged saves."""
from pathlib import Path
import sys
source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")

def body(name: str) -> str:
    start = source.find(f"func {name}(")
    if start < 0:
        return ""
    end = source.find("\nfunc ", start + 6)
    return source[start:end] if end >= 0 else source[start:]

start = source.find("func _load_progress(")
end = source.find("\nfunc ", start + 6)
load = source[start:end] if start >= 0 else ""
save_start = source.find("func _save_progress(")
save_end = source.find("\nfunc ", save_start + 6)
save = source[save_start:save_end] if save_start >= 0 else ""
fields = {
    "canister pickup flags": "canister_pickups",
    "investigation completion flags": "location_objectives",
    "investigation stage values": "objective_stage",
    "office cleanup flags": "cleanup_spots",
    "evidence notebook": "readable_notes",
}
for label, key in fields.items():
    expected = f'data.get("{key}"'
    line = next((x.strip() for x in load.splitlines() if expected in x and "var saved_" in x), "")
    passed = " is Array else " in line
    print(("PASS" if passed else "FAIL") + " — malformed " + label + " falls back safely")
    if not passed:
        raise SystemExit(1)
checks = {
    "invalid JSON is rejected before state restoration": "parser.parse(file.get_as_text()) != OK" in load,
    "non-dictionary save roots are rejected": "not (parser.data is Dictionary)" in load,
    "old saves missing notebook data remain compatible": 'data.get("readable_notes", [])' in load,
    "selected notebook index is clamped to available notes": "selected_note_index = clampi" in load,
    "save data is versioned and newer saves are protected": '"save_version": 4' in save and 'if save_version > 4:' in load,
    "newer saves cannot be overwritten by normal autosaves": "if incompatible_save_detected:" in save and "incompatible_save_detected = true" in load,
    "continue is blocked until the player chooses a new run": "if incompatible_save_detected:" in body("_start_game") and "incompatible_save_detected = false" in body("_start_new_game"),
}
for label, passed in checks.items():
    print(("PASS" if passed else "FAIL") + " — " + label)
    if not passed:
        raise SystemExit(1)
print(f"Validated {len(fields) + len(checks)} save-recovery contracts.")
