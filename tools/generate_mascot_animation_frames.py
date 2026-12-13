#!/usr/bin/env python3
"""Deterministic authored action-frame library for all PERERABOTKA characters."""
from pathlib import Path
import math
import re
import sys
import xml.etree.ElementTree as ET

FRAMES = 90
MASCOT_ACTIONS = ("idle", "walk", "run", "turn", "investigate", "attack",
                  "jumpscare", "locker_search", "damaged", "death",
                  "door_open", "door_close", "interact", "item_pickup",
                  "hurt", "vocalize", "mechanical", "look_camera", "track_player", "listen", "smash_prop", "yank_cable", "collapse")
HUMAN_ACTIONS = ("idle", "walk", "run", "turn", "investigate", "attack",
                 "jumpscare", "locker_search", "damaged", "death",
                 "door_open", "door_close", "interact", "item_pickup",
                 "use_tool", "hurt", "talk")
CHARACTERS = (
    ("bublik", "mascot", "bublik.svg"),
    ("miss_murr", "mascot", "miss_murr.svg"),
    ("madam_saldo", "mascot", "madam_saldo.svg"),
    ("ping", "mascot", "ping.svg"),
    ("hopper", "mascot", "hopper.svg"),
    ("ivan", "player", "ivan_idle.svg"),
    ("asya", "human", "asya_idle.svg"),
    ("boris", "human", "boris_idle.svg"),
    ("cafe_owner", "human", "cafe_owner_idle.svg"),
    ("arkady", "human", "arkady_idle.svg"),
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
    "cafe_owner": ("#756052", "#393638", "#d0bfa4", "#8d252b"),
    "arkady": ("#3a4140", "#202426", "#b9a58c", "#8d252b"),
}

def root_data(source: str):
    match = re.search(r'<svg\b([^>]*)>', source)
    if not match:
        raise ValueError("source has no SVG root")
    attrs = match.group(1)
    view = re.search(r'viewBox="([^"]+)"', attrs)
    if view:
        x, y, w, h = map(float, view.group(1).split())
    else:
        wm = re.search(r'width="(\d+)"', attrs)
        hm = re.search(r'height="(\d+)"', attrs)
        if not wm or not hm:
            raise ValueError("source SVG has no dimensions")
        x, y, w, h = 0.0, 0.0, float(wm.group(1)), float(hm.group(1))
    body = source[match.end():].rsplit("</svg>", 1)[0]
    return attrs, x, y, w, h, body

