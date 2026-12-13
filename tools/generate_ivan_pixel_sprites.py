#!/usr/bin/env python3
"""Generate Ivan's detailed 2D pixel-art sprites: idle and two walking poses."""
from pathlib import Path
import sys


def sprite(pose: str) -> str:
    walking = pose != "idle"
    left_step = -1 if pose == "walk_a" else (1 if pose == "walk_b" else 0)
    leg_l = left_step * 5
    leg_r = -left_step * 5
    arm_l = -left_step * 4
    arm_r = left_step * 4
    # 96x144 source is rendered at 32x48 in-game with nearest-neighbour filtering.
    # Hard-edged layered shapes keep the silhouette readable at the game's native scale.
    p = [
        '<ellipse cx="48" cy="133" rx="25" ry="5" fill="#030607" opacity=".72"/>',
        # Boots and cargo trousers.
        f'<path d="M31 {91+leg_l}h15l-1 27-4 9H27l2-8z" fill="#20282b" stroke="#090e10" stroke-width="3"/>',
        f'<path d="M51 {91+leg_r}h15l4 27-2 9H49l-2-9z" fill="#171f22" stroke="#090e10" stroke-width="3"/>',
        f'<path d="M29 {119+leg_l}h16l4 6-3 7H23l-2-4z" fill="#303638" stroke="#080d0f" stroke-width="3"/>',
        f'<path d="M49 {119+leg_r}h18l7 7-3 6H49l-3-5z" fill="#272f32" stroke="#080d0f" stroke-width="3"/>',
        f'<path d="M27 {124+leg_l}h17l3 4-2 4H21l-2-3z" fill="#101719"/>',
        f'<path d="M50 {124+leg_r}h18l6 4-2 4H49l-3-3z" fill="#0d1417"/>',
        '<path d="M30 98l13 3-2 4-12-2m24-2 12-3 2 5-12 3" fill="none" stroke="#59615c" stroke-width="2"/>',
        '<path d="M29 109h13m13 0h12" stroke="#11191c" stroke-width="3"/>',
        # Jacket silhouette and shoulder volume.
        '<path d="M31 53l-9 7-8 20 7 11 8-5 4-20 4-9z" fill="#11191c" stroke="#080d0f" stroke-width="3"/>',
        '<path d="M65 53l9 7 8 20-7 11-8-5-4-20-4-9z" fill="#0d1518" stroke="#080d0f" stroke-width="3"/>',
        '<path d="M31 52h34l9 14-4 36-8 7H34l-8-8-3-34z" fill="#20292d" stroke="#080e10" stroke-width="3"/>',
        '<path d="M34 57h28l6 10-4 31H31l-4-31z" fill="#364044"/>',
        '<path d="M28 68l7-7 4 9-5 29-6-4z" fill="#283438"/>',
        '<path d="M68 68l-7-7-4 9 5 29 6-4z" fill="#202a2e"/>',
        # Shirt, collar and zipper.
        '<path d="M39 54h18l8 13-7 34H38l-7-34z" fill="#b4a994"/>',
        '<path d="M41 57l7 9 7-9 5 8-7 12-5-4-5 4-7-12z" fill="#d0c6b3"/>',
        '<path d="M47 66h3v33h-3z" fill="#3a4140"/>',
        '<path d="M44 79h4v3h-4m4 10h4v3h-4" fill="#d4c9b5"/>',
        # Collar, jacket lapels, seams and pockets.
        '<path d="M33 55l13 10-5 10-11-10z" fill="#7e827a" stroke="#1b2427" stroke-width="2"/>',
        '<path d="M63 55L51 65l5 10 11-10z" fill="#69716d" stroke="#1b2427" stroke-width="2"/>',
        '<path d="M27 81h14v16H27z" fill="#283438" stroke="#11191c" stroke-width="2"/>',
        '<path d="M55 81h14v16H55z" fill="#263236" stroke="#11191c" stroke-width="2"/>',
        '<path d="M29 84h10m-10 3h10m18-3h10m-10 3h10" stroke="#59615d" stroke-width="1"/>',
        '<path d="M26 101l9 4m34-4-9 4" stroke="#778078" stroke-width="2" opacity=".65"/>',
        # HOPPER employee badge.
        '<path d="M55 70h13v9H55z" fill="#11191d" stroke="#a99e88" stroke-width="1"/>',
        '<circle cx="59" cy="74.5" r="2" fill="#c7b99b"/><path d="M63 73h4m-4 2h4" stroke="#d1c7b4" stroke-width="1"/>',
        # Arms and hands with opposing walk swing.
        f'<path d="M24 67l-7 {15+arm_l} 4 9 9-13-2-9z" fill="#293438" stroke="#11191c" stroke-width="2"/>',
        f'<path d="M72 67l7 {15+arm_r} -4 9-9-13 2-9z" fill="#202b2f" stroke="#11191c" stroke-width="2"/>',
        f'<path d="M18 {88+arm_l}l-3 7 4 6 7-4-1-8z" fill="#a1846d" stroke="#3b2e27" stroke-width="2"/>',
        f'<path d="M78 {88+arm_r}l3 7-4 6-7-4 1-8z" fill="#9a7c65" stroke="#3b2e27" stroke-width="2"/>',
        # Wristwatch on the left side of the displayed sprite.
        f'<path d="M70 {83+arm_r}h7v10h-7z" fill="#11191b" stroke="#090e10" stroke-width="1"/>',
        f'<path d="M71 {85+arm_r}h5v6h-5z" fill="#c0ad86" stroke="#35352e" stroke-width="1"/>',
        f'<path d="M73 {86+arm_r}v3m0-3 2 2" stroke="#202a2a" stroke-width="1"/>',
        # Neck and face.
        '<path d="M42 47h13v10H42z" fill="#8d705d"/>',
        '<path d="M34 25h29v28l-6 8H40l-7-9z" fill="#b08e77" stroke="#342a25" stroke-width="3"/>',
        '<path d="M35 37l-4 10 5 8 5-7z M62 37l5 10-5 8-5-7z" fill="#987760"/>',
        '<path d="M37 39h9v4h-9zm15 0h9v4h-9z" fill="#17191a"/>',
        '<path d="M39 40h4v2h-4zm15 0h4v2h-4z" fill="#e2d6c1"/>',
        '<path d="M47 43h5v7h-5z" fill="#98765f"/>',
        '<path d="M43 52h11" stroke="#60493e" stroke-width="2"/>',
        '<path d="M44 54h9" stroke="#d2ad91" stroke-width="1"/>',
        '<path d="M36 31h25v6H36z" fill="#3a302a" opacity=".55"/>',
        # Messy layered black hair framing the tired face.
        '<path d="M31 34l-2-13 9-10 8 3 6-8 8 9 9 5-3 19-5-8-5 9-5-9-5 7-5-8-6 11z" fill="#17191b" stroke="#080d0f" stroke-width="3"/>',
        '<path d="M34 21l8-10 5 5-5 15-6 8-4-5z M49 14l8-8 7 8-6 17-5 5-4-11z" fill="#27292a"/>',
        '<path d="M31 25l-5 8 4 15 5-8-1-9m34-6 5 10-4 13-5-9 1-9" fill="#1c2021"/>',
        '<path d="M39 18l7-8m8 7 6-6m-25 20 5-5m21 0 4 5" stroke="#454543" stroke-width="2"/>',
        '<path d="M39 35l4-3m11 0 5 3" stroke="#111517" stroke-width="2"/>',
        # Subtle jacket wear and pixel highlights.
        '<path d="M24 74l4-4m42 4 4-4M33 91l4 2m25-2-4 2M36 105h7m10 0h7" stroke="#879087" stroke-width="1" opacity=".7"/>',
        '<path d="M31 61l4-3m26 0 4 3M39 70h4m11 0h4" stroke="#c1b6a0" stroke-width="1" opacity=".55"/>',
    ]
    if walking:
        p += [
            '<path d="M31 113l-3 5m34-5 3 5" stroke="#758078" stroke-width="2"/>',
            '<path d="M22 80l-3 5m56-5 3 5" stroke="#67736e" stroke-width="2"/>',
        ]
    else:
        p += [
            '<path d="M37 45h5m13 0h5" stroke="#d3b99e" stroke-width="1"/>',
            '<path d="M30 92h6m29-6h5" stroke="#66736c" stroke-width="1"/>',
        ]
    detail = """
<g shape-rendering="crispEdges" fill="none" stroke-linecap="square">
 <path d="M25 62l7-4m-5 8 6-4m39 0-6-4m4 8-6-4" stroke="#66736c" stroke-width="1.2"/>
 <path d="M32 72h8m19 0h8M31 76h7m22 0h7" stroke="#8b9588" stroke-width="1"/>
 <path d="M39 80l4 4m15-4-4 4M36 88h7m17 0h7" stroke="#b3a68e" stroke-width="1"/>
 <path d="M34 96h8m18 0h8M35 100h6m20 0h6" stroke="#69766e" stroke-width="1.2"/>
 <path d="M40 107l-2 4m18-4 2 4" stroke="#a49a83" stroke-width="1"/>
 <path d="M38 27l4-5m9-7 5-4m5 9 4 4" stroke="#555552" stroke-width="1.2"/>
</g>
<g fill="#c2b69b"><rect x="34" y="65" width="2" height="2"/><rect x="63" y="65" width="2" height="2"/><rect x="30" y="103" width="2" height="2"/><rect x="65" y="103" width="2" height="2"/></g>
<path d="M46 76h5v2h-5m-2 5h9" fill="none" stroke="#d0b99d" stroke-width="1"/>
"""
    return \'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="384" viewBox="0 0 128 192"><g transform="scale(1.333333)" shape-rendering="crispEdges">\' + \'\'.join(p) + detail + \'</g>\' + """<g shape-rendering="crispEdges" fill="none" stroke-linecap="square">
 <path d="M39 91h12m29 0h12M41 96h9m30 0h9M43 105h10m27 0h10" stroke="#859087" stroke-width="1.2"/>
 <path d="M62 83v48m-4-40h8m-8 9h8m-8 9h8" stroke="#a99b80" stroke-width="1"/>
 <path d="M44 118l-3 6m14-6-2 6m30-6 3 6m-14-6 2 6" stroke="#b6a58b" stroke-width="1.2"/>
 <path d="M42 43l5-6m13 1 4-5m-23 19 4-4" stroke="#4b4d4a" stroke-width="1.3"/>
</g>
<g fill="#c6b89e"><rect x="42" y="101" width="2" height="2"/><rect x="88" y="101" width="2" height="2"/><rect x="48" y="142" width="2" height="2"/><rect x="82" y="142" width="2" height="2"/></g>""" + \'</svg>\'


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("art/player_sprites")
    out.mkdir(parents=True, exist_ok=True)
    for pose in ("idle", "walk_a", "walk_b"):
        (out / f"ivan_{pose}.svg").write_text(sprite(pose), encoding="utf-8")
    print("Generated detailed Ivan idle/walk pixel-art poses with HOPPER uniform, face and wristwatch.")


if __name__ == "__main__":
    main()
