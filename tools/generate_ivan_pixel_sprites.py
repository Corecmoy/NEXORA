#!/usr/bin/env python3
"""Generate original detailed 2D pixel-art animation poses for Ivan."""
from pathlib import Path
import sys

def sprite(pose: str) -> str:
    step = -1 if pose == "walk_a" else (1 if pose == "walk_b" else 0)
    leg_l = step * 8
    leg_r = -step * 8
    arm_l = -step * 5
    arm_r = step * 5
    # Drawn on a 3x pixel grid; the game downsamples this to a crisp 32x48 sprite.
    parts = [
      # Back shadow, boots and trousers.
      '<path d="M25 126h48v5H25z" fill="#080c0e" opacity=".55"/>',
      f'<path d="M34 91h14l{leg_l} 27-3 8H29l2-8z" fill="#293437" stroke="#101719" stroke-width="3"/>',
      f'<path d="M51 91h14l{leg_r} 27-3 8H46l2-8z" fill="#202b2e" stroke="#101719" stroke-width="3"/>',
      f'<path d="M29 {119+leg_l}h17v8H27l-3-3v-3z" fill="#343a38" stroke="#101719" stroke-width="2"/>',
      f'<path d="M49 {119+leg_r}h18l3 5-3 3H47v-5z" fill="#343a38" stroke="#101719" stroke-width="2"/>',
      f'<path d="M28 {124+leg_l}h18v5H25l-2-3z" fill="#11191c" stroke="#070b0d" stroke-width="2"/>',
      f'<path d="M49 {124+leg_r}h20l3 4-2 2H48z" fill="#11191c" stroke="#070b0d" stroke-width="2"/>',
      # Heavy work jacket and inner shirt.
      '<path d="M31 55h34l8 13-4 31-7 7H34l-8-8-3-29z" fill="#111a1d" stroke="#080e10" stroke-width="3"/>',
      '<path d="M35 58h26l7 10-4 31H32l-4-31z" fill="#344044" stroke="#182225" stroke-width="2"/>',
      '<path d="M39 59h18l-3 13-6 7-7-7z" fill="#9b927f"/>',
      '<path d="M46 69h6v27h-6z" fill="#1b2528"/>',
      '<path d="M35 79l-4 19 5 5 6-20z M61 79l5 19-5 5-6-20z" fill="#202b2f"/>',
      # Collar, seams, pocket and employee badge.
      '<path d="M35 57l11 9-5 8-9-9z M61 57l-10 9 5 8 9-9z" fill="#a69b85" stroke="#222a29" stroke-width="2"/>',
      '<path d="M31 83l12 2-1 13H31z" fill="#263337" stroke="#101719" stroke-width="2"/>',
      '<path d="M52 83h12v14H52z" fill="#293639" stroke="#101719" stroke-width="2"/>',
      '<path d="M55 86h7v8h-7z" fill="#c1b18d"/><path d="M57 88h3v2h-3z" fill="#52665f"/>',
      '<path d="M48 78v20" stroke="#111a1d" stroke-width="2"/>',
      '<path d="M33 103h31" stroke="#65706a" stroke-width="2" opacity=".7"/>',
      # Arms swing opposite the legs; hands remain visible.
      f'<path d="M29 66l-7 {15+arm_l} 4 7 9-14-2-8z" fill="#29373a" stroke="#111719" stroke-width="2"/>',
      f'<path d="M66 66l7 {15+arm_r} -4 7-9-14 2-8z" fill="#202c30" stroke="#111719" stroke-width="2"/>',
      f'<path d="M22 {84+arm_l}l-3 7 4 5 6-4-1-7z" fill="#987b63" stroke="#332820" stroke-width="2"/>',
      f'<path d="M73 {84+arm_r}l3 7-4 5-6-4 1-7z" fill="#987b63" stroke="#332820" stroke-width="2"/>',
      # A battered analog wristwatch on Ivan's right wrist, visible on the in-game sprite.
      f'<path d="M69 {82+arm_r}h7v8h-7z" fill="#171e20" stroke="#080d0e" stroke-width="1"/>',
      f'<path d="M70 {83+arm_r}h5v5h-5z" fill="#b09b76" stroke="#282b27" stroke-width="1"/>',
      f'<path d="M71 {84+arm_r}h3v3h-3z" fill="#17282a"/>',
      f'<path d="M72 {84+arm_r}v2m0-2 1 1" stroke="#d4c7a6" stroke-width="1"/>',
      # Head, hair, ears, eyes and tired expression.
      '<path d="M36 29h25v27H36z" fill="#9b8067" stroke="#342a23" stroke-width="3"/>',
      '<path d="M33 32h31v9H33z" fill="#252626" stroke="#101516" stroke-width="2"/>',
      '<path d="M36 25h27l4 9H32z" fill="#1d2324" stroke="#090e10" stroke-width="3"/>',
      '<path d="M34 34l-4 10 5 8 5-9z M62 34l5 10-5 8-5-9z" fill="#252a29"/>',
      '<path d="M38 40h7v4h-7z M53 40h7v4h-7z" fill="#1a1b1a"/>',
      '<path d="M40 41h3v2h-3z M55 41h3v2h-3z" fill="#d9cdb5"/>',
      '<path d="M47 44h5v5h-5z" fill="#80634f"/>',
      '<path d="M43 51h12" stroke="#594438" stroke-width="2"/>',
      '<path d="M43 53h10" stroke="#c0a184" stroke-width="1"/>',
      # Ear/neck, jacket wear, stitching and small reflective details.
      '<path d="M43 54h12v5H43z" fill="#80644f"/>',
      '<path d="M29 72l4 3m31-3-4 3M35 95l5 2m18-2-5 2" stroke="#7d8980" stroke-width="2"/>',
      '<path d="M37 112h7m9 0h7" stroke="#59645f" stroke-width="2"/>',
      '<path d="M31 120h5m29 0h5" stroke="#68716b" stroke-width="2"/>',
      '<path d="M39 33h5m12 0h5" stroke="#515b58" stroke-width="2"/>',
      '<path d="M28 66l-3 7m42-7 3 7" stroke="#65716d" stroke-width="2"/>',
      '<path d="M45 73h7" stroke="#d0c4aa" stroke-width="2"/>',
    ]
    if pose == "idle":
        parts += [
          '<path d="M30 91h6v4h-6zm29 0h6v4h-6z" fill="#53605b"/>',
          '<path d="M39 47h4m12 0h4" stroke="#b49b7d" stroke-width="1"/>',
        ]
    else:
        parts += [
          '<path d="M31 108l-3 7m35-7 3 7" stroke="#8a9388" stroke-width="2"/>',
          '<path d="M36 62l-4 8m28-8 4 8" stroke="#748078" stroke-width="2"/>',
        ]
    return '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="144" viewBox="0 0 96 144"><g shape-rendering="crispEdges">' + ''.join(parts) + '</g></svg>'

def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("art/player_sprites")
    out.mkdir(parents=True, exist_ok=True)
    for pose in ("idle", "walk_a", "walk_b"):
        (out / f"ivan_{pose}.svg").write_text(sprite(pose), encoding="utf-8")
    print("Generated detailed Ivan idle/walk pixel-art poses.")

if __name__ == "__main__":
    main()
