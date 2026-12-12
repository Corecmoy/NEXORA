from pathlib import Path
from urllib.request import Request, urlopen
from io import BytesIO
import sys

try:
    from PIL import Image
except ImportError as exc:
    raise SystemExit("Pillow is required for fal texture atlas import: " + str(exc))

root = Path(sys.argv[1])
art = root / "art" / "materials"
art.mkdir(parents=True, exist_ok=True)

# Generated for PERERABOTKA with FLUX.3 Klein free-use generation.
# The CI job downloads the original fal output and splits its four material quadrants.
atlas_url = "https://v3b.fal.media/files/b/0ab61db3/bIWsDLxCLvX8664m7ik3f_6CX7LB60.png"
request = Request(atlas_url, headers={"User-Agent": "PERERABOTKA-asset-builder/1.0"})
with urlopen(request, timeout=45) as response:
    raw = response.read()
if len(raw) < 100_000:
    raise SystemExit(f"fal texture atlas download looks incomplete ({len(raw)} bytes)")
atlas = Image.open(BytesIO(raw)).convert("RGB")
if atlas.size != (1024, 1024):
    raise SystemExit(f"Unexpected fal atlas dimensions: {atlas.size}; expected 1024x1024")

# 2x2 material atlas: concrete, plaster, steel, linoleum.
regions = {
    "fal_concrete.png": (0, 0, 512, 512),
    "fal_plaster.png": (512, 0, 1024, 512),
    "fal_steel.png": (0, 512, 512, 1024),
    "fal_linoleum.png": (512, 512, 1024, 1024),
}
for filename, bounds in regions.items():
    tile = atlas.crop(bounds)
    tile.save(art / filename, format="PNG", optimize=True)

# Apply the generated albedo textures to the live material factories.
game_path = root / "scripts" / "game.gd"
game = game_path.read_text(encoding="utf-8")
replacements = {
    'load("res://art/materials/scratched_metal.png")': 'load("res://art/materials/fal_steel.png")',
    'load("res://art/materials/stained_tile.png")': 'load("res://art/materials/fal_linoleum.png")',
    'load("res://art/materials/peeling_paint.png")': 'load("res://art/materials/fal_plaster.png")',
    'load("res://art/materials/grease.png")': 'load("res://art/materials/fal_concrete.png")',
}
for old, new in replacements.items():
    game = game.replace(old, new)
game_path.write_text(game, encoding="utf-8")

mascot_path = root / "scripts" / "mascot.gd"
mascot = mascot_path.read_text(encoding="utf-8")
mascot = mascot.replace(
    'load("res://art/materials/steel.png")',
    'load("res://art/materials/fal_steel.png")'
).replace(
    'load("res://art/materials/paint.png")',
    'load("res://art/materials/fal_plaster.png")'
)
mascot_path.write_text(mascot, encoding="utf-8")

for filename in regions:
    target = art / filename
    if not target.is_file() or target.stat().st_size < 10_000:
        raise SystemExit(f"Missing or invalid generated texture: {target}")
print("Imported four FLUX.3 Klein material textures (concrete, plaster, steel, linoleum) and assigned them to environment and mascot material factories.")
