#!/usr/bin/env python3
"""Verify every mascot has two distinct, valid authored walk-cycle SVGs."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

root = Path(sys.argv[1])
names = ("bublik", "miss_murr", "madam_saldo", "ping", "hopper")
errors = []
for name in names:
    frames = []
    for pose in ("walk_a", "walk_b"):
        path = root / f"{name}_{pose}.svg"
        if not path.is_file() or path.stat().st_size < 500:
            errors.append(f"missing or too-small frame: {path.name}")
            continue
        raw = path.read_text(encoding="utf-8")
        try:
            ET.fromstring(raw)
        except ET.ParseError as exc:
            errors.append(f"invalid SVG {path.name}: {exc}")
        if f'id="{name}-walk-' not in raw or "shape-rendering=\"crispEdges\"" not in raw:
            errors.append(f"missing pixel-walk marker: {path.name}")
        frames.append(raw)
    if len(frames) == 2 and frames[0] == frames[1]:
        errors.append(f"walk poses are identical: {name}")
if errors:
    for error in errors:
        print("FAIL:", error)
    raise SystemExit("Mascot animation frame validation failed.")
print("PASS: all five mascots have two distinct, valid pixel-art walk poses.")
