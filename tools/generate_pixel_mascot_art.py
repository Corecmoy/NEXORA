#!/usr/bin/env python3
"""Generate original transparent, pixel-edged mascot portraits using only Python stdlib."""
from pathlib import Path
import html
import sys

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("art/mascot_sprites")
OUT.mkdir(parents=True, exist_ok=True)

def detail_layer(name):
    """Character-specific pixel detailing; kept inside the 128x192 source canvas."""
    layers = {
      "bublik": """
<g shape-rendering="crispEdges" fill="none" stroke-linecap="square">
 <path d="M37 99h8m-8 4h6m43-4h-8m8 4h-6" stroke="#e0b783" stroke-width="1.5"/>
 <path d="M43 119h9m24 0h9M45 123h7m24 0h7" stroke="#c79b6b" stroke-width="1"/>
 <path d="M42 132l-3 7m8-6-2 8m40-9 3 7m-8-6 2 8" stroke="#d7ae7d" stroke-width="1.2"/>
 <path d="M47 115h7m20 0h7" stroke="#30231e" stroke-width="2"/>
 <path d="M34 59l5-4m-3 9 5-4m53-1-5-4m3 9-5-4" stroke="#d2a06b" stroke-width="1.2"/>
 <path d="M55 115h4m12 0h4" stroke="#f0d7b2" stroke-width="1"/>
</g>
<g fill="#e1c49b"><rect x="39" y="106" width="2" height="2"/><rect x="87" y="106" width="2" height="2"/><rect x="47" y="143" width="2" height="2"/><rect x="79" y="143" width="2" height="2"/></g>
<path d="M45 128h7v2h-7m24 0h7v2h-7" fill="none" stroke="#30231e" stroke-width="1.5"/>
""",
      "miss_murr": """
<g shape-rendering="crispEdges" fill="none" stroke-linejoin="miter">
 <path d="M45 54l5 4-3 5 5 4-3 5m31-18-5 4 3 5-5 4 3 5" stroke="#ddd2bd" stroke-width="1.4"/>
 <path d="M50 83h7m15 0h7M46 86h5m27 0h5" stroke="#e0d4c0" stroke-width="1"/>
 <path d="M40 107h8m32 0h8M42 112h5m34 0h5" stroke="#d0c4ae" stroke-width="1"/>
 <path d="M47 118l-3 7m9-7-2 8m29-8 3 7m-9-7 2 8" stroke="#e0d2b9" stroke-width="1.2"/>
 <path d="M33 44l5-4m53 4-5-4" stroke="#d3c4aa" stroke-width="1.4"/>
</g>
<g fill="#d0b77e"><rect x="42" y="95" width="2" height="2"/><rect x="84" y="95" width="2" height="2"/><rect x="61" y="101" width="2" height="2"/><rect x="68" y="101" width="2" height="2"/></g>
<path d="M53 91h5m13 0h5" stroke="#f0e5d0" stroke-width="1"/>
""",
      "madam_saldo": """
<g shape-rendering="crispEdges" fill="none" stroke-linecap="square">
 <path d="M42 48l-4 9m11-12-3 10m35-7 5 9m-12-13 3 10" stroke="#a9d0ad" stroke-width="1.4"/>
 <path d="M45 62l-5 8m13-8-3 8m29-8 5 8m-13-8 3 8" stroke="#d9bd79" stroke-width="1.2"/>
 <path d="M48 103h8m17 0h8M47 107h7m19 0h7" stroke="#e1b66b" stroke-width="1"/>
 <path d="M45 119l-3 8m10-8-2 8m30-8 3 8m-10-8 2 8" stroke="#9bc5a8" stroke-width="1.3"/>
 <path d="M58 132h12m-10 4h8" stroke="#241f1c" stroke-width="1.5"/>
</g>
<g fill="#e0c27b"><rect x="39" y="93" width="2" height="2"/><rect x="87" y="93" width="2" height="2"/><rect x="52" y="139" width="2" height="2"/><rect x="75" y="139" width="2" height="2"/></g>
<path d="M51 114h7m12 0h7" stroke="#d9c18c" stroke-width="1.5"/>
""",
      "ping": """
<g shape-rendering="crispEdges" fill="none" stroke-linecap="square">
 <path d="M43 102h7m27 0h7M43 106h5m31 0h5" stroke="#eef0df" stroke-width="1.2"/>
 <path d="M47 113l-3 8m10-8-2 8m29-8 3 8m-10-8 2 8" stroke="#e2e0d0" stroke-width="1.2"/>
 <path d="M40 91h8m32 0h8M42 95h6m32 0h6" stroke="#aeb9b5" stroke-width="1"/>
 <path d="M29 117h7m-7 4h5m57-4h7m-7 4h5" stroke="#d2b16e" stroke-width="1.3"/>
 <path d="M49 134h7m17 0h7" stroke="#9ca9aa" stroke-width="1.4"/>
</g>
<g fill="#d7d9cf"><rect x="45" y="96" width="2" height="2"/><rect x="81" y="96" width="2" height="2"/><rect x="52" y="139" width="2" height="2"/><rect x="75" y="139" width="2" height="2"/></g>
<path d="M58 114h12v2H58z" fill="#1a2328"/>
""",
      "hopper": """
<g shape-rendering="crispEdges" fill="none" stroke-linecap="square">
 <path d="M35 69l7-5m-6 10 7-5m48 0-7-5m6 10-7-5" stroke="#c1ad8e" stroke-width="1.4"/>
 <path d="M33 108h8m47 0h8M35 112h6m43 0h6" stroke="#bca98c" stroke-width="1.3"/>
 <path d="M29 120l-4 7m10-7-3 8m65-8 4 7m-10-7 3 8" stroke="#c8b493" stroke-width="1.3"/>
 <path d="M48 143h8m18 0h8M50 147h6m14 0h6" stroke="#8e806c" stroke-width="1.2"/>
 <path d="M47 105l4 3m26-3-4 3" stroke="#d6c6a9" stroke-width="1.2"/>
</g>
<g fill="#d2c1a2"><rect x="29" y="89" width="2" height="2"/><rect x="96" y="89" width="2" height="2"/><rect x="39" y="137" width="2" height="2"/><rect x="87" y="137" width="2" height="2"/></g>
<g stroke="#b5a58b" stroke-width="1.5" fill="none"><circle cx="34" cy="117" r="2"/><circle cx="94" cy="117" r="2"/><circle cx="44" cy="151" r="2"/><circle cx="84" cy="151" r="2"/></g>
"""
    }
    return layers.get(name, "")


