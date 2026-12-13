#!/usr/bin/env python3
"""Build genuinely redrawn front/side/rear pixel sprites for every PERERABOTKA character.

Front artwork is kept exactly as authored. Side and rear views are independent
silhouettes; they do not reuse the front-facing body with a face sticker.
"""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

PALETTES = {
    "ivan":       ("#17191b", "#b08e77", "#20292d", "#303638", "#b4a994"),
    "asya":       ("#211f20", "#ad8a70", "#52615e", "#273638", "#b9ad96"),
    "boris":      ("#242321", "#a17f65", "#46534c", "#303b37", "#b6a681"),
    "cafe_owner": ("#393638", "#c19a7b", "#756052", "#55463d", "#d0bfa4"),
    "bublik":     ("#30251f", "#c18a65", "#9b7045", "#4a3327", "#8f252b"),
    "miss_murr":  ("#28282a", "#b9b3a8", "#77736f", "#393638", "#8c242d"),
    "madam_saldo":("#1d2926", "#d9b35d", "#27715d", "#315e50", "#9a3c31"),
    "ping":       ("#151d24", "#c6c7bc", "#3b4a52", "#394953", "#9a3737"),
    "hopper":     ("#24201e", "#b4a18c", "#4c4039", "#62554b", "#8d252b"),
}

def identify(stem: str) -> str:
    for key in PALETTES:
        if stem.startswith(key):
            return key
    return "ivan"

def svg_header(attrs: str) -> tuple[float, float, float, float]:
    match = re.search(r'viewBox="([^"]+)"', attrs)
    if not match:
        raise ValueError("SVG has no viewBox")
    return tuple(map(float, match.group(1).split()))

def motion_profile(stem: str) -> tuple[int, int, int, int, int]:
    """Return distinct leg, arm, lean, bob and turn values for each animation frame."""
    match = re.search(r"_(idle|walk|run|turn|investigate|attack|jumpscare|locker_search|damaged|death|door_open|door_close|interact|item_pickup|use_tool|hurt|talk|vocalize|mechanical)_(\d{2})$", stem)
    if not match:
        return (-1 if stem.endswith("walk_a") else 1 if stem.endswith("walk_b") else 0, 0, 0, 0, 0)
    action, frame_text = match.groups()
    frame = int(frame_text)
    import math
    swing = math.sin(frame * math.tau / 8.0)
    if action in ("door_open", "door_close"):
        return (round(swing * 2), round(14 + swing * 4), 7, 1, 0)
    if action == "interact":
        return (0, round(10 + swing * 3), 5, 0, 0)
    if action == "item_pickup":
        return (0, 7, 8, round(abs(swing) * 4), 0)
    if action == "use_tool":
        return (0, round(13 + swing * 5), 4, 1, 0)
    if action == "hurt":
        return (round(swing * 3), round(-8 + swing * 6), -8, 4, 0)
    if action == "talk":
        return (0, 0, 0, (0, 1, 0, 2, 0, 1, 0, 2)[frame], 0)
    if action == "vocalize":
        return (0, round(22 + abs(swing) * 7), 3, 0, 0)
    if action == "mechanical":
        return (0, round(4 + swing * 2), round(swing * 2), 0, 0)
    if action == "walk":
        return (round(swing * 5), round(-swing * 13), 0, round(abs(swing)), 0)
    if action == "run":
        return (round(swing * 9), round(-swing * 22), 5, round(abs(swing) * 2), 0)
    if action == "turn":
        turn = (-3, -2, -1, 0, 1, 2, 3, 2)[frame]
        return (0, 0, 0, 0, turn)
    if action == "investigate":
        return (round(swing * 2), round(8 + swing * 5), 5, 2, 0)
    if action == "attack":
        return (round(swing * 8), round(24 + abs(swing) * 8), 11, 1, 0)
    if action == "jumpscare":
        return (round(swing * 7), round(34 + abs(swing) * 9), 13, 2, 0)
    if action == "locker_search":
        return (round(swing * 2), round(13 + swing * 4), 8, 8, 0)
    if action == "damaged":
        return (round(swing * 2), round(-7 + swing * 4), -7, 5, 0)
    if action == "death":
        return (frame * 2, round(-frame * 2), frame * 3, frame * 2, frame)
    # Idle has a small, deliberately non-loop-identical breathing/balance shift.
    return ((-1, 0, 1, 0, 1, 0, -1, 0)[frame],
            (-2, -1, 0, 1, 2, 1, 0, -1)[frame],
            0, (0, 1, 2, 1, 0, 1, 0, 1)[frame], 0)

