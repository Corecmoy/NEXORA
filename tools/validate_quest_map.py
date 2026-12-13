#!/usr/bin/env python3
"""Static gameplay contract checks for physical map-guided quest progression."""
from pathlib import Path
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")


def function_body(name: str) -> str:
    marker = f"func {name}("
    start = source.find(marker)
    if start < 0:
        raise AssertionError(f"Missing function: {name}")
    end = source.find("\nfunc ", start + len(marker))
    return source[start:] if end < 0 else source[start:end]


checks = {
    "map displays objective markers": "_map_room_has_objective(room_ids[i])" in function_body("_draw_map"),
    "map highlights a route instead of teleporting": "_find_room_path(room, map_destination_room)" in function_body("_draw_map"),
    "map has a visible objective legend": "ЗЕЛЁНАЯ ТОЧКА = ПРЕДМЕТ / ЗАДАНИЕ" in function_body("_draw_map"),
    "all ten investigation rooms are mapped": "6, 7, 8, 9, 10, 11, 12, 13, 14, 15" in function_body("_map_room_has_objective"),
    "story-gated seven-night investigation schedule exists": "func _quest_room_unlocked(room_id: int)" in source and "15: 6" in function_body("_quest_room_unlocked"),
    "locked investigation cannot be completed early": "if not _quest_room_unlocked(room)" in function_body("_interact"),
    "map hides objectives until their story chapter": "_quest_room_unlocked(room_id) and not location_objectives[room_id - 6]" in function_body("_map_room_has_objective"),
    "workshop canisters are mapped": "not canister_pickups[0] or not canister_pickups[1]" in function_body("_map_room_has_objective"),
    "park clue remains separate": "not park_clue_collected" in function_body("_map_room_has_objective"),
    "generator destination appears when fuel is available": "not generator_on and canisters > 0" in function_body("_map_room_has_objective"),
    "investigation stages use per-room physical hotspots": "_investigation_hotspot_x(room, objective_stage[objective_index])" in function_body("_interact"),
    "investigation hotspot helper covers all ten company rooms": all(f"{room_id}:" in function_body("_investigation_hotspot_x") for room_id in range(6, 16)),
    "door prompts are available near actual room exits": "_nearby_room_exit()" in function_body("_interaction_hint_text") and "E — ДВЕРЬ:" in function_body("_interaction_hint_text"),
    "quest action is performed by player interaction": "_location_task_step(room)" in function_body("_interact"),
    "map destination does not directly change room": "_change_room(" not in function_body("_travel_from_map"),
    "morning map shows the four walkable city destinations": all(token in function_body("_draw_day_map") for token in ("ПАРК", "УЛИЦА", "ДОМ", "КАФЕ")),
    "morning map only appears during the day": "if day_mode:" in function_body("_draw_map") and "_draw_day_map()" in function_body("_draw_map"),
    "morning map uses physical city route links": "for pair in [[4, 16], [16, 17], [16, 18]]" in function_body("_draw_day_map"),
    "morning map destinations are touch-selectable": "if day_mode:" in function_body("_map_room_at") and "day_nodes" in function_body("_map_room_at"),
}

failed = [name for name, passed in checks.items() if not passed]
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + " — " + name)
if failed:
    raise SystemExit(1)
print(f"Validated {len(checks)} map/quest gameplay contracts.")
