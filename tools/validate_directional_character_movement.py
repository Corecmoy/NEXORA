#!/usr/bin/env python3
"""Static guard for four-way movement and contextual 2D character facing."""
from pathlib import Path
import sys
source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")
checks = {
    "up and down touch controls": '_make_touch_button("▲", Vector2(8, 94), "up")' in source and '_make_touch_button("▼", Vector2(42, 94), "down")' in source,
    "keyboard depth controls": "Input.is_key_pressed(KEY_UP)" in source and "Input.is_key_pressed(KEY_DOWN)" in source,
    "bounded room depth movement": "player_y = clampf(player_y + player_depth_axis" in source,
    "side-facing player sprite": "player_side_textures[frame_index]" in source,
    "rear-facing player sprite": "player_back_textures[frame_index]" in source,
    "front-facing player sprite": "player_front_textures[frame_index]" in source,
    "depth-dependent sprite scale": "var depth_scale := lerpf(0.82, 1.0" in source,
    "mascots face player at close range": "if closing_distance and mascot_front_textures.size() > index" in source,
    "mascot side views loaded": "mascot_side_textures.append(load(side_path)" in source,
}
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + name)
if not all(checks.values()):
    raise SystemExit(1)
print("Directional character movement checks passed.")
