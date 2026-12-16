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
    "secret ending requires the full investigation, including the original shop and all ten rooms": all(x in finale for x in ("bathroom_body_found", "park_clue_collected", "old_store_searched", "home_letter_read", "cafe_clue_heard", "spare_parts_taken", "location_objectives.count(false) == 0")),
    "Boris warns Ivan and is killed in front of him": "Иван, беги!" in finale and "БОРИС, НЕТ!" in finale and "СОТРУДНИК БОРИС НЕ ПОДАЁТ ПРИЗНАКОВ ДВИЖЕНИЯ" in finale,
    "Boris has a visible standing and fallen pixel-art pose": "_draw_boris_finale_figure(103.0, 132.0, false)" in drawing and "_draw_boris_finale_figure(112.0, 139.0, true)" in drawing,
    "Arkady's springlock failure happens after Boris's death": finale.find("СОТРУДНИК БОРИС НЕ ПОДАЁТ") < finale.find("НАРУШЕНА ФИКСАЦИЯ SPRINGLOCK"),
    "the ending transitions to a post-fire newspaper": "newspaper_ending_active = true" in body("_advance_story") and "_draw_newspaper_ending()" in body("_draw"),
    "newspaper adapts its report to all three ending routes": all(x in newspaper for x in ('match ending_kind:', '"secret":', '"standard":', '"bad":')),
    "secret route reports forged company records and hidden H-01 trials": "ПОДМЕНА КАДРОВЫХ ДЕЛ" in newspaper and "ИСПЫТАНИЯ H-01 СКРЫВАЛИ ГОДАМИ." in newspaper,
    "secret ending keeps Ivan as protagonist without revealing an android origin": '"speaker":"ИВАН"' in finale and not any(x in finale.lower() for x in ("андроид", "android", "npc unit 13f", "профиль ивана не найден")),
    "standard route reports evidence delivery and an open investigation": "ДОКАЗАТЕЛЬСТВА ПЕРЕДАНЫ КОМИССИИ:" in newspaper and "СВИДЕТЕЛИ ДАЮТ ПОКАЗАНИЯ. ДЕЛО ОТКРЫТО." in newspaper,
    "bad route reports failed evacuation without claiming evidence was found": "ЭВАКУАЦИЯ НЕ ПОДТВЕРЖДЕНА:" in newspaper and "ПРОТОКОЛ НЕ НАЙДЕН" in newspaper,
    "newspaper is not covered by the generic ending overlay": "won and not newspaper_ending_active" in body("_draw"),
    "the final newspaper cannot be skipped": "newspaper_ending_active" in body("_unhandled_input"),
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " — " + name)
if failed:
    raise SystemExit(1)
print(f"Validated {len(checks)} Boris finale and newspaper contracts.")
