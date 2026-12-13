#!/usr/bin/env python3
"""Static regression checks for the six supporting-human poses and the restroom body sprite."""
from pathlib import Path
import sys
source = Path(sys.argv[1]).read_text(encoding="utf-8")
required = [
    'func _load_human_sprites()',
    'res://art/human_sprites/',
    '["asya_idle", "asya_walk_a", "asya_walk_b", "boris_idle", "boris_walk_a", "boris_walk_b", "unknown_employee_body", "cafe_owner_idle", "cafe_owner_walk_a", "cafe_owner_walk_b"]',
    'human_sprite_textures',
    'gallery_selected == 1 or gallery_selected == 2',
    'draw_texture_rect(human_texture',
]
missing = [item for item in required if item not in source]
if missing:
    raise SystemExit("Human sprite integration missing: " + ", ".join(missing))
print("Verified Asya, Boris and cafe-owner animated sprites plus the restroom body sprite.")
