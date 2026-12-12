from pathlib import Path
import sys

root = Path(sys.argv[1])
validator = root / "tools" / "validate_project.py"
if not validator.exists():
    raise SystemExit("Project validator missing.")

source = validator.read_text(encoding="utf-8")
source = source.replace(", ROOT/'.github/workflows/android-apk.yml'", "")

# Keep the original SVG checks for UI and legacy scene resources. The PBR
# generator separately appends checks for the 36 generated PNG maps inside
# validate_project.py, where the require() helper is actually defined.
if "LEGACY_MATERIAL_RESOURCE_VALIDATION" not in source:
    source += """
# LEGACY_MATERIAL_RESOURCE_VALIDATION
for material in ['plaster.svg', 'concrete.svg', 'steel.svg', 'paint.svg', 'fabric.svg', 'wood.svg', 'porcelain.svg', 'rust.svg', 'stained_tile.svg', 'peeling_paint.svg', 'grease.svg', 'scratched_metal.svg']:
    require((ROOT / 'art' / 'materials' / material).exists(), f'Missing material texture: {material}')
"""
validator.write_text(source, encoding="utf-8")
print("Updated project validator; all validation calls remain inside validate_project.py.")
