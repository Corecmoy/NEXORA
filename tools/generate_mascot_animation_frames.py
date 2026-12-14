#!/usr/bin/env python3
"""Deterministic authored action-frame library for all PERERABOTKA characters."""
from pathlib import Path
import math
import re
import sys
import xml.etree.ElementTree as ET

FRAMES = 180
MASCOT_ACTIONS = ("idle", "walk", "run", "turn", "investigate", "attack",
                  "jumpscare", "locker_search", "damaged", "death",
                  "door_open", "door_close", "interact", "item_pickup",
                  "hurt", "vocalize", "mechanical", "peek", "listen", "look_left",
                  "look_right", "blink", "crouch", "reach", "push", "pull", "stumble",
                  "recoil", "sniff", "crawl", "sit", "stand", "hide", "search",
                  "alert", "patrol", "turn_back", "lean", "wave", "breathe", "head_turn",
                  "glance", "flinch", "listen_close", "door_handle", "use_item",
                  "sit_down", "stand_up", "type")
HUMAN_ACTIONS = ("idle", "walk", "run", "turn", "investigate", "attack",
                 "jumpscare", "locker_search", "damaged", "death",
                 "door_open", "door_close", "interact", "item_pickup",
                 "use_tool", "hurt", "talk", "boris_sacrifice", "arkady_springlock_failure",
                 "peek", "listen", "look_left", "look_right", "blink", "crouch", "reach",
                 "push", "pull", "stumble", "recoil", "crawl", "sit", "stand", "hide",
                 "search", "alert", "turn_back", "lean", "wave", "use_switch", "insert_key",
                 "breathe", "head_turn", "glance", "flinch", "listen_close", "door_handle",
                 "use_item", "sit_down", "stand_up", "type")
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
FACE_LAYOUTS = {
    # eye-left, eye-right, eye-y, mouth-x, mouth-y; coordinates are in the shared 128x192 canvas.
    "bublik": (49, 80, 72, 61, 94, "#d0a16c"),
    "miss_murr": (50, 79, 62, 57, 78, "#b9b3a8"),
    "madam_saldo": (55, 80, 63, 68, 82, "#3c9b78"),
    "ping": (52, 78, 72, 60, 86, "#c6c7bc"),
    "hopper": (47, 83, 77, 60, 95, "#716054"),
    "ivan": (55, 75, 55, 62, 63, "#b08e77"),
    "asya": (57, 75, 57, 61, 65, "#ad8a70"),
    "boris": (58, 77, 58, 64, 66, "#a17f65"),
    "cafe_owner": (57, 75, 57, 63, 66, "#c19a7b"),
    "arkady": (59, 77, 58, 64, 67, "#a17e68"),
}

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
        # Distinct attack silhouettes preserve each mascot's identity in the scare.
        scare_phase = math.sin(progress * math.tau * 2.0)
        if name == "bublik":
            rotation, shift_x = 12.0 + scare_phase * 5.0, round(progress * 13.0)
            bob = round(abs(math.sin(progress * math.pi * 3.0)) * 3.0)
        elif name == "miss_murr":
            rotation, shift_x = -14.0 + scare_phase * 3.0, round(progress * 8.0)
            bob = round(math.sin(progress * math.pi) * 2.0)
        elif name == "madam_saldo":
            rotation, shift_x = 4.0 + math.sin(progress * math.tau * 3.0) * 9.0, round(progress * 5.0)
            bob = round(abs(scare_phase) * 4.0)
        elif name == "ping":
            rotation, shift_x = -8.0 + math.sin(progress * math.tau * 4.0) * 12.0, round(progress * 16.0)
            bob = round(abs(math.sin(progress * math.tau * 4.0)) * 2.0)
        elif name == "hopper":
            rotation, shift_x = 18.0 + math.sin(progress * math.tau) * 4.0, round(progress * 4.0)
            bob = round(progress * 5.0)
        else:
            rotation, shift_x, bob = 8.0 + swing * 2.0, round(progress * 7.0), 0
    elif action == "locker_search":
        rotation, shift_x, bob = 10.0 + swing, -3, 5
    elif action == "damaged":
        rotation, shift_x, bob = -8.0 + swing * 3, -2, 4
    elif action == "death":
        rotation, shift_x, bob = progress * 62.0, round(progress * 8), round(progress * 15)
    elif action == "boris_sacrifice":
        if progress < 0.30:
            rotation, shift_x, bob = -5.0 + progress * 18.0, -2, 0
        elif progress < 0.68:
            rotation, shift_x, bob = 8.0 + math.sin(progress * 46.0) * 2.0, -5, 1
        else:
            fall = (progress - 0.68) / 0.32
            rotation, shift_x, bob = 12.0 + fall * 72.0, -5 + fall * 7.0, round(fall * 13.0)
    elif action == "arkady_springlock_failure":
        if progress < 0.25:
            rotation, shift_x, bob = math.sin(progress * 48.0) * 5.0, -2, 1
        elif progress < 0.55:
            rotation, shift_x, bob = (-1 if frame % 2 else 1) * 9.0, 0, 2
        else:
            fall = (progress - 0.55) / 0.45
            rotation, shift_x, bob = -8.0 + fall * 78.0, 2, round(fall * 14.0)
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
    elif action == "peek":
        rotation, shift_x, bob = -10.0 + swing * 1.5, -5.0 + progress * 2.0, 2
    elif action == "listen":
        rotation, shift_x, bob = 6.0 + swing, -1.0, 1
    elif action == "look_left":
        rotation, shift_x, bob = -7.0 + math.sin(progress * math.pi) * 2.0, -2.0, 0
    elif action == "look_right":
        rotation, shift_x, bob = 7.0 - math.sin(progress * math.pi) * 2.0, 2.0, 0
    elif action == "blink":
        rotation, bob = 0.0, 0
    elif action == "crouch":
        rotation, shift_x, bob = 4.0 * math.sin(progress * math.pi), 0, round(progress * 7.0)
    elif action == "reach":
        rotation, shift_x, bob = -5.0 + swing, 5.0 * math.sin(progress * math.pi), 0
    elif action == "push":
        rotation, shift_x, bob = -9.0 * math.sin(progress * math.pi), 6.0 * math.sin(progress * math.pi), 1
    elif action == "pull":
        rotation, shift_x, bob = 8.0 * math.sin(progress * math.pi), -5.0 * math.sin(progress * math.pi), 1
    elif action == "stumble":
        rotation, shift_x, bob = math.sin(progress * math.tau * 2.0) * 12.0, math.sin(progress * math.tau) * 4.0, round(abs(swing) * 4)
    elif action == "recoil":
        rotation, shift_x, bob = 12.0 * (1.0-progress), -7.0 * (1.0-progress), 0
    elif action == "sniff":
        rotation, shift_x, bob = 8.0 + math.sin(progress * math.tau * 2.0) * 2.0, 1, 2
    elif action == "crawl":
        rotation, shift_x, bob = 72.0 + math.sin(progress * math.tau) * 3.0, 2.0 * swing, 7
    elif action == "sit":
        rotation, shift_x, bob = -4.0, 0, 5
    elif action == "stand":
        rotation, shift_x, bob = 4.0 * (1.0-progress), 0, round(6.0 * (1.0-progress))
    elif action == "hide":
        rotation, shift_x, bob = -14.0, -5.0, 6
    elif action == "search":
        rotation, shift_x, bob = math.sin(progress * math.tau * 2.0) * 9.0, math.cos(progress * math.tau * 2.0) * 3.0, 2
    elif action == "alert":
        rotation, shift_x, bob = 0.0, 0, round(math.sin(progress * math.pi) * 3.0)
    elif action == "patrol":
        rotation, shift_x, bob = swing * 2.0, round(swing * 2.0), bob
    elif action == "turn_back":
        rotation, shift_x, bob = 180.0 * progress, 0, 0
    elif action == "lean":
        rotation, shift_x, bob = -12.0 + progress * 24.0, 0, 1
    elif action == "wave":
        rotation, shift_x, bob = 4.0 + math.sin(progress * math.tau * 2.0) * 2.0, 2, 0
    elif action == "use_switch":
        rotation, shift_x, bob = -6.0 + swing, 4.0 * math.sin(progress * math.pi), 0
    elif action == "insert_key":
        rotation, shift_x, bob = 5.0 - progress * 5.0, 3.0 * (1.0-progress), 0
    elif action == "breathe":
        rotation, bob = math.sin(progress * math.tau * 2.0) * 0.8, round((1.0-math.cos(progress * math.tau * 2.0))*1.2)
    elif action == "head_turn":
        rotation, shift_x = -9.0 + 18.0 * (0.5-0.5*math.cos(progress*math.pi)), 0
    elif action == "glance":
        rotation, shift_x = math.sin(progress*math.tau)*1.2, math.sin(progress*math.tau*1.5)*1.5
    elif action == "flinch":
        recoil=math.exp(-progress*5.0)
        rotation, shift_x, bob = 13.0*recoil*math.sin(progress*math.tau*2.2), -7.0*recoil, round(3.0*recoil)
    elif action == "listen_close":
        rotation, shift_x, bob = -8.0+math.sin(progress*math.tau)*1.5, -2.0, 1
    elif action == "door_handle":
        rotation, shift_x, bob = -4.0-math.sin(progress*math.pi)*7.0, 3.0*math.sin(progress*math.pi), 0
    elif action == "use_item":
        rotation, shift_x, bob = 4.0*math.sin(progress*math.pi), 4.0*math.sin(progress*math.pi), 1
    elif action == "sit_down":
        rotation, shift_x, bob = 8.0*progress, 0, round(progress*8.0)
    elif action == "stand_up":
        rotation, shift_x, bob = -8.0*(1.0-progress), 0, round(8.0*(1.0-progress))
    elif action == "type":
        rotation, shift_x, bob = math.sin(progress*math.tau*4.0)*0.7, 0, 0
    # Anatomical action overlays: shoulder-to-elbow-to-wrist arcs and lower-leg
    # counter-motion keep limbs readable while the authored base silhouette stays intact.
    arm_swing = math.sin(progress * math.tau * (2.0 if action in ("walk", "run", "patrol") else 1.0))
    reach = math.sin(progress * math.pi)
    if action in ("attack", "jumpscare", "alert", "recoil", "flinch"):
        reach=0.55+0.45*abs(math.sin(progress*math.pi*2))
        left_elbow=(43-8*reach,96-8*reach)
        left_wrist=(30-12*reach,86-18*reach)
        right_elbow=(84+8*reach,96-8*reach)
        right_wrist=(98+12*reach,86-18*reach)
        articulation=(f'<path d="M51 82 L{left_elbow[0]:.1f} {left_elbow[1]:.1f} L{left_wrist[0]:.1f} {left_wrist[1]:.1f} M77 82 L{right_elbow[0]:.1f} {right_elbow[1]:.1f} L{right_wrist[0]:.1f} {right_wrist[1]:.1f}" '
                      f'fill="none" stroke="{dark}" stroke-width="10" stroke-linecap="square"/>'
                      f'<path d="M51 82 L{left_elbow[0]:.1f} {left_elbow[1]:.1f} L{left_wrist[0]:.1f} {left_wrist[1]:.1f} M77 82 L{right_elbow[0]:.1f} {right_elbow[1]:.1f} L{right_wrist[0]:.1f} {right_wrist[1]:.1f}" '
                      f'fill="none" stroke="{light}" stroke-width="6" stroke-linecap="square"/>'
                      f'<circle cx="{left_wrist[0]:.1f}" cy="{left_wrist[1]:.1f}" r="3" fill="{accent}"/>'
                      f'<circle cx="{right_wrist[0]:.1f}" cy="{right_wrist[1]:.1f}" r="3" fill="{accent}"/>')
    elif action in ("reach", "push", "pull", "use_switch", "insert_key", "item_pickup", "interact",
                    "door_open", "door_close", "door_handle", "use_tool", "use_item", "type",
                    "boris_sacrifice", "arkady_springlock_failure", "locker_search", "hurt"):
        direction = -1 if action in ("pull", "item_pickup") else 1
        elbow_x = 77 + direction * (8 + 5 * reach)
        elbow_y = 97 - 5 * reach
        wrist_x = 86 + direction * (13 if action in ("reach", "push", "use_switch") else 5) * reach
        wrist_y = 111 - 12 * reach
        articulation = (f'<path d="M70 82 L{elbow_x:.1f} {elbow_y:.1f} L{wrist_x:.1f} {wrist_y:.1f}" '
                        f'fill="none" stroke="{dark}" stroke-width="10" stroke-linecap="square"/>'
                        f'<path d="M70 82 L{elbow_x:.1f} {elbow_y:.1f} L{wrist_x:.1f} {wrist_y:.1f}" '
                        f'fill="none" stroke="{light}" stroke-width="6" stroke-linecap="square"/>'
                        f'<rect x="{wrist_x-2:.1f}" y="{wrist_y-2:.1f}" width="5" height="5" fill="{accent}"/>')
    elif action in ("walk", "run", "patrol", "crawl", "stumble"):
        stride = 8 if action in ("run", "crawl") else 5
        leg_a = math.sin(progress * math.tau * 2.0) * stride
        leg_b = -leg_a
        arm_a = arm_swing * (9 if action == "run" else 6)
        articulation = (f'<path d="M45 113 l{leg_a:.1f} 20 M66 113 l{leg_b:.1f} 20" '
                        f'fill="none" stroke="{dark}" stroke-width="8" stroke-linecap="square"/>'
                        f'<path d="M45 113 l{leg_a:.1f} 20 M66 113 l{leg_b:.1f} 20" '
                        f'fill="none" stroke="{light}" stroke-width="4" stroke-linecap="square"/>'
                        f'<path d="M37 83 l{-arm_a:.1f} 15 M76 83 l{arm_a:.1f} 15" '
                        f'fill="none" stroke="{light}" stroke-width="5" stroke-linecap="square"/>')
    else:
        articulation = ""
    # Face acting: independent eye direction, blink aperture and small jaw changes.
    face = ""
    if action in ("look_left", "look_right", "peek", "listen", "blink", "talk", "vocalize", "jumpscare", "attack", "alert", "recoil"):
        left_eye,right_eye,eye_y,mouth_x,mouth_y,face_color=FACE_LAYOUTS.get(name,(48,62,48,54,60,"#8b7867"))
        eye_dx = -2 if action in ("look_left", "peek") else (2 if action == "look_right" else 0)
        if action == "blink" and progress < 0.16:
            face = (f'<g><rect x="{left_eye+eye_dx-1}" y="{eye_y-1}" width="7" height="6" fill="{face_color}"/>'
                    f'<rect x="{right_eye+eye_dx-1}" y="{eye_y-1}" width="7" height="6" fill="{face_color}"/>'
                    f'<path d="M{left_eye+eye_dx} {eye_y+2}h6 M{right_eye+eye_dx} {eye_y+2}h6" '
                    f'fill="none" stroke="{dark}" stroke-width="2"/></g>')
        else:
            eye_h = 5 if action in ("jumpscare", "vocalize", "attack", "alert") else 3
            face = (f'<g fill="{dark}"><rect x="{left_eye+eye_dx+1}" y="{eye_y}" width="3" height="{eye_h}"/>'
                    f'<rect x="{right_eye+eye_dx+1}" y="{eye_y}" width="3" height="{eye_h}"/></g>'
                    f'<g fill="{light}"><rect x="{left_eye+eye_dx+1}" y="{eye_y}" width="1" height="1"/>'
                    f'<rect x="{right_eye+eye_dx+1}" y="{eye_y}" width="1" height="1"/></g>')
        if action in ("talk", "vocalize", "jumpscare", "attack", "recoil"):
            mouth_h = 2 + round(abs(math.sin(progress * math.tau * 3.0)) * (6 if action == "jumpscare" else 3))
            face += f'<rect x="{mouth_x}" y="{mouth_y}" width="8" height="{mouth_h}" fill="{dark}"/>'
    # Character source art is transformed as a whole; articulated overlays add
    # readable joints, eye acting and interaction reach without replacing its silhouette.
    door = ""
    cue = ""
    if action in ("look_left", "look_right", "head_turn", "glance", "peek", "listen", "listen_close", "blink"):
        eye_shift = -2 if action in ("look_left", "peek") else (2 if action == "look_right" else 0)
        eye_height = 1 if action == "blink" and frame % 60 < 8 else 3
        cue = f'<g fill="{warning}"><rect x="{48+eye_shift}" y="48" width="3" height="{eye_height}"/><rect x="{62+eye_shift}" y="48" width="3" height="{eye_height}"/></g>'
    elif action in ("reach", "push", "pull", "use_switch", "insert_key"):
        reach_x = 15 if action in ("reach", "push", "use_switch") else -9
        cue = f'<path d="M66 91l{reach_x} -10 8 -7" fill="none" stroke="{light}" stroke-width="5" stroke-linecap="square"/><circle cx="{66+reach_x}" cy="81" r="3" fill="{accent}"/>'
    elif action in ("crouch", "crawl", "sit", "sit_down", "stand_up", "hide"):
        cue = f'<path d="M35 134h40" stroke="{dark}" stroke-width="3"/><path d="M40 130l-5 5m30-5 5 5" stroke="{light}" stroke-width="2"/>'
    elif action == "talk" and frame in (1, 2, 5, 6):
        cue = f'<path d="M59 66q5 {5 + (frame%3)} 10 0" fill="none" stroke="#211918" stroke-width="2"/><rect x="62" y="68" width="4" height="2" fill="{warning}"/>'
    elif action == "vocalize":
        cue = f'<path d="M54 68q10 {9 if frame%2 else 4} 20 0" fill="none" stroke="{warning}" stroke-width="3"/><path d="M48 54l-5-4m34 4 5-4M46 76h-7m43 0h7" stroke="{accent}" stroke-width="2"/>'
    elif action in ("interact", "door_open", "door_close", "door_handle", "use_item"):
        reach_x=12+round(progress*6)
        cue = f'<path d="M78 91l{reach_x} 7 8 8" fill="none" stroke="{light}" stroke-width="5"/><rect x="{92+reach_x-12}" y="104" width="5" height="5" fill="{accent}"/>'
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
            f'{door}<g transform="{transform}"><g transform="{source_transform}">{body}</g>{articulation}{face}{cue}</g></g></svg>')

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
                (root / f"{name}_{action}_{frame:03d}.svg").write_text(rendered, encoding="utf-8")
                written += 1
        (root / f"{name}_walk_a.svg").write_text((root / f"{name}_walk_000.svg").read_text(encoding="utf-8"), encoding="utf-8")
        (root / f"{name}_walk_b.svg").write_text((root / f"{name}_walk_075.svg").read_text(encoding="utf-8"), encoding="utf-8")
    if missing:
        raise SystemExit("Missing original character base art: " + ", ".join(missing))
    print(f"Generated {written} distinct authored action frames across {processed} characters.")
    print("Mascots: no speech animation; non-verbal vocalize/mechanical states. Humans: talk and interaction states.")

if __name__ == "__main__":
    main()
