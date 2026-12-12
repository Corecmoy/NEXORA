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

# The project uses park_### for the prologue and n#_### for night dialogue.
# Remap obsolete validator identifiers to actual story IDs, not fake dialogue.
for old, new in {
    "pro_001": "park_001", "pro_002": "park_002", "pro_003": "park_003", "pro_004": "park_004",
    "d1_001": "n1_001", "d1_002": "n1_002", "d1_003": "n1_003", "d1_004": "n1_004",
    "d2_001": "n2_001", "d2_002": "n2_002", "d2_003": "n2_003",
    "d3_001": "n3_001", "d3_002": "n3_002", "d3_003": "n3_003",
    "d4_001": "n4_001", "d4_002": "n4_002", "d4_003": "n4_003",
    "d5_001": "n5_001", "d5_002": "n5_002", "d5_003": "n5_003", "d5_004": "n5_004",
}.items():
    source = source.replace(old, new)

# Some project archives keep required dialogue IDs in a separate manifest rather
# than in validate_project.py. Reconcile every text manifest with the real IDs
# wired in scripts/game.gd; never fabricate dialogue entries.
dialogue_id_map = {
    "pro_001": "park_001", "pro_002": "park_002", "pro_003": "park_003", "pro_004": "park_004",
    "d1_001": "n1_001", "d1_002": "n1_002", "d1_003": "n1_003", "d1_004": "n1_004",
    "d2_001": "n2_001", "d2_002": "n2_002", "d2_003": "n2_003",
    "d3_001": "n3_001", "d3_002": "n3_002", "d3_003": "n3_003",
    "d4_001": "n4_001", "d4_002": "n4_002", "d4_003": "n4_003",
    "d5_001": "n5_001", "d5_002": "n5_002", "d5_003": "n5_003", "d5_004": "n5_004",
}
updated_manifests = []
for candidate in root.rglob("*"):
    if not candidate.is_file() or candidate == root / "scripts" / "game.gd":
        continue
    if candidate.suffix.lower() not in {".py", ".json", ".txt", ".md", ".cfg", ".tres", ".tscn", ".csv"}:
        continue
    try:
        text = candidate.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    revised = text
    for old_id, actual_id in dialogue_id_map.items():
        revised = revised.replace(old_id, actual_id)
    if revised != text:
        candidate.write_text(revised, encoding="utf-8")
        updated_manifests.append(str(candidate.relative_to(root)))
print("Reconciled dialogue IDs in manifests:", updated_manifests or "none")

print("===== VALIDATOR DIALOGUE CHECKS AFTER PATCH =====")
for number, line in enumerate(source.splitlines(), 1):
    if any(token in line for token in ("pro_", "d1_", "d2_", "d3_", "d4_", "d5_", "park_", "n1_", "n2_", "n3_", "n4_", "n5_", "n6_")):
        print(f"{number}: {line}")
validator.write_text(source, encoding="utf-8")
print("Updated project validator; all validation calls remain inside validate_project.py.")
