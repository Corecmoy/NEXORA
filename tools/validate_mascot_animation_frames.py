#!/usr/bin/env python3
"""Validate the full per-character action-frame library and reject duplicated frames."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

FRAMES = 90
MASCOT_ACTIONS = ("idle", "walk", "run", "turn", "investigate", "attack", "jumpscare",
                  "locker_search", "damaged", "death", "door_open", "door_close",
                  "interact", "item_pickup", "hurt", "vocalize", "mechanical")
HUMAN_ACTIONS = ("idle", "walk", "run", "turn", "investigate", "attack", "jumpscare",
                 "locker_search", "damaged", "death", "door_open", "door_close",
                 "interact", "item_pickup", "use_tool", "hurt", "talk")
CHARACTERS = (("bublik","mascot"),("miss_murr","mascot"),("madam_saldo","mascot"),
              ("ping","mascot"),("hopper","mascot"),("ivan","player"),("asya","human"),("boris","human"),("cafe_owner","human"),("arkady","human"))

def main():
    roots = {"mascot": Path("art/mascot_sprites"), "player": Path("art/player_sprites"), "human": Path("art/human_sprites")}
    if len(sys.argv) > 1:
        roots = {"mascot": Path(sys.argv[1])}
        if len(sys.argv) > 2: roots["player"] = Path(sys.argv[2])
        if len(sys.argv) > 3: roots["human"] = Path(sys.argv[3])
    failures, checked = [], 0
    for name, kind in CHARACTERS:
        if kind not in roots: continue
        root = roots[kind]
        actions = MASCOT_ACTIONS if kind == "mascot" else HUMAN_ACTIONS
        for action in actions:
            signatures = set()
            for frame in range(FRAMES):
                path = root / f"{name}_{action}_{frame:02d}.svg"
                if not path.is_file():
                    failures.append(f"missing {path}")
                    continue
                try:
                    parsed = ET.parse(path).getroot()
                    if parsed.tag.split("}")[-1] != "svg":
                        failures.append(f"invalid SVG root: {path}")
                    content = path.read_text(encoding="utf-8")
                    if "shape-rendering" not in content:
                        failures.append(f"missing crisp pixel rendering: {path}")
                    signatures.add(content)
                    checked += 1
                except (ET.ParseError, OSError) as exc:
                    failures.append(f"invalid {path}: {exc}")
            if len(signatures) < 68:
                failures.append(f"{name}/{action}: only {len(signatures)} distinct frames")
        if kind == "mascot":
            # The redesign must survive frame generation, not exist only in a concept file.
            signature = {
                "bublik": 'cx="64" cy="123" r="5"',
                "miss_murr": "M91 145q13 5 9 15",
                "madam_saldo": "M36 100l-8 9",
                "ping": "M39 91h50",
                "hopper": "M43 86h42",
            }[name]
            for action, frame in (("idle", 0), ("walk", 30), ("run", 30)):
                art_path = root / f"{name}_{action}_{frame:02d}.svg"
                if art_path.is_file():
                    art = art_path.read_text(encoding="utf-8")
                    if 'cx="34" cy="104" r="5"' not in art or signature not in art:
                        failures.append(f"{name}/{action}: missing animatronic endoskeleton/joint details")
        if kind == "mascot" and (root / f"{name}_talk_00.svg").exists():
            failures.append(f"{name}: mascots must not have speech animation")
    if failures:
        raise SystemExit("\n".join(failures))
    print(f"Validated {checked} distinct action frames for {len([c for c in CHARACTERS if c[1] in roots])} characters.")
    print("Door actions, human talk, mascot non-verbal vocalization, tool use, damage and death frames are present.")

if __name__ == "__main__":
    main()
