#!/usr/bin/env python3
"""Static regression checks for the six supporting-human poses and the restroom body sprite."""
from pathlib import Path
import sys
source = Path(sys.argv[1]).read_text(encoding="utf-8")
required = [
    'func _load_human_sprites()',
    'res://art/human_sprites/',
    '["asya_idle", "asya_walk_a", "asya_walk_b", "boris_idle", "boris_walk_a", "boris_walk_b", "unknown_employee_body", "cafe_owner_idle", "cafe_owner_walk_a", "cafe_owner_walk_b", "arkady_idle", "arkady_walk_a", "arkady_walk_b"]',
    'human_sprite_textures',
    'gallery_selected == 1 or gallery_selected == 2',
    'draw_texture_rect(human_texture',
    'human_animation_textures.append(_load_character_animation_library("res://art/human_sprites/cafe_owner"))',
    'speaker.contains("ХОЗЯЙКА")',
    'human_animation_textures.append(_load_character_animation_library("res://art/human_sprites/arkady"))',
    'speaker.contains("АРКАДИЙ")',
]
missing = [item for item in required if item not in source]
if missing:
    raise SystemExit("Human sprite integration missing: " + ", ".join(missing))
print("Verified Asya, Boris, cafe-owner and Arkady talk/interaction sprites plus the restroom body sprite.")
