#!/usr/bin/env python3
"""Regression checks for designated locker access and first-person hiding/springlock views."""
from pathlib import Path
import re
import sys

source = Path(sys.argv[1]).read_text(encoding="utf-8")


def function_body(name: str) -> str:
    match = re.search(r"(?m)^func " + re.escape(name) + r"\\([^\\n]*\\)(?:\\s*->\\s*[^\\n]+)?:\\n", source)
    if not match:
        return ""
    following = re.search(r"(?m)^func ", source[match.end():])
    end = match.end() + following.start() if following else len(source)
    return source[match.end():end]


checks = {
    "locker eligibility helper exists": bool(function_body("_can_hide_at_current_position")),
    "locker is restricted to room 10": "room == 10" in function_body("_can_hide_at_current_position"),
    "locker interaction is position-bounded": all(token in function_body("_can_hide_at_current_position") for token in ("player_x", "player_y")),
    "locker entry rechecks eligibility": "_can_hide_at_current_position()" in function_body("_enter_locker"),
    "locker entry has the only state mutation": source.count("in_locker = true") == 1 and "in_locker = true" in function_body("_enter_locker"),
    "office interaction cannot enter a locker": "in_locker = true" not in function_body("_interact").split("        1:", 1)[0],
    "changing-room interaction offers the locker": "_can_hide_at_current_position()" in function_body("_interact") and "_enter_locker()" in function_body("_interact"),
    "locker exit restores normal play": "in_locker = false" in function_body("_exit_locker"),
    "locker uses a dedicated first-person interior view": "func _draw_locker_first_person() -> void:" in source and "_draw_locker_first_person()" in function_body("_draw_room"),
    "locker eye slits restrict the visible field": all(token in function_body("_draw_locker_first_person") for token in ("Rect2(0, 0, W, 48)", "Rect2(0, 48, 96, 84)", "Rect2(224, 48, 96, 84)")),
    "springlock has a dedicated first-person interior view": "func _draw_springlock_first_person() -> void:" in source and "_draw_springlock_first_person()" in function_body("_draw_room"),
    "springlock view shows three-fixator progress": '"H-01  ФИКСАТОРЫ %d/3" % springlock_stage' in function_body("_draw_springlock_first_person"),
    "springlock entry begins with zero secured fixators": "springlock_stage = 0" in function_body("_interact"),
    "entering the bear suit switches to first person": "springlock_inside = true" in function_body("_interact"),
    "springlock failure clears first-person state": "springlock_inside = false" in function_body("_tick_springlock"),
    "springlock success safely exits the suit": "springlock_inside = false" in function_body("_interact"),
    "locker view is not obscured by a duplicate overlay": "if in_locker:" not in function_body("_draw"),
    "mascots must physically reach room 10 to search the locker": "enemy_room[i] == 10" in function_body("_update_enemies") and "room == 10" in function_body("_update_enemies"),
    "a mascot can discover a player who stays hidden too long": "locker_thresholds" in function_body("_update_enemies") and "_exit_locker()" in function_body("_update_enemies") and "_die(i)" in function_body("_update_enemies"),
}
for label, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit("Locker access regression validation failed.")
print(f"Validated {len(checks)} locker and springlock gameplay contracts.")
