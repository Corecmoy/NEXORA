#!/usr/bin/env python3
"""Validate generated character-specific SVG views and their XML structure."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

roots = [Path(p) for p in sys.argv[1:]]
if not roots:
    roots = [Path("art/player_sprites"), Path("art/human_sprites"), Path("art/mascot_sprites")]
checked = 0
errors = []
animation_groups = {}
for root in roots:
    if not root.exists():
        errors.append(f"missing sprite directory: {root}")
        continue
    for source in sorted(root.glob("*.svg")):
        if source.stem.endswith(("_front", "_back", "_side")) or source.stem == "unknown_employee_body":
            continue
        base = source.read_text(encoding="utf-8")
        for direction in ("front", "back", "side"):
            target = root / f"{source.stem}_{direction}.svg"
            if not target.is_file() or target.stat().st_size == 0:
                errors.append(f"missing {direction} view: {target}")
                continue
            rendered = target.read_text(encoding="utf-8")
            try:
                ET.fromstring(rendered)
            except ET.ParseError as exc:
                errors.append(f"invalid SVG {target}: {exc}")
                continue
            if direction == "front" and rendered != base:
                errors.append(f"front view must preserve approved base art: {target}")
            if direction in ("back", "side") and rendered == base:
                errors.append(f"{direction} view duplicates the front: {target}")
            if direction == "back" and 'id="rear-face-mask"' not in rendered:
                errors.append(f"rear view does not mask the frontal face: {target}")
            if direction == "side" and 'id="profile-face-mask"' not in rendered:
                errors.append(f"side view does not mask the frontal face: {target}")
            checked += 1
        import re
        match = re.match(r"^(.*)_(idle|walk|run|turn|investigate|attack|jumpscare|locker_search|damaged|death|door_open|door_close|interact|item_pickup|use_tool|hurt|talk|vocalize|mechanical)_(\d{2})$", source.stem)
        if match:
            character, action, frame = match.groups()
            side_path = root / f"{source.stem}_side.svg"
            if side_path.is_file():
                animation_groups.setdefault((str(root), character, action), []).append(side_path.read_text(encoding="utf-8"))
if errors:
    for error in errors:
        print("FAIL:", error)
    raise SystemExit(1)
for (key, frames) in animation_groups.items():
    if len(frames) != 24:
        errors.append(f"{key}: expected 24 directional animation frames, found {len(frames)}")
    elif len(set(frames)) < 18:
        errors.append(f"{key}: side-view animation frames are mostly duplicates")
if errors:
    for error in errors:
        print("FAIL:", error)
    raise SystemExit(1)
if checked < 24:
    raise SystemExit(f"FAIL: only {checked} directional assets checked; expected at least 24")
print(f"PASS: {checked} valid directional SVG assets across {len(roots)} character folders.")
