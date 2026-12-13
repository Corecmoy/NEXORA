#!/usr/bin/env python3
"""Regression checks for the unified Hopper origin, established mystery, and sequel hook."""
from pathlib import Path
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")

def body(name: str) -> str:
    start = source.find(f"func {name}(")
    if start < 0:
        return ""
    end = source.find("\nfunc ", start + 6)
    return source[start:] if end < 0 else source[start:end]

interact = body("_interact")
day = body("_complete_day_quest")
investigation = body("_location_task_step")
finale = body("_start_hopper_finale")
checks = {
    "Hopper's family tragedy is discovered in the original shop": "погибла во время испытания раннего пружинного механизма" in interact,
    "H-01 is tied to voice and behavior reconstruction": "сохранить её голос и реакции" in interact and "модуль памяти" in interact,
    "Hopper's escalation and deliberate abuse are established": "требовать от работников участвовать в испытаниях" in interact,
    "Asya and Boris expose the cover-up": "Ася и Борис попытались остановить испытания" in day,
    "H-04 night workers connect to the hidden tests": "H-04" in day and "тайных испытаниях костюма" in day,
    "the public park remains city-owned and separate": "парк принадлежал городскому кооперативу и никогда не входил в Hopper Inc." in day,
    "the six-night investigation seeds the old shop reveal": "модуль памяти" in investigation and "H-01 — не номер детали" in investigation,
    "the finale still contains Boris's death and the newspaper setup": "БОРИС, НЕТ!" in finale and "newspaper_ending_active" in body("_advance_story"),
    "a post-fire H-01 transmission hints at an unresolved outside node": "ПОЛУЧЕН ПАКЕТ, ОТПРАВЛЕННЫЙ ПОСЛЕ ПОЖАРА" in finale and "КООРДИНАТЫ УДАЛЕНЫ" in finale,
    "the continuation hook does not identify the sender": "НЕИЗВЕСТНЫЙ ГОЛОС" in finale and "ИСТОЧНИК СИГНАЛА НЕ ОПРЕДЕЛЁН" in finale,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " — " + name)
if failed:
    raise SystemExit(1)
print(f"Validated {len(checks)} unified story contracts.")