def mechanical_layer(name):
    """Visible endoskeleton, segmented shell plates and service hardware."""
    common = """
<g shape-rendering="crispEdges" stroke-linejoin="miter">
 <g fill="#252a2b" stroke="#111719" stroke-width="2">
  <circle cx="34" cy="104" r="5"/><circle cx="94" cy="104" r="5"/>
  <circle cx="34" cy="126" r="4"/><circle cx="94" cy="126" r="4"/>
  <circle cx="47" cy="151" r="5"/><circle cx="81" cy="151" r="5"/>
  <path d="M34 108l-3 15m63-15 3 15M47 146l-2-10m36 10 2-10" fill="none" stroke="#77766b" stroke-width="3"/>
 </g>
 <g fill="#8d9187" stroke="#252a2b" stroke-width="2">
  <circle cx="34" cy="104" r="2"/><circle cx="94" cy="104" r="2"/>
  <circle cx="34" cy="126" r="2"/><circle cx="94" cy="126" r="2"/>
  <circle cx="47" cy="151" r="2"/><circle cx="81" cy="151" r="2"/>
 </g>
 <g fill="none" stroke="#b3a17c" stroke-width="2">
  <path d="M34 109l-4 9m64-9 4 9M47 145l-2-8m36 8 2-8"/>
 </g>
 <g fill="#171c1e" stroke="#8c897b" stroke-width="2">
  <path d="M46 109h36v27H46z"/><path d="M50 113h28v19H50z" fill="#343a38"/>
 </g>
 <g fill="#a88d60">
  <rect x="53" y="116" width="3" height="13"/><rect x="60" y="116" width="3" height="13"/><rect x="67" y="116" width="3" height="13"/>
 </g>
 <g fill="#c0b49a" stroke="#262b2b" stroke-width="1">
  <circle cx="49" cy="112" r="1.7"/><circle cx="79" cy="112" r="1.7"/>
  <circle cx="49" cy="133" r="1.7"/><circle cx="79" cy="133" r="1.7"/>
 </g>
</g>
"""
    unique = {
      "bublik": """
<g shape-rendering="crispEdges">
 <path d="M42 92h44v8H42z" fill="#5a4737" stroke="#211d1a" stroke-width="2"/>
 <path d="M47 94h34" stroke="#b68b55" stroke-width="2"/>
 <path d="M31 108l-5 12 7 8m64-20 5 12-7 8" fill="none" stroke="#a78b63" stroke-width="3"/>
 <circle cx="64" cy="123" r="5" fill="#d0a15e" stroke="#30251f" stroke-width="2"/>
 <path d="M61 123h6m-3-3v6" stroke="#342a22" stroke-width="1"/>
 <path d="M38 145l-5 9m57-9 5 9" stroke="#4d5651" stroke-width="3"/>
</g>
""",
      "miss_murr": """
<g shape-rendering="crispEdges">
 <path d="M42 91l-4 9 5 6m43-15 4 9-5 6" fill="none" stroke="#aaa99e" stroke-width="3"/>
 <path d="M39 111l-5 11 4 7m51-18 5 11-4 7" fill="none" stroke="#85877f" stroke-width="2"/>
 <path d="M44 145l-3 11m43-11 3 11" stroke="#b6b1a5" stroke-width="3"/>
 <path d="M53 88h22v5H53z" fill="#373a39" stroke="#15191b" stroke-width="2"/>
 <path d="M57 89v-5m14 5v-5" stroke="#b8a98d" stroke-width="2"/>
 <path d="M91 145q13 5 9 15" fill="none" stroke="#4d5552" stroke-width="3"/>
</g>
""",
      "madam_saldo": """
<g shape-rendering="crispEdges">
 <path d="M36 100l-8 9 6 8 10-7m38-10 8 9-6 8-10-7" fill="#1e2825" stroke="#a88d60" stroke-width="3"/>
 <path d="M28 110l-6 13 12 7 8-10m48-10 6 13-12 7-8-10" fill="#27715d" stroke="#17231f" stroke-width="2"/>
 <path d="M47 88h34v8H47z" fill="#272b28" stroke="#d0a66c" stroke-width="2"/>
 <path d="M52 91h24m-20-4v-5m16 5v-5" stroke="#d7bd80" stroke-width="2"/>
 <path d="M48 145l-6 9 5 3 8-8m20-4 6 9-5 3-8-8" fill="none" stroke="#d0a66c" stroke-width="3"/>
</g>
""",
      "ping": """
<g shape-rendering="crispEdges">
 <path d="M39 91h50v10H39z" fill="#343f43" stroke="#131a1e" stroke-width="2"/>
 <path d="M45 94h38m-32-3v8m26-8v8" stroke="#8c9a98" stroke-width="2"/>
 <path d="M30 107l-7 13 10 8 8-12m57-9 7 13-10 8-8-12" fill="#29343a" stroke="#b2b9b1" stroke-width="3"/>
 <path d="M43 144h13v9H43zm29 0h13v9H72z" fill="#242c31" stroke="#d09b45" stroke-width="2"/>
 <path d="M47 148h5m24 0h5" stroke="#c5c6b8" stroke-width="2"/>
</g>
""",
      "hopper": """
<g shape-rendering="crispEdges">
 <path d="M43 86h42v12H43z" fill="#292725" stroke="#b7a58d" stroke-width="2"/>
 <path d="M48 89h32m-28 4h24" stroke="#9c8c75" stroke-width="2"/>
 <path d="M49 101l-5 7 5 8m30-15 5 7-5 8" fill="none" stroke="#c0ae8f" stroke-width="3"/>
 <path d="M50 109l-8 25m36-25 8 25" stroke="#9d927d" stroke-width="3"/>
 <path d="M55 115l9 8 9-8" fill="none" stroke="#b6a58b" stroke-width="2"/>
 <path d="M48 146l-4 11m36-11 4 11" stroke="#a69a86" stroke-width="3"/>
 <path d="M54 75h20v7H54z" fill="#262321" stroke="#a58d70" stroke-width="2"/>
 <path d="M58 78h12" stroke="#c5b18d" stroke-width="2"/>
</g>
"""
    }
    return common + unique.get(name, "")


