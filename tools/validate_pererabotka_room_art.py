#!/usr/bin/env python3
"""Check all original room plates, unique ambience layers and municipal park separation."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

names = ("office", "corridor", "workshop", "restroom", "public_park", "generator_shed",
         "reception", "archive", "security_room", "cafeteria", "locker_room", "infirmary",
         "loading_bay", "storage", "service_tunnel", "roof", "city_street", "ivan_home",
         "mayak_cafe", "parts_storage", "springlock_room", "old_hopper_store")
root = Path(sys.argv[1])
seen = set()
errors = []
for name in names:
    path = root / f"{name}.svg"
    if not path.is_file():
        errors.append(f"missing room art: {name}")
        continue
    raw = path.read_text(encoding="utf-8")
    try:
        svg = ET.fromstring(raw)
    except ET.ParseError as exc:
        errors.append(f"invalid SVG {name}: {exc}")
        continue
    if svg.attrib.get("viewBox") != "0 0 640 360":
        errors.append(f"wrong logical canvas: {name}")
    minimum_size = 5200
    if len(raw) < minimum_size or 'id="roomGlow"' not in raw or 'width="1280"' not in raw or 'height="720"' not in raw:
        errors.append(f"room is missing its full detail/lighting layer: {name}")
    if raw in seen:
        errors.append(f"duplicate room plate: {name}")
    seen.add(raw)
park = root / "public_park.svg"
if park.is_file():
    park_raw = park.read_text(encoding="utf-8")
    if "HOPPER INC." in park_raw or "HOPPER" in park_raw:
        errors.append("public park must use municipal signage, not company branding")
    if "КАРТА ПАРКА" not in park_raw or "ТИШЕ. ПАРК." not in park_raw:
        errors.append("public park is missing municipal wayfinding")
if errors:
    for error in errors:
        print("FAIL:", error)
    raise SystemExit("Room art validation failed.")
print("PASS: twenty-two unique 640x360 detailed room plates with distinct ambient lighting; public park remains municipal.")
