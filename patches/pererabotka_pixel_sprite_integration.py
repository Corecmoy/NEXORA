#!/usr/bin/env python3
"""Connect Blender-baked pixel mascot atlases to the game as billboard sprites."""
from pathlib import Path
import sys

def main(project: Path) -> None:
    path = project / "scripts" / "mascot.gd"
    source = path.read_text(encoding="utf-8")
    if "PIXEL_MASCOT_SPRITE_V1" in source:
        print("Pixel mascot sprite integration already present.")
        return
    source = source.replace("var blender_animation_player: AnimationPlayer\n", "var blender_animation_player: AnimationPlayer\nvar pixel_sprite: Sprite3D\n", 1)
    old = """\tvar model := packed.instantiate()
\troot_visual.add_child(model)
\tblender_animation_player = model.find_child("AnimationPlayer", true, false) as AnimationPlayer
\tif blender_animation_player == null:
\t\tpush_error("Blender model has no AnimationPlayer: " + model_file)
"""
    new = """\tvar model := packed.instantiate()
\troot_visual.add_child(model)
\tblender_animation_player = model.find_child("AnimationPlayer", true, false) as AnimationPlayer
\t# PIXEL_MASCOT_SPRITE_V1: transparent 8x3 atlas: idle / walk / chase.
\t# Keep the collision/navigation body intact; replace only the visible mesh.
\tvar sprite_path := "res://art/pixel_sprites/" + model_file + ".png"
\tif ResourceLoader.exists(sprite_path):
\t\tpixel_sprite = Sprite3D.new()
\t\tpixel_sprite.name = "PixelMascotSprite"
\t\tpixel_sprite.texture = load(sprite_path) as Texture2D
\t\tpixel_sprite.hframes = 8
\t\tpixel_sprite.vframes = 3
\t\tpixel_sprite.pixel_size = 2.7 / 192.0
\t\tpixel_sprite.position = Vector3(0.0, 1.35, 0.0)
\t\tpixel_sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED
\t\tpixel_sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
\t\tpixel_sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
\t\troot_visual.add_child(pixel_sprite)
\t\tmodel.visible = false
\telse:
\t\tpush_warning("Pixel mascot atlas missing; keeping Blender model: " + sprite_path)
\tif blender_animation_player == null:
\t\tpush_error("Blender model has no AnimationPlayer: " + model_file)
"""
    if old not in source:
        raise SystemExit("Could not find stable mascot model construction block; refusing unsafe patch.")
    source = source.replace(old, new, 1)
    marker = "\tanim_clock += delta\n"
    inject = """\tanim_clock += delta
\tif pixel_sprite != null:
\t\tvar animation_row := 0
\t\tif state == "chase" or state == "attack" or state == "jumpscare":
\t\t\tanimation_row = 2
\t\telif Vector2(velocity.x, velocity.z).length() > 0.16:
\t\t\tanimation_row = 1
\t\tvar sprite_frame := int(floor(anim_clock * (11.0 if animation_row == 2 else 8.0))) % 8
\t\tpixel_sprite.frame = animation_row * 8 + sprite_frame
"""
    if marker not in source:
        raise SystemExit("Could not find mascot animation clock insertion point.")
    source = source.replace(marker, inject, 1)
    path.write_text(source, encoding="utf-8")
    print("Integrated pixel sprite atlases with idle/walk/chase frame selection.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: pererabotka_pixel_sprite_integration.py PROJECT_DIR")
    main(Path(sys.argv[1]))