def svg(name, label, body):
    # All geometry is aligned to a 2px grid and rendered with crisp edges.
    content = f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="384" viewBox="0 0 128 192" shape-rendering="crispEdges">
<title>{html.escape(label)}</title>
<defs>
 <linearGradient id="metal" x2="0" y2="1"><stop stop-color="#b9ad91"/><stop offset="1" stop-color="#514b40"/></linearGradient>
 <linearGradient id="fur" x2="0" y2="1"><stop stop-color="#8a7563"/><stop offset="1" stop-color="#39302c"/></linearGradient>
</defs>
{body}
{detail_layer(name)}
{mechanical_layer(name)}
</svg>'''
    (OUT / f"{name}.svg").write_text(content, encoding="utf-8")

# Bublik — stocky hamster mascot, amber plush, oversized cheeks and tiny vest.
svg("bublik", "Бублик — worn hamster mascot", """
<g stroke="#211d1a" stroke-width="3" stroke-linejoin="miter">
 <path fill="#30251f" d="M25 92h12V78h10V67h34v11h10v14h12v64H25z"/>
 <path fill="#60432f" d="M30 91h12V79h10V70h30v9h10v12h10v60H30z"/>
 <path fill="#9b7045" d="M36 94h10V82h10V75h26v7h10v12h8v49H36z"/>
 <path fill="#4a3327" d="M42 126h44v26H42z"/><path fill="#7e5637" d="M46 129h36v20H46z"/>
 <path fill="#352a24" d="M35 145h20v12H35zm38 0h20v12H73z"/>
 <path fill="#a77c51" d="M30 57h18V43h12V34h28v9h12v14h10v31H98v12H30V88H20V68h10z"/>
 <path fill="#68472f" d="M27 64h12V52h12V42h12v7h22v-7h12v10h12v20h-8v13H36V75H27z"/>
 <path fill="#d0a16c" d="M40 79h18v13H40zm34 0h18v13H74z"/>
 <path fill="#231c19" d="M42 66h15v12H42zm31 0h15v12H73z"/>
 <path fill="#f2e7d2" d="M49 70h5v5h-5zm31 0h5v5h-5z"/>
 <path fill="#c18a65" d="M48 91h34v17H48z"/><path fill="#e1b58a" d="M53 93h24v10H53z"/>
 <path fill="#211918" d="M61 91h9v7h-9zm-9 13h27v4H52z"/>
 <path fill="#efe2c7" d="M54 105h7v7h-7zm18 0h7v7h-7z"/>
 <path fill="#8f252b" d="M48 119h32v7H48z"/><path fill="#d7b08b" d="M60 116h8v14h-8z"/>
 <path fill="#c6a56f" d="M27 114h14v8H27zm60 0h14v8H87z"/>
 <path fill="#302923" d="M29 52h12V39h13V28h10v10H53v14H41v8H29z"/>
 <path fill="#302923" d="M86 52h12V39H85V28H75v10h12v14h12v8h-13z"/>
 <path fill="#b9a17c" d="M23 116h7v17h-7zm75 0h7v17h-7z"/>
</g>
<g fill="#c9b99b" opacity=".8"><path d="M36 60h4v3h-4zm8-12h3v3h-3zm43 3h4v3h-4zM34 99h3v3h-3zm55 19h3v3h-3z"/></g>
<g fill="none" stroke="#bca987" stroke-width="2"><path d="M50 84l-8 7m38-7 8 7M43 133h12m18 0h12"/></g>
<g stroke="#35271f" stroke-width="2" shape-rendering="crispEdges">
 <path d="M35 88q-12-5-14 5l13 8 11-4z M93 88q12-5 14 5l-13 8-11-4z" fill="#c18a65"/>
 <path d="M38 91l-9 5m59-5 9 5" stroke="#e0b58a"/>
</g>
""")

# Miss Murr — long-legged cat, cracked porcelain mask, collar and bell.
svg("miss_murr", "Мисс Мурр — porcelain cat mascot", """
<g stroke="#242526" stroke-width="3" stroke-linejoin="miter">
 <path fill="#28282a" d="M35 93h58v58H35z"/><path fill="#696765" d="M40 97h48v49H40z"/>
 <path fill="#a9a49a" d="M44 104h40v34H44z"/>
 <path fill="#393638" d="M43 143h18v14H43zm28 0h18v14H71z"/>
 <path fill="#2c292b" d="M29 58V27h20l12 15 13-15h20v31l-8 20H37z"/>
 <path fill="#77736f" d="M35 58V34h11l15 18 13-18h14v24l-8 18H42z"/>
 <path fill="#b9b3a8" d="M43 55h42v22H43z"/>
 <path fill="#1a1b1d" d="M43 57h14v12H43zm29 0h14v12H72z"/>
 <path fill="#f1e7d4" d="M48 60h5v5h-5zm29 0h5v5h-5z"/>
 <path fill="#272124" d="M56 75h17v6H56z"/><path fill="#a34d55" d="M61 80h8v6h-8z"/>
 <path fill="#c3b9a7" d="M50 87h28v12H50z"/><path fill="#393436" d="M57 89h14v6H57z"/>
 <path fill="#8c242d" d="M43 96h42v6H43z"/><path fill="#c5a36d" d="M61 95h8v12h-8z"/>
 <path fill="#b9b2a7" d="M26 104h13v30H26zm63 0h13v30H89z"/>
 <path fill="#4a4645" d="M24 128h17v8H24zm63 0h17v8H87z"/>
 <path fill="#c4bda9" d="M31 38h9v13h-9zm57 0h9v13h-9z"/>
 <path fill="#252426" d="M38 31h8v13h-8zm44 0h8v13h-8z"/>
 <path fill="#c9bfae" d="M32 113h6v4h-6zm58 0h6v4h-6z"/>
</g>
<g fill="none" stroke="#d4c7b1" stroke-width="2"><path d="M48 79l-18 2m18 3-20 8m52-13 18 2m-18 3 20 8"/></g>
<g fill="#b5a98e"><rect x="61" y="106" width="7" height="5"/><rect x="63" y="111" width="3" height="7"/></g>
<g stroke="#282527" stroke-width="2"><path d="M46 119l-5 9m40-9 5 9M52 136l-5 8m29-8 5 8"/></g>
<g fill="none" stroke="#383638" stroke-width="2" shape-rendering="crispEdges">
 <path d="M49 58l-5 7 6 5-4 7m30-19 5 8-5 5 4 7"/>
 <path d="M55 91l-4 5 5 4-3 5m17-13 4 5-5 4 3 5"/>
</g>
<path d="M57 96h14v4H57z" fill="#c5a36d" stroke="#242526" stroke-width="2"/>
""")

# Madam Saldo — parrot in faded show jacket, hooked beak and feather crest.
svg("madam_saldo", "Мадам Сальдо — parrot mascot", """
<g stroke="#1d2523" stroke-width="3" stroke-linejoin="miter">
 <path fill="#28322b" d="M36 89h56v65H36z"/><path fill="#315e50" d="M41 94h46v53H41z"/>
 <path fill="#8d3730" d="M45 115h38v28H45z"/><path fill="#d0a66c" d="M59 113h10v32H59z"/>
 <path fill="#252a25" d="M32 145h22v13H32zm42 0h22v13H74z"/>
 <path fill="#1d2926" d="M29 62h14V45h14V32h31v13h12v17l-8 28H37z"/>
 <path fill="#27715d" d="M35 62h12V47h12V38h25v9h12v16l-8 23H43z"/>
 <path fill="#3c9b78" d="M39 61h14V49h13v34H42z"/><path fill="#22644f" d="M72 48h14v13h8v22H72z"/>
 <path fill="#b53f31" d="M48 51h34v24H48z"/><path fill="#e0b15e" d="M52 54h27v16H52z"/>
 <path fill="#20201d" d="M50 58h11v9H50z"/><path fill="#f2e5c7" d="M54 59h4v4h-4z"/>
 <path fill="#20201d" d="M75 58h11v9H75z"/><path fill="#f2e5c7" d="M78 59h4v4h-4z"/>
 <path fill="#d9b35d" d="M56 75h28v13H56z"/><path fill="#8f382d" d="M68 76h22v14L68 95z"/>
 <path fill="#e0ad55" d="M67 82h17l-8 11h-9z"/>
 <path fill="#d7b36c" d="M41 92h46v7H41z"/>
 <path fill="#8f302b" d="M45 102h38v8H45z"/><path fill="#d8b26a" d="M62 100h8v13h-8z"/>
 <path fill="#25715d" d="M25 104h17v32H25z"/><path fill="#26705c" d="M86 104h17v32H86z"/>
 <path fill="#d6b36f" d="M29 131h13v6H29zm57 0h13v6H86z"/>
 <path fill="#9a3c31" d="M51 31l-7-17 13 8 3-17 8 17 12-13-3 21z"/>
 <path fill="#d5ad61" d="M61 72h9v5h-9z"/>
</g>
<g fill="none" stroke="#a9c2a0" stroke-width="2"><path d="M42 91l-9 17m53-17 9 17M47 122l-7 9m41-9 7 9"/></g>
<g fill="none" stroke="#e1c47d" stroke-width="2"><path d="M48 44l-5-8m17 8 3-10m7 13 8-7m-32 19 8-4m17 4 8-4"/></g>
<path d="M49 97l-6 7 7 5 6-7z M77 97l6 7-7 5-6-7z" fill="#9a3c31" stroke="#1d2926" stroke-width="2"/>
""")

# Ping — heavy penguin with scarf, chipped beak and industrial snow boots.
svg("ping", "Пинг — penguin mascot", """
<g stroke="#1c252a" stroke-width="3" stroke-linejoin="miter">
 <path fill="#161f26" d="M31 84h66v70H31z"/><path fill="#394953" d="M36 89h56v59H36z"/>
 <path fill="#c6c7bc" d="M45 99h38v43H45z"/>
 <path fill="#20282d" d="M30 145h25v13H30zm44 0h25v13H74z"/>
 <path fill="#151d24" d="M29 55h70v37H29z"/><path fill="#3b4a52" d="M35 60h58v27H35z"/>
 <path fill="#c3c6ba" d="M43 64h42v23H43z"/>
 <path fill="#11171c" d="M46 67h12v11H46zm26 0h12v11H72z"/>
 <path fill="#f4ead4" d="M50 70h4v4h-4zm26 0h4v4h-4z"/>
 <path fill="#d09b45" d="M55 82h19v10H55z"/><path fill="#8d5b2b" d="M61 88h8v8h-8z"/>
 <path fill="#b7c0bd" d="M43 94h42v9H43z"/>
 <path fill="#9a3737" d="M37 99h54v10H37z"/><path fill="#d5b16c" d="M61 98h8v15h-8z"/>
 <path fill="#b9c3bf" d="M27 105h14v27H27zm60 0h14v27H87z"/>
 <path fill="#d1d1c5" d="M39 118h50v24H39z"/>
 <path fill="#1b2429" d="M23 108h14v16H23zm68 0h14v16H91z"/>
 <path fill="#d3a24e" d="M28 132h16v6H28zm56 0h16v6H84z"/>
 <path fill="#151e25" d="M40 39h48v19H40z"/><path fill="#4a5b63" d="M46 42h36v13H46z"/>
 <path fill="#d0d0c4" d="M54 45h20v8H54z"/>
 <path fill="#d29b43" d="M29 58h12v8H29z"/>
</g>
<g fill="#89969a"><rect x="43" y="116" width="5" height="4"/><rect x="80" y="116" width="5" height="4"/><rect x="49" y="130" width="5" height="3"/><rect x="74" y="130" width="5" height="3"/></g>
<g shape-rendering="crispEdges" stroke="#1c252a" stroke-width="2">
 <path d="M38 96h52l-5 9H43z" fill="#9a3737"/>
 <path d="M44 104l-7 13 12 4 10-13z M83 104l7 13-12 4-10-13z" fill="#b84a43"/>
 <path d="M53 109h22v7H53z" fill="#d4b16a"/>
</g>
""")

# Hopper — a human trapped in a decayed rabbit springlock suit, not a rabbit creature.
svg("hopper", "Хоппер — Аркадий в старом спринглок-костюме", """
<g stroke="#191717" stroke-width="3" stroke-linejoin="miter">
 <path fill="#25211f" d="M29 91h70v70H29z"/><path fill="#4a403a" d="M35 96h58v58H35z"/>
 <path fill="#62554b" d="M41 100h46v47H41z"/>
 <path fill="#302a27" d="M34 145h23v15H34zm39 0h23v15H73z"/>
 <path fill="#24201e" d="M25 57h78v39H25z"/><path fill="#4c4039" d="M31 62h66v28H31z"/>
 <path fill="#716054" d="M38 66h52v19H38z"/>
 <path fill="#211c1c" d="M37 69h18v16H37zm36 0h18v16H73z"/>
 <path fill="#07090b" d="M40 71h14v12H40zm36 0h14v12H76z"/>
 <path fill="#e5dfcf" d="M47 74h4v4h-4zm36 0h4v4h-4z"/>
 <path fill="#b4a18c" d="M46 87h38v17H46z"/><path fill="#332b29" d="M51 90h28v9H51z"/>
 <path fill="#151313" d="M60 89h10v6H60z"/><path fill="#b8aa94" d="M53 99h7v5h-7zm21 0h7v5h-7z"/>
 <path fill="#26201e" d="M27 63V18h21v39H37v12z"/><path fill="#4b4039" d="M33 24h9v33h-9z"/>
 <path fill="#26201e" d="M80 60V11h22v53H91V60z"/><path fill="#4c4038" d="M86 17h10v39H86z"/>
 <path fill="#79675a" d="M34 20h8v27h-8zm54-4h8v32h-8z"/>
 <path fill="#2a2421" d="M25 112h16v25H25zm62 0h16v25H87z"/>
 <path fill="#9b8b73" d="M28 115h8v17h-8zm64 0h8v17h-8z"/>
 <path fill="#8d252b" d="M51 119h25v8H51z"/><path fill="#c6a36e" d="M61 116h7v15h-7z"/>
 <path fill="#b5a58b" d="M80 109h14v14H80z"/><path fill="#292522" d="M83 112h8v8h-8z"/>
 <path fill="#b5a58b" d="M34 94h7v17h-7zm54 0h7v17h-7z"/>
 <path fill="#9b927f" d="M35 102h7v5h-7zm51 0h7v5h-7z"/>
 <path fill="#272322" d="M17 130h15v9H17zm79 0h15v9H96z"/>
</g>
<g fill="none" stroke="#b7a58a" stroke-width="2">
 <path d="M37 106l-5 22m59-22 5 22M45 111l-4 18m46-18 4 18"/>
 <path d="M34 60l9 8m43-8-8 8M46 93l-7 9m43-9 7 9"/>
</g>
<g fill="#d0c2a5"><rect x="30" y="72" width="3" height="3"/><rect x="94" y="72" width="3" height="3"/><rect x="44" y="137" width="4" height="3"/><rect x="80" y="137" width="4" height="3"/></g>
<g fill="#17191a"><rect x="57" y="135" width="14" height="4"/><rect x="60" y="132" width="8" height="3"/></g>
<!-- Arkady's suit-specific details: crooked teeth, whiskers, bow tie, HOPPER badge and exposed spring hardware. -->
<g shape-rendering="crispEdges" stroke="#191717" stroke-width="2" stroke-linejoin="miter">
 <path d="M47 95l10-2 4 5-8 4-7-3z M69 94l11 1 4 5-10 3-7-4z" fill="#d8cbb1"/>
 <path d="M55 97v5m8-6v6m8-6v5" stroke="#302a27" stroke-width="2"/>
 <path d="M40 94l-17-4m18 8-20 5m60-9 18-5m-18 9 20 5" fill="none" stroke="#c1b19a"/>
 <path d="M48 111l-10 7 11 4 7-7z M78 111l10 7-11 4-7-7z" fill="#9b252d"/>
 <path d="M58 111h11v13H58z" fill="#b52d34"/>
 <path d="M68 126h22v13H68z" fill="#b5a58b"/>
 <path d="M70 128h18v9H70z" fill="#272322"/>
 <path d="M72 130h3v2h-3m5 0h5v2h-5m-5 2h10" stroke="#e2d5bb" stroke-width="1"/>
 <path d="M24 113h12v24H24z M92 113h12v24H92z" fill="#2b2926"/>
 <path d="M27 116h6v4h-6m0 5h6v4h-6m62-9h6v4h-6m0 5h6v4h-6" fill="none" stroke="#c2b49b" stroke-width="2"/>
 <path d="M30 118l-6 4 6 5-5 5m65-14 6 4-6 5 5 5" fill="none" stroke="#c0ad8e" stroke-width="2"/>
 <path d="M37 62l-8-7 7-4 8 7m42 4 8-7-7-4-8 7" fill="none" stroke="#9e8d77" stroke-width="3"/>
 <path d="M36 17l-5-8 10 5m45 3 8-9-1 13" fill="none" stroke="#b7a58a" stroke-width="2"/>
</g>
""")

print("Generated five original transparent pixel-edged mascot portraits:", ", ".join(p.name for p in sorted(OUT.glob("*.svg"))))
