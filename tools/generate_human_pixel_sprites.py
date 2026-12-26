#!/usr/bin/env python3
"""Generate original, three-pose 2D pixel-art sprites for Asya and Boris."""
from pathlib import Path
import sys

def high_res_detail(character: str) -> str:
    """Extra authored highlights and seams on the 128x192 character canvas."""
    layers = {
      "asya": '<g fill="none" stroke="#a9b9ac" stroke-width="1.2" shape-rendering="crispEdges"><path d="M38 88h13m30 0h13M40 94h10m30 0h10M45 109h12m18 0h12M47 125h9m18 0h9"/><path d="M62 88v50m-4-39h8m-8 9h8"/><path d="M43 44l5-6m17 2 5-6m-26 20 4-4"/></g><g fill="#d0c3a9"><rect x="41" y="98" width="2" height="2"/><rect x="87" y="98" width="2" height="2"/><rect x="49" y="139" width="2" height="2"/></g>',
      "boris": '<g fill="none" stroke="#a7b0a1" stroke-width="1.2" shape-rendering="crispEdges"><path d="M34 88h13m35 0h13M36 94h11m33 0h11M43 111h13m19 0h13M45 127h10m20 0h10"/><path d="M64 89v47m-4-35h8m-8 9h8"/><path d="M39 42l-4-6m35 5 5-6"/></g><g fill="#c6b89a"><rect x="38" y="99" width="2" height="2"/><rect x="90" y="99" width="2" height="2"/><rect x="53" y="139" width="2" height="2"/></g>',
      "cafe_owner": '<g fill="none" stroke="#c7b28d" stroke-width="1.2" shape-rendering="crispEdges"><path d="M38 89h14m28 0h14M42 96h10m26 0h10M46 109h12m14 0h12M48 124h10m12 0h10"/><path d="M61 91v43m-4-32h8"/><path d="M44 46l5-6m19 3 5-6"/></g><g fill="#ddc59b"><rect x="45" y="101" width="2" height="2"/><rect x="82" y="101" width="2" height="2"/></g>',
      "arkady": '<g fill="none" stroke="#c2b095" stroke-width="1.3" shape-rendering="crispEdges"><path d="M35 88h14m32 0h14M38 95h11m29 0h11M43 111h13m18 0h13M45 127h10m20 0h10"/><path d="M63 87v50m-4-38h8m-8 9h8"/><path d="M43 43l-4-6m28 5 5-7"/></g><g fill="#d3c2a5"><rect x="39" y="100" width="2" height="2"/><rect x="87" y="100" width="2" height="2"/><rect x="51" y="139" width="2" height="2"/></g>'
    }
    return layers.get(character, "")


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
    # Fine pixel clusters: cloth folds, stitching, worn edges, face highlights and unique kit.
    if character == "asya":
        parts += [
          '<path d="M29 64l5-4m28 0 5 4M29 72l5 2m31-2-5 2" stroke="#9ba99e" stroke-width="1"/>',
          '<path d="M31 83h10v2H31zm24 0h10v2H55zM31 88h10v2H31zm24 0h10v2H55z" fill="#788780"/>',
          '<path d="M33 103l5 2m20-2 5 2M29 107l5 2m29-2 5 2" stroke="#111a1b" stroke-width="2"/>',
          '<path d="M55 78h12v17H55z" fill="#1b2929" stroke="#111819" stroke-width="1"/>',
          '<path d="M57 81h8v9h-8z" fill="#b9a783"/><path d="M59 83h4v2h-4m0 3h4v2h-4" fill="#52635c"/>',
          '<path d="M40 43h5m10 0h5" stroke="#e1cbb0" stroke-width="1"/>',
          '<path d="M46 48h5m-6 7h8" stroke="#684e43" stroke-width="1"/>',
          '<path d="M29 124h13m11 0h12" stroke="#69756d" stroke-width="1"/>',
          '<path d="M26 126h16m8 0h19" stroke="#899087" stroke-width="1"/>',
          '<path d="M68 74l4 4-2 5-4-3z" fill="#8d3c36"/>',
        ]
    else:
        parts += [
          '<path d="M23 64l7-4m39 4 7-4M22 73l7 3m42-3 7-3" stroke="#849087" stroke-width="1"/>',
          '<path d="M26 79h12v2H26zm33 0h12v2H59zM27 84h11v2H27zm32 0h11v2H59z" fill="#758078"/>',
          '<path d="M26 101l8 3m31-3 8-3M23 105l8 3m37-3 8-3" stroke="#131b18" stroke-width="2"/>',
          '<path d="M53 78h15v20H53z" fill="#1c2924" stroke="#101815" stroke-width="1"/>',
          '<path d="M56 82h9v10h-9z" fill="#b7a982"/><path d="M58 84h5v2h-5m0 3h5v2h-5" fill="#56675b"/>',
          '<path d="M31 41h7m25 0h6" stroke="#d3b99d" stroke-width="1"/>',
          '<path d="M46 48h7m-9 7h11" stroke="#604a3c" stroke-width="1"/>',
          '<path d="M26 123h17m9 0h18" stroke="#758078" stroke-width="1"/>',
          '<path d="M22 126h23m4 0h24" stroke="#8a9286" stroke-width="1"/>',
          '<path d="M18 88h8v3h-8zm55 0h8v3h-8z" fill="#1b2521"/>',
          '<path d="M78 77h5v12h-5z" fill="#222b27" stroke="#101614" stroke-width="1"/>',
        ]
    detail = """
<g fill="none" stroke-linecap="square" shape-rendering="crispEdges">
 <path d="M29 66l5-3m31 3-5-3M31 72h8m20 0h8M32 76h7m22 0h7" stroke="#91aaa1" stroke-width="1.2"/>
 <path d="M37 84h7m13 0h7M38 89h6m14 0h6" stroke="#c6b99e" stroke-width="1"/>
 <path d="M38 99l-2 5m27-5 2 5M41 105h8m7 0h7" stroke="#8b9990" stroke-width="1.2"/>
 <path d="M37 34l4-5m13-3 5-4m-23 13 3-3" stroke="#53504a" stroke-width="1.2"/>
</g>
<g fill="#c6b99e"><rect x="34" y="68" width="2" height="2"/><rect x="62" y="68" width="2" height="2"/><rect x="40" y="94" width="2" height="2"/><rect x="59" y="94" width="2" height="2"/></g>
"""
    if character == "boris":
        detail = detail.replace("#91aaa1", "#8a9993").replace("#c6b99e", "#b3a68e").replace("#53504a", "#444847")
    return '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="384" viewBox="0 0 128 192"><g transform="scale(1.333333)" shape-rendering="crispEdges">' + ''.join(parts) + detail + '</g>' + high_res_detail(character) + '</svg>'

