#!/usr/bin/env python3
"""Regression checks for the Boris confrontation and post-fire newspaper ending."""
from pathlib import Path
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")


def body(name: str) -> str:
    start = source.find(f"func {name}(")
    if start < 0:
        return ""
    end = source.find("\\nfunc ", start + 6)
    return source[start:] if end < 0 else source[start:end]


finale = body("_start_hopper_finale")
drawing = body("_draw_finale_scene")
newspaper = body("_draw_newspaper_ending")
checks = {
    "Boris arrives during the final confrontation": '"speaker":"БОРИС"' in finale and "Отойди от него" in finale,
    "Arkady threatens Boris before the attack": "Ты должен был остаться в архиве, Борис." in finale,
    "Boris warns Ivan and is killed in front of him": "Иван, беги!" in finale and "БОРИС, НЕТ!" in finale and "СОТРУДНИК БОРИС НЕ ПОДАЁТ ПРИЗНАКОВ ДВИЖЕНИЯ" in finale,
    "Boris has a visible standing and fallen pixel-art pose": "_draw_boris_finale_figure(103.0, 132.0, false)" in drawing and "_draw_boris_finale_figure(112.0, 139.0, true)" in drawing,
    "Arkady's springlock failure happens after Boris's death": finale.find("СОТРУДНИК БОРИС НЕ ПОДАЁТ") < finale.find("НАРУШЕНА ФИКСАЦИЯ SPRINGLOCK"),
    "the ending transitions to a post-fire newspaper": "newspaper_ending_active = true" in body("_advance_story") and "_draw_newspaper_ending()" in body("_draw"),
    "newspaper reports all animatronics fully non-functional": "ВСЕ АНИМАТРОНИКИ НАЙДЕНЫ" in newspaper and "В ПОЛНОСТЬЮ НЕРАБОЧЕМ СОСТОЯНИИ." in newspaper,
    "newspaper says mascot Hopper is missing": "МАСКОТ ХОППЕР НЕ ОБНАРУЖЕН." in newspaper,
    "newspaper leaves the fire cause unresolved": "ПРИЧИНА ПОЖАРА УСТАНАВЛИВАЕТСЯ." in newspaper and "ДЕЛО ОСТАЁТСЯ ОТКРЫТЫМ." in newspaper,
    "newspaper is not covered by the generic ending overlay": "won and not newspaper_ending_active" in body("_draw"),
    "the final newspaper cannot be skipped": "newspaper_ending_active" in body("_unhandled_input"),
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " — " + name)
if failed:
    raise SystemExit(1)
print(f"Validated {len(checks)} Boris finale and newspaper contracts.")