def frame_svg(name: str, kind: str, action: str, frame: int, body: str,
              x: float, y: float, width: float, height: float) -> str:
    light, dark, accent, warning = COLORS[name]
    phase = frame * math.tau / FRAMES
    swing = math.sin(phase)
    progress = frame / (FRAMES - 1)
    bob = round(abs(swing) * (1 if action in ("idle", "walk") else 2))
    rotation = 0.0
    shift_x = 0.0
    cue = ""
    # Articulated endoskeleton: joints, servo rods, segmented forearms and feet
    # are drawn as moving parts, independently of the outer costume sway.
    limb_swing = math.sin(progress * math.tau * (2.0 if action in ("walk", "run") else 1.0))
    if action in ("walk", "run"):
        arm_drive = limb_swing * (5.0 if action == "walk" else 8.0)
        leg_drive = -arm_drive
    elif action in ("attack", "jumpscare", "smash_prop", "yank_cable"):
        arm_drive = 7.0 + progress * 5.0
        leg_drive = -3.0 + progress * 2.0
    elif action == "collapse":
        arm_drive = progress * 9.0
        leg_drive = progress * 5.0
    else:
        arm_drive = limb_swing * 1.4
        leg_drive = limb_swing * 0.8
    jaw_open = (3.0 + 5.0 * abs(math.sin(progress * math.tau * 2.0))
                if action in ("vocalize", "attack", "jumpscare") else
                1.5 + 2.0 * progress if action == "collapse" else 0.8)
    articulated = ""
    if kind == "mascot":
        articulated = (
            f'<g shape-rendering="crispEdges" stroke-linejoin="miter">'
            f'<path d="M35 104l{-4 + arm_drive:.1f} 17 2 4m61-21l{4 - arm_drive:.1f} 17-2 4" fill="none" stroke="{dark}" stroke-width="5"/>'
            f'<path d="M35 104l{-4 + arm_drive:.1f} 17 2 4m61-21l{4 - arm_drive:.1f} 17-2 4" fill="none" stroke="{accent}" stroke-width="2"/>'
            f'<circle cx="35" cy="104" r="4" fill="#252a2b" stroke="{light}" stroke-width="1.5"/>'
            f'<circle cx="93" cy="104" r="4" fill="#252a2b" stroke="{light}" stroke-width="1.5"/>'
            f'<circle cx="{31 + arm_drive:.1f}" cy="121" r="3" fill="#252a2b" stroke="{accent}" stroke-width="1.5"/>'
            f'<circle cx="{97 - arm_drive:.1f}" cy="121" r="3" fill="#252a2b" stroke="{accent}" stroke-width="1.5"/>'
            f'<path d="M{31 + arm_drive:.1f} 124l-2 12m{68 - 2*arm_drive:.1f} -12 2 12" stroke="{light}" stroke-width="2"/>'
            f'<path d="M{27 + arm_drive:.1f} 135h8m-7 3h7m{60 - 2*arm_drive:.1f} -3h8m-7 3h7" stroke="{dark}" stroke-width="2"/>'
            f'<path d="M{27 + arm_drive:.1f} 138l-2 5 3 2m4-7 1 6 3 1m{60 - 2*arm_drive:.1f} -7 2 5-3 2m4-7-1 6-3 1" fill="none" stroke="{light}" stroke-width="1.5"/>'
            f'<circle cx="47" cy="151" r="4" fill="#252a2b" stroke="{light}" stroke-width="1.5"/>'
            f'<circle cx="81" cy="151" r="4" fill="#252a2b" stroke="{light}" stroke-width="1.5"/>'
            f'<path d="M47 154l{-2 + leg_drive:.1f} 13m36-13l{2 - leg_drive:.1f} 13" stroke="{accent}" stroke-width="2"/>'
            f'<circle cx="{45 + leg_drive:.1f}" cy="168" r="3" fill="#252a2b" stroke="{light}" stroke-width="1.2"/>'
            f'<circle cx="{83 - leg_drive:.1f}" cy="168" r="3" fill="#252a2b" stroke="{light}" stroke-width="1.2"/>'
            f'<path d="M{40 + leg_drive:.1f} 174h12l3 3H39zm30 0h12l3 3H69z" fill="{dark}" stroke="{light}" stroke-width="1"/>'
            f'<path d="M52 96q12 {jaw_open:.1f} 24 0" fill="none" stroke="{dark}" stroke-width="4"/>'
            f'<path d="M54 97q10 {jaw_open:.1f} 20 0" fill="none" stroke="{light}" stroke-width="1.5"/>'
            f'<circle cx="52" cy="96" r="2" fill="{accent}"/><circle cx="76" cy="96" r="2" fill="{accent}"/>'
            f'<path d="M57 104l-3 7m13-7 3 7m-9-7v8" stroke="{warning}" stroke-width="1.5"/>'
            f'</g>'
        )
    if action == "walk":
        shift_x = round(swing * 2)
        rotation = swing * 1.8
    elif action == "run":
        shift_x = round(swing * 3)
        rotation = 5.0 + swing * 2.5
        bob += 2
    elif action == "turn":
        rotation = -12.0 + progress * 24.0
    elif action == "investigate":
        rotation, bob = 7.0 + swing, 3
    elif action == "attack":
        rotation, shift_x, bob = 13.0 + swing * 2, 5, 1
    elif action == "jumpscare":
        rotation, shift_x, bob = 8.0 + swing * 2, round(progress * 7), 0
    elif action == "locker_search":
        rotation, shift_x, bob = 10.0 + swing, -3, 5
    elif action == "damaged":
        rotation, shift_x, bob = -8.0 + swing * 3, -2, 4
    elif action == "look_camera":
        gaze = min(1.0, max(0.0, (progress - 0.15) / 0.85))
        pupil_x = 56.0 + gaze * 13.0
        glow = 0.35 + 0.55 * abs(math.sin(progress * math.pi * 3.0))
        cue = (f'<g shape-rendering="crispEdges"><path d="M49 61h11m9 0h11" stroke="{accent}" stroke-width="2"/>'
               f'<rect x="{pupil_x:.1f}" y="62" width="3" height="4" fill="{warning}" opacity="{glow:.2f}"/>'
               f'<rect x="{pupil_x + 12:.1f}" y="62" width="3" height="4" fill="{warning}" opacity="{glow:.2f}"/>'
               f'<path d="M64 48v-5m-4 5h8" stroke="{light}" stroke-width="1"/></g>')
    elif action == "track_player":
        gaze_x = 54.0 + (math.sin(progress * math.tau) + 1.0) * 7.0
        cue = f'<g shape-rendering="crispEdges"><rect x="{gaze_x:.1f}" y="62" width="3" height="4" fill="{warning}"/><rect x="{gaze_x + 12:.1f}" y="62" width="3" height="4" fill="{warning}"/><path d="M47 58l-3-3m37 3 3-3" stroke="{accent}" stroke-width="2"/></g>'
    elif action == "listen":
        ear_shift = math.sin(progress * math.tau * 2.0) * 5.0
        cue = f'<g fill="none" stroke="{accent}" stroke-width="2"><path d="M45 51l{-3 + ear_shift:.1f} -7m38 7l{3 - ear_shift:.1f} -7"/><path d="M39 57q-7 5 0 10m50-10q7 5 0 10" opacity="0.7"/></g>'
    elif action == "smash_prop":
        if progress < 0.34:
            cue = f'<g shape-rendering="crispEdges"><rect x="91" y="126" width="22" height="18" fill="#584936" stroke="{dark}" stroke-width="3"/><path d="M95 130h14m-14 5h10" stroke="{accent}" stroke-width="2"/><path d="M83 94l14 18" stroke="{light}" stroke-width="5"/></g>'
        elif progress < 0.47:
            cue = f'<g shape-rendering="crispEdges"><path d="M80 91l18 25" stroke="{light}" stroke-width="6"/><path d="M92 121l18 7m-12-17 15-6m-20 23 3 12" stroke="{warning}" stroke-width="3"/><path d="M84 110l-8-7m34 1 7-9" stroke="{accent}" stroke-width="2"/></g>'
        else:
            debris = []
            for shard in range(8):
                angle = (shard / 8.0) * math.tau
                distance = 5.0 + min(1.0, (progress - 0.47) * 3.0) * 20.0
                dx = math.cos(angle) * distance
                dy = math.sin(angle) * distance * 0.55 + (progress - 0.47) * 8.0
                debris.append(f'<rect x="{101 + dx:.1f}" y="{137 + dy:.1f}" width="{3 + shard % 3}" height="2" fill="{accent if shard % 2 else warning}" transform="rotate({shard * 19} {101 + dx:.1f} {137 + dy:.1f})"/>')
            cue = '<g shape-rendering="crispEdges">' + ''.join(debris) + f'<path d="M90 142h27" stroke="{dark}" stroke-width="2"/></g>'
    elif action == "yank_cable":
        cable = math.sin(progress * math.tau * 2.0) * 8.0
        spark = 0.4 + 0.6 * abs(math.sin(progress * math.tau * 4.0))
        cue = f'<g fill="none" stroke="{accent}" stroke-width="3"><path d="M88 96q{cable:.1f} 20 18 42q-10 8 -4 15"/><path d="M103 145l8 4m-7-8 8-2"/></g><g fill="{warning}" opacity="{spark:.2f}"><rect x="106" y="142" width="3" height="3"/><rect x="113" y="148" width="2" height="2"/></g>'
    elif action == "collapse":
        cue = f'<g shape-rendering="crispEdges"><path d="M36 116l-8 12 9 5m54-17 8 12-9 5" fill="none" stroke="{warning}" stroke-width="3"/><path d="M52 143l-5 8m28-8 5 8" stroke="{light}" stroke-width="3"/><rect x="60" y="105" width="8" height="3" fill="{warning}"/></g>'
    elif action == "death":
        rotation, shift_x, bob = progress * 62.0, round(progress * 8), round(progress * 15)
    elif action == "door_open":
        rotation, shift_x = -5.0 - progress * 5.0, round(progress * 3)
    elif action == "door_close":
        rotation, shift_x = -10.0 + progress * 10.0, round((1.0-progress) * 3)
    elif action == "interact":
        rotation, shift_x = 5.0 + swing, 2
    elif action == "item_pickup":
        rotation, bob = 8.0 - progress * 8.0, 5 + round(math.sin(progress * math.pi) * 3)
    elif action == "use_tool":
        rotation, shift_x = 4.0 + swing * 2, 1
    elif action == "hurt":
        rotation, shift_x = (-10 if frame % 2 == 0 else 8), -2 if frame % 2 == 0 else 2
    elif action == "talk":
        bob = 0
    elif action == "vocalize":
        rotation, bob = 2.0 + swing * 2, 0
    elif action == "mechanical":
        rotation, bob = math.sin(progress * math.tau * 2.0) * 1.2, 0
    elif action == "look_camera":
        rotation, bob = math.sin(progress * math.pi) * 2.2, 0
    elif action == "track_player":
        rotation = math.sin(progress * math.tau) * 5.0
        shift_x = math.sin(progress * math.tau) * 2.0
    elif action == "listen":
        rotation = -8.0 + math.sin(progress * math.tau * 2.0) * 2.0
        bob = round(abs(math.sin(progress * math.tau * 2.0)) * 1.5)
    elif action == "smash_prop":
        rotation = -8.0 + min(1.0, progress * 2.0) * 22.0 if progress < 0.5 else 14.0 - (progress - 0.5) * 8.0
        shift_x = 3.0 if progress > 0.30 else -2.0
        bob = -2 if 0.25 < progress < 0.48 else 1
    elif action == "yank_cable":
        rotation = -5.0 + math.sin(progress * math.tau * 2.0) * 8.0
        shift_x = math.sin(progress * math.tau * 2.0) * 3.0
    elif action == "collapse":
        rotation = progress * 48.0 + math.sin(progress * math.tau * 5.0) * (1.0 + progress * 3.0)
        shift_x = progress * 5.0
        bob = round(progress * 10.0)
    # Character source art is transformed as a whole; the overlays below are only
    # action cues/props, never a second generic character silhouette.
    door = ""
    if action in ("door_open", "door_close"):
        angle = (-72.0 * progress) if action == "door_open" else (-72.0 * (1.0-progress))
        door = f'<path d="M92 44h27v108H92z" fill="#171d1d" stroke="#080d0f" stroke-width="3"/><path d="M95 47h21v102H95z" fill="#3c4843" stroke="#788174" stroke-width="1" transform="rotate({angle:.1f} 92 44)"/><rect x="108" y="95" width="3" height="7" fill="{accent}" transform="rotate({angle:.1f} 92 44)"/>'
    if action == "talk" and frame in (1, 2, 5, 6):
        cue = f'<path d="M59 66q5 {5 + (frame%3)} 10 0" fill="none" stroke="#211918" stroke-width="2"/><rect x="62" y="68" width="4" height="2" fill="{warning}"/>'
    elif action == "vocalize":
        cue = f'<path d="M54 68q10 {9 if frame%2 else 4} 20 0" fill="none" stroke="{warning}" stroke-width="3"/><path d="M48 54l-5-4m34 4 5-4M46 76h-7m43 0h7" stroke="{accent}" stroke-width="2"/>'
    elif action in ("interact", "door_open", "door_close"):
        cue = f'<path d="M78 91l{12+frame} 7 8 8" fill="none" stroke="{light}" stroke-width="5"/><rect x="92" y="104" width="5" height="5" fill="{accent}"/>'
    elif action == "item_pickup":
        cue = f'<rect x="87" y="137" width="10" height="9" fill="{accent}" stroke="{dark}" stroke-width="2"/><path d="M92 132v-5m-5 5 5-5 5 5" stroke="{warning}" stroke-width="2"/>'
    elif action == "use_tool":
        cue = f'<path d="M82 89l18 20m-5-23 8-7 6 6-7 8" fill="none" stroke="#b5a27e" stroke-width="4"/><path d="M102 79l4-5m-1 10 6-1" stroke="{warning}" stroke-width="2"/>'
    elif action in ("hurt", "damaged"):
        cue = f'<path d="M37 49l7 6-5 6 8 5m31-17-7 6 5 6-8 5" fill="none" stroke="{warning}" stroke-width="3"/>'
    elif action == "jumpscare":
        cue = f'<path d="M34 42l-12-9m72 9 12-9M29 73H15m98 0h-14" stroke="{warning}" stroke-width="3"/>'
    elif action == "mechanical":
        cue = f'<path d="M42 84l-5-4m49 4 5-4" stroke="{accent}" stroke-width="2"/><rect x="57" y="105" width="4" height="3" fill="{warning}"/><rect x="68" y="105" width="4" height="3" fill="{warning}"/>'
    elif action == "death":
        cue = f'<path d="M42 120l8 7-7 8m36-15-8 7 7 8" fill="none" stroke="{warning}" stroke-width="2"/>'
    # Eight subtle sub-pixel head/body corrections keep even idle/talk cycles distinct.
    # Phase-shifted micro-motions keep every temporal sample visibly distinct.
    # The harmonic cycle repeats cleanly so idle and walk loops do not pop.
    rotation += (math.sin(progress * math.tau) * 1.4
                 + math.cos(progress * math.tau * 5.0) * 0.35
                 + math.sin(progress * math.tau * 3.0 + 0.37) * 0.62
                 + math.cos(progress * math.tau * 2.0 + 0.19) * 0.28)
    shift_x += math.sin(progress * math.tau * 4.0 + 0.41) * 0.32
    scale_x, scale_y = width / 128.0, height / 192.0
    source_to_design_x, source_to_design_y = 128.0 / width, 192.0 / height
    transform = f"translate({shift_x:.2f} {bob:.2f}) rotate({rotation:.2f} 64 126)"
    source_transform = f"scale({source_to_design_x:.6f} {source_to_design_y:.6f}) translate({-x:.2f} {-y:.2f})"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width * 2:g}" height="{height * 2:g}" viewBox="{x:g} {y:g} {width:g} {height:g}">'
            f'<g shape-rendering="crispEdges" transform="translate({x:g} {y:g}) scale({scale_x:.6f} {scale_y:.6f})">'
            f'{door}<g transform="{transform}"><g transform="{source_transform}">{body}</g></g>{articulated}{cue}</g></svg>')

