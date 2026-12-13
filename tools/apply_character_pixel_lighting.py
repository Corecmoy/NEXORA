#!/usr/bin/env python3
"""Add a restrained, crisp pixel-lighting pass to every generated character sprite.

The original silhouettes, frame timing, frame count and animation transforms are
left intact. A clipped, stepped highlight/shadow layer adds volume to flat art.
"""
from pathlib import Path
import hashlib
import re
import sys
import xml.etree.ElementTree as ET

ROOTS = ("art/mascot_sprites", "art/player_sprites", "art/human_sprites")
FORM_PROFILES = {
    # Correct character-specific silhouettes without changing any animation poses.
    "bublik": (1.10, 0.95),
    "miss_murr": (0.90, 1.06),
    "madam_saldo": (0.96, 1.02),
    "ping": (1.08, 0.96),
    "hopper": (0.97, 1.02),
}
PALETTES = {
    "bublik": ("#f0c58c", "#17110e", "#d99b60"),
    "miss_murr": ("#e6dfd0", "#17191c", "#b9b0a2"),
    "madam_saldo": ("#a9d8a8", "#101b18", "#e0b65f"),
    "ping": ("#e2e4d8", "#101820", "#d5a24a"),
    "hopper": ("#c5b39a", "#100e0d", "#8c292e"),
    "ivan": ("#c2c6b7", "#090e11", "#a38e78"),
    "asya": ("#b8c5b8", "#101718", "#9d3e3b"),
    "boris": ("#c0b18d", "#111310", "#9b3933"),
    "cafe_owner": ("#d5c2a4", "#171312", "#a44b3f"),
    "arkady": ("#bdb09b", "#0d1112", "#8f292c"),
}

def character_for(path: Path) -> str:
    stem = path.stem.lower()
    for name in PALETTES:
        if stem.startswith(name + "_") or stem == name:
            return name
    return "ivan"

def shade_svg(path: Path) -> bool:
    source = path.read_text(encoding="utf-8")
    if "PIXEL_LIGHT_PASS_V1" in source:
        return False
    root = re.search(r"<svg\b([^>]*)>", source)
    close = source.rfind("</svg>")
    if not root or close < root.end():
        raise ValueError(f"invalid SVG wrapper: {path}")
    attrs = root.group(1)
    vb = re.search(r'viewBox="([^"]+)"', attrs)
    if vb:
        x, y, w, h = map(float, vb.group(1).split())
    else:
        wm = re.search(r'width="([0-9.]+)', attrs)
        hm = re.search(r'height="([0-9.]+)', attrs)
        if not wm or not hm:
            raise ValueError(f"missing dimensions: {path}")
        x, y, w, h = 0.0, 0.0, float(wm.group(1)), float(hm.group(1))
    body = source[root.end():close]
    # Keep any existing definitions outside the silhouette group.
    defs_match = re.search(r"<defs\b[^>]*>.*?</defs>", body, re.S)
    defs = defs_match.group(0) if defs_match else ""
    if defs_match:
        body = body[:defs_match.start()] + body[defs_match.end():]
    token = hashlib.sha1(str(path).encode()).hexdigest()[:10]
    base_id, clip_id = "spriteBase_" + token, "spriteClip_" + token
    hi, shadow, accent = PALETTES[character_for(path)]
    right = x + w
    bottom = y + h
    # Deliberately stepped, hard-edged facets; no blur, resampling or geometry edits.
    highlight = (
        f'<path d="M{x:.2f} {y:.2f}h{w*.62:.2f}l{-w*.08:.2f} {h*.10:.2f}'
        f'l{-w*.18:.2f} {h*.04:.2f}l{-w*.12:.2f} {h*.12:.2f}'
        f'l{-w*.24:.2f} {h*.04:.2f}z" fill="{hi}" opacity=".17"/>'
    )
    side_shadow = (
        f'<path d="M{right-w*.76:.2f} {y+h*.16:.2f}l{w*.17:.2f} {-h*.06:.2f}'
        f'l{w*.22:.2f} {h*.07:.2f}v{h*.64:.2f}l{-w*.12:.2f} {h*.11:.2f}'
        f'l{-w*.15:.2f} {-h*.04:.2f}z" fill="{shadow}" opacity=".24"/>'
    )
    lower_shadow = (
        f'<path d="M{x+w*.13:.2f} {bottom-h*.20:.2f}l{w*.19:.2f} {h*.025:.2f}'
        f'l{w*.20:.2f} {-h*.015:.2f}l{w*.22:.2f} {h*.02:.2f}'
        f'l{w*.13:.2f} {-h*.025:.2f}v{h*.14:.2f}h{-w*.74:.2f}z"'
        f' fill="{shadow}" opacity=".18"/>'
    )
    rim = (
        f'<path d="M{x+w*.14:.2f} {y+h*.28:.2f}l{w*.035:.2f} {-h*.035:.2f}'
        f'v{h*.35:.2f}l{-w*.025:.2f} {h*.06:.2f}z" fill="{hi}" opacity=".32"/>'
    )
    detail = (
        f'<path d="M{x+w*.30:.2f} {y+h*.54:.2f}h{w*.10:.2f}'
        f'v{max(1,h*.012):.2f}h{-w*.10:.2f}z" fill="{accent}" opacity=".20"/>'
    )
    overlay = f'<g clip-path="url(#{clip_id})" shape-rendering="crispEdges">{highlight}{side_shadow}{lower_shadow}{rim}{detail}</g>'
    sx, sy = FORM_PROFILES.get(character_for(path), (1.0, 1.0))
    cx, cy = x + w / 2.0, y + h / 2.0
    transform = f"translate({cx*(1-sx):.2f} {cy*(1-sy):.2f}) scale({sx:.3f} {sy:.3f})"
    defs += (
        f'<defs><clipPath id="{clip_id}"><use href="#{base_id}"/></clipPath></defs>'
    )
    new_body = defs + f'<g id="{base_id}" transform="{transform}">{body}</g>' + overlay
    result = source[:root.end()] + '<!-- PIXEL_LIGHT_PASS_V1 -->' + new_body + source[close:]
    ET.fromstring(result)
    path.write_text(result, encoding="utf-8")
    return True

def main():
    roots = [Path(p) for p in sys.argv[1:]] if len(sys.argv) > 1 else [Path(p) for p in ROOTS]
    files = [p for root in roots if root.exists() for p in root.glob("*.svg")]
    changed = 0
    for path in files:
        changed += shade_svg(path)
    print(f"Pixel lighting pass applied to {changed} SVG sprites; {len(files)-changed} already shaded.")
    if not files:
        raise SystemExit("No generated character SVGs found.")

if __name__ == "__main__":
    main()
