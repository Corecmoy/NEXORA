#!/usr/bin/env python3
"""Regression checks for the abandoned original Hopper toy shop."""
from pathlib import Path
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")


def body(name: str) -> str:
    start = source.find(f"func {name}(")
    if start < 0:
        return ""
    end = source.find("\nfunc ", start + 6)
    return source[start:] if end < 0 else source[start:end]


checks = {
    "shop is a named standalone room": "СТАРЫЙ МАГАЗИН ХОППЕРА" in source.split("const ROOM_NAMES := ", 1)[1].split("\n", 1)[0],
    "shop has a dedicated abandoned pixel-art scene": "21:" in body("_draw_new_location_art") and "ИГРУШКИ И МЕХАНИЗМЫ" in body("_draw_new_location_art"),
    "toys and scattered documents are visible": all(x in body("_draw_new_location_art") for x in ("Vector2(70, 116)", "Rect2(238, 105, 30, 18)", "HOPPER'S")),
    "shop is reachable from the independent public park": "4: [1, 16, 21]" in body("_room_neighbors") and "21: [4]" in body("_room_neighbors"),
    "shop is story-gated until night five": "night >= 5" in body("_interact") and "if night < 5" in body("_interact"),
    "documents create a persistent notebook clue": "hopper_first_store" in body("_interact") and "old_store_searched" in body("_save_progress") and "old_store_searched" in body("_load_progress"),
    "shop appears on the map with an objective marker": "МАГАЗИН" in body("_draw_map") and "return night >= 5 and not old_store_searched" in body("_map_room_has_objective"),
    "shop remains closed to daytime routes": "next_room not in [4, 16, 17, 18]" in body("_change_room"),
    "blood details are present in restroom and shop": "Color(\"#4b201f\"" in body("_draw_room_foreground") and "Color(\"#4b211f\"" in body("_draw_new_location_art"),
}

for label, passed in checks.items():
    print(("PASS" if passed else "FAIL") + " " + label)
if not all(checks.values()):
    raise SystemExit(1)
