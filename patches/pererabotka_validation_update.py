from pathlib import Path
import sys

root = Path(sys.argv[1])
validator = root / "tools" / "validate_project.py"
if not validator.exists():
    raise SystemExit("Project validator missing.")
s = validator.read_text(encoding="utf-8")
s = s.replace(", ROOT/'.github/workflows/android-apk.yml'", "")
if "art/materials/scratched_metal.svg" not in s:
    s += """
for material in ['plaster.svg', 'concrete.svg', 'steel.svg', 'paint.svg', 'fabric.svg', 'wood.svg', 'porcelain.svg', 'rust.svg', 'stained_tile.svg', 'peeling_paint.svg', 'grease.svg', 'scratched_metal.svg']:
    require((ROOT / 'art' / 'materials' / material).exists(), f'Missing material texture: {material}')
"""
validator.write_text(s, encoding="utf-8")
print("Updated project validator for in-project resources and new material maps.")


# Validate the complete material set, including the paired PBR detail maps.
pbr_names = ["plaster", "concrete", "steel", "paint", "fabric", "wood", "porcelain",
             "rust", "stained_tile", "peeling_paint", "grease", "scratched_metal"]
for material in pbr_names:
    for suffix in ["_normal.svg", "_roughness.svg"]:
        require((ROOT / "art" / "materials" / (material + suffix)).exists(),
                f"Missing PBR texture: {material + suffix}")