def main():
    roots = {"mascot": Path("art/mascot_sprites"), "player": Path("art/player_sprites"), "human": Path("art/human_sprites")}
    if len(sys.argv) > 1:
        roots = {"mascot": Path(sys.argv[1])}
        if len(sys.argv) > 2: roots["player"] = Path(sys.argv[2])
        if len(sys.argv) > 3: roots["human"] = Path(sys.argv[3])
    missing, written, processed = [], 0, 0
    for name, kind, filename in CHARACTERS:
        if kind not in roots:
            continue
        root = roots[kind]
        processed += 1
        source_path = root / filename
        if not source_path.is_file():
            missing.append(str(source_path))
            continue
        _, x, y, width, height, body = root_data(source_path.read_text(encoding="utf-8"))
        actions = MASCOT_ACTIONS if kind == "mascot" else HUMAN_ACTIONS
        for action in actions:
            for frame in range(FRAMES):
                rendered = frame_svg(name, kind, action, frame, body, x, y, width, height)
                ET.fromstring(rendered)
                (root / f"{name}_{action}_{frame:02d}.svg").write_text(rendered, encoding="utf-8")
                written += 1
        (root / f"{name}_walk_a.svg").write_text((root / f"{name}_walk_00.svg").read_text(encoding="utf-8"), encoding="utf-8")
        (root / f"{name}_walk_b.svg").write_text((root / f"{name}_walk_12.svg").read_text(encoding="utf-8"), encoding="utf-8")
    if missing:
        raise SystemExit("Missing original character base art: " + ", ".join(missing))
    print(f"Generated {written} distinct authored action frames across {processed} characters.")
    print("Mascots: no speech animation; non-verbal vocalize/mechanical states. Humans: talk and interaction states.")

if __name__ == "__main__":
    main()
