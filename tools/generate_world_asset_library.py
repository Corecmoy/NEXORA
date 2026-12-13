#!/usr/bin/env python3
"""Generate a deterministic, original pixel-art world prop library for PERERABOTKA.

Every sprite is authored from vector pixel primitives, never copied from a game
or generated as a noisy atlas. Action frames are separate SVG resources so Godot
can stream only the props used in the current room.
"""
from __future__ import annotations
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# id: (visual family, body colour, secondary colour, highlight colour, size)
SPECS = {
    # Handheld equipment, evidence and inventory objects.
    "flashlight": ("handheld", "#252d30", "#9eaa9b", "#d9c99c", "small"),
    "tablet": ("electronic", "#202a2d", "#405b5b", "#91c5a5", "medium"),
    "keyring": ("handheld", "#a58b5d", "#514a3d", "#d8c28e", "small"),
    "access_badge": ("paper", "#b9ad91", "#3e5953", "#d4c7a8", "small"),
    "notebook": ("paper", "#5b5144", "#d0c3a5", "#9b493c", "small"),
    "canister": ("container", "#4d5b50", "#8d7957", "#c5a36d", "medium"),
    "wrench": ("tool", "#737b75", "#343b3a", "#b8c0b5", "small"),
    "screwdriver": ("tool", "#a75b3e", "#6d7772", "#c5bca4", "small"),
    "fuse": ("handheld", "#b5a27c", "#454c48", "#e0d1a5", "small"),
    "spring": ("machine", "#858c83", "#373f3d", "#c8b78f", "small"),
    "medicine_bottle": ("container", "#667a6c", "#d0c8aa", "#a8b7a0", "small"),
    "lunch_tray": ("food", "#777d73", "#b6a78b", "#d6c6a5", "medium"),
    "coffee_cup": ("food", "#c4b89d", "#655447", "#e2d5b7", "small"),
    "paper_note": ("paper", "#c8bea5", "#80745f", "#e2d7bd", "small"),
    "photograph": ("paper", "#8b806d", "#b9b09b", "#ded3b7", "small"),
    "tape_recorder": ("electronic", "#303b3c", "#11191c", "#b58e5d", "medium"),
    "hand_camera": ("electronic", "#30393b", "#151d20", "#8ca99a", "small"),
    "radio": ("electronic", "#3a3b35", "#151b1c", "#b28c58", "medium"),
    "phone": ("electronic", "#303a3b", "#101719", "#a5bba8", "small"),
    "mop": ("tool", "#77684d", "#9caa9b", "#c4b89a", "medium"),
    "broom": ("tool", "#786047", "#9d8861", "#c4b48d", "medium"),
    "first_aid_kit": ("container", "#b8b3a0", "#8c4039", "#ded5bc", "medium"),
    "battery": ("container", "#4b5553", "#b28b54", "#c4c6b5", "small"),
    "cassette": ("electronic", "#55574e", "#22292a", "#b89b6d", "small"),
    "toolbox": ("container", "#6d5140", "#343c3a", "#b28b59", "medium"),
    "gear": ("machine", "#7d8177", "#343c3b", "#c3b28c", "small"),
    "cable_spool": ("machine", "#4a4e49", "#8b7959", "#b5a17b", "medium"),
    "mask": ("toy", "#a7a292", "#353c3b", "#c6b48f", "medium"),
    "toy_bear": ("toy", "#8b6246", "#44342c", "#c69b6b", "medium"),
    "doll": ("toy", "#b49a7e", "#4c4540", "#d6c4a4", "medium"),
    "wooden_blocks": ("toy", "#a27c50", "#504435", "#c7a06a", "small"),
    "plush_rabbit": ("toy", "#aaa69b", "#6c665e", "#d2c9b6", "medium"),
    # Furniture, storage and interior fittings.
    "desk": ("furniture", "#554637", "#302c27", "#9b805b", "large"),
    "office_chair": ("furniture", "#343c3d", "#171e20", "#7e8a82", "medium"),
    "stool": ("furniture", "#65513d", "#343b37", "#a48a61", "small"),
    "bench": ("furniture", "#66533d", "#333a36", "#a88a5e", "large"),
    "couch": ("furniture", "#4b5148", "#303735", "#92917b", "large"),
    "table": ("furniture", "#65503b", "#343b36", "#a88c61", "large"),
    "shelf": ("furniture", "#4d5149", "#272e2c", "#8e8165", "large"),
    "locker": ("door", "#46514d", "#242d2d", "#b5a27c", "large"),
    "door": ("door", "#4a514b", "#242b2a", "#b59a6b", "large"),
    "window": ("door", "#475955", "#182527", "#9ab6a9", "large"),
    "shutter": ("door", "#59615b", "#252d2d", "#a99c7b", "large"),
    "filing_cabinet": ("container", "#59605a", "#303735", "#b5a27c", "large"),
    "bed": ("furniture", "#9a9a88", "#414a46", "#d0c9b4", "large"),
    "medical_cart": ("furniture", "#69756d", "#343d39", "#c0b89f", "medium"),
    "vending_machine": ("electronic", "#4b5750", "#111a1b", "#8eb39e", "large"),
    "microwave": ("electronic", "#646a63", "#202729", "#b4b9a7", "medium"),
    "fridge": ("electronic", "#73796f", "#313a39", "#c3c5b3", "large"),
    "coffee_machine": ("electronic", "#505a55", "#222b2b", "#b58d5b", "medium"),
    "monitor": ("electronic", "#323b3d", "#101819", "#80b49c", "medium"),
    "keyboard": ("electronic", "#3b4140", "#161d1e", "#a7a995", "medium"),
    "cctv_camera": ("electronic", "#4d5550", "#202827", "#bd9b69", "small"),
    "desk_lamp": ("electronic", "#655b48", "#252e2d", "#e0c58c", "medium"),
    "ceiling_light": ("electronic", "#8d8a78", "#303a38", "#d9d3b9", "medium"),
    "exit_sign": ("electronic", "#465b4d", "#18251f", "#8fb89b", "small"),
    "printer": ("electronic", "#666b62", "#252d2d", "#c4bda7", "medium"),
    "sink": ("furniture", "#a8aa9d", "#414a46", "#d4d0bd", "medium"),
    "toilet": ("furniture", "#b5b3a4", "#535b55", "#ded8c4", "medium"),
    "mirror": ("electronic", "#738780", "#263433", "#b7c8b9", "medium"),
    # Street, park and exterior scenery.
    "tree": ("scenery", "#435a43", "#292f2b", "#84916a", "large"),
    "bush": ("scenery", "#435c47", "#29392f", "#788a61", "medium"),
    "street_lamp": ("scenery", "#565d56", "#252d2d", "#d9bd82", "large"),
    "traffic_light": ("electronic", "#343d3a", "#151d1d", "#b94c3e", "medium"),
    "bus_stop": ("furniture", "#59645e", "#293432", "#a79a79", "large"),
    "street_bin": ("container", "#4e5b54", "#293331", "#a68b60", "medium"),
    "mailbox": ("container", "#56645b", "#29332f", "#b48a58", "medium"),
    "hydrant": ("container", "#8b4037", "#4c2928", "#c17b59", "small"),
    "road_cone": ("container", "#b56a3e", "#4c4036", "#d2b38a", "small"),
    "umbrella": ("scenery", "#6b5947", "#303b38", "#b7a47f", "medium"),
    "awning": ("scenery", "#7b5545", "#353b36", "#c2a27a", "large"),
    "antenna": ("machine", "#7c8178", "#343d3b", "#b6a17b", "large"),
    "vent_fan": ("machine", "#626b64", "#252d2d", "#a9aa93", "medium"),
    "fountain": ("scenery", "#667c78", "#343f3c", "#a8c0b5", "large"),
    "park_sign": ("scenery", "#6b755d", "#353e34", "#c0ae84", "medium"),
    "park_litter": ("container", "#726b5b", "#353b36", "#a99a78", "small"),
    # Vehicles, workshop and large machinery.
    "car_sedan": ("vehicle", "#3e4c4a", "#202b2d", "#b7b9a7", "large"),
    "car_van": ("vehicle", "#7b7665", "#303a39", "#c7b995", "large"),
    "delivery_truck": ("vehicle", "#666c61", "#303a37", "#b79b70", "large"),
    "city_bus": ("vehicle", "#77765e", "#343e3b", "#c2b58e", "large"),
    "bicycle": ("vehicle", "#6a7168", "#2c3433", "#b5a27b", "medium"),
    "forklift": ("vehicle", "#8b7146", "#343c38", "#c7a56c", "large"),
    "hand_truck": ("vehicle", "#6c746e", "#303836", "#b9a67c", "medium"),
    "generator": ("machine", "#4d5a50", "#252e2c", "#b88a52", "large"),
    "springlock_suit": ("toy", "#68574b", "#282d2b", "#b49a70", "large"),
    "endoskeleton": ("machine", "#7d8179", "#353d3c", "#c5b58d", "large"),
    "mechanical_arm": ("machine", "#70786f", "#303938", "#b5a17a", "medium"),
    "pallet": ("furniture", "#74583e", "#3a342c", "#ad8a5e", "large"),
    "crate": ("container", "#71563d", "#3d382f", "#b18e5e", "medium"),
    "cardboard_box": ("container", "#9a8058", "#514534", "#c6a878", "medium"),
    "rolling_cart": ("vehicle", "#626c65", "#303937", "#b3a27e", "medium"),
}