def cafe_owner_svg(pose: str) -> str:
    step = -1 if pose == "walk_a" else (1 if pose == "walk_b" else 0)
    left = step * 6
    right = -step * 6
    parts = [
      '<ellipse cx="48" cy="132" rx="29" ry="5" fill="#080c0e" opacity=".62"/>',
      f'<path d="M32 96h14l{left} 25-3 9H27l2-8z M51 96h14l{right} 25-3 9H48l2-8z" fill="#34312e" stroke="#111516" stroke-width="3"/>',
      '<path d="M27 126h19l2 5H23z M49 126h20l4 5H49z" fill="#211e1d" stroke="#0a0e0f" stroke-width="2"/>',
      '<path d="M25 57h46l8 17-6 34-10 7H31l-9-10-4-31z" fill="#55463d" stroke="#171a19" stroke-width="4"/>',
      '<path d="M31 62h34l7 12-6 29H28l-5-29z" fill="#756052" stroke="#292523" stroke-width="2"/>',
      '<path d="M40 60h17l-4 14-5 8-7-8z" fill="#d0bfa4"/>',
      '<path d="M47 78h5v28h-5z" fill="#473a34"/>',
      '<path d="M24 68l-9 19 6 9 12-16z M72 68l9 18-6 10-12-16z" fill="#625247" stroke="#282321" stroke-width="2"/>',
      f'<path d="M15 {88+left}l-3 8 6 6 7-5-2-8z M83 {88+right}l3 8-6 6-7-5 2-8z" fill="#c19a7b" stroke="#49382e" stroke-width="2"/>',
      '<path d="M31 83h35v24H31z" fill="#a38a6d" stroke="#514235" stroke-width="2"/>',
      '<path d="M37 85h23v18H37z" fill="#d0c0a2"/><path d="M42 89h13v2H42m0 5h13v2H42" fill="#8a7965"/>',
      '<path d="M35 28h28v30H35z" fill="#c19a7b" stroke="#49382e" stroke-width="3"/>',
      '<path d="M30 30q-2-20 17-23 23 0 25 21l-5 15-7-10-8 7-7-9-10 10z" fill="#aaa59a" stroke="#393638" stroke-width="3"/>',
      '<path d="M29 24l-8 10 5 18 9-7-3-15z M65 20l12 9-4 19-9-5 3-13z" fill="#8c8984" stroke="#393638" stroke-width="2"/>',
      '<path d="M39 41h7v3h-7z M53 41h7v3h-7z" fill="#272322"/><path d="M41 42h2v2h-2z M55 42h2v2h-2z" fill="#eee0c8"/>',
      '<path d="M47 48h6v4h-6z" fill="#805d4e"/><path d="M43 54h14" stroke="#755347" stroke-width="2"/>',
      '<path d="M35 58h28" stroke="#d3c4aa" stroke-width="2"/>',
      '<path d="M27 73l7 3m33-3-7 3M30 98l8 2m20-2-8 2" stroke="#9d8873" stroke-width="2"/>',
      '<path d="M57 82h11v18H57z" fill="#242b28" stroke="#111719" stroke-width="1"/><path d="M60 85h5v7h-5z" fill="#bba77e"/>',
      '<path d="M71 105l8 9-4 4-8-9z" fill="#b6a681"/><circle cx="78" cy="118" r="3" fill="#b6a681"/>',
    ]
    if step:
        parts.append('<path d="M29 116l5 4m30-4-5 4" stroke="#c4b39b" stroke-width="2"/>')
    else:
        parts.append('<path d="M34 93h7m18 0h7" stroke="#a99a84" stroke-width="2"/>')
    detail = """
<g fill="none" stroke="#b4a07d" stroke-width="1.2" shape-rendering="crispEdges">
 <path d="M25 67h7m38 0h7M28 72h5m32 0h5M31 78h5m26 0h5"/>
 <path d="M38 92l-2 5m26-5 2 5M41 103h8m6 0h8"/>
 <path d="M34 32l4-5m12-2 4-4m7 8 4-4"/>
</g>
<g fill="#d0bc98"><rect x="34" y="70" width="2" height="2"/><rect x="64" y="70" width="2" height="2"/><rect x="42" y="98" width="2" height="2"/></g>
"""
    return '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="384" viewBox="0 0 128 192"><g transform="scale(1.333333)" shape-rendering="crispEdges">' + ''.join(parts) + detail + '</g>' + high_res_detail("cafe_owner") + '</svg>'

