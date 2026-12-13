#!/usr/bin/env python3
"""Generate original, detailed 320x180 pixel-art room plates for PERERABOTKA."""
from pathlib import Path
import sys

W, H = 320, 180

def rect(x,y,w,h,fill,stroke="#101719",sw=1,extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'
def line(x1,y1,x2,y2,color="#111719",sw=1,extra=""):
    return f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{sw}" {extra}/>'
def circle(x,y,r,fill,stroke="#111719",sw=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def poly(points,fill,stroke="#111719",sw=1):
    pts=" ".join(f"{x},{y}" for x,y in points)
    return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def group(items, extra=""):
    return f'<g {extra}>{"".join(items)}</g>'

def base(index, wall, floor, trim, accent):
    a=[rect(0,0,W,H,"#080d10","none",0),
       rect(0,0,W,132,wall,"none",0),
       rect(0,128,W,52,floor,"none",0),
       rect(0,123,W,7,trim,"none",0),
       rect(0,130,W,3,"#101516","none",0),
       rect(0,25,W,3,"#080d0f","none",0),
       rect(0,29,W,2,trim,"none",0)]
    # Wall panels, inset seams and aged plaster marks.
    for x in range(-8, W+16, 40):
        a += [line(x,34,x,121,"#11191a",2), line(x+3,36,x+3,119,"#687069",1)]
        a += [rect(x+7,42,25,2,accent,"none",0, 'opacity=".18"')]
    for y in (46,82,119):
        a.append(line(0,y,W,y,"#101719",1))
    # Perspective floor seams and scuffed tile/plank joints.
    for x in range(-30,W+30,32):
        a.append(line(160,130,x,180,"#171d1b",1))
    for y in (143,158,173):
        a.append(line(0,y,W,y,"#171c1a",1))
    # Ceiling fixtures with a weak warm pool of light.
    for x in (48,160,272):
        a += [rect(x-13,17,26,5,"#101719","none",0),
              rect(x-9,19,18,2,"#a18c68","none",0, 'opacity=".8"'),
              rect(x-5,21,10,1,"#e0c89a","none",0, 'opacity=".65"')]
    # Deterministic chipped paint and floor grit.
    for i in range(46):
        x=(i*67+index*29)%316+2
        y=36+(i*31+index*17)%84
        a.append(rect(x,y,1+(i%4),1,"#0b1112","none",0, 'opacity=".34"'))
    for i in range(35):
        x=(i*43+index*11)%318
        y=134+(i*19)%43
        a.append(rect(x,y,1+(i%3),1,"#080d0e","none",0, 'opacity=".48"'))
    # Vignette is intentionally geometric so it survives mobile SVG import.
    a += [rect(0,0,320,8,"#05090b","none",0, 'opacity=".42"'),
          rect(0,174,320,6,"#05090b","none",0, 'opacity=".55"')]
    return a

def cabinet(x,y,w,h,body,door,accent):
    return [rect(x+3,y+4,w,h,"#080c0d","none",0, 'opacity=".55"'),
            rect(x,y,w,h,body,"#101718",2),
            rect(x+3,y+3,w-6,h-6,door,"#657068",1),
            line(x+w/2,y+4,x+w/2,y+h-4,"#202a29",2),
            rect(x+w-8,y+h*.45,3,7,accent,"#111719",1),
            line(x+5,y+9,x+w-5,y+9,"#899087",1)]
def monitor(x,y,w,h,screen,glow):
    return [rect(x+3,y+4,w,h,"#080d0f","none",0),
            rect(x,y,w,h,"#171e20","#080c0d",2),
            rect(x+4,y+4,w-8,h-10,screen,"#5b655d",1),
            line(x+7,y+8,x+w-8,y+8,glow,1),
            rect(x+w*.42,y+h-5,w*.16,4,"#343b39","none",0),
            rect(x+w*.28,y+h-1,w*.44,3,"#222a29","none",0)]
def desk(x,y,w,wood="#514638"):
    return [rect(x+3,y+5,w,21,"#0b1011","none",0),
            rect(x,y,w,14,wood,"#151918",1),
            line(x+3,y+3,x+w-4,y+3,"#9a805d",1),
            rect(x+6,y+14,5,20,"#292e2b","none",0),
            rect(x+w-11,y+14,5,20,"#292e2b","none",0)]
def shelf(x,y,w,h):
    a=[rect(x+3,y+4,w,h,"#080c0d","none",0),
       rect(x,y,w,h,"#252d2b","#111819",2)]
    for sy in range(y+8,y+h,19):
        a += [rect(x+3,sy,w-6,3,"#8a775c","none",0)]
        for j in range(3):
            bw=8+(j*7)%12
            bx=x+7+j*((w-25)//3)
            a.append(rect(bx,sy-12,bw,11,("#74644e","#4d5a52","#8c8067")[(j+sy//19)%3],"#1b2422",1))
    return a

def wall_text(x,y,value,size=5,color="#d8c6a1",weight="bold"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="DejaVu Sans, sans-serif" font-size="{size}" font-weight="{weight}" letter-spacing=".35">{value}</text>'
def wayfinding_sign(x,y,label,number,accent="#c7ad7d",arrow="right"):
    w=105
    a=[rect(x+2,y+2,w,15,"#080d0e","none",0, 'opacity=".55"'),
       rect(x,y,w,14,"#1b2525","#0a1011",1),
       rect(x+2,y+2,12,10,accent,"#111819",1),
       wall_text(x+5,y+9,str(number),5,"#17201d"),
       wall_text(x+18,y+9,label,5,"#e1d2b4")]
    if label == "HOPPER INC.":
        a += [rect(x+w-31,y+3,8,8,"#172221","#8f8061",1),
              rect(x+w-29,y+4,2,6,"#c7b38b","none",0),
              rect(x+w-26,y+4,2,6,"#c7b38b","none",0),
              rect(x+w-29,y+6,5,2,"#c7b38b","none",0)]
    if arrow=="right":
        a.append(poly([(x+w-13,y+4),(x+w-5,y+7),(x+w-13,y+10)],accent,"#111819",1))
    elif arrow=="left":
        a.append(poly([(x+w-5,y+4),(x+w-13,y+7),(x+w-5,y+10)],accent,"#111819",1))
    else:
        a.append(poly([(x+w-9,y+3),(x+w-4,y+8),(x+w-14,y+8)],accent,"#111819",1))
    return a
def mascot_wall_poster(x,y,kind):
    palettes=[("#b77c43","#f0c77c"),("#b7b1a2","#e4d7b6"),("#398f83","#b6d2a8"),("#9baeb7","#e4d6b7"),("#5b453d","#c0a27b")]
    names=["Бублик","Мисс Мурр","Мадам Сальдо","Пинг","Хоппер"]
    body,light=palettes[kind%5]
    a=[rect(x+2,y+2,43,53,"#080d0e","none",0, 'opacity=".55"'),
       rect(x,y,43,53,"#b6a987","#171d1b",2),
       rect(x+3,y+3,37,47,"#26302d","#697064",1),
       rect(x+6,y+6,31,20,"#3d4b42","none",0),
       wall_text(x+6,y+13,"МАСКОТЫ",4,"#e6d7b6"),
       wall_text(x+6,y+19,"HOPPER INC.",2.5,"#b8a987","normal"),
       rect(x+8,y+28,27,19,"#202a27","#0c1212",1)]
    # Distinct graphic silhouettes: hamster, cat, parrot, penguin and springlock rabbit suit.
    if kind%5==0:
        a += [circle(x+21,y+35,7,body,"#111918",1),circle(x+15,y+29,4,body),circle(x+27,y+29,4,body),circle(x+18,y+34,1,"#111918","none",0),circle(x+24,y+34,1,"#111918","none",0)]
    elif kind%5==1:
        a += [circle(x+21,y+36,7,body,"#111918",1),poly([(x+13,y+31),(x+14,y+23),(x+20,y+29)],body),poly([(x+22,y+29),(x+29,y+23),(x+29,y+32)],body),circle(x+18,y+34,1,"#111918","none",0),circle(x+24,y+34,1,"#111918","none",0)]
    elif kind%5==2:
        a += [circle(x+21,y+36,7,body,"#111918",1),poly([(x+24,y+34),(x+36,y+37),(x+24,y+39)],light),poly([(x+15,y+29),(x+18,y+23),(x+21,y+29)],light)]
    elif kind%5==3:
        a += [circle(x+21,y+35,8,body,"#111918",1),circle(x+21,y+35,4,"#d9ddd0","none",0),poly([(x+27,y+34),(x+35,y+36),(x+27,y+38)],"#c18b52"),rect(x+17,y+27,2,2,"#111918","none",0)]
    else:
        a += [circle(x+21,y+36,8,body,"#111918",1),poly([(x+14,y+31),(x+13,y+20),(x+19,y+29)],body),poly([(x+23,y+29),(x+29,y+20),(x+28,y+32)],body),rect(x+18,y+34,6,3,"#171c1b","none",0)]
    a += [wall_text(x+6,y+51,names[kind%5],4,"#e7d8b8")]
    return a
def safety_wall_poster(x,y,variant):
    a=[rect(x+2,y+2,39,48,"#080d0e","none",0, 'opacity=".55"'),
       rect(x,y,39,48,"#c0b38f","#111819",2),
       rect(x+3,y+3,33,42,"#293633","#6b725f",1),
       wall_text(x+6,y+11,"ПАМЯТКА",4,"#e4d5b6")]
    if variant%3==0:
        a += [poly([(x+19,y+17),(x+31,y+38),(x+7,y+38)],"#b34b3f","#111819",1),
              line(x+19,y+24,x+19,y+32,"#f0d7aa",2),circle(x+19,y+35,1,"#f0d7aa","none",0),
              wall_text(x+6,y+45,"ОСТОРОЖНО",3,"#e4d5b6")]
    elif variant%3==1:
        a += [rect(x+9,y+18,20,17,"#172322","#9aa18e",1),
              line(x+12,y+22,x+26,y+22,"#8cb4a2",1),line(x+12,y+26,x+24,y+26,"#8cb4a2",1),
              line(x+12,y+30,x+21,y+30,"#8cb4a2",1),wall_text(x+6,y+44,"ПОРЯДОК",3,"#e4d5b6")]
    else:
        a += [circle(x+19,y+26,10,"#9b3d34","#e4d5b6",1),
              line(x+12,y+19,x+26,y+33,"#e4d5b6",2),line(x+26,y+19,x+12,y+33,"#e4d5b6",2),
              wall_text(x+6,y+44,"ДОСТУП",3,"#e4d5b6")]
    return a

def floor_guide_board(x,y):
    a=[rect(x+2,y+2,53,55,"#080d0e","none",0, 'opacity=".55"'),
       rect(x,y,53,55,"#b8aa85","#111819",2),
       rect(x+3,y+3,47,49,"#27332f","#687261",1),
       wall_text(x+7,y+11,"ПЛАН 13",5,"#e2d3b3"),
       line(x+8,y+15,x+44,y+15,"#9c8b68",1)]
    # Simplified floor plan: central corridor and six marked rooms.
    a += [rect(x+21,y+20,10,26,"#59645a","#101817",1),
          rect(x+8,y+21,10,8,"#9a815c","#101817",1),
          rect(x+36,y+21,9,8,"#9a815c","#101817",1),
          rect(x+8,y+36,10,8,"#9a815c","#101817",1),
          rect(x+36,y+36,9,8,"#9a815c","#101817",1),
          rect(x+23,y+24,6,5,"#bd4c3e","#111819",1),
          circle(x+26,y+32,2,"#e2d3b3","none",0),
          wall_text(x+6,y+51,"ВЫ ЗДЕСЬ",3,"#e2d3b3")]
    return a

def room_foreground_details(index):
    """Room-specific foreground silhouettes and tactile clutter to sell scale/depth."""
    a=[]
    if index == 0:  # Office: loose shift papers, desk cable and chair wheels.
        a += [poly([(78,151),(126,149),(133,153),(83,157)],"#c1b394","#252a26",1),
              line(86,152,119,151,"#756c58",1),line(88,155,111,154,"#756c58",1),
              circle(73,165,5,"#222a28"),circle(245,165,5,"#222a28"),
              line(245,164,267,171,"#171f20",2),line(267,171,286,167,"#171f20",2)]
    elif index == 1:  # Corridor: floor threshold, emergency pull and cable shadow.
        a += [rect(0,151,320,2,"#5b655b","none",0,'opacity=".35"'),
              rect(18,157,48,3,"#a18c67","none",0,'opacity=".25"'),
              rect(287,151,18,16,"#343b36","#101719",1),
              circle(296,157,3,"#a6473d"),line(296,160,296,166,"#c0a27a",1)]
    elif index == 2:  # Workshop: heavy bench feet, wrench and metal shavings.
        a += [rect(98,145,8,22,"#282f2b","none",0),rect(211,145,8,22,"#282f2b","none",0),
              poly([(121,151),(143,146),(151,149),(130,155)],"#8b795b","#222a26",1),
              line(132,150,146,148,"#c5b28a",2),circle(157,158,2,"#b59a68"),
              circle(166,162,1,"#d1c09a"),circle(175,156,1,"#b59a68")]
    elif index == 3:  # Restroom: bucket, mop and broken tile fragments.
        a += [rect(257,145,19,22,"#4b5651","#131b19",2),rect(260,148,13,3,"#9aa59a","none",0),
              line(267,145,278,125,"#8d927e",2),line(278,125,283,121,"#a9b39e",2),
              poly([(38,165),(54,160),(65,165),(51,170)],"#687e78","none",0),
              line(44,165,59,163,"#b2c2b5",1)]
    elif index == 4:  # Public park: near-camera leaves, bench feet and gravel.
        a += [poly([(0,141),(17,136),(31,140),(22,146),(0,147)],"#293c2d","none",0),
              poly([(294,139),(309,134),(320,138),(320,148),(300,146)],"#26392c","none",0),
              rect(123,147,72,4,"#5a5140","none",0),rect(130,151,4,13,"#262f27","none",0),
              rect(183,151,4,13,"#262f27","none",0),
              circle(49,171,2,"#9a956c"),circle(64,167,1,"#b4a779"),circle(84,173,2,"#7f8860")]
    elif index == 5:  # Generator: fuel can, pressure hose and vibrating base.
        a += [rect(22,145,18,27,"#765536","#171d1a",2),rect(26,141,10,5,"#a18a62","none",0),
              rect(27,151,8,12,"#292e28","none",0),line(39,156,65,156,"#b18b5b",2),
              line(65,156,75,147,"#b18b5b",2),rect(122,151,76,5,"#151c1b","none",0),
              line(132,157,187,157,"#6e7466",1)]
    elif index == 6:  # Reception: queue post, brass bell and visitor cards.
        a += [rect(22,151,4,21,"#272f2b","none",0),circle(24,149,4,"#a48c63"),
              line(24,150,89,150,"#8b7857",2),rect(144,145,9,5,"#b69c70","#242a25",1),
              circle(148,143,3,"#d1bc8f"),rect(156,148,17,11,"#c0b08b","#333a33",1),
              line(160,151,169,151,"#6d6c5a",1)]
    elif index == 7:  # Archive: fallen folders and paper stacks.
        a += [poly([(18,153),(49,150),(60,155),(29,159)],"#76634a","#1b211e",1),
              poly([(22,149),(51,147),(58,151),(28,154)],"#b6a47f","#292e27",1),
              rect(248,148,34,8,"#8c785a","#252b26",1),line(253,151,275,151,"#d1bf98",1),
              rect(254,157,27,6,"#4d584f","#202723",1)]
    elif index == 8:  # Security: keyboard edge, CRT glow spill and cable loops.
        a += [rect(100,145,69,9,"#171f20","#090f11",1),
              *[rect(104+x*7,147,4,2,"#889185","none",0) for x in range(8)],
              line(168,151,187,162,"#171f20",2),line(187,162,206,160,"#171f20",2),
              circle(208,160,3,"#303a35"),circle(215,164,2,"#202a28")]
    elif index == 9:  # Cafeteria: tray, cutlery and chair legs.
        a += [rect(219,146,45,7,"#65513b","#191f1b",1),rect(224,143,34,3,"#b6a17b","none",0),
              line(230,144,230,151,"#ded0ad",1),line(239,144,239,151,"#ded0ad",1),
              line(223,153,220,170,"#252b27",2),line(260,153,263,170,"#252b27",2),
              circle(74,164,3,"#8f7657")]
    elif index == 10:  # Locker room: gym bag, shoes and a second bank of locker vents.
        a += [rect(17,58,27,62,"#39443e","#111918",2),rect(21,62,19,54,"#202a27","#697367",1),
              *[line(24,68+y*7,37,68+y*7,"#7c8477",1) for y in range(6)],
              poly([(145,151),(173,148),(190,155),(185,166),(151,166)],"#343a35","#121918",2),
              line(150,156,183,156,"#8c795a",1),rect(60,162,16,6,"#292b28","#111819",1)]
    elif index == 11:  # Infirmary: bed footboard, IV stand and monitor cable.
        a += [rect(20,141,99,5,"#b5b6a8","#303832",1),rect(25,146,5,21,"#353e3a","none",0),
              rect(109,146,5,21,"#353e3a","none",0),line(229,52,229,148,"#a6aa9d",2),
              circle(229,49,3,"#b9c3b4"),line(229,70,249,75,"#a5ad9e",1),
              line(250,75,250,142,"#293330",1)]
    elif index == 12:  # Loading bay: pallet corners, straps and wheel marks.
        a += [rect(26,149,77,8,"#6a543b","#1a211e",1),rect(31,157,6,9,"#252d29","none",0),
              rect(92,157,6,9,"#252d29","none",0),line(40,150,40,157,"#b69b6b",1),
              line(80,150,80,157,"#b69b6b",1),line(202,167,241,165,"#101716",2)]
    elif index == 13:  # Storage: tarp, torn carton and stacked wooden runners.
        a += [poly([(17,137),(51,132),(66,139),(55,153),(24,153)],"#4a5048","#151b19",1),
              line(21,140,57,147,"#899080",1),rect(244,148,51,7,"#594936","#151b19",1),
              rect(250,155,5,11,"#2b302b","none",0),rect(284,155,5,11,"#2b302b","none",0),
              poly([(126,160),(139,155),(151,159),(142,165)],"#b09b76","none",0)]
    elif index == 14:  # Service tunnel: floor cable tray and a leaking joint.
        a += [line(0,152,320,152,"#59645e",2),line(0,156,320,156,"#111918",2),
              line(36,160,87,160,"#a18a61",2),line(87,160,98,169,"#a18a61",2),
              circle(242,147,2,"#b3c2b4"),circle(245,155,1,"#b3c2b4"),
              rect(270,162,28,3,"#a34437","none",0)]
    else:  # Roof: HVAC base, rain channel and antenna cable.
        a += [rect(18,143,72,18,"#303b3b","#11191b",2),rect(23,147,62,10,"#202b2d","none",0),
              *[line(27+i*10,149,27+i*10,155,"#68777a",1) for i in range(6)],
              line(89,152,120,168,"#252e30",2),line(120,168,158,164,"#252e30",2),
              rect(266,145,33,8,"#4a4b40","#121819",1),circle(282,149,2,"#b64b3f")]
    return a

def high_detail(index, accent):
    """Add a second, authored 640x360 detail pass over the 2x room design."""
    parts = []
    wall_hi = ("#59615a", "#68675a", "#625b4f", "#626b64")[index % 4]
    wall_lo = ("#151d1d", "#1a2020", "#1c201d", "#182020")[index % 4]
    floor_hi = ("#756b58", "#6a685a", "#70624f", "#66706a")[index % 4]
    # Fine wall-panel seams, chipped paint and age streaks.
    for i in range(13):
        x = (i * 83 + index * 37 + 19) % 622 + 8
        y = 66 + (i * 47 + index * 23) % 166
        parts.append(line(x, y, x + 5 + (i % 5) * 3, y - (2 + i % 4), wall_hi, 0.7, 'opacity=".38"'))
        if i % 3 == 0:
            parts.append(rect(x + 7, y + 3, 1 + i % 3, 1, wall_lo, "none", 0, 'opacity=".62"'))
    # Fine floor joints and scuffs at the larger logical resolution.
    for i in range(19):
        x = (i * 59 + index * 31) % 636
        y = 270 + (i * 17 + index * 11) % 82
        parts.append(line(x, y, min(639, x + 8 + (i % 6) * 4), y - (1 + i % 3), floor_hi, 0.65, 'opacity=".34"'))
    # Hardware screws and edge glints on wall-mounted equipment.
    for i in range(10):
        x = 18 + (i * 67 + index * 13) % 604
        y = 52 + (i * 29 + index * 7) % 192
        parts.append(circle(x, y, 1.15, accent, "none", 0))
        parts.append(circle(x, y, 0.45, "#e1d4b8", "none", 0))
    if index in (0, 8, 10, 11, 13, 20):
        for x in (34, 606):
            parts.append(line(x, 58, x, 246, "#9a9076", 0.8, 'opacity=".28"'))
            for y in (70, 118, 166, 214):
                parts.append(rect(x - 2, y, 4, 2, "#b49b70", "none", 0, 'opacity=".42"'))
    elif index in (4, 15, 16, 17, 18):
        for i in range(12):
            x = (i * 53 + index * 17) % 628 + 4
            y = 258 + (i * 19) % 94
            parts.append(line(x, y, x + 3, y - 2, "#9a927a", 0.8, 'opacity=".36"'))
    else:
        for i in range(8):
            x = (i * 71 + index * 29) % 624 + 8
            y = 82 + (i * 31) % 146
            parts.append(line(x, y, x + 2, y + 5, "#a18b68", 0.7, 'opacity=".25"'))
    # Secondary horror-detail pass: exposed conduits, damaged fixtures,
    # loose hardware, warning lamps and small environmental storytelling clues.
    for i in range(7):
        x = (index * 71 + i * 89 + 17) % 594 + 12
        y = 62 + (i * 31 + index * 13) % 178
        parts.append(rect(x, y, 2 + i % 3, 1, wall_lo, "none", 0, 'opacity=".72"'))
        if i % 2 == 0:
            parts.append(line(x - 3, y + 3, x + 5, y + 1, wall_hi, 0.8, 'opacity=".32"'))
    # Cable trays and hanging leads are concentrated in service-heavy rooms.
    if index in (1, 2, 5, 7, 8, 12, 13, 14, 19, 20, 21):
        parts += [
            line(18, 54, 622, 54, "#111819", 4, 'opacity=".85"'),
            line(18, 52, 622, 52, "#7b806f", 1, 'opacity=".46"'),
            line(94, 54, 94, 73, "#171e1d", 3),
            line(94, 73, 105, 82, "#171e1d", 2),
            line(105, 82, 105, 99, accent, 1.4, 'opacity=".62"'),
            rect(84, 48, 20, 8, "#252e2b", "#0c1213", 1),
            rect(86, 50, 16, 3, accent, "none", 0, 'opacity=".55"'),
        ]
        for x in (74, 214, 354, 494):
            parts.append(rect(x, 47, 3, 12, "#8b8068", "#111819", 0.7))
    # Damaged panels and cracked safety glass: each room gets a different pattern.
    if index in (3, 7, 8, 11, 13, 14, 20, 21):
        cx = 82 + (index * 37) % 470
        cy = 104 + (index * 19) % 86
        parts += [
            line(cx, cy, cx + 9, cy + 12, "#b7ad91", 0.9, 'opacity=".48"'),
            line(cx + 9, cy + 12, cx + 4, cy + 23, "#b7ad91", 0.8, 'opacity=".42"'),
            line(cx + 9, cy + 12, cx + 20, cy + 16, "#b7ad91", 0.8, 'opacity=".42"'),
            line(cx + 4, cy + 23, cx - 4, cy + 31, "#b7ad91", 0.7, 'opacity=".34"'),
            rect(cx + 23, cy + 4, 5, 2, "#7c4a3e", "none", 0, 'opacity=".42"'),
        ]
    # A few broken fixture fragments sit on the foreground floor, not as random noise.
    for i in range(5):
        x = (index * 43 + i * 113 + 31) % 612 + 4
        y = 300 + (i * 11 + index * 7) % 47
        parts.append(poly([(x, y), (x + 5 + i % 4, y - 2), (x + 10, y + 1), (x + 3, y + 3)],
                          "#4b5048", "#171e1d", 0.6))
    # Room-specific emergency/service indicators provide readable focal pixels.
    if index in (0, 1, 5, 8, 12, 14, 20):
        label = {0: "ПИТАНИЕ", 1: "ВЫХОД", 5: "ГЕНЕРАТОР", 8: "КАМЕРЫ", 12: "ПОГРУЗКА", 14: "СЕРВИС", 20: "H-01"}[index]
        lx = 462 if index % 2 == 0 else 24
        parts += [
            rect(lx, 286, 151, 20, "#121a1b", "#687064", 1),
            rect(lx + 4, 290, 7, 11, accent, "#111819", 0.7),
            circle(lx + 7, 295, 1.5, "#e0c58f", "none", 0),
            wall_text(lx + 17, 299, label, 5, "#d8c8a7"),
            circle(lx + 140, 296, 2, "#9a3c31" if index in (5, 8, 14, 20) else "#879b7e", "none", 0),
        ]
    return "".join(parts)


def build_expansion(index, name):
    """Detailed 320x180 plates for the morning city and two restricted back rooms."""
    palettes = {
        16: ("#3c4748", "#353b36", "#7d7765", "#c5a879"),
        17: ("#51483f", "#3c3933", "#9a8060", "#d0b98e"),
        18: ("#51483d", "#393b35", "#a08059", "#d8bd8d"),
        19: ("#30393a", "#343a36", "#786d59", "#b39a70"),
        20: ("#292f30", "#302f2b", "#765b42", "#c19a62"),
        21: ("#282c29", "#302d28", "#6a5945", "#b58b5e"),
    }
    wall, floor, trim, accent = palettes[index]
    a = base(index, wall, floor, trim, accent)
    if index == 16:  # Old town street
        a += [poly([(0,110),(320,99),(320,180),(0,180)],"#45453d","none",0),
              rect(8,49,82,62,"#685a49","#171f20",2), rect(15,57,68,31,"#263c40","#11191a",2),
              rect(18,60,62,24,"#84938b","none",0), line(49,58,49,88,"#283331",2),
              rect(110,44,98,70,"#79624b","#171f20",2), rect(118,54,82,38,"#263b3b","#111819",2),
              rect(122,58,74,30,"#8d9c8d","none",0), rect(127,96,63,18,"#514335","#161d1b",2),
              rect(229,53,78,59,"#5a5145","#151c1c",2), rect(236,62,64,28,"#233638","#111819",2),
              rect(239,65,58,22,"#9c9b82","none",0),
              *[line(x,29,x+35,48,"#202a2a",2) for x in (4,95,190,278)],
              *[rect(x,116,3,33,"#222c29","none",0) for x in (34,286)],
              rect(135,36,52,9,"#202b2a","#9a8866",1), wall_text(141,43,"СТАРЫЙ ГОРОД",4,"#e1d1b1"),
              rect(16,91,36,13,"#8c704e","#1a211e",1), wall_text(20,100,"ПЕКАРНЯ",4,"#e9d8b8"),
              rect(240,41,57,11,"#293633","#a38b67",1), wall_text(245,49,"ОСТАНОВКА",4,"#e4d3b1"),
              *[line(x,153,x+18,180,"#77715d",1) for x in range(0,320,38)]]
    elif index == 17:  # Ivan's home
        a += [rect(18,42,110,75,"#3b3d38","#171e1c",2), rect(24,48,98,63,"#6e7468","#202725",1),
              rect(30,54,86,48,"#82918a","none",0), line(73,54,73,102,"#28312e",2),
              rect(144,48,69,67,"#5a4838","#171d1b",2), rect(150,54,57,56,"#c0ad89","#272b25",1),
              rect(157,61,43,35,"#8b795f","none",0), rect(163,66,31,23,"#d4c7a6","none",0),
              rect(229,57,69,58,"#343d3a","#111918",2),
              *[line(240,70+i*7,286,70+i*7,"#b09a73",1) for i in range(5)],
              rect(30,113,88,10,"#6b5945","#1a211e",1), rect(39,123,5,15,"#302e27","none",0),
              rect(106,123,5,15,"#302e27","none",0), rect(155,113,50,5,"#6c5841","none",0),
              rect(161,106,38,7,"#b7a583","#222823",1), circle(180,103,3,"#a58a61"),
              rect(18,34,72,10,"#27332f","#aa9671",1), wall_text(24,41,"КВАРТИРА 14",4,"#e5d6b8"),
              rect(235,38,52,12,"#292f2d","#9b8765",1), wall_text(240,46,"СЕМЬЯ",4,"#e5d6b8"),
              poly([(20,147),(96,143),(113,153),(35,158)],"#4b4035","#171d1a",1)]
    elif index == 18:  # Cafe "At the Lighthouse"
        a += [rect(0,34,320,94,"#665844","none",0), rect(18,44,284,78,"#3d4138","#161e1c",2),
              rect(27,51,105,58,"#233b3b","#121a1a",2), rect(33,57,93,45,"#a4a28a","none",0),
              line(79,57,79,103,"#26312d",2), rect(188,51,103,58,"#233a39","#121a1a",2),
              rect(194,57,91,45,"#9d9a80","none",0), line(239,57,239,103,"#26312d",2),
              rect(108,86,111,28,"#594532","#171d1a",2), rect(116,80,95,9,"#9b7952","#282b25",1),
              rect(38,113,59,6,"#6a543b","none",0), rect(47,119,5,17,"#302e27","none",0),
              rect(83,119,5,17,"#302e27","none",0), rect(225,113,58,6,"#6a543b","none",0),
              rect(233,119,5,17,"#302e27","none",0), rect(270,119,5,17,"#302e27","none",0),
              rect(132,47,54,8,"#283633","#c4a575",1), wall_text(138,53,"У МАЯКА",5,"#e5d4b0"),
              *[circle(x,70,3,"#e2c58a","none",0) for x in (47,112,208,275)]]
    elif index == 19:  # Spare parts store and endoskeleton racks
        for x in (12,92,216,296):
            a += [rect(x,42,5,88,"#857b65","#151c1b",1), rect(x+3,52,66,4,"#9b8967","none",0),
                  rect(x+3,83,66,4,"#9b8967","none",0), rect(x+3,113,66,4,"#9b8967","none",0)]
        for x,y,label in ((22,61,"E-02"),(102,61,"E-04"),(226,61,"H-01"),(22,92,"ARM"),(226,92,"HEAD")):
            a += [rect(x,y,49,19,"#514b3e","#171e1c",1), rect(x+4,y+4,41,11,"#9b8866","none",0),
                  wall_text(x+9,y+12,label,5,"#202823")]
        for x in (143,183):
            a += [circle(x,54,10,"#9b9b86","#1a211f",2), circle(x-3,52,2,"#111918","none",0),
                  circle(x+3,52,2,"#111918","none",0), line(x,64,x,103,"#a9a28d",4),
                  line(x,72,x-13,84,"#8f9687",3), line(x,72,x+13,84,"#8f9687",3),
                  line(x,103,x-9,123,"#8e9587",3), line(x,103,x+9,123,"#8e9587",3)]
        a += [rect(121,132,84,7,"#494337","#141b19",1), wall_text(126,127,"РАЗОБРАННЫЕ УЗЛЫ",4,"#d5c4a2")]
    elif index == 20:  # Springlock chamber
        a += [rect(18,42,284,82,"#202726","#101718",2), rect(24,48,272,70,"#3b4039","#73705f",1),
              rect(110,48,100,77,"#292d29","#111817",2), rect(120,54,80,63,"#59432f","#171d1a",2),
              circle(160,62,20,"#7a5a3c","#1a211c",2), circle(146,49,8,"#805f3f","#1a211c",2),
              circle(174,49,8,"#805f3f","#1a211c",2), rect(145,72,30,44,"#6c5038","#171d1a",2),
              rect(151,79,18,26,"#b08a58","#252922",1),
              *[line(146,79+i*9,151,82+i*9,"#c6ad7d",2) for i in range(4)],
              *[line(169,82+i*9,174,79+i*9,"#c6ad7d",2) for i in range(4)],
              rect(35,58,50,43,"#1b2827","#8e8063",2), circle(60,79,15,"#202d2a","#b69c70",2),
              line(60,64,60,94,"#a58c62",2), line(45,79,75,79,"#a58c62",2),
              rect(235,57,48,46,"#1c2826","#8e8063",2), circle(259,80,15,"#202d2a","#b69c70",2),
              line(259,65,259,95,"#a58c62",2), line(244,80,274,80,"#a58c62",2),
              rect(16,35,97,10,"#211e1a","#a28b67",1), wall_text(22,42,"ПРОЦЕДУРА H-01",4,"#e1c79a"),
              rect(214,35,90,10,"#3b2823","#a85f4c",1), wall_text(220,42,"НЕ ВХОДИТЬ",4,"#e6c6a9"),
              *[line(x,126,x,143,"#8a775a",3) for x in (122,198)],
              rect(116,142,88,5,"#8c7655","none",0)]
    else:  # Original Hopper toy shop, abandoned before the company was founded.
        a += [rect(0,34,320,94,"#302f2a","none",0),
              poly([(0,38),(320,38),(300,56),(20,56)],"#514333","#171d1b",2),
              rect(18,58,86,56,"#182322","#111918",2),rect(23,63,76,45,"#53615a","#1b2522",1),
              line(25,65,95,105,"#b3a78a",2),line(94,64,43,107,"#b3a78a",2),
              rect(199,66,103,10,"#594532","#171d1a",2),rect(205,76,91,5,"#282a25","none",0),
              rect(214,54,24,12,"#705039","#171d1a",1),rect(219,50,14,6,"#a17a4e","none",0),
              # A little wind-up bear abandoned beside the display window.
              circle(69,120,9,"#a47b4d","#171c19",2),circle(61,112,4,"#a47b4d"),circle(77,112,4,"#a47b4d"),
              rect(63,120,12,10,"#79573c","#171c19",1),circle(65,118,1,"#171c19","none",0),circle(73,118,1,"#171c19","none",0),
              rect(116,119,12,10,"#9d5b48","#171c19",1),rect(131,115,10,14,"#c0a36f","#171c19",1),
              rect(149,120,9,9,"#687e77","#171c19",1),circle(177,115,4,"#c4a98a"),rect(173,119,8,11,"#806b8a","none",0),
              # Loose papers, a torn ledger and a child's drawing.
              poly([(238,105),(268,105),(266,124),(240,123)],"#c9bea0","#292a24",1),
              *[line(243,y,261,y,"#6f6859",1) for y in (111,115,119)],
              poly([(278,108),(298,108),(295,124),(280,122)],"#b8aa8a","#292a24",1),
              line(280,111,294,120,"#9a5c4c",1),
              # Old blood is a dried trace, not a graphic splash.
              rect(32,145,22,3,"#4b211f","none",0),rect(43,149,10,2,"#6b3029","none",0),
              circle(59,147,2,"#542421","none",0),
              rect(16,35,132,10,"#1b2522","#a28b67",1),wall_text(22,42,"МАГАЗИН ХОППЕРА",4,"#e1c79a"),
              rect(222,35,81,10,"#392d25","#a85f4c",1),wall_text(228,42,"ЗАКРЫТО",4,"#e6c6a9"),
              rect(18,132,284,2,"#111817","none",0)]
    a += [rect(10,34,108,11,"#1c2725","#9c8966",1), wall_text(16,42,name.upper().replace("_"," "),4,"#e1d1b1"),
          rect(0,128,320,3,"#111718","none",0,'opacity=".7"')]
    for i in range(52):
        x=(i*47+index*13)%318
        y=134+(i*23+index*7)%44
        a.append(rect(x,y,1+(i%3),1,"#0a1010","none",0,'opacity=".48"'))
    def flatten(items):
        for item in items:
            if isinstance(item, (list, tuple)):
                yield from flatten(item)
            else:
                yield item
    a = list(flatten(a))
    glow = {16:"#a9b9aa",17:"#c2a983",18:"#e0b77a",19:"#9da99c",20:"#b17c55",21:"#9a7757"}[index]
    detail = high_detail(index, "#b49b70")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 640 360">
<defs>
 <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#020607" stop-opacity=".30"/><stop offset=".48" stop-color="#101719" stop-opacity="0"/><stop offset="1" stop-color="#020506" stop-opacity=".46"/></linearGradient>
 <radialGradient id="lamp"><stop offset="0" stop-color="{glow}" stop-opacity=".18"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>
 <radialGradient id="roomGlow"><stop offset="0" stop-color="{glow}" stop-opacity=".19"/><stop offset="1" stop-color="#05090b" stop-opacity="0"/></radialGradient>
</defs>
<g shape-rendering="crispEdges" transform="scale(2)">{"".join(a)}</g>
<g transform="scale(2)"><ellipse cx="160" cy="73" rx="120" ry="78" fill="url(#lamp)"/><ellipse cx="160" cy="84" rx="150" ry="94" fill="url(#roomGlow)"/><rect width="320" height="180" fill="url(#shade)"/></g>
{detail}
</svg>'''

def build(index, name):
    if index >= 16:
        return build_expansion(index, name)
    palettes=[
      ("#2c3433","#353b36","#6e6759","#a48d69"),("#252e30","#303431","#777363","#a18d6a"),
      ("#34312c","#3c3931","#6c5841","#b18b5d"),("#353d3a","#343a36","#8b8b7b","#c0b69d"),
      ("#1b2926","#34382f","#59634d","#b08d5b"),("#272c2a","#34332d","#615846","#c18a4d"),
      ("#303736","#3a3b34","#77684e","#c0a475"),("#2d3431","#343831","#78654c","#ad966c"),
      ("#222e30","#303735","#64746d","#8fb2a3"),("#343632","#3a3830","#76634a","#b69a70"),
      ("#293334","#343a37","#66716c","#b7a17b"),("#353a37","#363a35","#8c9188","#c2b9a2"),
      ("#333a3a","#393a34","#6b6557","#c19a67"),("#2d3432","#373a34","#72634d","#b89c70"),
      ("#202a2d","#303633","#515c59","#a98b5e"),("#202a30","#343831","#5c625b","#b1a17f")]
    wall,floor,trim,accent=palettes[index]
    a=base(index,wall,floor,trim,accent)
    # Room-specific architecture and unmistakable focal props.
    if index==0: # security office
        a += [rect(0,43,65,80,"#11191b","#080d0e",2),rect(255,43,65,80,"#11191b","#080d0e",2)]
        a += [rect(4,48,57,71,"#202a2a","#68716a",1),rect(259,48,57,71,"#202a2a","#68716a",1)]
        for y in range(53,118,8):
            a += [line(5,y,60,y,"#58615a",1),line(260,y,315,y,"#58615a",1)]
        a += desk(82,101,156,"#514335")
        for i in range(5): a += monitor(105+i*22,67,19,27,"#142b2e","#75a79a")
        a += [rect(24,85,32,19,"#313b39","#111719",2),rect(26,88,28,13,"#5c4d39","none",0)]
        a += [rect(266,85,32,19,"#313b39","#111719",2),rect(269,88,26,13,"#5c4d39","none",0)]
        a += [rect(142,57,36,3,"#8c7c61","none",0),rect(148,52,24,4,"#b7a27b","none",0)]
        a += [rect(15,35,48,3,"#a28b64","none",0),rect(257,35,48,3,"#a28b64","none",0)]
        a += [rect(190,40,52,20,"#222b2b","#101719",1),line(196,45,235,45,"#a08b65",1)]
    elif index==1: # corridor perspective
        a += [poly([(0,34),(320,34),(248,128),(72,128)],"#293331","#101719",2)]
        for x in (34,94,226,286):
            a += [rect(x-18,49,36,72,"#0e1517","#7a725f",2),rect(x-14,53,28,64,"#424c46","#151b1b",1)]
            a += [rect(x-3,81,3,4,"#b89a68","none",0),rect(x-13,58,26,2,"#8a8b7a","none",0)]
        a += [line(160,34,160,126,"#101819",2),line(0,126,320,126,"#11191a",2)]
        a += [rect(130,53,60,67,"#101719","#0a0f10",2),rect(135,58,50,59,"#35403b","#7c745f",1)]
        a += [rect(145,66,30,51,"#121a1c","none",0),rect(147,68,26,2,"#a08c68","none",0)]
        a += [line(12,40,72,128,"#687169",1),line(308,40,248,128,"#687169",1)]
    elif index==2: # workshop
        a += shelf(20,46,74,78)+shelf(226,43,75,82)
        a += desk(96,100,132,"#51412f")
        a += [rect(105,65,111,34,"#202a29","#111718",2),line(108,70,212,70,"#9b835e",2)]
        for i in range(7):
            x=112+i*14
            a += [rect(x,74,3,18,"#a58a61","none",0),rect(x-3,88,9,3,"#252b28","none",0)]
        a += [rect(42,95,28,26,"#4c514a","#151a19",2),rect(47,99,18,16,"#1a2424","none",0)]
        a += [circle(159,92,10,"#8b6a43"),circle(159,92,5,"#262b28")]
        a += [rect(260,97,16,28,"#4d5147","#141a19",1),rect(264,91,8,7,"#a17a4e","none",0)]
    elif index==3: # restroom
        for x in (30,112,194):
            a += [rect(x,49,70,62,"#111819","#a6a99b",2),rect(x+5,54,60,52,"#626e69","#202827",1)]
            a += [line(x+8,58,x+62,58,"#a9b0a5",1),line(x+10,100,x+60,100,"#424b48",2)]
        a += [desk(36,113,248,"#5b5344")]
        for x in (72,160,248):
            a += [rect(x-18,91,36,16,"#b9b9aa","#666e69",2),rect(x-13,94,26,10,"#6e7771","none",0)]
            a += [line(x,88,x,78,"#b3b8ad",2),circle(x,77,3,"#aab4ae")]
        a += [rect(8,41,20,72,"#252d2c","#111819",2),rect(292,41,20,72,"#252d2c","#111819",2)]
    elif index==4: # separate public park
        a += [rect(0,34,320,96,"#172a27","none",0),poly([(0,117),(320,101),(320,180),(0,180)],"#343a2e","none",0)]
        for x,y in ((24,68),(74,55),(258,62),(302,76)):
            a += [rect(x,y+18,7,47,"#282a22","none",0)]
            for dx,dy,r in ((0,0,20),(-13,9,14),(13,8,15),(0,-10,14)):
                a.append(circle(x+dx,y+dy,r,"#30493a","#17241e",2))
        a += [rect(118,105,90,9,"#514735","#111716",2),rect(124,96,78,10,"#80694a","#1a211e",2)]
        for x in (132,196): a += [rect(x,112,5,21,"#242b25","none",0)]
        a += [rect(22,120,4,36,"#171e1c","none",0),rect(18,112,12,10,"#a38b5d","none",0)]
        a += [line(0,139,320,126,"#5d604a",2),line(0,151,320,137,"#272f27",2)]
        a += [rect(0,34,320,3,"#111b19","none",0)]
    elif index==5: # remote generator shed
        a += [poly([(18,45),(160,28),(302,45),(302,130),(18,130)],"#242b29","#101719",2)]
        a += [poly([(18,45),(160,20),(302,45),(286,57),(160,34),(34,57)],"#4b4940","#141a19",2)]
        a += [rect(68,78,184,47,"#252c29","#111718",2),rect(74,83,172,35,"#444c44","#111819",1)]
        a += [circle(160,100,22,"#202522","#0c1213",3),circle(160,100,14,"#997448","#1b211f",2),circle(160,100,5,"#222a28")]
        for x in (89,231):
            a += [rect(x,63,12,44,"#202726","#111718",2),line(x+3,70,x+9,99,"#9a805b",2)]
        a += [rect(25,92,32,31,"#303a35","#101719",2),rect(28,96,26,7,"#9b7447","none",0)]
        a += [rect(264,87,30,38,"#343c37","#101719",2),rect(268,91,22,29,"#1a2625","none",0)]
    elif index==6: # reception
        a += [rect(16,44,288,78,"#252e2d","#101719",2),rect(22,50,276,66,"#3b4540","#69736a",1)]
        a += [rect(42,57,88,53,"#101819","#8c8269",2),rect(48,63,76,41,"#222f30","none",0)]
        a += [rect(184,53,96,55,"#172021","#101719",2)]
        for x in range(194,272,18): a += [line(x,60,x,102,"#657066",1)]
        a += desk(64,104,192,"#62513b")
        a += monitor(120,65,55,33,"#132b2c","#9ab3a0")
        a += [rect(24,36,70,3,"#b49a6c","none",0),line(24,39,94,39,"#4c5149",1)]
        a += [circle(281,100,7,"#4e634b"),rect(276,104,11,13,"#66533d","none",0)]
    elif index==7: # archive
        a += shelf(12,40,70,86)+shelf(92,40,62,86)+shelf(166,40,62,86)+shelf(238,40,70,86)
        a += [rect(103,112,114,10,"#4e4335","#151918",1)]
        for x in (116,142,168,194): a += [rect(x,97,18,15,"#71614a","#202624",1)]
        a += [rect(142,55,38,28,"#1b2625","#080d0e",2),line(148,61,173,61,"#b39a70",1)]
    elif index==8: # security station
        a += [rect(12,39,296,82,"#11191b","#080d0f",2)]
        for i in range(5):
            x=20+i*58
            a += monitor(x,48,52,39,("#1a3332","#243b3a","#182d31","#30423c","#1a2a2a")[i],"#8ab5a1")
            a += [rect(x+7,91,38,3,"#4b5650","none",0)]
        a += desk(30,104,260,"#4d4438")
        a += [rect(140,72,38,26,"#101719","#657268",2),circle(159,84,4,"#a17c50")]
    elif index==9: # cafeteria
        for x in (24,198):
            a += desk(x,91,98,"#64513b")
            for lx in (x+10,x+82): a += [rect(lx,104,6,25,"#252c29","none",0)]
            for k in range(3): a += [rect(x+12+k*25,82,18,7,"#a69b83","#262c28",1)]
        a += [rect(119,54,82,47,"#1d2928","#101718",2),rect(125,60,70,35,"#3d4c43","#121919",1)]
        for x in (137,160,183): a += [rect(x,68,13,16,"#c0b69b","#4b5148",1)]
        a += [rect(12,44,42,38,"#202927","#101718",2),rect(17,49,32,28,"#78694f","none",0)]
    elif index==10: # lockers
        for x in range(12,310,38):
            a += cabinet(x,47,31,79,"#252f31","#58625d","#b69b70")
            a += [rect(x+5,54,21,3,"#1b2425","none",0),line(x+6,91,x+24,91,"#7d867b",1)]
        a += [rect(0,40,320,4,"#7a7464","none",0),rect(130,35,60,3,"#b29b73","none",0)]
    elif index==11: # infirmary
        a += [rect(38,76,126,34,"#b3b3a7","#4b5550",2),rect(44,68,116,14,"#d4d0c0","#6c746c",2)]
        a += [rect(44,108,8,20,"#333c39","none",0),rect(150,108,8,20,"#333c39","none",0)]
        a += [rect(208,45,74,78,"#222d2b","#101718",2),rect(214,51,62,67,"#4d5c55","#1b2422",1)]
        a += [rect(231,61,28,45,"#b5b7a9","#68736a",1),line(245,66,245,101,"#9b3e34",4),line(232,83,258,83,"#9b3e34",4)]
        a += [rect(58,55,54,10,"#a7a995","#303a35",1),circle(84,60,3,"#8e3d35")]
    elif index==12: # loading bay
        a += [rect(28,39,264,83,"#101718","#657069",2),rect(38,47,244,72,"#4b5148","#151b1a",2)]
        for y in range(52,116,9): a += [line(40,y,280,y,"#252d2a",2)]
        a += [rect(39,93,65,31,"#66533d","#151a18",2),rect(46,84,51,11,"#92744e","#171c19",1)]
        a += [rect(222,83,56,40,"#3e4943","#151a18",2),rect(230,88,40,28,"#746048","#1c211e",1)]
        a += [circle(62,130,9,"#161d1b"),circle(246,130,9,"#161d1b")]
    elif index==13: # storage
        for y in (48,78,108):
            a += [rect(16,y,288,4,"#778071","none",0)]
            for x in range(24,294,43):
                a += [rect(x,y-20,34,18,("#67533d","#4c5a51","#8a775b")[(x//43+y//30)%3],"#1a211f",1)]
                a += [line(x+4,y-16,x+29,y-16,"#b19b73",1)]
        a += [rect(126,115,68,12,"#4e4437","#151a18",1)]
    elif index==14: # service tunnel
        a += [poly([(0,34),(320,34),(270,128),(50,128)],"#202b2e","#101719",2)]
        for x in (30,70,250,290):
            a += [line(x,36,x+(160-x)*.18,127,"#67706a",5),line(x+5,36,x+5+(160-x)*.18,127,"#252e2f",2)]
        for y in (52,68,86):
            a += [line(0,y,320,y,"#59645e",3),line(0,y+3,320,y+3,"#11191b",1)]
        a += [rect(122,69,76,55,"#131c1e","#657069",2),circle(160,96,20,"#303a37","#0b1113",3)]
        for i in range(4):
            a += [rect(155+i*3,80,2,32,"#8e805e","none",0)]
    elif index==15: # roof
        a += [rect(0,34,320,92,"#19282e","none",0),poly([(0,124),(320,112),(320,180),(0,180)],"#343a35","none",0)]
        for x,h in ((38,52),(96,36),(226,49),(282,60)):
            a += [rect(x,124-h,5,h,"#242d2e","#101719",1),rect(x-5,124-h,15,4,"#69716a","none",0)]
        a += [rect(136,67,48,59,"#202a2b","#101719",2),rect(142,73,36,48,"#46534d","#111819",1)]
        a += [line(160,73,160,34,"#a29a7d",2),line(147,47,173,47,"#a29a7d",2)]
        a += [circle(160,34,3,"#b6a17b"),line(0,128,320,128,"#7e7b6a",2)]
    # Secondary storytelling dressing: small, readable silhouettes and wear marks
    # create foreground/background separation without covering the investigation hotspot.
    if index == 0:  # Office: personal workstation clutter and a tired employee corner.
        a += [rect(12,104,48,18,"#252b29","#111718",1),rect(16,108,40,10,"#6b604b","none",0),
              rect(20,109,14,7,"#b7aa8d","#333a35",1),line(22,112,31,112,"#4d5148",1),
              rect(265,104,38,19,"#202725","#0e1415",1),rect(270,99,27,6,"#8d7754","none",0),
              circle(284,96,3,"#b18c5a"),line(284,93,284,89,"#b18c5a",1)]
        for k in range(5):
            a += [line(18+k*8,132,22+k*8,139,"#6b6656",1),rect(18+k*8,139,3,1,"#b39a70","none",0)]
    elif index == 1:  # Corridor: ceiling conduit, wall lamps, floor dirt.
        for x in (18,82,238,302):
            a += [rect(x,30,3,10,"#7d806e","none",0),rect(x-3,39,9,2,"#b8a47c","none",0),
                  rect(x-2,42,7,15,"#26312e","#0c1213",1),rect(x,45,3,8,"#a18a62","none",0, 'opacity=".55"')]
        for x in range(24,310,36):
            a += [line(x,153,x+7,155,"#81745c",1),rect(x+11,166,2,1,"#a08b69","none",0)]
    elif index == 2:  # Workshop: hanging tools, parts bins and cable runs.
        for k in range(5):
            x=22+k*13
            a += [line(x,39,x,52+(k%2)*5,"#9a8968",1),rect(x-3,51+(k%2)*5,6,3,"#687269","#111817",1)]
        for x in (18,286):
            a += [rect(x,111,18,12,"#4b5048","#111819",1),rect(x+3,114,12,2,"#a18a62","none",0),
                  circle(x+9,108,2,"#b58a54")]
        a += [line(94,59,105,66,"#a17f52",2),line(105,66,111,59,"#a17f52",2),
              rect(205,119,24,5,"#222a28","none",0)]
    elif index == 3:  # Restroom: cracked tiles, paper dispenser, wet floor.
        for x in (18,102,218,302):
            a += [rect(x,57,9,18,"#777d72","#252e2b",1),rect(x+2,60,5,12,"#c0b9a2","none",0),
                  line(x+3,63,x+6,63,"#6a7168",1)]
        a += [poly([(20,145),(45,141),(63,146),(49,151),(25,151)],"#6b8279","none",0),
              line(31,148,51,145,"#a7b6a4",1),rect(275,137,19,3,"#252c29","none",0)]
    elif index == 4:  # Public park: municipal litter bin, path stones and distant lamps.
        a += [rect(18,105,16,29,"#4b5948","#18231e",2),rect(15,102,22,5,"#85846a","#17211d",1),
              rect(22,112,8,2,"#b2a57f","none",0),line(22,119,30,119,"#26352b",1),
              circle(90,119,2,"#c1aa75"),circle(99,125,1,"#b7a16d"),
              line(0,164,320,151,"#697052",2),line(0,169,320,157,"#252f28",1)]
        for x in (48,272):
            a += [rect(x,74,3,35,"#272d25","none",0),rect(x-4,69,11,6,"#8c896c","#202820",1),
                  circle(x+1,67,4,"#d4c08a","#333c2f",1)]
    elif index == 5:  # Generator room: fuel hose, warning placards, vent slats.
        for k in range(6):
            a += [line(28,48+k*4,68,48+k*4,"#6e7466",1)]
        a += [rect(18,65,35,18,"#7c3d31","#171c19",1),rect(22,69,27,10,"#252a25","none",0),
              line(26,74,44,74,"#d1a16c",1),circle(279,58,8,"#3e4941","#111819",2),
              line(279,58,279,48,"#a68a60",2),line(279,58,287,64,"#a68a60",2),
              line(251,119,266,126,"#a17b4e",2),line(266,126,280,119,"#a17b4e",2)]
    elif index == 6:  # Reception: visitor log, pen cup, queue barrier.
        a += [rect(20,112,36,13,"#574936","#111819",1),rect(23,108,30,7,"#d0c4a4","#343a34",1),
              line(26,111,47,111,"#57594e",1),line(26,114,43,114,"#57594e",1),
              rect(269,93,9,18,"#333d39","#111819",1),rect(271,89,5,6,"#9c8057","none",0),
              line(24,132,24,148,"#81775f",2),line(24,132,76,132,"#81775f",2),
              line(76,132,76,148,"#81775f",2)]
    elif index == 7:  # Archive: boxes, loose folders, labels and paper edges.
        for k in range(4):
            x=18+k*74
            a += [rect(x,117,24,8,"#65543f","#171d1a",1),rect(x+3,119,18,2,"#b19b73","none",0),
                  rect(x+29,109,11,15,"#8b795a","#252b27",1),line(x+31,113,x+38,113,"#d0c09c",1)]
        a += [line(84,46,93,43,"#b6a27b",1),line(93,43,101,46,"#b6a27b",1),
              rect(221,51,10,20,"#6e5d45","#202724",1)]
    elif index == 8:  # Security: chair, coffee, cable bundle.
        a += [rect(18,113,36,13,"#252c2a","#111819",1),rect(24,126,5,12,"#3a4039","none",0),
              rect(45,126,5,12,"#3a4039","none",0),rect(275,111,17,12,"#534536","#171d1a",1),
              rect(279,107,9,5,"#b4a07a","none",0),circle(283,106,2,"#302b25"),
              line(70,126,92,139,"#171f1e",2),line(92,139,114,135,"#171f1e",2)]
    elif index == 9:  # Cafeteria: tray return, vending machine glow, abandoned chair.
        a += [rect(15,54,31,61,"#26302c","#111819",2),rect(19,59,23,36,"#11191a","#758072",1),
              rect(22,64,17,23,"#6c795f","none",0),rect(21,101,18,7,"#8c7958","none",0),
              rect(265,113,30,6,"#5a4937","#171d1a",1),line(271,119,271,137,"#242b27",2),
              line(289,119,289,137,"#242b27",2),circle(275,99,3,"#c3a16b", "none",0)]
    elif index == 10:  # Locker room: bench, shoes, scattered clothing.
        a += [rect(18,111,94,8,"#6b5942","#171d1a",1),rect(24,119,5,16,"#302f28","none",0),
              rect(101,119,5,16,"#302f28","none",0),rect(36,126,12,6,"#242a27","#111819",1),
              rect(53,125,13,7,"#3b3029","#111819",1),rect(270,110,27,15,"#3c4640","#141b19",1)]
    elif index == 11:  # Infirmary: medicine cart, hanging curtain, clinical light.
        a += [rect(180,101,34,25,"#72786d","#1a211e",1),rect(184,105,26,6,"#d0c7ae","none",0),
              rect(185,114,8,8,"#a58a61","#343a34",1),rect(197,114,9,8,"#7b9a88","#343a34",1),
              line(176,126,218,126,"#252d29",2),line(181,126,181,137,"#252d29",2),
              line(212,126,212,137,"#252d29",2),line(232,40,232,60,"#b8b39e",1),
              rect(224,59,16,2,"#d8d1b8","none",0)]
    elif index == 12:  # Loading bay: pallet jack, shipping labels and floor stripes.
        a += [rect(12,118,62,7,"#6c5840","#151b19",1),rect(18,125,5,8,"#282f2b","none",0),
              rect(64,125,5,8,"#282f2b","none",0),line(72,120,88,103,"#a38c64",2),
              line(88,103,88,119,"#a38c64",2),rect(245,45,49,10,"#4a5149","#151b19",1),
              line(250,49,288,49,"#c0ad85",1)]
        for x in range(12,320,28):
            a.append(poly([(x,174),(x+8,174),(x+17,180),(x+9,180)],"#b3945f","#111819",0))
    elif index == 13:  # Storage: stacked cartons, labels, torn wrapping.
        for x,y in ((18,84),(55,53),(252,84),(278,53)):
            a += [rect(x,y,28,21,"#786347","#1b211e",1),line(x+4,y+5,x+24,y+5,"#b39a70",1),
                  line(x+14,y+1,x+14,y+19,"#a68a60",1),rect(x+6,y+9,14,6,"#c2b18c","#3c4239",1)]
        a += [line(104,121,117,134,"#b7ab91",1),line(117,134,127,126,"#b7ab91",1)]
    elif index == 14:  # Tunnel: pipe joints, cable trays, emergency lamps.
        for x in (18,42,278,302):
            a += [line(x,35,x,123,"#7a8175",3),line(x+4,35,x+4,123,"#151e20",1),
                  rect(x-2,61,8,3,"#a18b64","none",0),rect(x-2,98,8,3,"#a18b64","none",0)]
        a += [rect(22,43,18,9,"#7d3e35","#151b1a",1),circle(31,47,2,"#e17c62"),
              rect(279,43,18,9,"#334d42","#151b1a",1),circle(288,47,2,"#86b29a")]
    elif index == 15:  # Roof: antenna cables, weathered warning lights and skyline.
        for x in (22,66,250,296):
            a += [line(x,38,x+10,129,"#242c2b",2),line(x+10,129,x+22,131,"#59645b",1)]
        a += [rect(17,58,23,13,"#293633","#111819",1),circle(28,64,3,"#b84d3e"),
              rect(277,76,24,12,"#293633","#111819",1),circle(289,82,3,"#b18d5c"),
              line(132,133,186,133,"#1b2422",2),line(144,136,144,148,"#1b2422",2),
              line(176,136,176,148,"#1b2422",2)]

    # Diegetic wall dressing: every company room gets a numbered wayfinding plaque,
    # an arrow marker, and a rotating employee/mascot poster. The public park uses
    # municipal trail signs instead of HOPPER branding.
    if index == 4:
        a += [rect(16,39,84,47,"#343c32","#111918",2),rect(20,43,76,39,"#b6a984","#202823",1)]
        a += [wall_text(26,52,"КАРТА ПАРКА",6,"#202a25"),
              line(27,58,87,58,"#625f48",1),
              line(32,64,49,72,"#526b50",2),line(49,72,73,65,"#526b50",2),
              circle(32,64,2,"#a34e3d","none",0),circle(73,65,2,"#a34e3d","none",0),
              wall_text(25,77,"ВЫХОД  →",4,"#202a25")]
        a += [rect(238,42,66,15,"#28352f","#a39a78",1),wall_text(243,52,"ТИШЕ. ПАРК.",5,"#d6c6a2")]
        a += [poly([(242,66),(299,66),(299,81),(242,81)],"#4b604b","#111918",1),
              wall_text(247,76,"ТРОПА  →",5,"#e2d4b4")]
    else:
        room_labels=["ОФИС","КОРИДОР A","МАСТЕРСКАЯ","САНУЗЕЛ","ПАРК","ГЕНЕРАТОРНАЯ","РЕСЕПШЕН","АРХИВ","ОХРАНА","СТОЛОВАЯ","РАЗДЕВАЛКА","МЕДПУНКТ","ПОГРУЗКА","СКЛАД","ТЕХ. ТОННЕЛЬ","КРЫША"]
        a += wayfinding_sign(9,34,room_labels[index],index+1,accent,"right" if index%2==0 else "left")
        a += wayfinding_sign(206,34,"HOPPER INC.", "13", "#9d8060","left" if index%2==0 else "right")
        # Keep wall art on clear wall sections; the office's right wall is
        # reserved for the physical floor-plan board below.
        if index in (1,2,5,6,7,8,9,10,11,12,13,14,15):
            if index%2==0:
                a += mascot_wall_poster(263,52,index%5)
            else:
                a += mascot_wall_poster(12,52,index%5)
        if index in (1,3,5,7,8,10,11,12,13,14):
            # Put safety notices opposite the mascot poster so the two remain
            # independently readable instead of stacking over one another.
            px=12 if index%2==0 else 258
            a += safety_wall_poster(px,83,index)
        # The reception and office carry physical floor-guide boards, matching the
    # tablet map while remaining readable as world props.
    if index == 0:
        a += floor_guide_board(260,58)
        a += [rect(262,42,46,9,"#283330","#9d8964",1),wall_text(266,49,"СЕКТОР A",4,"#e1d0ad")]
    elif index == 6:
        a += floor_guide_board(10,58)
        a += [rect(12,42,49,9,"#283330","#9d8964",1),wall_text(16,49,"ИНФОЦЕНТР",4,"#e1d0ad")]
    # Floor-level directional paint appears in every interior room; the park
    # gets municipal trail markers instead of company wayfinding.
    if index == 4:
        a += [poly([(276,148),(288,143),(288,146),(300,146),(300,150),(288,150),(288,153)],"#8e9b69","#17231e",1)]
    else:
        arrow_x=18 if index%2==0 else 302
        if index%2==0:
            a += [poly([(arrow_x,147),(arrow_x+8,142),(arrow_x+8,145),(arrow_x+17,145),(arrow_x+17,149),(arrow_x+8,149),(arrow_x+8,152)],"#b79b6e","#111819",1)]
        else:
            a += [poly([(arrow_x,147),(arrow_x-8,142),(arrow_x-8,145),(arrow_x-17,145),(arrow_x-17,149),(arrow_x-8,149),(arrow_x-8,152)],"#b79b6e","#111819",1)]

    # Foreground prop silhouettes are unique to each room and add a second depth plane.
    a += room_foreground_details(index)

    # Flatten nested helper output (shelves, desks, monitors) before SVG serialization.
    def flatten(items):
        for item in items:
            if isinstance(item, (list, tuple)):
                yield from flatten(item)
            else:
                yield item
    a = list(flatten(a))
    # Foreground depth: dark floor edge and selective bounce light.
    a += [rect(0,128,320,3,"#111718","none",0, 'opacity=".7"'),
          rect(0,174,320,6,"#080c0d","none",0, 'opacity=".5"')]
    detail = high_detail(index, accent)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 640 360">
<defs>
 <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#020607" stop-opacity=".36"/><stop offset=".48" stop-color="#101719" stop-opacity="0"/><stop offset="1" stop-color="#020506" stop-opacity=".48"/></linearGradient>
 <radialGradient id="lamp"><stop offset="0" stop-color="#d7c49a" stop-opacity=".16"/><stop offset="1" stop-color="#d7c49a" stop-opacity="0"/></radialGradient>
 <radialGradient id="roomGlow"><stop offset="0" stop-color="{['#9aaea1','#9eab9a','#b48e63','#9bb9b4','#91a57c','#d49a59','#c3aa7b','#a58a69','#7bb59c','#c7aa78','#9bb2a2','#bdc6b8','#b99163','#9c8869','#bb7159','#91a8bf'][index]}" stop-opacity=".17"/><stop offset="1" stop-color="#05090b" stop-opacity="0"/></radialGradient>
</defs>
<g shape-rendering="crispEdges" transform="scale(2)">{"".join(a)}</g>
<g><ellipse cx="160" cy="73" rx="120" ry="78" fill="url(#lamp)"/><ellipse cx="{[160,160,160,160,160,160,160,160,160,160,160,160,160,160,160,160][index]}" cy="{[80,72,88,78,66,95,82,75,83,80,77,74,92,90,82,68][index]}" rx="{[150,138,130,142,170,132,142,130,125,145,140,128,136,135,130,160][index]}" ry="{[100,92,88,96,98,88,90,90,86,92,91,88,90,86,92,96][index]}" fill="url(#roomGlow)"/><rect width="320" height="180" fill="url(#shade)"/></g>
{detail}
</svg>'''

NAMES=["office","corridor","workshop","restroom","public_park","generator_shed","reception","archive","security_room","cafeteria","locker_room","infirmary","loading_bay","storage","service_tunnel","roof","city_street","ivan_home","mayak_cafe","parts_storage","springlock_room","old_hopper_store"]
def main():
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path("art/room_backgrounds")
    out.mkdir(parents=True,exist_ok=True)
    for i,name in enumerate(NAMES):
        (out/f"{name}.svg").write_text(build(i,name),encoding="utf-8")
    print(f"Generated {len(NAMES)} original detailed room plates in {out}")
if __name__=="__main__":
    main()