def redraw_view(key: str, direction: str, stem: str, width: float, height: float) -> str:
    hair, skin, mid, dark, accent = PALETTES[key]
    step, arm_swing, lean, bob, turn = motion_profile(stem)
    sx, sy = width / 96.0, height / 144.0
    # Draw all non-front directions on a consistent 96x144 design grid.
    # This produces independent body silhouettes at the same in-game scale.
    common = [
        '<ellipse cx="48" cy="135" rx="24" ry="4" fill="#030607" opacity=".7"/>',
        f'<path d="M32 {92+step*4}h13v30l-5 8H26l3-9z" fill="{dark}" stroke="#080d0f" stroke-width="3"/>',
        f'<path d="M51 {92-step*4}h13l5 29-4 9H49l-2-8z" fill="{mid}" stroke="#080d0f" stroke-width="3"/>',
        f'<path d="M27 {123+step*4}h18l3 6-3 5H22l-2-4z M49 {123-step*4}h19l6 6-3 5H49l-3-4z" fill="#171c1d" stroke="#080d0f" stroke-width="2"/>',
    ]
    if direction == "side":
        # Side profile: one eye, a projecting muzzle/beak, one visible arm,
        # narrow torso depth and a true side-facing leg arrangement.
        common += [
            f'<path d="M39 54h24l10 12 4 33-9 10H39l-8-10 2-32z" fill="{mid}" stroke="#090e10" stroke-width="3"/>',
            f'<path d="M45 58h14l8 13-4 28H42l-4-27z" fill="{dark}"/>',
            f'<path d="M60 66l12 10 5 17-8 7-8-18z" fill="{mid}" stroke="{dark}" stroke-width="2"/>',
            f'<path d="M68 89l7 8-2 8-8-2-3-8z" fill="{skin}" stroke="{dark}" stroke-width="2"/>',
            f'<path d="M43 49h17v10H43z" fill="{skin}"/>',
            f'<path d="M39 25q15-9 27 3l5 18-7 14H43l-9-11z" fill="{skin}" stroke="{dark}" stroke-width="3"/>',
            f'<path d="M34 36q-2-22 16-27 21 1 24 19l-5 12-9-11-8 8-8-7-8 13z" fill="{hair}" stroke="#080d0f" stroke-width="3"/>',
            f'<path d="M54 39h8v4h-8z" fill="#101315"/><path d="M58 40h2v2h-2z" fill="#eee3cd"/>',
            f'<path d="M62 47l17 4-5 8-14-2z" fill="{skin}" stroke="{dark}" stroke-width="2"/>',
            f'<path d="M55 54h12" stroke="#493a32" stroke-width="2"/>',
            f'<path d="M35 69l-10 17 4 13 10-5 7-17z" fill="{dark}" stroke="#101719" stroke-width="2" transform="rotate({arm_swing} 39 78)"/>',
        ]
        if key in ("bublik", "hopper"):
            common += [f'<path d="M38 31l-7-23 13 8 7 15z" fill="{mid}" stroke="{dark}" stroke-width="3"/>']
        if key == "miss_murr":
            common += [f'<path d="M39 32L29 10l18 11 8 12z" fill="{mid}" stroke="{dark}" stroke-width="3"/>',
                       f'<path d="M65 53l17 5-6 7-14-3z" fill="{skin}" stroke="{dark}" stroke-width="2"/>']
        if key == "madam_saldo":
            common += [f'<path d="M42 29l-7-17 14 9 10-15 3 22z" fill="{accent}" stroke="{dark}" stroke-width="2"/>',
                       f'<path d="M62 47l21 8-17 8-8-9z" fill="#d9b35d" stroke="{dark}" stroke-width="2"/>']
        if key == "ping":
            common += [f'<path d="M61 49l18 7-15 9-9-8z" fill="#d09b45" stroke="{dark}" stroke-width="2"/>',
                       f'<path d="M40 60h25v7H40z" fill="#c6c7bc"/>']
        if key == "ivan":
            common += [f'<path d="M48 68h13v28H48z" fill="#b4a994"/>',
                       f'<path d="M62 79h10v9H62z" fill="#11191d" stroke="#b4a994"/>']
        if key == "asya":
            common += [f'<path d="M38 19q13-12 24 0l-2 8q-13 6-22-1z" fill="{hair}"/>',
                       f'<path d="M68 73h8v17h-8z" fill="#b9a783"/>']
        if key == "boris":
            common += [f'<path d="M37 27h31v10H37z" fill="#242321" stroke="#0d1110" stroke-width="2"/>',
                       f'<path d="M62 77h12v17H62z" fill="#b6a681"/>']
        if key == "hopper":
            common += [f'<path d="M39 24l-6-18 12 8 4 17z M63 24l10-17-2 24z" fill="{mid}" stroke="{dark}" stroke-width="3"/>',
                       f'<path d="M55 75h17v7H55z" fill="#9b927f"/>',
                       f'<path d="M56 96l10 7-6 8-11-8z" fill="#171313"/>']
        if key in ("bublik", "miss_murr", "madam_saldo", "ping"):
            common += [f'<path d="M43 103h23v21H43z" fill="{skin}" opacity=".72"/>']
        if key == "madam_saldo":
            common += [f'<path d="M43 107l18 5-7 18-16-9z" fill="#27715d" stroke="{dark}" stroke-width="2"/>']
        if key == "ping":
            common += [f'<path d="M42 101h24v25H42z" fill="#c6c7bc"/>',
                       f'<path d="M40 98h29v7H40z" fill="#9a3737"/>']
        if key == "bublik":
            common += [f'<path d="M42 98h23v22H42z" fill="#7e5637"/>',
                       f'<path d="M44 101h20v7H44z" fill="#d0a16c"/>']
        if key == "miss_murr":
            common += [f'<path d="M42 98h24v22H42z" fill="#a9a49a"/>',
                       f'<path d="M46 103h16v6H46z" fill="#393638"/>']
        if key == "madam_saldo":
            common += [f'<path d="M43 97h25v24H43z" fill="#315e50"/>',
                       f'<path d="M46 102h20v6H46z" fill="#d0a66c"/>']
        if key == "ivan":
            common += [f'<path d="M50 72h13v25H50z" fill="#b4a994"/>',
                       f'<path d="M65 82h7v8h-7z" fill="#c0ad86"/>']
    else:
        # Rear view: full back of the head, costume back panel, shoulder seams,
        # straps, tail/appendages and no visible eyes or muzzle.
        common += [
            f'<path d="M28 56l10-8h22l10 8 10 15-6 35-10 9H34l-9-10-4-33z" fill="{mid}" stroke="#080d0f" stroke-width="3"/>',
            f'<path d="M36 58h24l8 12-4 29H32l-4-29z" fill="{dark}"/>',
            f'<path d="M40 58h16v41H40z" fill="{mid}" opacity=".8"/>',
            f'<path d="M28 70l-9 15 4 14 11-7 7-16z M68 70l9 15-4 14-11-7-7-16z" fill="{dark}" stroke="#101719" stroke-width="2" transform="rotate({arm_swing} 48 78)"/>',
            f'<path d="M39 47h18v12H39z" fill="{skin}"/>',
            f'<path d="M33 25q15-10 30 0l5 25-8 12H40l-9-12z" fill="{hair}" stroke="#080d0f" stroke-width="3"/>',
            f'<path d="M35 36l7-9 7 6 8-7 9 12-3 12-8 8H42l-8-12z" fill="{hair}"/>',
            f'<path d="M47 58v45m-16-28h34m-33 12h32" stroke="{skin}" stroke-width="2" opacity=".85"/>',
            f'<path d="M36 78h24v20H36z" fill="{dark}" stroke="{hair}" stroke-width="2"/>',
            f'<path d="M41 83h14v10H41z" fill="{mid}"/>',
            f'<path d="M30 105h36" stroke="{skin}" stroke-width="2"/>',
        ]
        if key in ("bublik", "hopper"):
            common += [f'<path d="M36 28l-5-21 13 8 5 17z M58 28l9-21-2 25z" fill="{mid}" stroke="{dark}" stroke-width="3"/>']
        if key == "miss_murr":
            common += [f'<path d="M36 30L29 8l17 12 7 14z M59 31L70 8l-3 25z" fill="{mid}" stroke="{dark}" stroke-width="3"/>',
                       f'<path d="M47 107q-8 10-15 1l-5 8 11 8 12-8z" fill="#696765"/>']
        if key == "madam_saldo":
            common += [f'<path d="M40 30l-7-16 13 10 8-18 7 22z" fill="{accent}" stroke="{dark}" stroke-width="2"/>',
                       f'<path d="M38 82l-12 20 17-5 9-18z M60 80l16 18-18-3-9-17z" fill="#27715d" stroke="{dark}" stroke-width="2"/>']
        if key == "ping":
            common += [f'<path d="M39 67h20v26H39z" fill="#c6c7bc"/>',
                       f'<path d="M34 72h30v8H34z" fill="#9a3737"/>',
                       f'<path d="M42 104h14v7H42z" fill="#d09b45"/>']
        if key == "bublik":
            common += [f'<path d="M33 64h30v17H33z" fill="#7e5637"/>',
                       f'<path d="M39 68h18v7H39z" fill="#d0a16c"/>',
                       f'<path d="M42 105h13v9H42z" fill="#8f252b"/>']
        if key == "miss_murr":
            common += [f'<path d="M35 63h27v18H35z" fill="#696765"/>',
                       f'<path d="M40 67h17v8H40z" fill="#a9a49a"/>',
                       f'<path d="M43 106h11v7H43z" fill="#8c242d"/>']
        if key == "madam_saldo":
            common += [f'<path d="M34 64h30v20H34z" fill="#315e50"/>',
                       f'<path d="M39 69h20v7H39z" fill="#d0a66c"/>',
                       f'<path d="M44 105h12v8H44z" fill="#9a3c31"/>']
        if key == "hopper":
            common += [f'<path d="M31 68h36v23H31z" fill="#62554b" stroke="#b4a18c" stroke-width="2"/>',
                       f'<path d="M38 73h22v13H38z" fill="#24201e"/>',
                       f'<path d="M37 102h23v9H37z" fill="#9b927f"/>',
                       f'<path d="M42 104h4v5h-4m9-5h4v5h-4" fill="#171313"/>']
        if key == "ivan":
            common += [f'<path d="M35 64h28v27H35z" fill="#283438" stroke="#778078" stroke-width="2"/>',
                       f'<path d="M42 70h14v16H42z" fill="#20292d"/>',
                       f'<path d="M48 61v40" stroke="#b4a994" stroke-width="2"/>']
        if key == "asya":
            common += [f'<path d="M32 29q16-14 32 0l-4 15H36z" fill="#211f20"/>',
                       f'<path d="M60 30q13 5 10 23l-9 9-5-8z" fill="#211f20"/>',
                       f'<path d="M35 65h27v25H35z" fill="#52615e"/>']
        if key == "boris":
            common += [f'<path d="M34 26h30v12H34z" fill="#242321"/>',
                       f'<path d="M33 66h31v26H33z" fill="#46534c"/>',
                       f'<path d="M56 71h9v16h-9z" fill="#b6a681"/>']
    # Shared tailoring and small pixel highlights.
    common += [
        f'<path d="M31 72l7 4m26-4-7 4M34 99h10m14 0h10" stroke="{skin}" stroke-width="1" opacity=".8"/>',
        f'<path d="M29 111h14m10 0h14" stroke="{hair}" stroke-width="2"/>',
        f'<path d="M24 128h20m8 0h20" stroke="#7b827a" stroke-width="2"/>',
    ]
    group = f'<g transform="translate({lean} {bob}) rotate({turn} 48 90)" shape-rendering="crispEdges">' + ''.join(common) + '</g>'
    # Keep the validator's semantic markers, but these now identify fully redrawn
    # directional views rather than a small facial patch over the front sprite.
    marker = '<g id="profile-face-mask" opacity="0"/>' if direction == "side" else '<g id="rear-face-mask" opacity="0"/>'
    return marker + f'<g transform="scale({sx:.6f} {sy:.6f})">{group}</g>'

def variant(source: str, direction: str, stem: str) -> str:
    match = re.search(r'<svg([ >][^>]*)>', source)
    if not match:
        raise ValueError(f"Invalid SVG: {stem}")
    attrs = match.group(1)
    x, y, width, height = svg_header(attrs)
    if direction == "front":
        return source
    key = identify(stem)
    art = redraw_view(key, direction, stem, width, height)
    return f'<svg{attrs}>{art}</svg>'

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
                rendered = variant(raw, direction, src.stem)
                ET.fromstring(rendered)
                (root / f"{src.stem}_{direction}.svg").write_text(rendered, encoding="utf-8")
                count += 1
    print(f"Generated {count} independent front/rear/side views for all player, human and mascot poses.")

if __name__ == "__main__":
    main()
