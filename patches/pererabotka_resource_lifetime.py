from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
game_path = root / "scripts" / "game.gd"
game = game_path.read_text(encoding="utf-8")

def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count == 0 and new in source:
        return source
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count}")
    return source.replace(old, new, 1)

# Break the SubViewportTexture -> SubViewport -> shared World3D reference chain
# before the scene tree is destroyed. Keep the mirror feature alive in-game.
game = replace_once(
    game,
    "var mirror_material: StandardMaterial3D\n",
    "var mirror_material: StandardMaterial3D\nvar mirror_surface: MeshInstance3D\n",
    "mirror surface reference"
)
game = replace_once(
    game,
    "\tif is_instance_valid(mirror_viewport):\n\t\tmirror_viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED\n\t\tif is_instance_valid(mirror_material):\n\t\t\tmirror_material.albedo_texture = null\n\t\tmirror_viewport.world_3d = null\n",
    "\tif is_instance_valid(mirror_viewport):\n\t\tmirror_viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED\n\t\tif is_instance_valid(mirror_surface):\n\t\t\tmirror_surface.material_override = null\n\t\tif is_instance_valid(mirror_material):\n\t\t\tmirror_material.albedo_texture = null\n\t\tmirror_viewport.world_3d = null\n",
    "mirror viewport shutdown cleanup"
)
game = replace_once(
    game,
    "\tvar mirror_mesh := MeshInstance3D.new()\n",
    "\tvar mirror_mesh := MeshInstance3D.new()\n\tmirror_surface = mirror_mesh\n",
    "mirror surface ownership"
)

# Avoid a captured anonymous callable on the looping ambient player signal.
game = replace_once(
    game,
    "\t\tambient_player.finished.connect(func(): ambient_player.play())\n",
    "\t\tambient_player.finished.connect(_on_ambient_finished)\n",
    "ambient finished signal"
)
anchor = "func _park_material(color: Color, roughness := 0.9) -> StandardMaterial3D:\n"
handler = """func _on_ambient_finished() -> void:
\tif is_instance_valid(ambient_player) and ambient_player.stream != null and not is_queued_for_deletion():
\t\tambient_player.play()


"""
if "func _on_ambient_finished() -> void:" not in game:
    if game.count(anchor) != 1:
        raise SystemExit("ambient callback insertion anchor missing")
    game = game.replace(anchor, handler + anchor, 1)

game_path.write_text(game, encoding="utf-8")

# Add a regression check so later patches cannot reintroduce the viewport cycle.
validator_path = root / "tools" / "validate_project.py"
validator = validator_path.read_text(encoding="utf-8")
marker = "# PERERABOTKA_RESOURCE_LIFETIME_VALIDATION"
if marker not in validator:
    validator += """

# PERERABOTKA_RESOURCE_LIFETIME_VALIDATION
require('var mirror_surface: MeshInstance3D' in game, 'Mirror surface must be tracked for shutdown cleanup')
require('mirror_surface.material_override = null' in game, 'Mirror SubViewportTexture cycle must be broken before shutdown')
require('mirror_material.albedo_texture = null' in game, 'Mirror render texture must be released before shutdown')
require('ambient_player.finished.connect(_on_ambient_finished)' in game, 'Ambient loop must use a named signal handler')
require('func _on_ambient_finished() -> void:' in game, 'Ambient audio loop handler is missing')
"""
    validator_path.write_text(validator, encoding="utf-8")

print("Applied explicit mirror viewport cycle cleanup and named ambient-audio callback.")
