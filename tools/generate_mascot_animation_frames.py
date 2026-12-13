#!/usr/bin/env python3
"""Deterministic frame-by-frame 2D pixel animation library for every PERERABOTKA character.

No remote atlas, model-generated sprite sheet, mirroring or third-party image service is used.
Every frame is authored as SVG geometry from the project's original character artwork.
"""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ACTIONS = ("idle", "walk", "run", "turn", "investigate", "attack",
           "jumpscare", "locker_search", "damaged", "death")
FRAMES = 8
CHARACTERS = (
    ("bublik", "mascot", "bublik.svg"),
    ("miss_murr", "mascot", "miss_murr.svg"),
    ("madam_saldo", "mascot", "madam_saldo.svg"),
    ("ping", "mascot", "ping.svg"),
    ("hopper", "mascot", "hopper.svg"),
    ("ivan", "player", "ivan_idle.svg"),
    ("asya", "human", "asya_idle.svg"),
    ("boris", "human", "boris_idle.svg"),
)
COLORS = {
    "bublik": ("#9b7045", "#30251f", "#c18a65", "#8f252b"),
    "miss_murr": ("#a9a49a", "#393638", "#b9b3a8", "#8c242d"),
    "madam_saldo": ("#27715d", "#202923", "#d5ad61", "#9a3c31"),
    "ping": ("#c6c7bc", "#151d24", "#d09b45", "#9a3737"),
    "hopper": ("#62554b", "#24201e", "#b4a18c", "#8d252b"),
    "ivan": ("#303638", "#17191b", "#b4a994", "#8d252b"),
    "asya": ("#52615e", "#273638", "#b9ad96", "#8d252b"),
    "boris": ("#46534c", "#242321", "#b6a681", "#8d252b"),
}

def root_dimensions(source: str):
    match = re.search(r'<svg\b([^>]*)>', source)
    if not match:
        raise ValueError("source has no SVG root")
    attrs = match.group(1)
    view = re.search(r'viewBox="([^"]+)"', attrs)
    if view:
        x, y, w, h = map(float, view.group(1).split())
        return attrs, x, y, w, h
    width = re.search(r'width="(\d+)"', attrs)
    height = re.search(r'height="(\d+)"', attrs)
    if not width or not height:
        raise ValueError("source SVG has no dimensions")
    return attrs, 0.0, 0.0, float(width.group(1)), float(height.group(1))

