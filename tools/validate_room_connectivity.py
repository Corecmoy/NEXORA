#!/usr/bin/env python3
"""Verify every authored location can be reached from the office via real interactions."""
from pathlib import Path
import re
import sys

source = Path(sys.argv[1]).read_text(encoding="utf-8")
start = source.find("func _interact() -> void:")
end = source.find("func _change_room(", start)
if start < 0 or end < 0:
    raise SystemExit("FAIL: could not isolate room interaction graph")
body = source[start:end]
match = re.search(r"(?m)^\s{4}match room:\s*$", body)
if not match:
    raise SystemExit("FAIL: room interaction match statement is missing")
body = body[match.end():]

headers = list(re.finditer(r"(?m)^        (\d+):\s*$", body))
graph = {}
for i, header in enumerate(headers):
    room_id = int(header.group(1))
    block_end = headers[i + 1].start() if i + 1 < len(headers) else len(body)
    block = body[header.end():block_end]
    graph[room_id] = {int(x) for x in re.findall(r"_change_room\((\d+)\)", block)}

expected_rooms = set(range(22))
checks = {
    "all twenty-two locations have interaction handlers": set(graph) == expected_rooms,
    "all room transitions target valid location IDs": all(target in expected_rooms for edges in graph.values() for target in edges),
}
reachable = set()
pending = [0]
while pending:
    room_id = pending.pop()
    if room_id in reachable or room_id not in graph:
        continue
    reachable.add(room_id)
    pending.extend(graph[room_id] - reachable)
checks["every location is reachable from the office"] = reachable == expected_rooms
checks["public park is connected as a separate destination"] = 4 in graph.get(1, set()) and 4 not in graph.get(0, set())

for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ": " + name)
if not all(checks.values()):
    print("Room graph:", {key: sorted(value) for key, value in sorted(graph.items())})
    print("Reachable:", sorted(reachable))
    raise SystemExit("Room connectivity validation failed.")
print("All twenty-two locations are reachable from the office.")
