#!/usr/bin/env python3
"""Generate character-aware 2D front, side and rear sprite views."""
from pathlib import Path
import re, sys

PALETTES = {
    "ivan": ("#17191b", "#b08e77", "#20292d", "#303638"),
    "asya": ("#211f20", "#ad8a70", "#52615e", "#273638"),
    "boris": ("#242321", "#a17f65", "#46534c", "#303b37"),
    "bublik": ("#60432f", "#c18a65", "#9b7045", "#4a3327"),
    "miss_murr": ("#28282a", "#b9b3a8", "#77736f", "#696765"),
    "madam_saldo": ("#1d2926", "#d9b35d", "#27715d", "#315e50"),
    "ping": ("#151d24", "#c6c7bc", "#3b4a52", "#394953"),
    "hopper": ("#24201e", "#b4a18c", "#4c4039", "#62554b"),
}

def variant(source: str, direction: str, stem: str) -> str:
    match = re.search(r'<svg([ >][^>]*)>', source)
    if not match:
        raise ValueError(f"Invalid SVG: {stem}")
    attrs = match.group(1)
    vb = re.search(r'viewBox="([^"]+)"', attrs)
    if not vb:
        raise ValueError(f"SVG has no viewBox: {stem}")
    x, y, w, h = map(float, vb.group(1).split())
    inner = source[match.end():source.rfind("</svg>")]
    key = next((name for name in PALETTES if stem.startswith(name)), "ivan")
    hair, skin, mid, dark = PALETTES[key]
    cx = x + w * .5
    # Keep the approved front pose exactly as authored; generate only the other angles.
    if direction == "front":
        return source
    if direction == "side":
        # Compress the silhouette slightly and rebuild the head profile with one visible
        # eye and a character-specific muzzle/beak. This avoids mirrored front faces.
        hx, hy = x + w * .50, y + h * .285
        head_w, head_h = w * .23, h * .145
        if key in ("bublik", "hopper"):
            feature = f'<path d="M {hx+head_w*.25} {hy+head_h*.28} l {head_w*.75} {head_h*.18} -{head_w*.18} {head_h*.42} -{head_w*.62} {head_h*.08}z" fill="{skin}" stroke="{dark}" stroke-width="2"/>'
            ears = f'<path d="M {hx-head_w*.2} {hy+head_h*.08} l -{head_w*.08} -{h*.12} {head_w*.30} {h*.02}z" fill="{mid}" stroke="{dark}" stroke-width="2"/>'
        elif key == "miss_murr":
            feature = f'<path d="M {hx+head_w*.2} {hy+head_h*.45} l {head_w*.6} {head_h*.08} -{head_w*.18} {head_h*.25} -{head_w*.48} 0z" fill="{skin}" stroke="{dark}" stroke-width="2"/>'
            ears = f'<path d="M {hx-head_w*.55} {hy+head_h*.25} l -{head_w*.10} -{h*.10} {head_w*.42} {h*.04}z" fill="{mid}" stroke="{dark}" stroke-width="2"/>'
        elif key == "madam_saldo":
            feature = f'<path d="M {hx+head_w*.15} {hy+head_h*.30} l {head_w*.90} {head_h*.16} -{head_w*.72} {head_h*.52} -{head_w*.20} -{head_h*.18}z" fill="#d9b35d" stroke="{dark}" stroke-width="2"/>'
            ears = f'<path d="M {hx-head_w*.25} {hy} l -{head_w*.15} -{h*.08} {head_w*.55} {h*.02}z" fill="#9a3c31" stroke="{dark}" stroke-width="2"/>'
        elif key == "ping":
            feature = f'<path d="M {hx+head_w*.1} {hy+head_h*.50} l {head_w*.70} {head_h*.18} -{head_w*.12} {head_h*.25} -{head_w*.55} -{head_h*.12}z" fill="#d09b45" stroke="{dark}" stroke-width="2"/>'
            ears = ""
        else:
            feature = f'<path d="M {hx+head_w*.15} {hy+head_h*.45} l {head_w*.55} {head_h*.10} -{head_w*.18} {head_h*.25} -{head_w*.40} 0z" fill="{skin}" stroke="{dark}" stroke-width="2"/>'
            ears = ""
        eye = f'<rect x="{hx-head_w*.05:.2f}" y="{hy+head_h*.35:.2f}" width="{max(3,w*.035):.2f}" height="{max(3,h*.025):.2f}" fill="#080b0c"/><rect x="{hx-head_w*.02:.2f}" y="{hy+head_h*.36:.2f}" width="{max(1,w*.012):.2f}" height="{max(1,h*.012):.2f}" fill="#e6ddc9"/>'
        # Cover the original two-eye frontal face before drawing the profile. The
        # body and costume remain from the approved sprite, but no second eye leaks
        # through from the front pose.
        profile_mask = f'<path id="profile-face-mask" d="M {hx-head_w*.58} {hy+head_h*.12} q {head_w*.58} -{head_h*.18} {head_w*1.16} {head_h*.08} l {head_w*.02} {head_h*.90} -{head_w*1.16} 0z" fill="{skin}" stroke="{dark}" stroke-width="1"/>'
        overlay = f"""
        <g shape-rendering="crispEdges">
          {profile_mask}
          <path d="M {hx-head_w*.65} {hy+head_h*.10} q {head_w*.7} -{head_h*.55} {head_w*1.25} {head_h*.05} l {head_w*.2} {head_h*.9} -{head_w*.45} {head_h*.55} -{head_w*.8} -{head_h*.12}z" fill="{hair}" stroke="{dark}" stroke-width="2"/>
          {ears}
          <path d="M {hx-head_w*.05} {hy+head_h*.35} q {head_w*.5} -{head_h*.2} {head_w*.78} {head_h*.25} l -{head_w*.1} {head_h*.50} -{head_w*.7} {head_h*.08}z" fill="{skin}" stroke="{dark}" stroke-width="2"/>
          {eye}{feature}
          <path d="M {cx-w*.10} {y+h*.49} h {w*.20}" stroke="{mid}" stroke-width="2"/>
        </g>"""
        transform = f'<g transform="translate({cx*.10:.2f} 0) scale(.90 1)">{inner}{overlay}</g>'
        return f'<svg{attrs}>{transform}</svg>'

    # Rear-facing view: mask the facial plane using the character's own fur/hair palette,
    # then add the correct ears/crest and garment seams rather than a generic black head.
    hx, hy = cx, y + h*.285
    head_w, head_h = w*.34, h*.20
    if key in ("bublik", "hopper"):
        appendage = f'<path d="M {hx-head_w*.55} {hy+head_h*.05} l -{head_w*.08} -{h*.13} {head_w*.35} {h*.03}z M {hx+head_w*.2} {hy+head_h*.05} l {head_w*.08} -{h*.13} -{head_w*.35} {h*.03}z" fill="{mid}" stroke="{dark}" stroke-width="2"/>'
    elif key == "miss_murr":
        appendage = f'<path d="M {hx-head_w*.55} {hy+head_h*.12} l -{head_w*.08} -{h*.11} {head_w*.35} {h*.04}z M {hx+head_w*.2} {hy+head_h*.12} l {head_w*.08} -{h*.11} -{head_w*.35} {h*.04}z" fill="{mid}" stroke="{dark}" stroke-width="2"/>'
    elif key == "madam_saldo":
        appendage = f'<path d="M {hx-head_w*.35} {hy} l -{head_w*.10} -{h*.09} {head_w*.35} {h*.04} {head_w*.2} -{h*.07} {head_w*.18} {h*.12}z" fill="#9a3c31" stroke="{dark}" stroke-width="2"/>'
    else:
        appendage = ""
    # Hide the complete frontal face before rebuilding the rear silhouette. This is
    # essential for rabbit ears, cat ears and human hair: no eyes, beaks or muzzles
    # should remain visible through a back-facing sprite.
    rear_mask = f'<path id="rear-face-mask" d="M {cx-w*.29} {y+h*.235} q {w*.29} -{h*.085} {w*.58} 0 l {w*.035} {h*.19} -{w*.07} {h*.105} -{w*.51} 0 -{w*.07} -{h*.105}z" fill="{mid}" stroke="{dark}" stroke-width="2"/>'
    rear_head = f'<path d="M {hx-head_w*.5} {hy} q {head_w*.5} -{head_h*.55} {head_w} 0 l {head_w*.12} {head_h*.7} -{head_w*.2} {head_h*.42} -{head_w*.85} 0 -{head_w*.2} -{head_h*.42}z" fill="{mid}" stroke="{dark}" stroke-width="2"/>'
    seam_y = y + h*.53
    rear_details = f"""
      <path d="M {cx} {seam_y} v {h*.28}" stroke="{dark}" stroke-width="2"/>
      <path d="M {cx-w*.16} {seam_y+h*.06} h {w*.32} M {cx-w*.17} {seam_y+h*.20} h {w*.34}" stroke="{hair}" stroke-width="1" opacity=".85"/>
      <path d="M {cx-w*.10} {seam_y-h*.02} h {w*.20} v {h*.055} h -{w*.20}z" fill="{dark}" stroke="{hair}" stroke-width="1"/>
    """
    overlay = f'<g shape-rendering="crispEdges">{rear_mask}{appendage}{rear_head}{rear_details}</g>'
    return f'<svg{attrs}>{inner}{overlay}</svg>'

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
                (root / f"{src.stem}_{direction}.svg").write_text(variant(raw, direction, src.stem), encoding="utf-8")
                count += 1
    print(f"Generated {count} character-specific directional 2D views.")

if __name__ == "__main__":
    main()
