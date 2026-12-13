#!/usr/bin/env python3
"""Validate the complete deterministic animation library for every game character."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ACTIONS = ("idle", "walk", "run", "turn", "investigate", "attack",
           "jumpscare", "locker_search", "damaged", "death")
FRAMES = 8
CHARACTERS = {
    "mascot": ("bublik", "miss_murr", "madam_saldo", "ping", "hopper"),
    "player": ("ivan",),
    "human": ("asya", "boris"),
}

def main():
    roots = {
        "mascot": Path("art/mascot_sprites"),
        "player": Path("art/player_sprites"),
        "human": Path("art/human_sprites"),
    }
    if len(sys.argv) > 1:
        roots = {"mascot": Path(sys.argv[1])}
        if len(sys.argv) > 2: roots["player"] = Path(sys.argv[2])
        if len(sys.argv) > 3: roots["human"] = Path(sys.argv[3])
    errors, total = [], 0
    validated_characters = 0
    for kind, names in CHARACTERS.items():
        if kind not in roots:
            continue
        for name in names:
            validated_characters += 1
            for action in ACTIONS:
                seen = set()
                for frame in range(FRAMES):
                    path = roots[kind] / f"{name}_{action}_{frame:02d}.svg"
                    if not path.is_file() or path.stat().st_size < 500:
                        errors.append(f"missing/short: {path}")
                        continue
                    raw = path.read_text(encoding="utf-8")
                    try:
                        root = ET.fromstring(raw)
                    except ET.ParseError as exc:
                        errors.append(f"invalid SVG {path}: {exc}")
                        continue
                    marker = f'id="{name}-{action}-{frame:02d}"'
                    if marker not in raw or "shape-rendering=\"crispEdges\"" not in raw:
                        errors.append(f"missing authored frame marker: {path}")
                    seen.add(raw)
                    total += 1
                if len(seen) != FRAMES:
                    errors.append(f"{name}/{action}: only {len(seen)} unique frames, expected {FRAMES}")
    if errors:
        for error in errors[:80]:
            print("FAIL:", error)
        raise SystemExit(f"Animation library validation failed: {len(errors)} issue(s).")
    print(f"PASS: {total} unique, valid SVG frames across {validated_characters} characters and {len(ACTIONS)} actions.")

if __name__ == "__main__":
    main()
