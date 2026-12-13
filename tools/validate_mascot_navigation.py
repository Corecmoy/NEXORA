#!/usr/bin/env python3
"""Source-level behavioral contracts for the 2D mascot director."""
from pathlib import Path
import re
import sys

source = Path(sys.argv[1]).read_text(encoding="utf-8")


def body(name: str) -> str:
    match = re.search(r"(?m)^func " + re.escape(name) + r"\([^\n]*\)(?:\s*->\s*[^\n]+)?:\n", source)
    if not match:
        return ""
    following = re.search(r"(?m)^func ", source[match.end():])
    end = match.end() + following.start() if following else len(source)
    return source[match.end():end]


checks = {
    "mascot unlock order is story-gated (Bublik 2, Murr 3, Ping 4, Saldo 5, Hopper 6)": "[2, 3, 5, 4, 6]" in body("_mascot_unlock_night"),
    "all mascots have authored route waypoints": bool(body("_mascot_route_waypoints")) and all(token in body("_mascot_route_waypoints") for token in ("Bublik", "Miss Murr", "Ping", "Madam Saldo", "Hopper")),
    "next hop is computed with graph search": all(token in body("_mascot_next_hop") for token in ("_room_neighbors", "queue", "previous")),
    "doorway exit positions are explicit": "_mascot_exit_x" in source and "to_room" in body("_mascot_exit_x"),
    "entry positions are reciprocal": "_mascot_exit_x" in body("_mascot_entry_x") and "from_room" in body("_mascot_entry_x"),
    "mascots physically approach exits before room changes": all(token in body("_advance_mascot_room") for token in ("_mascot_exit_x", "move_toward", "_mascot_entry_x", "_room_neighbors")),
    "room changes are not performed by the global AI loop": not re.search(r"enemy_room\[i\]\s*=(?!=)", body("_update_enemies")),
    "perception is restricted to local or adjacent rooms": all(token in body("_update_mascot_perception") for token in ("enemy_room[index] == room", "_room_neighbors", "last_known")),
    "AI has patrol, investigate, search and chase states": all(token in body("_update_mascot_state") for token in ("PATROL", "INVESTIGATE", "SEARCH", "CHASE")),
    "enemy movement does not assign player coordinates directly": "enemy_x[index] = player_x" not in body("_update_mascot_state"),
    "route hops are cached until the goal changes": "enemy_goal_room[index] != target_room" in body("_advance_mascot_room"),
    "one-way room links still enter from an edge": "return 160.0" not in body("_mascot_entry_x"),
    "night one excludes locked mascots from rendering": "night >= _mascot_unlock_night(i)" in body("_draw_room"),
    "night one excludes locked mascots from CCTV": "night >= _mascot_unlock_night(enemy)" in body("_draw_camera_feed"),
    "night one excludes locked mascots from psyche drain": "night >= _mascot_unlock_night(enemy_index)" in body("_tick_game"),
}
route_arrays = re.findall(r"return\s+\[([0-9, ]+)\]", body("_mascot_route_waypoints"))
route_rooms = {int(value) for route in route_arrays for value in re.findall(r"\d+", route)}
checks["mascot routes collectively cover all sixteen rooms"] = route_rooms == set(range(16))

for label, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit("Mascot navigation regression validation failed.")
print("Mascot progression, perception and doorway-navigation contracts are present.")
