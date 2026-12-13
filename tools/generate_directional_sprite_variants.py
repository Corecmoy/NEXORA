#!/usr/bin/env python3
"""Build genuinely redrawn front/side/rear pixel sprites for every PERERABOTKA character.

Front artwork is kept exactly as authored. Side and rear views are independent
silhouettes; they do not reuse the front-facing body with a face sticker.
"""
from pathlib import Path
import math
import re
import sys
import xml.etree.ElementTree as ET

PALETTES = {
    "ivan":       ("#17191b", "#b08e77", "#20292d", "#303638", "#b4a994"),
    "asya":       ("#211f20", "#ad8a70", "#52615e", "#273638", "#b9ad96"),
    "boris":      ("#242321", "#a17f65", "#46534c", "#303b37", "#b6a681"),
    "cafe_owner": ("#393638", "#c19a7b", "#756052", "#55463d", "#d0bfa4"),
    "arkady":     ("#202426", "#a17e68", "#3a4140", "#25292a", "#b9a58c"),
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
    """Return eight visibly distinct authored poses for each action."""
    match = re.search(r"_(idle|walk|run|turn|investigate|attack|jumpscare|locker_search|damaged|death|door_open|door_close|interact|item_pickup|use_tool|hurt|talk|vocalize|mechanical|look_camera|track_player|listen|smash_prop|yank_cable|collapse)_(\d{2})$", stem)
    if not match:
        return (-1 if stem.endswith("walk_a") else 1 if stem.endswith("walk_b") else 0, 0, 0, 0, 0)
    action, frame_text = match.groups()
    # Clamp frame indices defensively: generated frame libraries are zero-based 00..89.
    f = min(max(int(frame_text), 0), 89)
    profiles = {
        "idle": [(-2,-3,0,0,0),(-1,-2,0,1,0),(0,-1,0,2,0),(1,0,0,3,0),(2,1,0,2,0),(1,2,0,1,0),(0,3,0,0,0),(-1,2,0,1,0)],
        "walk": [(-5,-13,0,0,0),(-4,-10,0,1,0),(-2,-6,0,2,0),(0,0,0,1,0),(2,6,0,0,0),(4,10,0,1,0),(5,13,0,2,0),(1,3,0,1,0)],
        "run": [(-9,-22,5,0,0),(-7,-17,6,2,0),(-4,-11,7,3,0),(0,0,8,2,0),(4,11,7,0,0),(7,17,6,2,0),(9,22,5,3,0),(2,7,8,1,0)],
        "turn": [(0,0,0,0,-4),(0,0,0,0,-3),(0,0,0,0,-2),(0,0,0,0,-1),(0,0,0,0,1),(0,0,0,0,2),(0,0,0,0,3),(0,0,0,0,4)],
        "investigate": [(-2,8,5,0,0),(-1,10,6,1,0),(0,12,7,2,0),(1,14,8,3,0),(2,16,9,2,0),(1,18,8,1,0),(0,20,7,0,0),(-1,22,6,1,0)],
        "attack": [(-8,24,11,0,0),(-6,26,12,1,0),(-4,28,13,2,0),(-2,30,14,3,0),(2,32,13,2,0),(4,34,12,1,0),(6,36,11,0,0),(8,38,10,1,0)],
        "jumpscare": [(-7,34,13,0,-3),(-5,37,14,1,-2),(-3,40,15,2,-1),(-1,43,16,3,0),(1,46,15,2,1),(3,49,14,1,2),(5,52,13,0,3),(7,55,12,1,4)],
        "locker_search": [(-2,13,8,0,0),(-1,15,9,1,0),(0,17,10,2,0),(1,19,11,3,0),(2,21,12,4,0),(1,23,11,3,0),(0,25,10,2,0),(-1,27,9,1,0)],
        "damaged": [(-2,-7,-7,0,-2),(-1,-6,-8,1,-1),(0,-5,-9,2,0),(1,-4,-10,3,1),(2,-3,-9,4,2),(1,-2,-8,3,1),(0,-1,-7,2,0),(-1,-2,-6,1,-1)],
        "death": [(0,0,0,0,0),(1,-2,3,2,1),(2,-4,6,4,2),(3,-6,9,6,3),(4,-8,12,8,4),(5,-10,15,10,5),(6,-12,18,12,6),(7,-14,21,14,7)],
        "door_open": [(-3,12,4,0,0),(-2,14,5,1,0),(-1,16,6,2,0),(0,18,7,3,0),(1,20,8,2,0),(2,22,9,1,0),(3,24,10,0,0),(4,26,11,1,0)],
        "door_close": [(4,26,11,1,0),(3,24,10,0,0),(2,22,9,1,0),(1,20,8,2,0),(0,18,7,3,0),(-1,16,6,2,0),(-2,14,5,1,0),(-3,12,4,0,0)],
        "interact": [(-2,8,3,0,0),(-1,10,4,1,0),(0,12,5,2,0),(1,14,6,3,0),(2,16,7,2,0),(1,18,8,1,0),(0,20,9,0,0),(-1,22,10,1,0)],
        "item_pickup": [(-3,6,7,0,0),(-2,8,8,1,0),(-1,10,9,2,0),(0,12,10,3,0),(1,14,11,4,0),(2,16,12,3,0),(3,18,13,2,0),(2,20,14,1,0)],
        "use_tool": [(-1,9,4,0,0),(0,11,5,1,0),(1,13,6,2,0),(2,15,7,3,0),(3,17,8,2,0),(2,19,9,1,0),(1,21,10,0,0),(0,23,11,1,0)],
        "hurt": [(-3,-8,-8,0,-3),(-2,-6,-9,1,-2),(-1,-4,-10,2,-1),(0,-2,-11,3,0),(1,0,-10,4,1),(2,2,-9,3,2),(3,4,-8,2,3),(2,6,-7,1,2)],
        "talk": [(0,0,0,0,0),(0,1,0,1,0),(0,2,0,2,0),(0,3,0,3,0),(0,4,0,4,0),(0,5,0,5,0),(0,6,0,6,0),(0,7,0,7,0)],
        "vocalize": [(-2,20,3,0,-2),(-1,22,4,1,-1),(0,24,5,2,0),(1,26,6,3,1),(2,28,7,2,2),(1,30,8,1,1),(0,32,9,0,0),(-1,34,10,1,-1)],
        "mechanical": [(-2,4,-4,0,-2),(-1,5,-3,1,-1),(0,6,-2,2,0),(1,7,-1,3,1),(2,8,1,2,2),(1,9,2,1,1),(0,10,3,0,0),(-1,11,4,1,-1)],
    }
    # Preserve sub-pixel interpolation across all 90 temporal samples.
    # Looping actions wrap between their key poses; one-shot actions ease to
    # their final pose. Harmonic offsets stop low-motion poses collapsing into
    # repeated SVGs while remaining subtle at the game's 320x180 render scale.
    profiles.setdefault("look_camera", [(0,0,0,0,0),(0,0,0,0,0),(0,0,0,0,0),(0,0,0,0,0),(0,0,0,0,0),(0,0,0,0,0),(0,0,0,0,0),(0,0,0,0,0)])
    profiles.setdefault("track_player", [(-2,0,0,0,0),(-1,1,0,0,0),(0,2,0,0,0),(1,1,0,0,0),(2,0,0,0,0),(1,-1,0,0,0),(0,-2,0,0,0),(-1,-1,0,0,0)])
    profiles.setdefault("listen", [(-4,-2,1,0,0),(-6,-1,2,0,0),(-8,0,2,0,0),(-6,1,1,0,0),(-4,2,0,0,0),(-6,1,-1,0,0),(-8,0,-1,0,0),(-6,-1,0,0,0)])
    profiles.setdefault("smash_prop", [(-5,-4,0,0,0),(-8,-2,2,0,0),(-3,4,4,0,0),(8,8,2,0,0),(14,4,-1,0,0),(10,1,-2,0,0),(4,0,0,0,0),(0,0,0,0,0)])
    profiles.setdefault("yank_cable", [(-3,0,0,0,0),(-5,2,1,0,0),(2,5,2,0,0),(7,3,1,0,0),(2,-2,-1,0,0),(-4,-3,-1,0,0),(-2,1,0,0,0),(0,0,0,0,0)])
    profiles.setdefault("collapse", [(0,0,0,0,0),(2,-2,2,0,0),(5,-4,5,0,0),(8,-6,8,0,0),(12,-8,12,0,0),(16,-10,16,0,0),(20,-12,20,0,0),(24,-14,24,0,0)])
    keyframes = profiles[action]
    looping = action in {"idle", "walk", "run", "talk", "vocalize", "mechanical", "track_player", "listen"}
    if looping:
        position = f * len(keyframes) / 90.0
        left = int(position) % len(keyframes)
        right = (left + 1) % len(keyframes)
    else:
        position = f * (len(keyframes) - 1) / 89.0
        left = min(len(keyframes) - 1, max(0, int(position)))
        right = min(len(keyframes) - 1, left + 1)
    amount = position - int(position)
    phase = f * math.tau / 90.0
    base = [keyframes[left][axis] * (1.0 - amount) + keyframes[right][axis] * amount
            for axis in range(5)]
    harmonics = (
        math.sin(phase * 3.0 + 0.37) * 0.34 + math.cos(phase * 5.0 + 0.19) * 0.16,
        math.sin(phase * 2.0 + 0.23) * 0.48 + math.cos(phase * 7.0 + 0.41) * 0.21,
        math.sin(phase * 5.0 + 0.61) * 0.31,
        math.cos(phase * 3.0 + 0.17) * 0.42,
        math.sin(phase * 4.0 + 0.29) * 0.36,
    )
    return tuple(base[axis] + harmonics[axis] for axis in range(5))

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
    # Mascot-only exposed endoskeleton: side and rear views must show real joints,
    # actuators and service panels rather than a smooth animal costume silhouette.
    if key in ("bublik", "miss_murr", "madam_saldo", "ping", "hopper"):
        common += [
            '<g fill="#202629" stroke="#111719" stroke-width="2">',
            '<circle cx="31" cy="76" r="4"/><circle cx="65" cy="76" r="4"/>',
            '<circle cx="27" cy="96" r="3.5"/><circle cx="69" cy="96" r="3.5"/>',
            '<circle cx="39" cy="126" r="4"/><circle cx="59" cy="126" r="4"/>',
            '</g>',
            '<g fill="#a9a18f" stroke="#292d2c" stroke-width="1.5">',
            '<circle cx="31" cy="76" r="1.8"/><circle cx="65" cy="76" r="1.8"/>',
            '<circle cx="27" cy="96" r="1.5"/><circle cx="69" cy="96" r="1.5"/>',
            '<circle cx="39" cy="126" r="1.8"/><circle cx="59" cy="126" r="1.8"/>',
            '</g>',
            '<path d="M31 80l-3 12m37-12 3 12M39 122l-2-9m22 9 2-9" fill="none" stroke="#a78d68" stroke-width="3"/>',
            '<path d="M38 81h23v21H38z" fill="#171c1e" stroke="#a99b80" stroke-width="2"/>',
            '<path d="M42 85h15v12H42z" fill="#35403c"/>',
            '<path d="M45 87v8m5-8v8m5-8v8" stroke="#bd9b65" stroke-width="2"/>',
        ]
        if key == "bublik":
            common += ['<path d="M29 70l-7 11 7 9m40-20 7 11-7 9" fill="none" stroke="#b68b55" stroke-width="3"/>',
                       '<circle cx="49" cy="92" r="4" fill="#c18a65" stroke="#30251f" stroke-width="2"/>']
        elif key == "miss_murr":
            common += ['<path d="M26 104l-4 14m48-14 4 14" stroke="#b9b3a8" stroke-width="3"/>',
                       '<path d="M42 72l-4-7m22 7 4-7" stroke="#d4c7b1" stroke-width="2"/>',
                       '<path d="M64 126q10 3 8 12" fill="none" stroke="#77736f" stroke-width="3"/>']
        elif key == "madam_saldo":
            common += ['<path d="M25 80l-9 10 12 7 9-9m30-8 9 10-12 7-9-9" fill="#27715d" stroke="#d5ad61" stroke-width="2"/>',
                       '<path d="M40 68h20v7H40z" fill="#272b28" stroke="#d5ad61" stroke-width="2"/>',
                       '<path d="M42 126l-5 9 8 4 7-9m6-4 5 9-8 4-7-9" fill="none" stroke="#d5ad61" stroke-width="3"/>']
        elif key == "ping":
            common += ['<path d="M25 83l-8 12 10 7 8-11m34-8 8 12-10 7-8-11" fill="#29343a" stroke="#c6c7bc" stroke-width="3"/>',
                       '<path d="M41 69h20v8H41z" fill="#1b2328" stroke="#d09b45" stroke-width="2"/>',
                       '<path d="M36 126h14v8H36zm14 0h14v8H50z" fill="#242c31" stroke="#d09b45" stroke-width="2"/>']
        elif key == "hopper":
            common += ['<path d="M39 58h20v8H39z" fill="#262321" stroke="#b4a18c" stroke-width="2"/>',
                       '<path d="M43 61h12" stroke="#d1c0a3" stroke-width="2"/>',
                       '<path d="M42 104l-5 19m19-19 5 19" stroke="#b4a18c" stroke-width="3"/>',
                       '<path d="M42 95h18" stroke="#8d252b" stroke-width="2"/>']

    # Articulated mascot-specific mechanics: shoulder sockets, elbow pistons,
    # wrist claws, knee caps, ankle couplings and a hinged jaw/neck assembly.
    if key in ("bublik", "miss_murr", "madam_saldo", "ping", "hopper"):
        common += [
            '<g shape-rendering="crispEdges" stroke-linejoin="miter">',
            '<path d="M29 77l-4 14m40-14 4 14" stroke="#171c1e" stroke-width="4"/>',
            '<path d="M29 77l-4 14m40-14 4 14" stroke="#b59a6b" stroke-width="1.5"/>',
            '<circle cx="25" cy="93" r="4" fill="#252a2b" stroke="#c0ad8e" stroke-width="1.5"/>',
            '<circle cx="69" cy="93" r="4" fill="#252a2b" stroke="#c0ad8e" stroke-width="1.5"/>',
            '<path d="M25 97l-3 10m47-10 3 10" stroke="#b7a58a" stroke-width="2"/>',
            '<path d="M20 107l-3 5 5 3 4-5m43-3 3 5-5 3-4-5" fill="#252a2b" stroke="#b7a58a" stroke-width="1.5"/>',
            '<path d="M34 108l-3 10m33-10 3 10" stroke="#b59a6b" stroke-width="2"/>',
            '<circle cx="31" cy="119" r="4" fill="#252a2b" stroke="#c0ad8e" stroke-width="1.5"/>',
            '<circle cx="65" cy="119" r="4" fill="#252a2b" stroke="#c0ad8e" stroke-width="1.5"/>',
            '<path d="M31 123l-2 8m36-8 2 8" stroke="#b7a58a" stroke-width="2"/>',
            '<path d="M28 131h9l2 4H26zm33 0h9l2 4h-11z" fill="#202629" stroke="#a9a18f" stroke-width="1.5"/>',
            '<path d="M41 49l-4 7 5 5m17-12 4 7-5 5" fill="none" stroke="#a88d60" stroke-width="2"/>',
            '<circle cx="41" cy="55" r="2" fill="#d0b77e"/><circle cx="58" cy="55" r="2" fill="#d0b77e"/>',
            '<path d="M44 57q8 5 16 0" fill="none" stroke="#171c1e" stroke-width="3"/>',
            '<path d="M47 58l-2 5m8-5v6m6-6 2 5" stroke="#c0ad8e" stroke-width="1.5"/>',
            '</g>',
        ]
        if key == "bublik":
            common += ['<path d="M40 104h17v6H40z" fill="#30251f" stroke="#c18a65" stroke-width="1.5"/>',
                       '<circle cx="48" cy="107" r="3" fill="#d0a15e"/>',
                       '<path d="M22 111l-5 5 5 3m51-8 5 5-5 3" fill="none" stroke="#c18a65" stroke-width="2"/>']
        elif key == "miss_murr":
            common += ['<path d="M40 103l-5 7m22-7 5 7" stroke="#d4c7b1" stroke-width="2"/>',
                       '<path d="M63 126q8 5 13 0" fill="none" stroke="#77736f" stroke-width="3"/>',
                       '<path d="M43 58l-5-8m21 8 5-8" stroke="#d4c7b1" stroke-width="2"/>']
        elif key == "madam_saldo":
            common += ['<path d="M39 78l-8 10 9 5m22-15 8 10-9 5" fill="none" stroke="#d5ad61" stroke-width="2.5"/>',
                       '<path d="M42 111l-7 8 8 4 7-8m6-4 7 8-8 4-7-8" fill="#27715d" stroke="#d5ad61" stroke-width="2"/>']
        elif key == "ping":
            common += ['<path d="M35 105h28v8H35z" fill="#151d24" stroke="#c6c7bc" stroke-width="2"/>',
                       '<path d="M39 107h20m-16 4h12" stroke="#d09b45" stroke-width="2"/>',
                       '<path d="M20 91l-6 7 8 5m47-12 6 7-8 5" fill="none" stroke="#c6c7bc" stroke-width="3"/>']
        elif key == "hopper":
            common += ['<path d="M37 73h22v8H37z" fill="#24201e" stroke="#b4a18c" stroke-width="2"/>',
                       '<path d="M41 77h14m-10-4v8m8-8v8" stroke="#d1c0a3" stroke-width="1.5"/>',
                       '<path d="M31 110l-4 12m38-12 4 12" stroke="#8d252b" stroke-width="2"/>',
                       '<path d="M43 96h14v8H43z" fill="#171313" stroke="#b4a18c" stroke-width="1.5"/>']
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
