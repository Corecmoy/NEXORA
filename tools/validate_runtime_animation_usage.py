#!/usr/bin/env python3
"""Check that the 90-frame character library is consumed by actual gameplay."""
from pathlib import Path
import re
import sys

source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")
checks = {
    "mascot action libraries allocate 90 frames": "for frame_index in range(90):" in source and "mascot_animation_textures.append(action_library)" in source,
    "all three mascot directions are stored": all(k in source for k in ('"side_path"', '"front_path"', '"back_path"')),
    "human/player action libraries allocate 90 frames": "frames.size() == 90" in source and "player_animation_textures = _load_character_animation_library" in source,
    "mascot AI selects action-specific animation": all(k in source for k in ('animation_name = "locker_search"', 'animation_name = "jumpscare"', 'animation_name = "attack"', 'animation_name = "run"', 'else "vocalize"')),
    "mascot renderer loads the selected directional frame": "var mascot_frame_texture := _load_animation_texture(mascot_frame_path)" in source,
    "player renderer loads the selected directional frame": "var player_frame_texture := _load_animation_texture(player_frame_path)" in source,
    "gallery uses full idle cycles for mascots": "mascot_gallery_frames.size() == 90" in source,
    "gallery uses full idle/walk cycles for humans": "preview_frames.size() == 90" in source and "preview_direction + \"_path\"" in source,
    "dialogue portrait uses 90 talk frames": "if frames.size() != 90:" in source and "frames[frame_index].get(\"side_path\"" in source,
    "game render cap is set to 60 FPS": "Engine.max_fps = 60" in source,
    "animation frames are lazy-loaded through a bounded cache": "_load_animation_texture(" in source and "ANIMATION_TEXTURE_CACHE_LIMIT" in source,
    "transient animation textures bypass global resource retention": "ResourceLoader.CACHE_MODE_IGNORE" in source,
    "animation cache promotes recently used frames": "animation_texture_cache_order.erase(base_path)" in source,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " — " + name)
if failed:
    raise SystemExit(1)
print(f"Validated {len(checks)} runtime animation integration contracts.")
