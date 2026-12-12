from pathlib import Path
import sys

root = Path(sys.argv[1])
game_path = root / "scripts" / "game.gd"
game = game_path.read_text(encoding="utf-8")

def ensure_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count}")
    return source.replace(old, new, 1)

# The mirror is created by the body/mirror patch before this pass. Track the
# existing surface explicitly and break the SubViewportTexture reference chain
# before the scene tree is destroyed. This is safe on both fresh and patched input.
game = ensure_once(
    game,
    "var mirror_viewport: SubViewport\n",
    "var mirror_viewport: SubViewport\nvar mirror_surface: MeshInstance3D\n",
    "mirror surface declaration"
)
game = ensure_once(
    game,
    "\tvar mirror_mesh := MeshInstance3D.new()\n",
    "\tvar mirror_mesh := MeshInstance3D.new()\n\tmirror_surface = mirror_mesh\n",
    "mirror surface ownership"
)
cleanup = """\tif is_instance_valid(mirror_viewport):
\t\tmirror_viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
\t\tif is_instance_valid(mirror_surface):
\t\t\tmirror_surface.material_override = null
\t\tif is_instance_valid(mirror_material):
\t\t\tmirror_material.albedo_texture = null
\t\tmirror_viewport.world_3d = null
"""
safe_cleanup = """\tif is_instance_valid(mirror_viewport):
\t\tmirror_viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
\t\tif is_instance_valid(mirror_surface):
\t\t\tmirror_surface.material_override = null
\t\tif is_instance_valid(mirror_material):
\t\t\tmirror_material.albedo_texture = null
\t\tmirror_viewport.world_3d = null
"""
if safe_cleanup not in game:
    if cleanup in game:
        game = game.replace(cleanup, safe_cleanup, 1)
    else:
        exit_anchor = "func _exit_tree() -> void:\n"
        if game.count(exit_anchor) != 1:
            raise SystemExit("Cannot locate unique _exit_tree cleanup function.")
        insertion = """func _exit_tree() -> void:
\tif is_instance_valid(mirror_viewport):
\t\tmirror_viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
\t\tif is_instance_valid(mirror_surface):
\t\t\tmirror_surface.material_override = null
\t\tif is_instance_valid(mirror_material):
\t\t\tmirror_material.albedo_texture = null
\t\tmirror_viewport.world_3d = null
"""
        game = game.replace(exit_anchor, insertion, 1)

# Use a named callback for the looping ambience; never retain an anonymous
# closure that captures the player node during scene teardown.
game = ensure_once(
    game,
    "\t\tambient_player.finished.connect(func(): ambient_player.play())\n",
    "\t\tambient_player.finished.connect(_on_ambient_finished)\n",
    "ambient finished signal"
)
if "func _on_ambient_finished() -> void:" not in game:
    anchor = "func _park_material(color: Color, roughness := 0.9) -> StandardMaterial3D:\n"
    handler = """func _on_ambient_finished() -> void:
\tif is_instance_valid(ambient_player) and ambient_player.stream != null and not is_queued_for_deletion():
\t\tambient_player.play()


"""
    if game.count(anchor) != 1:
        raise SystemExit("Ambient callback insertion anchor missing.")
    game = game.replace(anchor, handler + anchor, 1)

game_path.write_text(game, encoding="utf-8")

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

print("Applied idempotent mirror viewport cycle cleanup and named ambient-audio callback.")
