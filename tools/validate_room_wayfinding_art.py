#!/usr/bin/env python3
"""Validate all 22 room plates, diegetic wayfinding, character posters and non-company locations."""
from pathlib import Path
import importlib.util
import xml.etree.ElementTree as ET

GENERATOR = Path("tools/generate_pererabotka_room_art.py")
spec = importlib.util.spec_from_file_location("room_art", GENERATOR)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

ROOM_LABELS = (
    "ОФИС", "КОРИДОР A", "МАСТЕРСКАЯ", "САНУЗЕЛ", "ПАРК",
    "ГЕНЕРАТОРНАЯ", "РЕСЕПШЕН", "АРХИВ", "ОХРАНА", "СТОЛОВАЯ",
    "РАЗДЕВАЛКА", "МЕДПУНКТ", "ПОГРУЗКА", "СКЛАД", "ТЕХ. ТОННЕЛЬ", "КРЫША",
)
MASCOTS = ("Бублик", "Мисс Мурр", "Мадам Сальдо", "Пинг", "Хоппер")
SAFETY_ROOMS = {1, 3, 5, 7, 8, 10, 11, 12, 13, 14}
POSTER_ROOMS = {1, 2, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15}
errors = []
mascot_counts = {name: 0 for name in MASCOTS}

if len(module.NAMES) != 22:
    errors.append(f"expected exactly 22 room plates, found {len(module.NAMES)}")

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
        if "276,148" not in svg or "#8e9b69" not in svg:
            errors.append("public park missing its ground-level trail marker")
        continue

    if index >= 16:
        expansion_markers = {
            16: ("СТАРЫЙ ГОРОД", "ПЕКАРНЯ", "ОСТАНОВКА"),
            17: ("КВАРТИРА 14", "СЕМЬЯ"),
            18: ("У МАЯКА",),
            19: ("H-01", "РАЗОБРАННЫЕ УЗЛЫ"),
            20: ("ПРОЦЕДУРА H-01", "НЕ ВХОДИТЬ"),
            21: ("МАГАЗИН ХОППЕРА", "ЗАКРЫТО"),
        }
        for marker in expansion_markers[index]:
            if marker not in svg:
                errors.append(f"{name}: missing location-specific sign or story prop: {marker}")
        if index in (16, 17, 18, 19, 20, 21) and "HOPPER INC." in svg:
            errors.append(f"{name}: independent/non-company location incorrectly carries company branding")
        if index == 21:
            for clue in ("МАГАЗИН ХОППЕРА", "#4b211f", "#c9bea0"):
                if clue not in svg:
                    errors.append(f"old Hopper shop: missing abandoned-store clue detail: {clue}")
        if index == 20 and "НЕ ВХОДИТЬ" not in svg:
            errors.append("Springlock room is missing its warning sign")
        continue

    if "HOPPER INC." not in svg or ROOM_LABELS[index] not in svg:
        errors.append(f"{name}: missing company identity or room-name plaque")
    if "147" not in svg or "#b79b6e" not in svg:
        errors.append(f"{name}: missing floor-level directional marker")

    if index in POSTER_ROOMS:
        found = [mascot for mascot in MASCOTS if mascot in svg]
        if len(found) != 1:
            errors.append(f"{name}: expected one readable mascot poster, found {found}")
        else:
            mascot_counts[found[0]] += 1
        if "МАСКОТЫ" not in svg:
            errors.append(f"{name}: mascot poster missing its department heading")

    if index in SAFETY_ROOMS and "ПАМЯТКА" not in svg:
        errors.append(f"{name}: missing safety notice poster")

    if index in (0, 6):
        if "ПЛАН 13" not in svg or "ВЫ ЗДЕСЬ" not in svg:
            errors.append(f"{name}: missing physical 13th-floor guide board")

for mascot, count in mascot_counts.items():
    if count < 2:
        errors.append(f"mascot {mascot} needs at least two in-world poster appearances; found {count}")

if errors:
    print("\\n".join(f"FAIL: {error}" for error in errors))
    raise SystemExit(1)

print(
    f"Validated {len(module.NAMES)} SVG locations: 15 company wayfinding sets, six independent expansion locations, "
    f"{sum(mascot_counts.values())} mascot posters across {len(MASCOTS)} characters, "
    "safety notices, two floor-guide boards and a separately branded public park."
)
