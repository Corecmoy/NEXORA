#!/usr/bin/env python3
"""Validate the expanded, deterministic world-prop library."""
from pathlib import Path
import json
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
    if "idle" not in actions or actions["idle"] < 4:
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
        minimum = 3 if action == "idle" else max(4, count // 2)
        if len(signatures) < minimum:
            raise SystemExit(f"FAIL: {name}/{action} has too few distinct frames ({len(signatures)}/{count})")
if total != manifest.get("frame_count"):
    raise SystemExit(f"FAIL: manifest frame count mismatch: {manifest.get('frame_count')} vs {total}")
if total < 1800:
    raise SystemExit(f"FAIL: asset library too small: {total} frames")
print(f"PASS: {len(props)} unique world props, {total} distinct action frames, {sum(len(x['actions']) for x in props.values())} animation sets.")
