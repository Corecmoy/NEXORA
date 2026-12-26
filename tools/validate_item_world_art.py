#!/usr/bin/env python3
"""Validate generated item animation sheets and reusable world props."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

root = Path(sys.argv[1])
items = ["flashlight", "tablet", "keyring", "notebook", "canister", "medicine", "drink", "toolbox", "cassette", "badge", "fuse", "springlock_tool"]
actions = ["idle", "pickup", "use", "inspect", "drop", "damaged", "open", "close"]
props = ["bench", "street_car", "park_lamp", "trash_bin", "vending_machine", "wall_clock", "vent_fan", "pipe_bundle", "plant_pot", "wet_floor_sign", "poster_frame", "road_barrier"]
count = 0
for item in items:
    for action in actions:
        for frame in range(8):
            path = root / "item_sprites" / item / f"{action}_{frame:02}.svg"
            if not path.is_file() or path.stat().st_size < 100:
                raise SystemExit(f"FAIL: missing or empty item frame: {path}")
            ET.parse(path)
            count += 1
for prop in props:
    path = root / "world_props" / f"{prop}.svg"
    if not path.is_file() or path.stat().st_size < 100:
        raise SystemExit(f"FAIL: missing or empty world prop: {path}")
    ET.parse(path)
source = Path(sys.argv[2]).read_text(encoding="utf-8")
for token in ["_load_item_and_world_art()", "_draw_world_props()", "_draw_held_item()", "res://art/item_sprites/", "res://art/world_props/"]:
    if token not in source:
        raise SystemExit(f"FAIL: gameplay integration missing: {token}")
print(f"PASS: {count} item frames, {len(props)} props, SVG parse and game integration.")
