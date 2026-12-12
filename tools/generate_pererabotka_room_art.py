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

def build(index, name):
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
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 320 180">
<defs>
 <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#020607" stop-opacity=".36"/><stop offset=".48" stop-color="#101719" stop-opacity="0"/><stop offset="1" stop-color="#020506" stop-opacity=".48"/></linearGradient>
 <radialGradient id="lamp"><stop offset="0" stop-color="#d7c49a" stop-opacity=".16"/><stop offset="1" stop-color="#d7c49a" stop-opacity="0"/></radialGradient>
</defs>
<g shape-rendering="crispEdges">{"".join(a)}</g>
<g><ellipse cx="160" cy="73" rx="120" ry="78" fill="url(#lamp)"/><rect width="320" height="180" fill="url(#shade)"/></g>
</svg>'''

NAMES=["office","corridor","workshop","restroom","public_park","generator_shed","reception","archive","security_room","cafeteria","locker_room","infirmary","loading_bay","storage","service_tunnel","roof"]
def main():
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path("art/room_backgrounds")
    out.mkdir(parents=True,exist_ok=True)
    for i,name in enumerate(NAMES):
        (out/f"{name}.svg").write_text(build(i,name),encoding="utf-8")
    print(f"Generated {len(NAMES)} original detailed room plates in {out}")
if __name__=="__main__":
    main()
