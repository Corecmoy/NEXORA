#!/usr/bin/env python3
"""Regression checks for the office starter-equipment pickup."""
from pathlib import Path
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")
checks = {
    "starter gear is not owned by default": "var flashlight_owned := false" in source and "var tablet_owned := false" in source,
    "office locker has a dedicated interaction zone": "player_x >= 202.0 and player_x <= 246.0" in source and "_collect_office_equipment()" in source,
    "locker visibly displays uncollected gear": "if not (flashlight_owned and tablet_owned):" in source and '"E: СНАРЯЖЕНИЕ"' in source,
    "pickup grants both items": "flashlight_owned = true" in source and "tablet_owned = true" in source,
    "pickup is saved": "_save_progress()" in source[source.index("func _collect_office_equipment"):source.index("func _toggle_flashlight")],
    "flashlight is blocked until pickup": 'if not flashlight_owned:' in source[source.index("func _toggle_flashlight"):source.index("func _toggle_tablet_camera")],
    "tablet camera is blocked until pickup": 'if not tablet_owned:' in source[source.index("func _toggle_tablet_camera"):source.index("func _toggle_tablet_map")],
    "tablet map is blocked until pickup": 'if not tablet_owned:' in source[source.index("func _toggle_tablet_map"):source.index("func _interact() -> void:")],
    "keyboard camera control uses ownership gate": '_toggle_tablet_camera()' in source[source.index('if Input.is_action_just_pressed("ui_accept")'):source.index("if room == 0:", source.index('if Input.is_action_just_pressed("ui_accept")'))],
    "save file persists equipment ownership": '"flashlight_owned": flashlight_owned' in source and '"tablet_owned": tablet_owned' in source,
    "load restores equipment ownership": 'data.get("flashlight_owned", false)' in source and 'data.get("tablet_owned", false)' in source,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " - " + name)
if failed:
    raise SystemExit(f"{len(failed)} equipment checks failed")
print(f"All {len(checks)} office equipment checks passed.")
