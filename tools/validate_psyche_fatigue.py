#!/usr/bin/env python3
"""Static regression checks for Ivan's psyche and fatigue survival meters."""
from pathlib import Path
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")
checks = {
    "separate psyche and fatigue values": "var psyche := 100.0" in source and "var fatigue := 0.0" in source,
    "psyche drains in threatening conditions": "var psyche_drain := 0.012" in source and "if room == 14: psyche_drain" in source,
    "fatigue rises while moving and running adds extra drain": "fatigue = clampf(fatigue + delta * (0.075 + (0.045 if is_moving else 0.0) + (0.16 if player_is_running else 0.0))" in source,
    "high fatigue slows movement": "var fatigue_speed_factor := 0.68 if fatigue >= 85.0" in source,
    "low psyche causes heartbeat and visual hallucinations": 'if psyche < 28.0:' in source and '_play_sound("heartbeat.wav")' in source and "if psyche < 25.0 and started" in source,
    "cafeteria restores fatigue": "fatigue = maxf(0.0, fatigue - 42.0)" in source,
    "infirmary restores psyche": "psyche = minf(100.0, psyche + 38.0)" in source,
    "recovery limited once per shift": "meal_used_this_night" in source and "medicine_used_this_night" in source,
    "meters visible in HUD": "_meter_text(psyche)" in source and "_meter_text(fatigue)" in source,
    "meters saved and loaded": '"psyche": psyche' in source and '"fatigue": fatigue' in source and 'data.get("psyche", 100.0)' in source and 'data.get("fatigue", 0.0)' in source,
    "dawn recovery": "psyche = minf(100.0, psyche + 22.0)" in source and "fatigue = maxf(0.0, fatigue - 28.0)" in source,
    "new campaign resets meters": "func _start_new_game() -> void:" in source and source.split("func _start_new_game() -> void:", 1)[1].split("func _show_credits()", 1)[0].count("psyche = 100.0") == 1,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + name)
if failed:
    raise SystemExit(f"{len(failed)} psyche/fatigue validation check(s) failed")
print(f"All {len(checks)} psyche/fatigue checks passed.")
