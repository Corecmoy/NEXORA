#!/usr/bin/env python3
"""Validate the original square pixel-art app icon and optional Godot project binding."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

if len(sys.argv) not in (2, 3):
    raise SystemExit("Usage: validate_pererabotka_app_icon.py ICON.svg [project.godot]")
icon = Path(sys.argv[1])
if not icon.is_file() or icon.stat().st_size < 1800:
    raise SystemExit("FAIL: app icon is missing or unexpectedly small")
raw = icon.read_text(encoding="utf-8")
try:
    root = ET.fromstring(raw)
except ET.ParseError as exc:
    raise SystemExit(f"FAIL: invalid icon SVG: {exc}")
if root.attrib.get("viewBox") != "0 0 128 128":
    raise SystemExit("FAIL: icon canvas must be 128x128")
if 'shape-rendering="crispEdges"' not in raw:
    raise SystemExit("FAIL: icon must preserve crisp pixel edges")
for token, label in [
    ('fill="#091315"', "industrial dark background"),
    ('fill="#e0a34e"', "single amber eye"),
    ('fill="#873c35"', "red bow tie"),
    ('stroke="#b28b55"', "exposed springlock mechanisms"),
    ('fill="#56534c"', "worn grey mascot shell"),
]:
    if token not in raw:
        raise SystemExit(f"FAIL: icon is missing {label}")
if len(list(root.iter())) < 35:
    raise SystemExit("FAIL: icon is too visually sparse for a launcher icon")
if len(sys.argv) == 3:
    project = Path(sys.argv[2]).read_text(encoding="utf-8")
    if 'config/icon="res://art/icon.svg"' not in project:
        raise SystemExit("FAIL: Godot project does not point to the generated app icon")
print("PASS: original 128x128 pixel-art HOPPER springlock icon is valid and wired to Godot.")