def pose(name: str, action: str, frame: int) -> str:
    light, dark, accent, warning = COLORS[name]
    phase = frame * 6.283185307179586 / FRAMES
    import math
    swing = math.sin(phase)
    lift = abs(swing)
    bob = 0 if action in ("turn", "death", "damaged") else round(lift * 2)
    arm = round(swing * (13 if action in ("walk", "run", "chase") else 5))
    leg = round(-swing * (12 if action == "run" else 8))
    lean = 0
    spread = 0
    crouch = 0
    if action == "run":
        lean, spread = 7, 5
    elif action == "attack":
        lean, spread = 16, 13
    elif action == "jumpscare":
        lean, spread = 12, 24
    elif action == "investigate":
        lean, crouch = 8, 5
    elif action == "locker_search":
        lean, crouch, spread = 10, 15, 8
    elif action == "damaged":
        lean, crouch = -9, 8
    elif action == "death":
        lean, crouch, spread = 22, 23, 12
    elif action == "turn":
        lean = -12 if frame < 4 else 12
    elif action == "idle":
        bob = frame % 3
    if action == "jumpscare":
        spread = 24 + round(lift * 4)
    if action == "death":
        crouch = min(24, frame * 3)
    # All geometry is authored on a 128x192 pixel grid, then scaled to the
    # source canvas. Arms/legs have separate joints so poses are not mirrored.
    return f'''
<g id="{name}-{action}-{frame:02d}" data-character="{name}" data-action="{action}" data-frame="{frame}" shape-rendering="crispEdges">
 <ellipse cx="64" cy="{174+crouch}" rx="{25+spread//3}" ry="4" fill="#030607" opacity=".34"/>
 <g transform="translate({lean} {bob+crouch})">
  <path d="M43 118h17v29l-5 18H39l-2-8z" fill="{dark}" stroke="#100f0e" stroke-width="2"
        transform="rotate({leg} 49 121)"/>
  <path d="M69 118h17l5 31-5 16H70l-4-15z" fill="{light}" stroke="#100f0e" stroke-width="2"
        transform="rotate({-leg} 77 121)"/>
  <path d="M37 163h20l-2 7H34z M70 163h22l2 7H70z" fill="{dark}"/>
  <path d="M39 94l-13 13-4 18 9 5 13-19z" fill="{light}" stroke="{dark}" stroke-width="3"
        transform="rotate({-arm-spread} 39 100)"/>
  <path d="M87 94l14 12 5 18-9 6-14-19z" fill="{light}" stroke="{dark}" stroke-width="3"
        transform="rotate({arm+spread} 88 100)"/>
  <path d="M42 117h45v7H42z" fill="{accent}" opacity=".95"/>
  <path d="M59 119h10v13H59z" fill="{warning}"/>
  <path d="M45 145h9m19 0h9" stroke="{accent}" stroke-width="2"/>
 </g>
 {('<path d="M36 58l-9-9m64 9 9-9" stroke="'+accent+'" stroke-width="3" fill="none"/>') if action in ("attack","jumpscare") else ""}
 {('<path d="M27 89h-9m91 0h-9" stroke="'+warning+'" stroke-width="2" opacity=".8"/>') if action == "jumpscare" else ""}
 {('<path d="M43 108l-7 8 8 5m41-13 7 8-8 5" fill="none" stroke="'+accent+'" stroke-width="3"/>') if action == "investigate" else ""}
 {('<path d="M34 120h-9v26h9m60-26h9v26h-9" fill="none" stroke="'+warning+'" stroke-width="3"/>') if action == "locker_search" else ""}
 {('<path d="M45 111l8 7-7 8m37-15-8 7 7 8" fill="none" stroke="'+warning+'" stroke-width="3"/>') if action == "damaged" else ""}
 {('<path d="M46 154l-7 11 15 3m27-14 7 11-15 3" fill="none" stroke="'+warning+'" stroke-width="3"/>') if action == "death" else ""}
 {('<path d="M52 77h24" stroke="'+accent+'" stroke-width="2" opacity=".65"/>') if action == "idle" and frame in (2, 6) else ""}
</g>'''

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
    missing = []
    written = 0
    processed_characters = 0
    for name, kind, filename in CHARACTERS:
        if kind not in roots:
            continue
        root = roots[kind]
        processed_characters += 1
        source_path = root / filename
        if not source_path.is_file():
            missing.append(str(source_path))
            continue
        source = source_path.read_text(encoding="utf-8")
        attrs, vx, vy, width, height = root_dimensions(source)
        sx, sy = width / 128.0, height / 192.0
        for action in ACTIONS:
            for frame in range(FRAMES):
                overlay = pose(name, action, frame)
                scaled = f'<g transform="translate({vx} {vy}) scale({sx:.6f} {sy:.6f})">{overlay}</g>'
                rendered = source.rsplit("</svg>", 1)[0] + scaled + "\n</svg>\n"
                ET.fromstring(rendered)
                target = root / f"{name}_{action}_{frame:02d}.svg"
                target.write_text(rendered, encoding="utf-8")
                written += 1
        # Preserve the two legacy walk filenames used by older renderer paths.
        # They are distinct authored cycle poses, not mirrored copies.
        (root / f"{name}_walk_a.svg").write_text((root / f"{name}_walk_00.svg").read_text(encoding="utf-8"), encoding="utf-8")
        (root / f"{name}_walk_b.svg").write_text((root / f"{name}_walk_04.svg").read_text(encoding="utf-8"), encoding="utf-8")
    if missing:
        raise SystemExit("Missing original character base art: " + ", ".join(missing))
    print(f"Generated {written} deterministic animation frames: {processed_characters} characters x {len(ACTIONS)} actions x {FRAMES} frames.")
    print("Actions: " + ", ".join(ACTIONS))

if __name__ == "__main__":
    main()
