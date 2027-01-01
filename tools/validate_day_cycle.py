#!/usr/bin/env python3
"""Regression checks for the day -> home -> sleep -> night commute story loop."""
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
    "five mornings have chapter-specific quests": all(x in body("_day_quest_prompt") for x in ("КАФЕ", "ПАРК", "ПАМЯТНУЮ ТАБЛИЧКУ", "HOPPER INC.")),
    "daily quest targets alternate between cafe and park": all(x in body("_day_quest_target_room") for x in ("2, 4, 6", "3, 5", "return 18", "return 4")),
    "day quest writes historical evidence to notebook": all(x in body("_complete_day_quest") for x in ("_add_readable_note", "day_history_%d", "НАКЛАДНАЯ 17-Б", "КНИГА ПАРКА", "ПЕРВАЯ КНИГА HOPPER INC.")),
    "morning tells player today's objective": "_day_quest_prompt()" in body("_advance_story"),
    "player cannot start shift before completing daytime errand": "if not day_quest_done:" in body("_interact") and "ВЕРНУТЬСЯ ДОМОЙ" in body("_interact"),
    "home letter is readable before sleep": "ivan_home_letter" in body("_interact") and "sleep_transition_timer = 2.2" in body("_interact"),
    "sleep transitions into a separate night commute": "sleep_transition_timer > 0.0" in body("_tick_game") and "commute_active = true" in body("_tick_game"),
    "night commute is a playable street sequence": "func _tick_commute_world(delta: float)" in source and "player_x >= 294.0" in body("_tick_commute_world"),
    "night four has three escalating commute scares": all(x in body("_tick_commute_world") for x in ("player_x >= 76.0", "player_x >= 151.0", "player_x >= 226.0")),
    "night four scare is recorded in the notebook": "night4_commute" in body("_tick_commute_world"),
    "commute scares pause movement for readable cinematic beats": all(x in body("_tick_commute_world") for x in ("commute_pause_timer > 0.0", "commute_pause_timer = 1.35", "commute_pause_timer = 1.55", "commute_pause_timer = 1.1")),
    "company shift begins only after reaching its entrance": '_begin_story("night_%d" % night)' in body("_tick_commute_world"),
    "day quest completion persists across save": '"day_quest_done": day_quest_done' in body("_save_progress") and 'data.get("day_quest_done", false)' in body("_load_progress"),
    "daily quest resets after each completed shift": "day_quest_done = false" in body("_finish_night"),
    "commute scare has its own pixel visual": "func _draw_commute_scare()" in source and "_draw_commute_scare()" in body("_draw"),
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " — " + name)
if failed:
    raise SystemExit(1)
print(f"Validated {len(checks)} day-cycle/story contracts.")