def arkady_svg(pose: str) -> str:
    step = -1 if pose == "walk_a" else (1 if pose == "walk_b" else 0)
    left = step * 7
    right = -step * 7
    parts = [
      '<ellipse cx="48" cy="132" rx="27" ry="5" fill="#050708" opacity=".68"/>',
      f'<path d="M32 94h14l{left} 28-3 9H27l2-8z M51 94h14l{right} 28-3 9H48l2-8z" fill="#171c1e" stroke="#080d0f" stroke-width="3"/>',
      '<path d="M27 126h19l2 5H23z M49 126h20l4 5H49z" fill="#090d0f" stroke="#050708" stroke-width="2"/>',
      '<path d="M24 55h48l8 16-7 36-10 8H30l-9-10-4-31z" fill="#25292a" stroke="#090e10" stroke-width="4"/>',
      '<path d="M31 60h34l7 12-6 30H28l-5-30z" fill="#3a4140" stroke="#151b1c" stroke-width="2"/>',
      '<path d="M39 59h19l-5 15-5 7-7-8z" fill="#b9a58c"/>',
      '<path d="M47 78h5v27h-5z" fill="#1b2223"/>',
      '<path d="M24 67l-9 20 6 9 12-17z M72 67l9 18-6 10-12-16z" fill="#202627" stroke="#0c1112" stroke-width="2"/>',
      f'<path d="M15 {87+left}l-3 8 6 6 7-5-2-8z M83 {87+right}l3 8-6 6-7-5 2-8z" fill="#a17f68" stroke="#30231e" stroke-width="2"/>',
      '<path d="M39 29h23v29H39z" fill="#a17e68" stroke="#332722" stroke-width="3"/>',
      '<path d="M34 31q0-23 18-26 18 2 24 20l-4 19-9-9-7 5-7-9-11 11z" fill="#77736d" stroke="#202426" stroke-width="3"/>',
      '<path d="M34 31l-9 13 5 17 10-8-3-15z M65 27l11 9-3 19-9-7 3-13z" fill="#5c5b57" stroke="#202426" stroke-width="2"/>',
      '<path d="M41 42h7v3h-7z M54 42h7v3h-7z" fill="#111517"/><path d="M43 43h2v2h-2z M56 43h2v2h-2z" fill="#e1d3b8"/>',
      '<path d="M48 49h5v5h-5z" fill="#735044"/><path d="M43 56h14" stroke="#47342f" stroke-width="2"/>',
      '<path d="M34 58h31" stroke="#777b75" stroke-width="2"/>',
      '<path d="M30 74l7 3m29-3-7 3M29 98l8 2m22-2-8 2" stroke="#626b68" stroke-width="2"/>',
      '<path d="M51 79h14v19H51z" fill="#101819" stroke="#080d0f" stroke-width="1"/><path d="M54 82h8v10h-8z" fill="#b5a27e"/>',
      '<path d="M30 70l-5 13m45-13 5 13" stroke="#7c8179" stroke-width="1"/>',
      '<path d="M25 107l11 5m35-5-11 5" stroke="#8d252b" stroke-width="2" opacity=".65"/>',
    ]
    if step:
        parts.append('<path d="M28 117l6 4m34-4-6 4" stroke="#9ba39a" stroke-width="2"/>')
    else:
        parts.append('<path d="M34 93h7m18 0h7" stroke="#7a817c" stroke-width="2"/>')
    detail = """
<g fill="none" stroke="#c2ad8b" stroke-width="1.2" shape-rendering="crispEdges">
 <path d="M25 65l5-5m39 5-5-5M28 74h7m29 0h7M34 83h6m20 0h6"/>
 <path d="M39 92h7m12 0h7M37 100l-2 5m28-5 2 5"/>
 <path d="M34 34l-3-5m27 3 5-5m4 8 4-4"/>
</g>
<g fill="#d0b38b"><rect x="32" y="69" width="2" height="2"/><rect x="65" y="69" width="2" height="2"/><rect x="42" y="105" width="2" height="2"/><rect x="57" y="105" width="2" height="2"/></g>
"""
    return '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="384" viewBox="0 0 128 192"><g transform="scale(1.333333)" shape-rendering="crispEdges">' + ''.join(parts) + detail + '</g>' + high_res_detail("arkady") + '</svg>'

