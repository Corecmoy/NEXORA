#!/usr/bin/env python3
"""Create distinct front, rear and side-facing variants for every 2D character sprite."""
from pathlib import Path
import re, sys

def variant(source: str, direction: str) -> str:
    match = re.search(r'<svg\\b([^>]*)>', source)
    if not match:
        raise ValueError("Invalid SVG")
    attrs = match.group(1)
    vb = re.search(r'viewBox="([^"]+)"', attrs)
    if not vb:
        raise ValueError("SVG has no viewBox")
    x, y, w, h = map(float, vb.group(1).split())
    inner = source[match.end():source.rfind("</svg>")]
    cx, head_y = x + w/2, y + h*0.25
    if direction == "front":
        return source
    if direction == "side":
        overlay = f'''
        <g shape-rendering="crispEdges">
          <path d="M {cx-7} {head_y-8} l 13 -2 8 9 -2 18 -10 8 -12 -5 -4 -16z" fill="#17191a" opacity=".92"/>
          <path d="M {cx+3} {head_y+3} l 9 2 4 5 -10 4 -8 -3z" fill="#98765f"/>
          <path d="M {cx+8} {head_y+5} l 5 1" stroke="#ded0b8" stroke-width="2"/>
          <path d="M {cx-5} {head_y+1} h 4 v 3 h -4z" fill="#e0d4c0"/>
        </g>'''
        transform = f'<g transform="translate({cx*0.12} 0) scale(.88 1)">{inner}{overlay}</g>'
        return f'<svg xmlns="http://www.w3.org/2000/svg" {attrs}>{transform}</svg>'
    # Rear view: conceal facial features and replace them with a readable hair/head back
    # and jacket seam. Keep original silhouette, costume colours and transparent canvas.
    overlay = f'''
      <g shape-rendering="crispEdges">
        <path d="M {cx-18} {head_y-10} h 36 v 30 h -5 l -2 7 h -22 l -3 -7 h -4z" fill="#17191b" stroke="#080d0f" stroke-width="2"/>
        <path d="M {cx-12} {head_y-5} h 24 v 20 h -24z" fill="#27292a"/>
        <path d="M {cx-15} {head_y+9} l 5 7 -2 8 -6 -5z M {cx+15} {head_y+9} l -5 7 2 8 6 -5z" fill="#1c2021"/>
        <path d="M {cx} {y+h*.43} v {h*.30}" stroke="#879087" stroke-width="2" opacity=".75"/>
        <path d="M {cx-12} {y+h*.52} h 24 M {cx-13} {y+h*.68} h 26" stroke="#59615d" stroke-width="1" opacity=".8"/>
        <path d="M {cx-5} {y+h*.48} h 10 v 7 h -10z" fill="#b9ad91" stroke="#343c39" stroke-width="1"/>
      </g>'''
    return f'<svg xmlns="http://www.w3.org/2000/svg" {attrs}>{inner}{overlay}</svg>'

def main():
    roots = [Path(p) for p in sys.argv[1:]] or [Path("art/player_sprites"), Path("art/human_sprites"), Path("art/mascot_sprites")]
    count = 0
    for root in roots:
        if not root.exists():
            continue
        for src in sorted(root.glob("*.svg")):
            if src.stem.endswith(("_front", "_back", "_side")) or src.stem == "unknown_employee_body":
                continue
            raw = src.read_text(encoding="utf-8")
            for direction in ("front", "back", "side"):
                (root / f"{src.stem}_{direction}.svg").write_text(variant(raw, direction), encoding="utf-8")
                count += 1
    print(f"Generated {count} directional 2D character views.")
if __name__ == "__main__":
    main()