ACTION_FRAMES = {
    "handheld": {"idle": 96, "pickup": 96, "use": 96, "damaged": 96},
    "paper": {"idle": 96, "pickup": 96, "use": 96, "damaged": 96},
    "food": {"idle": 96, "pickup": 96, "use": 96, "damaged": 96},
    "tool": {"idle": 96, "pickup": 96, "use": 96, "damaged": 96},
    "container": {"idle": 96, "open": 96, "close": 96, "pickup": 96, "damaged": 96},
    "door": {"idle": 96, "open": 96, "close": 96, "damaged": 96},
    "electronic": {"idle": 96, "use": 96, "loop": 96, "damaged": 96},
    "machine": {"idle": 96, "use": 96, "loop": 96, "damaged": 96},
    "furniture": {"idle": 96, "use": 96, "damaged": 96},
    "scenery": {"idle": 96, "loop": 96, "damaged": 96},
    "vehicle": {"idle": 96, "loop": 96, "open": 96, "close": 96, "damaged": 96},
    "toy": {"idle": 96, "pickup": 96, "use": 96, "damaged": 96},
}

def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'
def line(x1, y1, x2, y2, color, width=1):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" stroke-width="{width}" fill="none"/>'
def circle(x, y, r, fill, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>'
def polygon(points, fill, extra=""):
    return f'<polygon points="{points}" fill="{fill}" {extra}/>'

def base_art(name, family, a, b, hi, frame, action):
    phase = frame / max(1, ACTION_FRAMES[family].get(action, 96))
    progress = frame / max(1, ACTION_FRAMES[family].get(action, 96) - 1)
    bob = (0.0 if action == "damaged" else round(__import__("math").sin(phase * 6.283) * 1.0, 2))
    lift = round(progress * 5.0, 2) if action == "pickup" else 0.0
    swing = round(__import__("math").sin(phase * 6.283) * 5.0, 2) if action in ("use", "loop") else 0.0
    panel_angle = round(progress * 88.0, 2) if action == "open" else round((1.0-progress)*88.0, 2) if action == "close" else 0.0
    micro_x = __import__("math").sin(phase * 3.0) * 0.42 + __import__("math").cos(phase * 5.0) * 0.19
    micro_y = __import__("math").sin(phase * 4.0 + 0.3) * 0.27
    group = f'transform="translate({micro_x:.2f} {bob-lift+micro_y:.2f})"'
    s = [f'<g {group}>']
    s.append(polygon("9,60 87,60 82,68 14,68", "#090e10", 'opacity=".55"'))
    if family == "vehicle":
        s += [polygon("8,42 17,26 34,20 68,20 82,31 89,43 87,55 10,55", a, 'stroke="#11191a" stroke-width="3"'),
              polygon("29,25 40,22 65,23 76,33 29,33", b, 'stroke="#151d1e" stroke-width="2"'),
              polygon("16,37 82,37 87,45 12,45", a),
              rect(13,44,72,8,"#252b2a"), circle(25,54,8,"#111719"), circle(72,54,8,"#111719"),
              circle(25,54,4,"#899087"), circle(72,54,4,"#899087"),
              rect(11,39,5,4,hi), rect(81,39,5,4,"#a84b3e"),
              line(42,24,42,33,"#141d1d",1), line(62,24,62,33,"#141d1d",1)]
        if action == "loop":
            s += [rect(21+(frame%4)*2,58,8,1,hi), rect(65-(frame%4)*2,58,8,1,hi)]
        if name == "forklift":
            s += [rect(79,15,4,39,"#4a514b"), rect(85,18,3,36,"#4a514b"), rect(74,49,18,3,hi)]
        if name in ("city_bus","delivery_truck","car_van"):
            s += [rect(15,29,69,2,hi), rect(18,33,12,8,"#263d3d"), rect(34,33,12,8,"#263d3d"), rect(50,33,12,8,"#263d3d"), rect(66,33,12,8,"#263d3d")]
        if action in ("open","close"):
            door_lift = round(progress * 18) if action == "open" else round((1.0-progress) * 18)
            s.append('<g transform="translate(0 ' + str(-door_lift) + ')">' + rect(48,24,17,22,b,'stroke="#11191a" stroke-width="2"') + '</g>')
    elif family == "door":
        # Recessed frame, layered door leaf, hinge barrels and a real pivoting handle.
        s += [rect(14,5,68,64,"#171f20", 'stroke="#090f10" stroke-width="2"'),
              rect(19,8,62,60,b, 'stroke="#0c1213" stroke-width="2"'),
              rect(23,12,54,52,"#222c2b", 'stroke="#111819" stroke-width="2"'),
              rect(27,15,46,47,a, 'stroke="#171e1d" stroke-width="2"'),
              rect(32,20,36,18,b), rect(32,42,36,15,a),
              line(29,17,29,60,hi,1), line(71,17,71,60,"#151d1d",1),
              rect(19,10,3,7,hi), rect(19,58,3,7,hi)]
        if action in ("open","close"):
            s.append('<g transform="rotate(' + str(panel_angle) + ' 27 15)">' +
                     rect(27,15,46,47,a,'stroke="#101718" stroke-width="2"') +
                     rect(32,20,36,18,b) + rect(32,42,36,15,a) +
                     line(35,21,35,59,hi,0.8) +
                     '<g transform="rotate(' + str(-panel_angle*0.35) + ' 66 40)">' +
                     rect(63,37,4,7,hi) + circle(66,40,1.6,"#d4c39a") + '</g></g>')
        else:
            s += [rect(63,37,4,7,hi), circle(66,40,1.6,"#d4c39a")]
        for hy in (19,55):
            s += [rect(24,hy,5,8,"#8d8a78"), line(25,hy+1,28,hy+1,"#d0c3a5",1)]
        if name == "locker":
            for y in (22,30,38,46): s.append(line(34,y,65,y,hi,1))
            s += [rect(70,37,3,10,"#c3b38b"), rect(36,16,24,3,"#202a29")]
        if name == "shutter":
            for y in range(13,61,6): s.append(line(23,y,77,y,"#242b2a",2))
            if action in ("open","close"): s.append(rect(24,12,52,5,"#b6a27c"))
        if name == "window":
            s += [rect(25,14,50,43,"#1a2c30"), line(50,14,50,57,hi,2), line(25,35,75,35,hi,2),
                  line(28,17,46,17,"#d1d4c1",1), line(53,17,72,17,"#d1d4c1",1)]
    elif family == "vehicle":
        pass
    elif family == "furniture":
        if name in ("bench","bus_stop"):
            s += [rect(13,31,72,12,a,'stroke="#161d1c" stroke-width="2"'), rect(15,25,68,8,b),
                  rect(19,43,5,19,b), rect(74,43,5,19,b)]
            for x in (24,40,56,72): s.append(line(x,33,x+4,41,hi,1))
            if name == "bus_stop": s += [rect(10,8,76,15,"#263635"), rect(15,11,66,9,"#78908a", 'opacity=".65"'), rect(12,61,72,3,b)]
        elif name in ("table","desk"):
            s += [rect(8,28,80,10,a,'stroke="#171d1b" stroke-width="2"'), rect(14,38,7,26,b), rect(76,38,7,26,b)]
            if name == "desk": s += [rect(24,41,48,15,b), rect(27,43,42,2,hi)]
        elif name in ("office_chair","stool"):
            s += [rect(26,18,42,30,a,'stroke="#151d1d" stroke-width="3"'), rect(21,43,52,9,b), rect(45,52,5,11,b), line(47,62,25,67,hi,2), line(47,62,70,67,hi,2)]
            if name == "office_chair": s.append(rect(21,8,52,30,b,'stroke="#151d1d" stroke-width="3"'))
        elif name == "couch":
            s += [rect(10,27,78,32,a,'stroke="#151c1c" stroke-width="3"'), rect(14,17,70,19,b), rect(8,30,12,27,b), rect(78,30,12,27,b), rect(19,59,5,7,"#252b29"), rect(74,59,5,7,"#252b29")]
        elif name in ("bed","medical_cart"):
            s += [rect(8,29,80,25,a,'stroke="#151c1c" stroke-width="2"'), rect(12,20,24,12,hi), rect(38,23,47,9,b), rect(15,54,5,12,b), rect(78,54,5,12,b)]
            if name == "medical_cart": s += [circle(19,64,5,"#171e1e"), circle(78,64,5,"#171e1e"), rect(14,10,68,8,b)]
        elif name == "shelf":
            s += [rect(13,8,5,57,b), rect(81,8,5,57,b)]
            for y in (21,39,57): s.append(rect(13,y,73,4,a))
            for x,y in ((23,10),(43,10),(63,10),(26,25),(53,25),(70,43),(30,43),(48,43)): s.append(rect(x,y,10,9,hi if (x+y)%3 else b))
        elif name == "filing_cabinet":
            s += [rect(18,8,64,57,a,'stroke="#151c1b" stroke-width="3"')]
            for y in (15,32,49):
                s += [rect(22,y,56,13,b), rect(46,y+4,12,3,hi), line(26,y+9,72,y+9,"#252c2a",1)]
        else:
            s += [rect(17,13,62,47,a,'stroke="#151c1b" stroke-width="3"'), rect(22,18,52,12,b), rect(22,34,52,15,hi), rect(24,60,6,6,b), rect(67,60,6,6,b)]
    elif family == "electronic":
        s += [rect(13,12,74,48,a,'stroke="#11191b" stroke-width="3"'), rect(19,18,62,34,b,'stroke="#11191b" stroke-width="2"')]
        if name in ("monitor","tablet","phone","hand_camera","cctv_camera","mirror"):
            s += [rect(23,22,54,25,"#101a1c"), rect(26,25,48,2,hi,'opacity=".65"'), line(27,31,68,31,hi,1)]
        else:
            s += [rect(22,21,34,22,"#10191a"), rect(60,22,15,5,hi), circle(67,39,5,"#252e2c"), circle(67,39,2,hi)]
        if action == "loop":
            glow = 0.25 + 0.65 * ((frame % 4) / 3)
            s.append(rect(25,24,46,19,hi, f'opacity="{glow:.2f}"'))
            s.append(line(25,47,76,47,"#10191a",1))
        if name == "cctv_camera":
            s += [polygon("30,57 67,57 82,69 18,69",b), circle(50,39,9,"#111719"), circle(50,39,4,hi)]
        if name == "desk_lamp":
            s += [line(49,60,63,20,b,5), polygon("54,13 82,13 72,29 56,27",hi), rect(35,59,30,5,b)]
        if name == "ceiling_light":
            s += [rect(9,8,78,10,hi), rect(16,18,64,4,b)]
    elif family in ("handheld","tool"):
        if name in ("wrench","screwdriver","mop","broom"):
            s += [rect(43,7,7,51,b), polygon("29,6 64,6 67,17 58,23 51,16 42,23 30,16",a,'stroke="#171e1e" stroke-width="2"')]
            if name == "screwdriver": s += [polygon("39,4 55,4 53,22 41,22",hi), rect(44,23,5,34,b)]
            if name in ("mop","broom"): s += [rect(28,57,38,9,a), line(32,59,62,59,hi,2)]
        elif name == "flashlight":
            s += [rect(21,27,58,16,a,'rx="2"'), polygon("73,24 88,27 88,43 73,46",hi), rect(27,30,36,10,b), rect(30,33,27,3,hi)]
            if action == "use": s.append(polygon("87,27 96,19 96,51 87,43", "#dfc98e", 'opacity=".22"'))
        else:
            s += [rect(24,18,52,42,a,'stroke="#141c1c" stroke-width="3"'), rect(29,23,42,30,b), rect(34,27,32,5,hi), circle(67,52,3,"#171e1d")]
        if name == "keyring":
            s += [circle(34,43,9,"none",'stroke="'+hi+'" stroke-width="3"'), line(41,43,72,53,hi,3), rect(65,49,4,9,hi), rect(73,52,4,8,hi)]
        if action == "use": s.append('<g transform="rotate(' + str(swing) + ' 48 36)">' + rect(40,22,16,35,hi,'opacity=".18"') + '</g>')
    elif family == "paper":
        s += [polygon("19,8 69,8 82,21 82,65 19,65",a,'stroke="#171d1b" stroke-width="2"'),
              polygon("69,8 69,21 82,21",hi)]
        for y,w in ((29,48),(36,39),(43,45),(50,31),(57,38)): s.append(line(27,y,27+w,y,b,1))
        if name in ("photograph","access_badge"):
            s += [rect(29,23,39,20,b), rect(33,26,13,14,hi), circle(54,31,5,"#353c38"), rect(49,37,12,4,"#252e2b")]
        if name == "notebook": s += [rect(15,8,7,57,"#3d3430"), line(24,12,24,62,hi,1)]
        if action == "pickup": s.append(line(23,64,77,64,hi,2))
    elif family == "food":
        if name == "coffee_cup":
            s += [polygon("28,18 70,18 65,62 34,62",a,'stroke="#171d1b" stroke-width="2"'), circle(72,34,10,"none",'stroke="'+b+'" stroke-width="4"'), rect(34,24,30,5,hi)]
            s.append(f'<path d="M42 14q-7 -8 0 -12 M55 14q-7 -8 0 -12" stroke="{hi}" fill="none" stroke-width="2" opacity=".65"/>')
        else:
            s += [rect(10,37,76,20,a,'rx="3"'), rect(15,29,30,9,hi), rect(51,30,25,8,b), rect(23,39,45,3,"#d4c7a8")]
            if name == "lunch_tray": s += [rect(19,33,20,5,"#7b886a"), circle(59,34,7,"#9d6847"), rect(69,32,8,5,"#c6b38d")]
    elif family == "container":
        s += [rect(22,17,54,47,a,'stroke="#141b1a" stroke-width="3"'), rect(27,22,44,34,b), rect(31,10,36,8,hi), rect(34,28,30,2,hi), rect(34,36,30,2,hi)]
        if name in ("cardboard_box","crate","pallet"):
            s += [line(22,17,76,64,b,2), line(76,17,22,64,b,2), rect(18,60,64,5,a)]
        if name == "first_aid_kit":
            s += [rect(43,27,10,25,hi), rect(35,34,26,9,hi)]
        if action in ("open","close"):
            open_y = -round(progress*14) if action == "open" else -round((1.0-progress)*14)
            s.append('<g transform="translate(0 ' + str(open_y) + ')">' + rect(19,9,60,11,a,'stroke="#141b1a" stroke-width="2"') + '</g>')
        if name == "medicine_bottle":
            s += [rect(36,8,28,10,hi), rect(31,25,38,29,"#8ba08c"), rect(45,31,10,15,"#d7d1bb")]
        if name == "filing_cabinet":
            s += [rect(24,22,48,11,a), rect(24,38,48,11,a), rect(24,54,48,8,a)]
            for y in (27,43,57): s.append(rect(44,y,9,2,hi))
    elif family == "machine":
        s += [rect(14,17,68,45,a,'stroke="#141b1a" stroke-width="3"'), rect(20,23,56,31,b), circle(32,37,8,"#1a2323"), circle(32,37,4,hi), rect(48,29,21,3,hi), rect(48,37,17,3,"#a18b62"), rect(48,45,24,3,"#252d2b")]
        if name in ("generator","springlock_suit","endoskeleton"):
            s += [circle(48,37,16,"none",'stroke="'+hi+'" stroke-width="3"'), line(48,20,48,54,hi,2), line(31,37,65,37,hi,2)]
        if name == "vent_fan":
            s += [circle(48,39,17,"none",'stroke="'+hi+'" stroke-width="3"')]
            for angle in (0,90,180,270): s.append(f'<g transform="rotate({angle+frame*4 if action=="loop" else angle} 48 39)">{polygon("48,39 53,20 60,29",hi)}</g>')
        if action == "loop":
            s.append(f'<g transform="rotate({frame*45} 48 39)">{line(48,24,48,54,hi,2)}{line(33,39,63,39,hi,2)}</g>')
    elif family == "scenery":
        if name in ("tree","bush"):
            s += [rect(43,36,12,31,b), circle(38,31,22,a), circle(58,26,19,b), circle(49,16,17,hi,'opacity=".55"'), circle(30,38,12,a)]
            if action == "loop": s.append('<g transform="rotate(' + str(swing) + ' 48 37)">' + circle(65,19,8,hi,'opacity=".45"') + '</g>')
        elif name in ("street_lamp","antenna"):
            s += [rect(46,8,5,59,b), line(48,10,73,10,a,4), rect(67,8,15,6,hi), circle(76,17,5,hi,'opacity=".65"')]
            if action == "loop": s.append(circle(76,17,9,hi, f'opacity="{0.12+0.12*(frame%4):.2f}"'))
        elif name == "fountain":
            s += [rect(13,43,70,22,a), rect(19,36,58,9,b), rect(28,28,40,8,hi), circle(48,25,5,"#a9c5b7")]
            if action == "loop":
                for i in range(4): s.append(rect(26+i*14, 17+(frame+i)%5, 2, 8, "#a9c5b7", 'opacity=".7"'))
        elif name == "traffic_light":
            s += [rect(40,8,17,52,b,'stroke="#11191a" stroke-width="2"'), circle(48,18,5,"#a8463a" if frame%3==0 else "#4b312d"), circle(48,33,5,"#b58c4c" if frame%3==1 else "#4b4430"), circle(48,48,5,"#668d69" if frame%3==2 else "#2b4338"), rect(46,60,5,8,a)]
        elif name == "awning":
            s += [rect(9,29,78,7,b), polygon("9,29 87,29 79,48 17,48",a), rect(13,47,4,18,b), rect(79,47,4,18,b)]
            for x in (23,39,55,71): s.append(rect(x,30,7,16,hi))
        else:
            s += [rect(14,20,68,43,a,'stroke="#141b1a" stroke-width="2"'), rect(20,26,56,30,b), circle(28,33,5,hi), line(20,57,76,57,hi,2)]
    elif family == "toy":
        if name in ("toy_bear","plush_rabbit","doll","mask","springlock_suit"):
            s += [circle(48,20,18,a,'stroke="#161d1c" stroke-width="3"'), rect(29,34,38,29,b,'stroke="#161d1c" stroke-width="3"'), circle(32,8,8,a), circle(64,8,8,a), rect(32,59,10,8,b), rect(55,59,10,8,b), circle(41,20,3,"#101718"), circle(55,20,3,"#101718"), rect(43,29,10,3,hi)]
            if name == "plush_rabbit": s += [polygon("34,10 24,0 30,20",a), polygon("60,10 72,0 66,20",a)]
            if name == "springlock_suit": s += [line(31,40,65,40,hi,2), circle(48,45,8,"none",'stroke="'+hi+'" stroke-width="2"'), line(48,37,48,54,hi,2)]
        else:
            s += [rect(23,25,50,35,a,'stroke="#171e1d" stroke-width="3"'), circle(37,34,4,hi), circle(59,34,4,hi), rect(35,45,26,5,b)]
            if name == "wooden_blocks": s += [rect(18,13,19,17,hi), rect(42,8,18,22,b), rect(64,14,17,16,a)]
    # Shared craftsmanship: seams, rivets, edge highlights and serial marks.
    if family not in ("scenery","paper","food"):
        for px,py in ((20,18),(76,18),(20,59),(76,59)): s.append(circle(px,py,1.3,hi,'opacity=".68"'))
    s.append(rect(18,66,60,1,"#080d0e",'opacity=".45"'))
    # Added high-density authored pixel clusters: edge wear, stitching and material-specific microdetail.
    # Coordinates stay on the original design grid; the 2x output preserves crisp pixel edges.
    if family in ("machine", "electronic", "door", "vehicle"):
        s += [line(22,13,39,13,hi,0.65), line(57,62,74,62,"#11191a",0.7),
              circle(24,22,0.85,hi,'opacity=".72"'), circle(72,22,0.85,hi,'opacity=".72"')]
    elif family in ("furniture", "container"):
        s += [line(22,16,38,16,hi,0.65), line(58,62,74,62,"#171d1b",0.7),
              rect(24,18,1.2,0.65,hi), rect(71,58,1.2,0.65,hi)]
    elif family == "toy":
        s += [line(36,16,42,13,hi,0.7), line(54,13,61,16,hi,0.7),
              circle(27,39,0.8,hi,'opacity=".65"'), circle(69,39,0.8,hi,'opacity=".65"')]
    elif family == "paper":
        s += [line(27,18,43,18,hi,0.65), line(28,61,48,61,"#6e6556",0.55),
              rect(72,22,1.0,1.0,"#8d3932")]
    elif family == "food":
        s += [line(24,56,40,58,hi,0.65), circle(70,31,0.8,hi,'opacity=".7"')]
    else:
        s += [line(20,19,34,17,hi,0.6), line(62,60,76,58,"#171d1b",0.6)]
    s.append("</g>")
    if action == "damaged":
        crack = progress * 6.0
        s += [line(61,14,54+crack*6,27,"#171413",2), line(54+crack*6,27,66,35,"#171413",1),
              line(23,51,32,46,"#8c3931",1), rect(69,57,5,2,"#8c3931", 'opacity=".65"')]
    elif action == "use":
        s += [circle(83,15,2+frame%3,hi, f'opacity="{0.12+0.08*(frame%4):.2f}"')]
    return '<svg xmlns="http://www.w3.org/2000/svg" width="192" height="144" viewBox="0 0 96 72"><g shape-rendering="crispEdges">' + ''.join(s) + '</g></svg>'

def main(out: Path) -> int:
    total = 0
    manifest = {"schema": 1, "render_size": [192,144], "props": {}}
    for name, spec in SPECS.items():
        family, a, b, hi, size = spec
        actions = ACTION_FRAMES[family]
        entry = {"family": family, "size": size, "actions": {}}
        folder = out / name
        folder.mkdir(parents=True, exist_ok=True)
        for action, count in actions.items():
            entry["actions"][action] = count
            for frame in range(count):
                path = folder / f"{action}_{frame:02d}.svg"
                svg = base_art(name, family, a, b, hi, frame, action)
                ET.fromstring(svg)
                path.write_text(svg, encoding="utf-8")
                total += 1
        manifest["props"][name] = entry
    manifest["frame_count"] = total
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(SPECS)} original world props and {total} validated action frames in {out}.")
    return total

if __name__ == "__main__":
    destination = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("art/world_props")
    main(destination)