def corpse_svg() -> str:
    """A restrained, non-graphic horizontal body sprite for the restroom discovery."""
    shapes = [
      '<ellipse cx="96" cy="82" rx="79" ry="7" fill="#05090a" opacity=".55"/>',
      '<path d="M22 54l15-12 30 4 15 13-9 13-35 3-19-8z" fill="#262f2c" stroke="#0c1212" stroke-width="4"/>',
      '<path d="M61 49l28-8 22 8 13 14-13 13-37-4-16-10z" fill="#394740" stroke="#121a18" stroke-width="4"/>',
      '<path d="M82 49l14-7 12 4 6 8-11 5-15-3z" fill="#5b675c"/>',
      '<path d="M108 53l16-10 15 4 12 13-7 13-20 1-13-9z" fill="#303a35" stroke="#111817" stroke-width="3"/>',
      '<path d="M128 54l15-6 13 5 9 10-7 9-17-1-11-8z" fill="#46534b"/>',
      '<path d="M145 65l15 4 10 8-3 7-19-2-12-8z" fill="#252c29" stroke="#0c1111" stroke-width="3"/>',
      '<path d="M20 53l-9-8-4 5 7 12 13 4z" fill="#a17f65" stroke="#3b2b24" stroke-width="3"/>',
      '<path d="M9 49l-3-7 5-5 8 5-1 8z" fill="#a17f65"/>',
      '<path d="M29 52l12 4-2 5-14-2z M75 57l13 3-2 5-14-2z" fill="#9b9b80" opacity=".72"/>',
      '<path d="M103 54h9v12h-9z" fill="#b9ad91" stroke="#4a5147" stroke-width="2"/>',
      '<path d="M105 57h5v2h-5z M105 61h5v2h-5z" fill="#6d7568"/>',
      '<path d="M4 35l8-5 11 4 4 10-8 9-11-3-5-7z" fill="#b28e73" stroke="#382a23" stroke-width="3"/>',
      '<path d="M4 36l7-7 10 3 5 7-7-2-5 5-8-1z" fill="#292827"/>',
      '<path d="M7 43h4v2H7z" fill="#17191a"/>',
      '<path d="M34 69l-8 7m31-2-7 6m54-13 7 6m23-2 8 7" stroke="#859087" stroke-width="2" opacity=".65"/>',
    ]
    return '<svg xmlns="http://www.w3.org/2000/svg" width="384" height="192" viewBox="0 0 192 96"><g shape-rendering="crispEdges">' + ''.join(shapes) + '</g></svg>'

def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("art/human_sprites")
    out.mkdir(parents=True, exist_ok=True)
    for person in ("asya", "boris"):
        for pose in ("idle", "walk_a", "walk_b"):
            (out / f"{person}_{pose}.svg").write_text(svg(person, pose), encoding="utf-8")
    for pose in ("idle", "walk_a", "walk_b"):
        (out / f"cafe_owner_{pose}.svg").write_text(cafe_owner_svg(pose), encoding="utf-8")
        (out / f"arkady_{pose}.svg").write_text(arkady_svg(pose), encoding="utf-8")
    (out / "unknown_employee_body.svg").write_text(corpse_svg(), encoding="utf-8")
    print("Generated Asya, Boris, cafe-owner and Arkady base poses plus the restroom body sprite.")

if __name__ == "__main__":
    main()
