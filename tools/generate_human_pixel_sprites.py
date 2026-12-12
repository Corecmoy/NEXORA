#!/usr/bin/env python3
"""Generate original, three-pose 2D pixel-art sprites for Asya and Boris."""
from pathlib import Path
import sys

def svg(character: str, pose: str) -> str:
    walking = pose != "idle"
    step = -1 if pose == "walk_a" else (1 if pose == "walk_b" else 0)
    ll, lr = step * 7, -step * 7
    if character == "asya":
        # Young archivist: tied-back dark hair, muted teal staff jacket, cream shirt,
        # slim trousers, worn shoes and a red access-card clip.
        parts = [
          '<path d="M25 127h46v4H25z" fill="#080c0e" opacity=".6"/>',
          f'<path d="M34 91h12l{ll} 28-3 8H29l2-9z" fill="#252f31" stroke="#111719" stroke-width="3"/>',
          f'<path d="M51 91h12l{lr} 28-3 8H46l2-9z" fill="#20292c" stroke="#111719" stroke-width="3"/>',
          f'<path d="M28 {121+ll}h19v7H25l-2-3z M47 {121+lr}h22l3 5-3 3H47z" fill="#171e20" stroke="#090e10" stroke-width="2"/>',
          '<path d="M31 57h34l8 13-5 32-8 7H34l-8-8-3-30z" fill="#273638" stroke="#101719" stroke-width="3"/>',
          '<path d="M36 60h25l6 10-4 30H32l-4-30z" fill="#52615e" stroke="#1b2929" stroke-width="2"/>',
          '<path d="M40 60h16l-4 13-5 5-7-7z" fill="#d0c3a9"/>',
          '<path d="M47 75h4v23h-4z" fill="#263337"/>',
          '<path d="M29 70l-7 17 5 7 9-15z M66 70l7 17-5 7-9-15z" fill="#354649" stroke="#172123" stroke-width="2"/>',
          f'<path d="M22 {88+step*4}l-3 7 5 5 6-4-1-8z M74 {88-step*4}l3 7-5 5-6-4 1-8z" fill="#a17e65" stroke="#352a24" stroke-width="2"/>',
          '<path d="M54 82h9v13h-9z" fill="#b5a27e" stroke="#343c39" stroke-width="1"/><path d="M56 85h5v2h-5z" fill="#8a3c35"/>',
          '<path d="M37 29h24v28H37z" fill="#ad8a70" stroke="#3b2b24" stroke-width="3"/>',
          '<path d="M33 27h31v13H33z" fill="#211f20" stroke="#0d1112" stroke-width="2"/>',
          '<path d="M34 34l-5 12 5 13 8-7-3-15z M61 34l7 9-4 13-8-5 2-15z" fill="#282526"/>',
          '<path d="M62 43h10v22H62z" fill="#30292a"/><path d="M65 57h8v8h-8z" fill="#211e20"/>',
          '<path d="M39 41h7v3h-7z M53 41h7v3h-7z" fill="#17191a"/><path d="M41 42h2v2h-2z M55 42h2v2h-2z" fill="#e1d3b8"/>',
          '<path d="M46 47h6v4h-6z" fill="#795b4b"/><path d="M43 53h12" stroke="#62493d" stroke-width="2"/>',
          '<path d="M35 58h26" stroke="#c1b59c" stroke-width="2"/>',
          '<path d="M28 75l5 3m33-3-5 3M35 97l5 2m18-2-5 2" stroke="#82908a" stroke-width="2"/>',
        ]
    else:
        # Boris: broad-shouldered maintenance supervisor, close-cropped hair,
        # heavy olive work jacket, radio, ID lanyard and reinforced boots.
        parts = [
          '<path d="M18 127h60v4H18z" fill="#080c0e" opacity=".6"/>',
          f'<path d="M31 91h17l{ll} 28-3 8H26l2-9z M53 91h17l{lr} 28-3 8H48l2-9z" fill="#303633" stroke="#101514" stroke-width="3"/>',
          f'<path d="M25 {121+ll}h22v7H22l-2-3z M49 {121+lr}h25l3 5-3 3H49z" fill="#171b1a" stroke="#080b0b" stroke-width="2"/>',
          '<path d="M24 55h49l9 15-6 34-10 7H29l-9-9-3-31z" fill="#303b37" stroke="#101615" stroke-width="4"/>',
          '<path d="M30 60h37l7 10-5 30H27l-5-30z" fill="#46534c" stroke="#1a2420" stroke-width="2"/>',
          '<path d="M39 59h20l-5 14-5 7-6-7z" fill="#b9ad96"/>',
          '<path d="M47 77h5v23h-5z" fill="#252e2a"/>',
          '<path d="M23 67l-8 19 6 9 11-16z M74 67l9 19-6 9-11-16z" fill="#39433d" stroke="#1b2420" stroke-width="2"/>',
          f'<path d="M15 {88+step*4}l-3 8 6 6 7-5-2-8z M83 {88-step*4}l3 8-6 6-7-5 2-8z" fill="#a17d62" stroke="#35291f" stroke-width="2"/>',
          '<path d="M52 81h12v17H52z" fill="#b6a681" stroke="#303b35" stroke-width="1"/><path d="M55 84h6v3h-6z" fill="#5b6d62"/>',
          '<path d="M26 82h10v14H26z" fill="#252f2c" stroke="#121a17" stroke-width="1"/>',
          '<path d="M36 29h29v28H36z" fill="#a17f65" stroke="#392b23" stroke-width="3"/>',
          '<path d="M32 27h36v12H32z" fill="#242321" stroke="#0d1110" stroke-width="3"/>',
          '<path d="M35 34l-3 11 5 9 5-8-1-12z M65 34l4 10-5 10-5-8 1-12z" fill="#292827"/>',
          '<path d="M40 42h7v3h-7z M54 42h7v3h-7z" fill="#171918"/><path d="M42 43h2v2h-2z M56 43h2v2h-2z" fill="#ddd0b6"/>',
          '<path d="M48 48h6v4h-6z" fill="#795a48"/><path d="M43 54h15" stroke="#604638" stroke-width="2"/>',
          '<path d="M31 59h39" stroke="#7d8980" stroke-width="2"/>',
          '<path d="M28 73l6 4m34-4-6 4M30 96l7 2m28-2-7 2" stroke="#859087" stroke-width="2"/>',
        ]
    if walking:
        parts += ['<path d="M30 112l-4 7m38-7 4 7" stroke="#9ba39a" stroke-width="2"/>']
    else:
        parts += ['<path d="M34 92h7m19 0h7" stroke="#77847b" stroke-width="2"/>']
    return '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="144" viewBox="0 0 96 144"><g shape-rendering="crispEdges">' + ''.join(parts) + '</g></svg>'

def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("art/human_sprites")
    out.mkdir(parents=True, exist_ok=True)
    for person in ("asya", "boris"):
        for pose in ("idle", "walk_a", "walk_b"):
            (out / f"{person}_{pose}.svg").write_text(svg(person, pose), encoding="utf-8")
    print("Generated six original human character poses.")

if __name__ == "__main__":
    main()
