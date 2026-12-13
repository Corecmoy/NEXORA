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


update_enemy_lines = body("_update_enemies").splitlines()
night_unlock_guard = any(
    line.strip() == "if night < _mascot_unlock_night(i):"
    and i + 1 < len(update_enemy_lines)
    and update_enemy_lines[i + 1].strip() == "continue"
    for i, line in enumerate(update_enemy_lines)
)

checks = {
    "mascot unlock order is story-gated (Bublik 2, Murr 3, Ping 4, Saldo 5, Hopper 6)": "[2, 3, 5, 4, 6]" in body("_mascot_unlock_night"),
    "night one keeps every mascot completely inactive": (
        "return [2, 3, 5, 4, 6]" in body("_mascot_unlock_night")
        and night_unlock_guard
        and body("_update_enemies").find("if night < _mascot_unlock_night(i):")
            < body("_update_enemies").find("_update_mascot_perception(i, delta)")
        and body("_update_enemies").find("if night < _mascot_unlock_night(i):")
            < body("_update_enemies").find("_advance_mascot_room(i, delta)")
    ),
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
    "dormant mascots are staged visibly but remain static before activation": (
        "if enemy_room[i] == room" in body("_draw_room")
        and "night < _mascot_unlock_night(index)" in body("_draw_mascot")
        and "return" in body("_draw_mascot")
    ),
    "dormant mascots remain visible on CCTV before activation": (
        "enemy_room[enemy] == view_room" in body("_draw_camera_feed")
        and "night >= _mascot_unlock_night(enemy)" not in body("_draw_camera_feed")
    ),
    "night one excludes locked mascots from psyche drain": "night >= _mascot_unlock_night(enemy_index)" in body("_tick_game"),
}
route_arrays = re.findall(r"return\s+\[([0-9, ]+)\]", body("_mascot_route_waypoints"))
route_rooms = {int(value) for route in route_arrays for value in re.findall(r"\d+", route)}
checks["mascot routes collectively cover all sixteen rooms"] = route_rooms == set(range(16))
neighbor_pairs = re.findall(r"(\d+):\s*\[([0-9, ]+)\]", body("_room_neighbors"))
graph = {int(room): [int(v) for v in re.findall(r"\d+", values)] for room, values in neighbor_pairs}
def reachable(start: int) -> set[int]:
    seen = set()
    queue = [start]
    while queue:
        current = queue.pop(0)
        if current in seen:
            continue
        seen.add(current)
        queue.extend(n for n in graph.get(current, []) if n not in seen)
    return seen
checks["the original sixteen company rooms remain connected in both travel directions"] = all((reachable(room) & set(range(16))) == set(range(16)) for room in range(16))
checks["morning city, home, cafe, parts store and springlock room are connected"] = all(room in graph for room in range(21)) and all((reachable(room) & set(range(21))) == set(range(21)) for room in range(21))
door_pairs = set()
for room, entries in re.findall(r"(\d+):\s*\{([^}]+)\}", body("_mascot_exit_x")):
    door_pairs.update((int(room), int(target)) for target in re.findall(r"(\d+):\s*\d+\.0", entries))
graph_pairs = {(room, target) for room, neighbors in graph.items() for target in neighbors if room < 16 and target < 16}
checks["every company-room graph edge has a physical mascot doorway marker"] = graph_pairs == door_pairs
advance_body = body("_advance_mascot_room")
checks["room changes happen only after reaching a doorway marker"] = (
    "if absf(enemy_x[index] - exit_x) <= 3.0:" in advance_body
    and advance_body.find("if absf(enemy_x[index] - exit_x) <= 3.0:") < advance_body.find("enemy_room[index] = next_room")
)
checks["Hopper freezes while watched on direct view or CCTV"] = "_hopper_is_observed()" in body("_update_enemies")
checks["Ping sabotages only after reaching the generator room"] = "index == 3 and next_room == 5" in body("_advance_mascot_room")
checks["Miss Murr can be interrupted by Ivan's flashlight"] = "index == 1 and flashlight" in body("_update_mascot_perception")

for label, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit("Mascot navigation regression validation failed.")
print("Mascot progression, perception and doorway-navigation contracts are present.")
