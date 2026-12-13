#!/usr/bin/env python3
"""Validate the expanded, deterministic world-prop library."""
from pathlib import Path
import json
import re
import sys
import xml.etree.ElementTree as ET

root = Path(sys.argv[1])
manifest_path = root / "manifest.json"
if not manifest_path.is_file():
    raise SystemExit("FAIL: world prop manifest is missing")
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
props = manifest.get("props", {})
if len(props) < 80:
    raise SystemExit(f"FAIL: expected at least 80 unique world props, found {len(props)}")
total = 0
for name, entry in props.items():
    folder = root / name
    if not folder.is_dir():
        raise SystemExit(f"FAIL: missing prop directory {name}")
    actions = entry.get("actions", {})
    if "idle" not in actions or actions["idle"] < 96:
        raise SystemExit(f"FAIL: {name} has no complete idle loop")
    for action, count in actions.items():
        signatures = set()
        for frame in range(count):
            path = folder / f"{action}_{frame:02d}.svg"
            if not path.is_file() or path.stat().st_size < 180:
                raise SystemExit(f"FAIL: missing/empty {name}/{action}_{frame:02d}.svg")
            ET.parse(path)
            signatures.add(path.read_bytes())
            total += 1
        minimum = 72 if action == "idle" else max(48, count * 3 // 4)
        if len(signatures) < minimum:
            raise SystemExit(f"FAIL: {name}/{action} has too few distinct frames ({len(signatures)}/{count})")
if total != manifest.get("frame_count"):
    raise SystemExit(f"FAIL: manifest frame count mismatch: {manifest.get('frame_count')} vs {total}")
if total < 20000:
    raise SystemExit(f"FAIL: asset library too small: {total} frames")
if len(sys.argv) > 2:
    source = Path(sys.argv[2]).read_text(encoding="utf-8")
    required = ["_world_prop_texture(", "_draw_world_props()", "_trigger_room_prop_action()",
                "world_active_item_action", '"city_bus"', '"springlock_suit"', "match room:"]
    for token in required:
        if token not in source:
            raise SystemExit(f"FAIL: gameplay does not integrate world asset feature: {token}")
    for room_id in range(22):
        if f"        {room_id}:" not in source and not (room_id in (2, 13, 19) and "2, 13, 19:" in source):
            raise SystemExit(f"FAIL: room {room_id} has no prop layout")
    draw_start = source.find("func _draw_world_props()")
    draw_end = source.find("\nfunc ", draw_start + 1)
    action_start = source.find("func _trigger_room_prop_action()")
    action_end = source.find("\nfunc ", action_start + 1)
    if min(draw_start, action_start) < 0:
        raise SystemExit("FAIL: world prop drawing or interaction function is missing")
    draw_source = source[draw_start:draw_end if draw_end >= 0 else None]
    action_source = source[action_start:action_end if action_end >= 0 else None]
    placed = set(re.findall(r'"name":"([^"]+)"', draw_source))
    targets = set(re.findall(r'target = "([^"]+)"', action_source))
    missing = (placed | targets) - set(props)
    if missing:
        raise SystemExit("FAIL: placed/interactable props missing generated art: " + ", ".join(sorted(missing)))
print(f"PASS: {len(props)} unique world props, {total} distinct action frames, {sum(len(x['actions']) for x in props.values())} animation sets; all placed and interactable props have generated art.")
