#!/usr/bin/env python3
"""Generate original transparent, crisp-edged Ivan pixel sprites for PERERABOTKA."""
from pathlib import Path
import sys

def sprite(pose: str) -> str:
    walk = pose != "idle"
    left_leg = -7 if pose == "walk_a" else (7 if pose == "walk_b" else 0)
    right_leg = -left_leg
    left_arm = 5 if pose == "walk_a" else (-5 if pose == "walk_b" else 0)
    right_arm = -left_arm
    # Pixel clusters are deliberately aligned to a 4px grid for crisp downscaling.
    parts = [
      '<rect x="28" y="126" width="40" height="5" fill="#080d0f" opacity=".55"/>',
      f'<path d="M37 91h11v{27+left_leg}H36z" fill="#222b2e" stroke="#0a1113" stroke-width="2"/>',
      f'<path d="M51 91h11v{27+right_leg}H51z" fill="#182124" stroke="#0a1113" stroke-width="2"/>',
      f'<path d="M34 {116+left_leg}h16v7H34z M50 {116+right_leg}h16v7H50z" fill="#282b2a" stroke="#0a1113" stroke-width="2"/>',
      '<path d="M33 53h30l7 42-9 10H35l-8-10z" fill="#202a2d" stroke="#090f11" stroke-width="3"/>',
      '<path d="M36 58h24l4 31H32z" fill="#354345"/>',
      '<path d="M39 59l9 8 9-8-3 20H42z" fill="#9a927f"/>',
      '<path d="M47 66v29" stroke="#151e20" stroke-width="3"/>',
      '<path d="M36 70l-6 22 5 5 7-22z M60 70l6 22-5 5-7-22z" fill="#283336" stroke="#0a1113" stroke-width="2"/>',
      f'<path d="M31 77l-5 {12+left_arm} 5 5 7-13z" fill="#9b8067" stroke="#332820" stroke-width="2"/>',
      f'<path d="M65 77l5 {12+right_arm} -5 5-7-13z" fill="#9b8067" stroke="#332820" stroke-width="2"/>',
      '<path d="M43 79h10v13H43z" fill="#c2b58f" stroke="#4c4a3e" stroke-width="2"/>',
      '<path d="M46 81h4v5h-4z" fill="#6e766d"/>',
      '<path d="M37 34h22v24H37z" fill="#9b8067" stroke="#332820" stroke-width="3"/>',
      '<path d="M35 30h26v8H35z" fill="#282725" stroke="#111719" stroke-width="2"/>',
      '<path d="M39 41h5v3h-5z M52 41h5v3h-5z" fill="#171a19"/>',
      '<path d="M44 50h8" stroke="#6c5141" stroke-width="2"/>',
      '<path d="M34 34l4-8h24l4 8" fill="#282725" stroke="#111719" stroke-width="2"/>',
      '<path d="M34 55h6l-4 6-5-3z M56 55h6l3 3-5 3z" fill="#b6a48a"/>',
      '<path d="M31 62l-5 8 3 4 7-7 M65 62l5 8-3 4-7-7" fill="#3c4846"/>',
      '<path d="M34 68l-3 7 M62 68l3 7" stroke="#748078" stroke-width="2"/>',
      '<path d="M38 96h5v13h-5z M54 96h5v13h-5z" fill="#11191b"/>',
      '<path d="M39 106h4v3h-4z M55 106h4v3h-4z" fill="#59615b"/>',
    ]
    if walk:
        parts += ['<path d="M42 70l-7 12 M55 70l7 12" stroke="#879087" stroke-width="2"/>']
    return '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="144" viewBox="0 0 96 144"><g shape-rendering="crispEdges">' + ''.join(parts) + '</g></svg>'

def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("art/player_sprites")
    out.mkdir(parents=True, exist_ok=True)
    for pose in ("idle", "walk_a", "walk_b"):
        (out / f"ivan_{pose}.svg").write_text(sprite(pose), encoding="utf-8")
    print("Generated three transparent Ivan pixel-art poses.")
if __name__ == "__main__":
    main()
