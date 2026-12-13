#!/usr/bin/env python3
"""Import the approved FLUX-generated Ivan sprite atlas as small transparent PNG frames.

The atlas is a 4x3 sheet at a fixed public fal media URL. The game uses nearest-neighbour
filtering and keeps the original SVG fallback if the download is unavailable.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from io import BytesIO
import sys

from PIL import Image

ATLAS_URL = "https://v3b.fal.media/files/b/0ab6368b/mYRkLiAKEw_Z5-MFGReWc_oUSqKuwv.png"
CELL_W = 240
CELL_H = 320
CANVAS = (96, 144)
# Logical cell coordinates in the 4x3 generated sheet.
FRAMES = {
    "ivan_idle": (2, 0),          # left-facing side idle
    "ivan_idle_front": (0, 0),
    "ivan_idle_back": (1, 0),
    "ivan_idle_side": (3, 0),     # right-facing side idle
    "ivan_walk_a": (0, 2),        # left-facing side, stride A
    "ivan_walk_b": (1, 2),        # left-facing side, stride B
    "ivan_walk_a_front": (0, 1),
    "ivan_walk_b_front": (1, 1),
    "ivan_walk_a_back": (2, 1),
    "ivan_walk_b_back": (3, 1),
    "ivan_walk_a_side": (2, 2),   # right-facing side, stride A
    "ivan_walk_b_side": (3, 2),   # right-facing side, stride B
}


def remove_magenta(image: Image.Image) -> Image.Image:
    image = image.convert("RGBA")
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = pixels[x, y]
            # Chroma-key only the connected vivid magenta background; preserve skin,
            # badge brass and the muted reds used in the character.
            if r > 145 and b > 125 and g < 115 and abs(r - b) < 105:
                pixels[x, y] = (0, 0, 0, 0)
    return image


def make_frame(atlas: Image.Image, col: int, row: int) -> Image.Image:
    cell = atlas.crop((col * CELL_W, row * CELL_H, (col + 1) * CELL_W, (row + 1) * CELL_H))
    cell = remove_magenta(cell)
    alpha = cell.getchannel("A")
    bounds = alpha.getbbox()
    if not bounds:
        raise ValueError(f"atlas cell ({col},{row}) contains no character pixels")
    character = cell.crop(bounds)
    # Keep the entire figure and a little breathing room, then use nearest-neighbour
    # scaling so the source pixel clusters remain hard-edged at phone resolution.
    max_w, max_h = 70, 130
    scale = min(max_w / character.width, max_h / character.height)
    target = (max(1, round(character.width * scale)), max(1, round(character.height * scale)))
    character = character.resize(target, Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    x = (CANVAS[0] - target[0]) // 2
    y = (CANVAS[1] - target[1]) // 2
    canvas.alpha_composite(character, (x, y))
    return canvas


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "art/player_sprites")
    out.mkdir(parents=True, exist_ok=True)
    request = Request(ATLAS_URL, headers={"User-Agent": "PERERABOTKA-asset-pipeline/1.0"})
    with urlopen(request, timeout=45) as response:
        payload = response.read()
    atlas = Image.open(BytesIO(payload)).convert("RGBA")
    if atlas.size != (960, 960):
        raise ValueError(f"expected a 960x960 4x3 atlas, got {atlas.size}")
    for name, (col, row) in FRAMES.items():
        frame = make_frame(atlas, col, row)
        path = out / f"{name}.png"
        frame.save(path, optimize=True)
        check = Image.open(path).convert("RGBA")
        if check.size != CANVAS or check.getchannel("A").getbbox() is None:
            raise ValueError(f"generated sprite failed validation: {path}")
    print(f"Imported {len(FRAMES)} original Ivan directional/animation PNG frames from the 4x3 atlas.")


if __name__ == "__main__":
    main()
