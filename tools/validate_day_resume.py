#!/usr/bin/env python3
"""Check that day quests and the commute survive closing and reopening the game."""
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

save = body("_save_progress")
load = body("_load_progress")
start = body("_start_game")
story = body("_advance_story")
tick = body("_tick_game")
commute = body("_tick_commute_world")
change = body("_change_room")
checks = {
    "day mode, pending morning story and commute state are persisted": all(f'"{key}":' in save for key in ("day_mode", "day_intro_pending", "commute_active", "day_room", "day_player_x", "day_player_y")),
    "day and commute state restore with safe room and coordinate bounds": all(token in load for token in ["day_mode = bool(data.get", "day_intro_pending = bool(data.get", "commute_active = bool(data.get", "restored_day_room in [4, 16, 17, 18]", 'data.get("day_player_x"', 'data.get("day_player_y"']),
    "continue resumes the pending morning story before the day begins": "elif day_intro_pending:" in start and '"day_%d" % maxi(1, night - 1)' in start,
    "the morning story clears its pending flag before entering the day": "day_intro_pending = false" in story and "day_mode = true" in story,
    "continue resumes a daytime chapter instead of replaying the night": "elif day_mode:" in start and "_day_quest_prompt()" in start and "room not in [4, 16, 17, 18]" in start,
    "continue resumes the street commute rather than restarting the shift": "elif commute_active:" in start and "НОЧНОЙ ПУТЬ ВОЗОБНОВЛЁН" in start,
    "the completed night records a pending morning story": "day_intro_pending = night <= 6" in body("_finish_night") and body("_finish_night").find("_save_progress()") > body("_finish_night").find("day_intro_pending = night <= 6"),
    "day mode is saved when the morning story finishes": "day_mode = true" in story and story.find("_save_progress()") > story.find("day_mode = true"),
    "commute state is saved when the sleep transition ends": "commute_active = true" in tick and tick.find("_save_progress()") > tick.find("commute_active = true"),
    "daytime room transitions persist the current destination": "if day_mode:" in change and "_save_progress()" in change,
    "the commute saves a clean night-entry state when reaching the building": "commute_active = false" in commute and "_save_progress()" in commute,
}
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + " — " + name)
if not all(checks.values()):
    raise SystemExit("Daytime resume regression failed.")
print(f"Validated {len(checks)} day-resume contracts.")
