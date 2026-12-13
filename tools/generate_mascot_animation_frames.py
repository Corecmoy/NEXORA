#!/usr/bin/env python3
"""Generate two original, crisp-edged walk poses for every mascot from its authored base art."""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

PALETTES = {
    "bublik": ("#60432f", "#9b7045", "#30251f", "#211d1a", "#c18a65"),
    "miss_murr": ("#696765", "#a9a49a", "#393638", "#242526", "#b9b3a8"),
    "madam_saldo": ("#315e50", "#27715d", "#202923", "#1d2523", "#d5ad61"),
    "ping": ("#394953", "#c6c7bc", "#151d24", "#1c252a", "#d09b45"),
    "hopper": ("#62554b", "#4c4039", "#24201e", "#24201e", "#b4a18c"),
}

def overlay(name: str, phase: int) -> str:
    body, mid, dark, outline, accent = PALETTES[name]
    if phase == 0:
        left_leg = f'<path d="M39 139h17v18l-7 11H31l2-8z" fill="{dark}" stroke="{outline}" stroke-width="3"/><path d="M31 162h20l-1 7H27z" fill="{accent}" stroke="{outline}" stroke-width="2"/>'
        right_leg = f'<path d="M72 139h17l3 19-4 9H71l-4-9z" fill="{body}" stroke="{outline}" stroke-width="3"/><path d="M70 163h22l2 6H69z" fill="{dark}" stroke="{outline}" stroke-width="2"/>'
        arms = f'<path d="M32 104l-9 13 5 10 9-7 4-11z M91 104l8 7-2 12-10-4-3-10z" fill="{mid}" stroke="{outline}" stroke-width="2"/>'
        foot_marks = '<path d="M23 171h17m44-1h18" stroke="#c1b397" stroke-width="2" opacity=".55"/>'
    else:
        left_leg = f'<path d="M39 139h17l-2 20-8 9H29l3-10z" fill="{body}" stroke="{outline}" stroke-width="3"/><path d="M27 164h22l-2 6H25z" fill="{dark}" stroke="{outline}" stroke-width="2"/>'
        right_leg = f'<path d="M72 139h17l6 17-2 12H76l-7-10z" fill="{dark}" stroke="{outline}" stroke-width="3"/><path d="M76 164h21l3 6H76z" fill="{accent}" stroke="{outline}" stroke-width="2"/>'
        arms = f'<path d="M32 104l-7 7-1 13 10 3 6-13z M91 104l11 12-6 10-10-8-2-9z" fill="{body}" stroke="{outline}" stroke-width="2"/>'
        foot_marks = '<path d="M20 171h18m53-1h18" stroke="#c1b397" stroke-width="2" opacity=".55"/>'

    # Keep a clean waist seam; the new limbs are layered over the base costume
    # so the two poses read clearly at the game's 320x180 render scale.
    torso = f'<path d="M38 132h53v15H38z" fill="{body}" stroke="{outline}" stroke-width="2"/>'
    mechanical = ""
    if name == "hopper":
        mechanical = (
            '<path d="M46 147v10m-3-8h7m-6 5h6" stroke="#c5bba4" stroke-width="2"/>'
            '<path d="M78 147v10m-3-8h7m-6 5h6" stroke="#c5bba4" stroke-width="2"/>'
            '<path d="M51 150l4 3-4 3m26-6-4 3 4 3" fill="none" stroke="#8d252b" stroke-width="2"/>'
        )
    elif name == "ping":
        mechanical = '<path d="M34 166h12v3H34zm44 0h12v3H78z" fill="#e1b45e"/>'
    elif name == "madam_saldo":
        mechanical = '<path d="M27 115l-8 8 8 3m73-11 8 8-8 3" fill="none" stroke="#d5ad61" stroke-width="2"/>'
    elif name == "miss_murr":
        mechanical = '<path d="M31 171l-7 3m67-3 7 3" stroke="#b9b3a8" stroke-width="2"/>'
    else:
        mechanical = '<path d="M28 170h10m52 0h10" stroke="#d0a16c" stroke-width="2"/>'
    return f'<g id="{name}-walk-{phase}" shape-rendering="crispEdges">{torso}{arms}{left_leg}{right_leg}{mechanical}{foot_marks}</g>'

def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("art/mascot_sprites")
    missing = []
    for name in PALETTES:
        base = out / f"{name}.svg"
        if not base.is_file():
            missing.append(str(base))
            continue
        raw = base.read_text(encoding="utf-8")
        if not raw.rstrip().endswith("</svg>"):
            raise SystemExit(f"Invalid mascot SVG: {base}")
        for phase, suffix in ((0, "walk_a"), (1, "walk_b")):
            rendered = raw.rsplit("</svg>", 1)[0] + overlay(name, phase) + "\n</svg>\n"
            ET.fromstring(rendered)
            (out / f"{name}_{suffix}.svg").write_text(rendered, encoding="utf-8")
    if missing:
        raise SystemExit("Missing mascot base art: " + ", ".join(missing))
    print("Generated two distinct, original walk poses for all five mascots.")

if __name__ == "__main__":
    main()
