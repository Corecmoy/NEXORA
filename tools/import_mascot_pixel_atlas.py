#!/usr/bin/env python3
"""Slice the FLUX-generated five-mascot atlas into compact transparent Godot sprites."""
from pathlib import Path
from urllib.request import Request, urlopen
from io import BytesIO
import sys
from PIL import Image

ATLAS_URL = "https://v3b.fal.media/files/b/0ab636ac/SCRv1SqyHWqRz_QPCo6iv_vIVYEUIe.png"
CELL_W, CELL_H = 240, 192
CANVAS = (96, 144)
NAMES = ("bublik", "miss_murr", "madam_saldo", "ping", "hopper")


def clean_magenta(im: Image.Image) -> Image.Image:
    im = im.convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if r > 150 and b > 125 and g < 115 and abs(r - b) < 110:
                px[x, y] = (0, 0, 0, 0)
    return im


def frame(atlas: Image.Image, col: int, row: int) -> Image.Image:
    crop = clean_magenta(atlas.crop((col*CELL_W, row*CELL_H, (col+1)*CELL_W, (row+1)*CELL_H)))
    bounds = crop.getchannel("A").getbbox()
    if not bounds:
        raise ValueError(f"empty mascot cell {col},{row}")
    crop = crop.crop(bounds)
    scale = min(78/crop.width, 126/crop.height)
    size = (max(1, round(crop.width*scale)), max(1, round(crop.height*scale)))
    crop = crop.resize(size, Image.Resampling.NEAREST)
    out = Image.new("RGBA", CANVAS, (0,0,0,0))
    out.alpha_composite(crop, ((CANVAS[0]-size[0])//2, (CANVAS[1]-size[1])//2))
    return out


def main():
    out = Path(sys.argv[1] if len(sys.argv)>1 else "art/mascot_sprites")
    out.mkdir(parents=True, exist_ok=True)
    req = Request(ATLAS_URL, headers={"User-Agent":"PERERABOTKA-art-pipeline/1.0"})
    with urlopen(req, timeout=45) as response:
        atlas = Image.open(BytesIO(response.read())).convert("RGBA")
    if atlas.size != (960,960):
        raise ValueError(f"Expected 960x960 mascot atlas, got {atlas.size}")
    # Generated atlas columns: front idle, rear, side idle, side walking A.
    columns = {
        "": 0, "_front": 0, "_back": 1, "_side": 2,
        "_walk_a": 3, "_walk_a_front": 0, "_walk_a_back": 1, "_walk_a_side": 3,
        "_walk_b": 3, "_walk_b_front": 0, "_walk_b_back": 1, "_walk_b_side": 3,
    }
    for row, name in enumerate(NAMES):
        for suffix, col in columns.items():
            im = frame(atlas, col, row)
            if suffix in ("_walk_b", "_walk_b_front", "_walk_b_back", "_walk_b_side"):
                im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            path = out / f"{name}{suffix}.png"
            im.save(path, optimize=True)
            check = Image.open(path).convert("RGBA")
            if check.size != CANVAS or check.getchannel("A").getbbox() is None:
                raise ValueError(f"Invalid sprite output: {path}")
    print(f"Imported {len(NAMES)*len(columns)} transparent PNG frames for five original mascots.")
if __name__ == "__main__":
    main()
