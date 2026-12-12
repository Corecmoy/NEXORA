#!/usr/bin/env python3
"""Validate room plates include diegetic wayfinding and character wall dressing."""
from pathlib import Path
import importlib.util
import xml.etree.ElementTree as ET
import sys

generator = Path("tools/generate_pererabotka_room_art.py")
spec = importlib.util.spec_from_file_location("room_art", generator)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

errors = []
mascot_names = ("Бублик", "Мисс Мурр", "Мадам Сальдо", "Пинг", "Хоппер")
company_rooms = 0
poster_rooms = 0
for index, name in enumerate(module.NAMES):
    svg = module.build(index, name)
    try:
        ET.fromstring(svg)
    except ET.ParseError as exc:
        errors.append(f"{name}: invalid SVG: {exc}")
        continue
    if index == 4:
        for label in ("КАРТА ПАРКА", "ВЫХОД", "ТРОПА"):
            if label not in svg:
                errors.append(f"public park missing municipal wayfinding: {label}")
        if "HOPPER INC." in svg:
            errors.append("public park incorrectly carries company branding")
        if "#8e9b69" not in svg or "276,148" not in svg:
            errors.append("public park missing its ground-level trail marker")
        continue
    company_rooms += 1
    if "#b79b6e" not in svg or "147" not in svg:
        errors.append(f"{name} missing floor-level directional paint")
    for label in ("HOPPER INC.", module.ROOM_NAMES[index] if hasattr(module, "ROOM_NAMES") else ("ОФИС","КОРИДОР A","МАСТЕРСКАЯ","САНУЗЕЛ","","ГЕНЕРАТОРНАЯ","РЕСЕПШЕН","АРХИВ","ОХРАНА","СТОЛОВАЯ","РАЗДЕВАЛКА","МЕДПУНКТ","ПОГРУЗКА","СКЛАД","ТЕХ. ТОННЕЛЬ","КРЫША")[index]):
        if label and label not in svg:
            errors.append(f"{name} missing wall label: {label}")
    if "HOPPER" in svg and any(m in svg for m in mascot_names):
        poster_rooms += 1
    if "ПАМЯТКА" not in svg and index in (1,3,5,7,8,10,11,12,13,14):
        errors.append(f"{name} missing safety notice poster")
if company_rooms != 15:
    errors.append(f"expected 15 company locations, found {company_rooms}")
if poster_rooms < 12:
    errors.append(f"expected character posters across most company rooms, found {poster_rooms}")
if errors:
    print("\n".join(f"FAIL: {e}" for e in errors))
    raise SystemExit(1)
print(f"Validated 16 SVG locations: {company_rooms} company wayfinding sets, {poster_rooms} mascot poster placements, separate public park signs.")
