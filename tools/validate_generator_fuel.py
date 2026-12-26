#!/usr/bin/env python3
"""Guard generator fuel, refuelling, and Ping sabotage behavior."""
from pathlib import Path
import sys

source = Path(sys.argv[1]).read_text(encoding="utf-8")

def section(start_name: str, next_name: str) -> str:
    start = source.find(start_name)
    if start < 0:
        raise SystemExit(f"FAIL: missing {start_name}")
    end = source.find(next_name, start + len(start_name))
    return source[start:end if end >= 0 else len(source)]

tick = section("func _tick_game(", "func _hopper_is_observed(")
enemies = section("func _update_enemies(", "func _interact(")
interact = section("func _interact(", "func _change_room(")
draw = section("func _draw_generator(", "func _draw_park(")

checks = {
    "normal fuel consumption stops the generator at empty": "fuel = maxf(0.0, fuel - delta)" in tick and "if fuel <= 0.0:" in tick and "generator_on = false" in tick,
    "Ping sabotage cannot make fuel negative": "fuel = maxf(0.0, fuel - 18.0)" in source,
    "Ping immediately shuts down an emptied generator": "if fuel <= 0.0:" in source[source.find("fuel = maxf(0.0, fuel - 18.0)"):source.find("func _update_enemies(")] and "generator_on = false" in source[source.find("fuel = maxf(0.0, fuel - 18.0)"):source.find("func _update_enemies(")],
    "Ping shutdown gives the player a clear warning": "ПИНГ ДОБРАЛСЯ ДО ГЕНЕРАТОРНОЙ И ОСТАНОВИЛ ГЕНЕРАТОР." in source,
    "refilling consumes one canister and adds 150 seconds": "canisters -= 1" in interact and "fuel += 150.0" in interact,
    "generator panel shows fuel level and low-fuel warning": "ТОПЛИВО %03d СЕК." in draw and "МАЛО ТОПЛИВА" in draw,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + name)
if failed:
    raise SystemExit(f"{len(failed)} generator validation check(s) failed")
print("Generator fuel behavior validated.")
