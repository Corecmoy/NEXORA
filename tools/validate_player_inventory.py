#!/usr/bin/env python3
"""Static gameplay contract checks for the player inventory UI."""
from pathlib import Path
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")


def body(name: str) -> str:
    marker = f"func {name}("
    start = source.find(marker)
    if start < 0:
        raise AssertionError(f"Missing function: {name}")
    end = source.find("\nfunc ", start + len(marker))
    return source[start:] if end < 0 else source[start:end]


draw = body("_draw_inventory")
pointer = body("_handle_inventory_pointer")
input_code = body("_unhandled_input")
save = body("_save_progress")
load = body("_load_progress")
checks = {
    "inventory has five distinct pages including notebook": "match inventory_page:" in draw and all(f"        {i}:" in draw for i in range(5)),
    "equipment page shows flashlight and tablet": '"ФОНАРИК"' in draw and '"ПЛАНШЕТ"' in draw,
    "resources page shows canisters and fuel": '"КАНИСТРЫ"' in draw and '"ТОПЛИВО"' in draw,
    "evidence page shows collected evidence and investigations": '"УЛИКИ"' in draw and '"ОСМОТРЫ"' in draw,
    "case page shows night and task progress": '"СМЕНА: %d / 6"' in draw and '"ВЫПОЛНЕНО: %d / %d ЗАДАЧ"' in draw,
    "inventory tabs respond to touch and mouse": "_handle_inventory_pointer(pointer_position)" in input_code and "pointer_position = event.position * 0.5" in input_code,
    "inventory pages support keyboard navigation": "inventory_page = posmod(inventory_page - 1, 5)" in input_code and "inventory_page = posmod(inventory_page + 1, 5)" in input_code,
    "inventory controls do not consume movement input": "if inventory_open and event is InputEventScreenTouch" in input_code,
    "resource use status reflects current shift": "meal_used_this_night" in draw and "medicine_used_this_night" in draw,
    "existing persistent inventory data remains saved": '"canisters": canisters' in save and '"flashlight_owned": flashlight_owned' in save and '"tablet_owned": tablet_owned' in save,
    "existing persistent inventory data remains loaded": 'data.get("canisters"' in load and 'data.get("flashlight_owned"' in load and 'data.get("tablet_owned"' in load,
}
failed = [name for name, passed in checks.items() if not passed]
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + " — " + name)
if failed:
    raise SystemExit(1)
print(f"Validated {len(checks)} player-inventory gameplay contracts.")
