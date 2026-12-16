#!/usr/bin/env python3
"""Generate the original PERERABOTKA Android/game icon as crisp pixel-art SVG."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

def build() -> str:
    # Custom HOPPER springlock rabbit silhouette: original design, not copied from an existing game.
    p = [
        '<rect width="128" height="128" fill="#091315"/>',
        '<rect x="5" y="5" width="118" height="118" fill="#101e20" stroke="#64736a" stroke-width="2"/>',
        '<rect x="10" y="10" width="108" height="108" fill="#142426" stroke="#283b39" stroke-width="2"/>',
        # Offset warning-light blocks and subtle industrial floor grid.
        '<path d="M12 20h18v3H12zM98 105h18v3H98zM18 98h7v3h-7zM103 24h7v3h-7z" fill="#8d4938"/>',
        '<path d="M16 38h96M16 90h96M34 14v100M94 14v100" stroke="#263b39" stroke-width="1"/>',
        # Uneven ears: left ear bent, right ear torn and taller.
        '<path d="M34 48L27 17 36 13 51 42 57 47 48 57z" fill="#3b4140" stroke="#080d0e" stroke-width="4"/>',
        '<path d="M79 44L91 12 101 15 96 53 89 59z" fill="#55514a" stroke="#080d0e" stroke-width="4"/>',
        '<path d="M33 39L31 21 36 20 45 42 40 45z" fill="#8a5145"/>',
        '<path d="M87 42L94 21 97 22 92 47z" fill="#a15b49"/>',
        '<path d="M89 14l5-7 5 5-4 5z" fill="#101e20"/>',
        # Head and worn plush planes.
        '<path d="M28 52L38 39 52 35 78 37 94 48 101 68 96 91 82 103 47 104 31 91 24 72z" fill="#56534c" stroke="#080d0e" stroke-width="5"/>',
        '<path d="M34 55L45 44 58 42 54 57 42 68 31 69z" fill="#777066"/>',
        '<path d="M72 42L88 49 95 64 83 61 74 53z" fill="#302f2c"/>',
        '<path d="M31 77l12 2 4 14-10-4zM82 84l12-9-3 15-10 8z" fill="#383b37"/>',
        '<path d="M43 98l8-5 8 4 8-4 9 5-8 7H49z" fill="#252c2a"/>',
        # Asymmetric dark sockets with one tiny amber pupil.
        '<path d="M35 61l8-9 13 1 5 9-5 9-15 1z" fill="#101719"/>',
        '<path d="M70 58l8-8 12 5 2 11-10 7-11-5z" fill="#0b1214"/>',
        '<rect x="78" y="58" width="4" height="4" fill="#e0a34e"/>',
        '<rect x="80" y="56" width="2" height="2" fill="#ffe1a0"/>',
        # Crooked muzzle, teeth, whiskers.
        '<path d="M45 75l13-8 13 2 13 10-7 14-17 4-17-9z" fill="#928777" stroke="#111817" stroke-width="3"/>',
        '<path d="M55 79l7-3 5 5-4 6-8-2zM69 79l8 2 2 7-8-1z" fill="#b9a98e"/>',
        '<path d="M59 86l7 1-1 9-6-1zM70 86l6 1-1 6-5-1z" fill="#e0d4bd" stroke="#3b332d" stroke-width="1"/>',
        '<path d="M43 79L19 73M43 84L17 86M84 80l25-9M84 86l27 4" stroke="#b3a78f" stroke-width="2"/>',
        # Exposed springlock mechanisms and metal rivets.
        '<path d="M26 57l-6 7 6 6-5 7 8 5M98 55l8 6-5 8 6 6-7 7" fill="none" stroke="#b28b55" stroke-width="3"/>',
        '<path d="M29 58l-4 6 4 5-4 6M96 57l5 5-4 7 5 6" fill="none" stroke="#d2b178" stroke-width="1.5"/>',
        '<rect x="30" y="88" width="5" height="5" fill="#a77f4b"/><rect x="92" y="88" width="5" height="5" fill="#a77f4b"/>',
        '<rect x="24" y="69" width="4" height="4" fill="#c19a5e"/><rect x="99" y="70" width="4" height="4" fill="#c19a5e"/>',
        # Red bow tie and small HOPPER badge.
        '<path d="M53 106L42 99 42 113 54 109 64 114 64 101z" fill="#873c35" stroke="#171817" stroke-width="3"/>',
        '<rect x="59" y="101" width="8" height="9" fill="#b34b3e" stroke="#171817" stroke-width="2"/>',
        '<rect x="69" y="106" width="18" height="8" fill="#b7a982" stroke="#171817" stroke-width="1"/>',
        '<path d="M72 109h12" stroke="#4b5148" stroke-width="1"/>',
        # Pixel highlights and frame corners.
        '<path d="M14 14h12v2H14zM14 14v12h2V14zM114 14h-12v2h12zM114 14v12h-2V14zM14 114h12v-2H14zM14 114v-12h2v12zM114 114h-12v-2h12zM114 114v-12h-2v12z" fill="#9b9b7f"/>',
        '<rect x="18" y="117" width="92" height="3" fill="#8b4839"/>',
    ]
    return '<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128"><g shape-rendering="crispEdges">' + ''.join(p) + '</g></svg>'

def main() -> None:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("art/icon.svg")
    target.parent.mkdir(parents=True, exist_ok=True)
    data = build()
    ET.fromstring(data)
    target.write_text(data, encoding="utf-8")
    print(f"Generated original 128x128 PERERABOTKA pixel app icon: {target}")

if __name__ == "__main__":
    main()
