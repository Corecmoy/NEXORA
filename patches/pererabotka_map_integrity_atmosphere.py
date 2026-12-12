from pathlib import Path
import os

root = Path(os.environ["PROJECT_DIR"])
path = root / "scripts/game.gd"
source = path.read_text(encoding="utf-8")

# The original map already owns the floor and full perimeter. ArchitectureSafety
# used to add a second coincident collision shell, creating stacked collision
# surfaces and duplicate wall faces. Keep its actual doors and signage only.
duplicate_lines = [
    '\t_architecture_static_box(safety, Vector3(57.8, 0.42, 53.8), Vector3(0, -0.22, 0))',
    '\t_architecture_static_box(safety, Vector3(0.55, 5.2, 53.8), Vector3(-28.72, 2.58, 0), wall_mat)',
    '\t_architecture_static_box(safety, Vector3(0.55, 5.2, 53.8), Vector3(28.72, 2.58, 0), wall_mat)',
    '\t_architecture_static_box(safety, Vector3(57.8, 5.2, 0.55), Vector3(0, 2.58, -26.72), wall_mat)',
    '\t_architecture_static_box(safety, Vector3(27.2, 5.2, 0.55), Vector3(-15.3, 2.58, 26.72), wall_mat)',
    '\t_architecture_static_box(safety, Vector3(27.2, 5.2, 0.55), Vector3(15.3, 2.58, 26.72), wall_mat)',
    '\t_architecture_static_box(safety, Vector3(3.4, 0.45, 0.55), Vector3(0, 5.15, 26.72), wall_mat)',
]
for line in duplicate_lines:
    if line not in source:
        raise SystemExit("Expected duplicate architecture collider not found: " + line)
    source = source.replace(line + "\n", "", 1)

source = source.replace(
    '\tenv.fog_density = 0.018\n\tenv.adjustment_enabled = true',
    '\tenv.fog_density = 0.014\n\tenv.glow_enabled = true\n\tenv.glow_intensity = 0.22\n\tenv.glow_bloom = 0.035\n\tenv.glow_hdr_threshold = 1.15\n\tenv.adjustment_enabled = true',
    1
)
source = source.replace(
    '\t\tenv.fog_density = 0.006\n\t\tenv.adjustment_contrast = 1.02',
    '\t\tenv.fog_density = 0.005\n\t\tenv.glow_intensity = 0.12\n\t\tenv.adjustment_contrast = 1.02',
    1
)
source = source.replace(
    '\t\tenv.fog_density = 0.018\n\t\tenv.adjustment_contrast = 1.18',
    '\t\tenv.fog_density = 0.014\n\t\tenv.glow_intensity = 0.24\n\t\tenv.adjustment_contrast = 1.12',
    1
)

# A small set of key luminaires cast shadows on medium/high settings. This
# preserves mobile performance while giving the room readable depth.
old = '\t\t\tlight.shadow_enabled = false\n\t\t\tlight.set_meta("base_energy", light.light_energy)'
new = '\t\t\tlight.shadow_enabled = graphics_quality >= 2 and ((x == 0 and z == 0) or (x == -12 and z == 0))\n\t\t\tlight.light_specular = 0.62\n\t\t\tlight.set_meta("base_energy", light.light_energy)'
if old not in source:
    raise SystemExit("Could not locate main room luminaire setup.")
source = source.replace(old, new, 1)

# Explicit map integrity marker for CI validator.
if "MAP_COLLISION_SHELL_DEDUP_V1" not in source:
    source = source.replace(
        'func _build_architecture_finish() -> void:\n',
        'func _build_architecture_finish() -> void:\n\t# MAP_COLLISION_SHELL_DEDUP_V1: map shell owns floor/perimeter collision; this node owns doors.\n',
        1
    )

path.write_text(source, encoding="utf-8")
print("Removed duplicate floor/perimeter colliders and tuned mobile lighting/atmosphere.")
