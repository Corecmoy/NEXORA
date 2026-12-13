#!/usr/bin/env python3
"""Generate deterministic, original pixel-art item animations and living-world props."""
from pathlib import Path
import sys, html

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("art")
items = {
 "flashlight": ("ФОНАРЬ","#b8b5a4","#343a3b","cylinder"),
 "tablet": ("ПЛАНШЕТ","#657b78","#182526","screen"),
 "keyring": ("КЛЮЧИ","#c5a45e","#5c4930","keys"),
 "notebook": ("БЛОКНОТ","#a47b52","#e0d1ad","book"),
 "canister": ("КАНИСТРА","#b76b42","#332d27","can"),
 "medicine": ("АПТЕЧКА","#d6d0bf","#9b554b","box"),
 "drink": ("НАПИТОК","#b4a66a","#384a42","bottle"),
 "toolbox": ("ЯЩИК ИНСТРУМЕНТОВ","#9b6045","#292f31","box"),
 "cassette": ("КАССЕТА","#8b8b7e","#252b2c","tape"),
 "badge": ("ПРОПУСК","#d4c7a4","#514a3e","card"),
 "fuse": ("ПРЕДОХРАНИТЕЛЬ","#c7b78d","#554a38","fuse"),
 "springlock_tool": ("КЛЮЧ SPRINGLOCK","#a6a18c","#363b3c","tool"),
}
actions=("idle","pickup","use","inspect","drop","damaged","open","close")
def svg_item(name, frame, action, label, main, dark, kind):
    progress = frame / 23.0
    phase = progress * 6.283185307179586
    bob = round(__import__("math").sin(phase) * 2) if action=="idle" else round(-__import__("math").sin(progress*3.141592653589793) * 7) if action=="pickup" else round(__import__("math").sin(phase*2) * 2) if action in ("use","inspect") else round(__import__("math").sin(progress*3.141592653589793) * 3) if action in ("open","close") else 0
    rot = round(__import__("math").sin(phase) * 2) if action in ("idle","inspect") else round(__import__("math").sin(progress*3.141592653589793) * 9 - 4) if action=="use" else round(__import__("math").sin(progress*3.141592653589793) * 3) if action in ("pickup","drop","open","close") else 0
    body = {
      "cylinder":'<rect x="35" y="23" width="26" height="88" rx="8"/><rect x="31" y="18" width="34" height="14" rx="4" fill="#d6d0b8"/><rect x="39" y="38" width="18" height="7" fill="#20282a"/>',
      "screen":'<rect x="19" y="20" width="58" height="88" rx="7"/><rect x="25" y="27" width="46" height="68" fill="#8ca49a"/><path d="M30 42h35M30 51h29M30 60h34M30 69h20" stroke="#283b39" stroke-width="3"/><circle cx="48" cy="101" r="3" fill="#c6b58d"/>',
      "keys":'<circle cx="36" cy="40" r="13" fill="none" stroke="#d7bd7d" stroke-width="6"/><path d="M46 50L71 83l-7 7-6-7-7 6-7-8" fill="none" stroke="#d7bd7d" stroke-width="6"/>',
      "book":'<path d="M20 24h54v83H20z" /><path d="M27 33h39M27 43h39M27 53h34M27 63h38M27 73h27" stroke="#d8c8a6" stroke-width="3"/>',
      "can":'<path d="M28 29h42l7 14v59H21V43z"/><rect x="36" y="20" width="26" height="10" rx="2" fill="#d4b18a"/><path d="M29 52h34v27H29z" fill="#d7b17b"/>',
      "box":'<rect x="20" y="34" width="56" height="65" rx="5"/><path d="M20 48h56M40 34v65" stroke="#d8c8a6" stroke-width="4"/><rect x="41" y="57" width="15" height="13" fill="#c8b58c"/>',
      "bottle":'<path d="M39 18h20v19l9 12v54H30V49l9-12z"/><rect x="39" y="12" width="20" height="9" fill="#d0bd8d"/><path d="M32 63h34v23H32z" fill="#d7c58e"/>',
      "tape":'<rect x="18" y="35" width="60" height="48" rx="5"/><circle cx="36" cy="59" r="11" fill="#c2b9a2"/><circle cx="60" cy="59" r="11" fill="#c2b9a2"/><path d="M36 59h24" stroke="#303638" stroke-width="4"/>',
      "card":'<rect x="19" y="30" width="60" height="58" rx="5"/><circle cx="35" cy="49" r="9" fill="#cdbd9a"/><path d="M49 45h22M49 54h18M27 72h44" stroke="#d8c8a6" stroke-width="3"/>',
      "fuse":'<rect x="35" y="20" width="30" height="82" rx="6"/><rect x="29" y="18" width="42" height="12" fill="#d5c7a1"/><rect x="29" y="93" width="42" height="12" fill="#d5c7a1"/><path d="M50 34v54" stroke="#d2a35d" stroke-width="5"/>',
      "tool":'<path d="M28 27a17 17 0 0 0 22 22l24 33-13 13-27-33a17 17 0 0 0-6-35z"/>'
    }[kind]
    details = {
      "cylinder": '<path d="M37 33h22m-22 5h22M38 47h20m-20 4h20M37 91h22m-20 5h18" stroke="#d7d1bd" stroke-width="1.2" fill="none"/><rect x="43" y="58" width="10" height="3" fill="#b9a77f"/><path d="M39 106h18" stroke="#111719" stroke-width="2"/>',
      "screen": '<path d="M29 34h30m-30 5h24m-24 5h30M29 78h17m-17 5h26" stroke="#d0dfce" stroke-width="1.2" fill="none"/><rect x="65" y="31" width="3" height="3" fill="#d5b978"/><path d="M26 101h44" stroke="#9eaa9f" stroke-width="1.2"/>',
      "keys": '<circle cx="40" cy="52" r="7" fill="none" stroke="#e0c47c" stroke-width="2"/><path d="M52 73l13 13m-8-18 7 7m-2-12 7 7" stroke="#e7d5a5" stroke-width="1.5" fill="none"/>',
      "book": '<path d="M27 33h39M27 40h32M27 47h35M27 90h38" stroke="#e6d6b7" stroke-width="1.2" fill="none"/><path d="M48 22v85" stroke="#5b3e2d" stroke-width="2"/><rect x="31" y="54" width="26" height="3" fill="#b49b72"/>',
      "can": '<path d="M34 33h28m-28 5h28M35 92h26m-24 5h22" stroke="#e0b48d" stroke-width="1.3" fill="none"/><rect x="40" y="54" width="16" height="14" fill="#282d29" stroke="#d2b88a" stroke-width="1"/><path d="M43 59h10m-10 4h7" stroke="#d2b88a" stroke-width="1"/>',
      "box": '<path d="M26 36h44m-44 6h44M29 92h38" stroke="#eee5cf" stroke-width="1.1" fill="none"/><rect x="42" y="53" width="12" height="16" fill="#b9aa89"/><path d="M45 58h6m-6 4h6" stroke="#5b5143" stroke-width="1.2"/>',
      "bottle": '<path d="M40 31h16m-17 6h18M38 91h20" stroke="#e3d3a9" stroke-width="1.2" fill="none"/><rect x="42" y="57" width="12" height="16" fill="#d8c98f" opacity=".8"/><path d="M44 60h8m-8 4h8" stroke="#6b6b4d" stroke-width="1"/>',
      "tape": '<circle cx="39" cy="59" r="10" fill="none" stroke="#c7c2ae" stroke-width="2"/><circle cx="57" cy="59" r="10" fill="none" stroke="#c7c2ae" stroke-width="2"/><path d="M39 45h18m-18 29h18M29 88h38" stroke="#c7c2ae" stroke-width="1.2" fill="none"/>',
      "card": '<path d="M27 38h42m-42 6h34" stroke="#f0e2c3" stroke-width="1.2" fill="none"/><rect x="32" y="58" width="10" height="12" fill="#c6ad79"/><path d="M48 60h17m-17 5h13m-13 5h17" stroke="#ddd0b0" stroke-width="1.2"/>',
      "fuse": '<path d="M35 35h26m-26 5h26M37 92h22" stroke="#e4d7b6" stroke-width="1.2" fill="none"/><rect x="42" y="55" width="12" height="17" fill="#d6c89c" stroke="#343a36" stroke-width="1"/><path d="M48 58v10" stroke="#9b554b" stroke-width="2"/>',
      "tool": '<path d="M35 38l9-8m-4 14 9-8m10 41 12 13m-8-18 11 11" stroke="#e0d0a8" stroke-width="1.4" fill="none"/><circle cx="42" cy="47" r="3" fill="#d0c19a"/>'
    }[kind]
    if action=="damaged":
        crack_x = 48 + round(progress * 15)
        flash = 0.18 + 0.42 * abs(__import__("math").sin(progress * 18.8496))
        extra=f'<path d="M25 28l{crack_x} 49L25 101M73 28L{crack_x} 49 73 101" stroke="#b94d42" stroke-width="3" opacity="{flash:.2f}"/>'
    elif action=="use":
        flash = 0.22 + 0.55 * abs(__import__("math").sin(progress * 18.8496))
        extra=f'<path d="M82 34l9-8M84 48h12M82 62l9 8" stroke="#e0c47c" stroke-width="3" opacity="{flash:.2f}"/>'
    elif action=="drop":
        extra=f'<path d="M24 {95+round(progress*10)}h48" stroke="#c5b28a" stroke-width="2" opacity="{0.5*(1-progress):.2f}"/><path d="M42 16l6 8 6-8" stroke="#e0c47c" stroke-width="2" opacity="{progress:.2f}"/>'
    elif action in ("open","close"):
        lid_progress = progress if action=="open" else 1-progress
        extra=f'<path d="M24 28l{round(lid_progress*10)} -{round(lid_progress*8)}" stroke="#d8c8a6" stroke-width="2"/><circle cx="75" cy="27" r="2" fill="#d0bd8d" opacity="{lid_progress:.2f}"/>'
    else: extra=""
    micro_bob = __import__("math").sin(phase*3.0+0.2)*0.35 + __import__("math").cos(phase*5.0+0.4)*0.18
    micro_rot = __import__("math").sin(phase*4.0+0.5)*0.22
    bob += micro_bob
    rot += micro_rot
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="192" height="256" viewBox="0 0 96 128">
<rect width="96" height="128" fill="none"/><g transform="translate(0 {bob:.2f}) rotate({rot:.2f} 48 64)" fill="{main}" stroke="{dark}" stroke-width="4" stroke-linejoin="round">{body}{details}</g>{extra}
<path d="M12 116h72" stroke="#ffffff" opacity=".12" stroke-width="2"/><path d="M25 29l5-3m36 74 5-2M27 88h4m34-52h5" stroke="#f0dfb8" stroke-width=".8" opacity=".55" fill="none"/>
</svg>'''
for name,(label,main,dark,kind) in items.items():
    out=ROOT/"item_sprites"/name
    out.mkdir(parents=True,exist_ok=True)
    for action in actions:
        for frame in range(24):
            (out/f"{action}_{frame:02}.svg").write_text(svg_item(name,frame,action,label,main,dark,kind),encoding="utf-8")

props = {
 "bench": ("#665b4c","#292f2d"), "street_car":("#59645e","#252c2b"),
 "park_lamp":("#9b916f","#303638"), "trash_bin":("#56645d","#202928"),
 "vending_machine":("#6b7771","#263331"), "wall_clock":("#c5b88f","#333a38"),
 "vent_fan":("#7d8981","#303a3b"), "pipe_bundle":("#6f7770","#303638"),
 "plant_pot":("#74614c","#2d352e"), "wet_floor_sign":("#c49b4e","#343b37"),
 "poster_frame":("#8d826c","#302f2a"), "road_barrier":("#a66d4e","#353a37"),
}
for name,(main,dark) in props.items():
    (ROOT/"world_props").mkdir(parents=True,exist_ok=True)
    # Purpose-built silhouettes with restrained highlights; props are authored as reusable transparent SVG assets.
    shapes={
      "bench":'<path d="M12 43h72v9H12zM17 28h62v12H17zM19 52v28h7V52M70 52v28h7V52"/>',
      "street_car":'<path d="M9 55l8-24q3-8 12-8h35q9 0 14 9l9 23v19H9z"/><path d="M25 31h37l10 17H18z" fill="#91a09a"/><circle cx="27" cy="73" r="10"/><circle cx="70" cy="73" r="10"/>',
      "park_lamp":'<path d="M46 12h8v75h-8zM30 12h40v8H30zM35 21h30v18H35z"/>',
      "trash_bin":'<path d="M20 24h56l-5 61H25zM15 17h66v8H15z"/>',
      "vending_machine":'<rect x="19" y="10" width="58" height="84" rx="4"/><rect x="26" y="18" width="44" height="35" fill="#81978e"/><path d="M29 61h38M29 70h38M29 79h22" stroke="#c7b68d" stroke-width="4"/>',
      "wall_clock":'<circle cx="48" cy="48" r="34"/><circle cx="48" cy="48" r="27" fill="#c6b991"/><path d="M48 48V27M48 48l18 9" stroke="#343a36" stroke-width="4"/>',
      "vent_fan":'<rect x="12" y="15" width="72" height="66"/><circle cx="48" cy="48" r="27" fill="none" stroke="#c2bda9" stroke-width="4"/><path d="M48 48Q26 23 38 20Q55 23 48 48Q75 29 76 43Q70 59 48 48Q56 77 43 75Q29 68 48 48" fill="#9ba39a"/>',
      "pipe_bundle":'<path d="M18 10v75M38 10v75M58 10v75M78 10v75" stroke-width="9"/><path d="M12 28h72M12 68h72" stroke="#b3a68b" stroke-width="4"/>',
      "plant_pot":'<path d="M25 55h46l-7 34H32z"/><path d="M48 55Q17 35 28 17Q48 18 48 55Q48 15 68 12Q78 38 48 55" fill="#789078"/>',
      "wet_floor_sign":'<path d="M48 15L84 86H12z"/><path d="M48 39v22M48 72v3" stroke="#252d2d" stroke-width="5"/>',
      "poster_frame":'<rect x="14" y="9" width="68" height="86"/><rect x="21" y="16" width="54" height="72" fill="#b7a88b"/><path d="M27 30h42M27 40h35M27 66h42" stroke="#4d5048" stroke-width="3"/>',
      "road_barrier":'<path d="M12 36h72v22H12zM20 58v25h7V58M69 58v25h7V58" /><path d="M19 39l12 16M43 39l12 16M67 39l12 16" stroke="#d8c59c" stroke-width="6"/>'
    }[name]
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="192" height="208" viewBox="0 0 96 104"><rect width="96" height="104" fill="none"/><g fill="{main}" stroke="{dark}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">{shapes}</g><g fill="none" stroke="#e1d1ae" stroke-width=".8" opacity=".55"><path d="M23 27h10m30 48h8M27 83l5 2m31-44h5"/></g></svg>'
    (ROOT/"world_props"/f"{name}.svg").write_text(svg,encoding="utf-8")

print(f"Generated {len(items)*len(actions)*24} item animation frames for {len(items)} items and {len(props)} reusable world props.")
