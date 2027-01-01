#!/usr/bin/env python3
"""Static guard for four-way movement and contextual 2D character facing."""
from pathlib import Path
import sys
source = Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/pixel_game.gd").read_text(encoding="utf-8")
checks = {
    "up and down touch controls": '_make_touch_button("▲", Vector2(8, 132), "up")' in source and '_make_touch_button("▼", Vector2(48, 132), "down")' in source,
    "keyboard depth controls": "Input.is_key_pressed(KEY_UP)" in source and "Input.is_key_pressed(KEY_DOWN)" in source,
    "bounded room depth movement": "player_y = clampf(player_y + player_depth_axis" in source,
    "side-facing player sprite": "player_side_textures[frame_index]" in source,
    "Release PNG animation frames take priority, with authored SVG frames as fallback before static poses": '_load_full_release_animation_texture(base_path)' in source and 'var legacy_frame_path: String = base_path + ".svg"' in source and 'texture = _load_sprite_texture(base_path)' in source,
    "rear-facing player sprite": "player_back_textures[frame_index]" in source,
    "front-facing player sprite": "player_front_textures[frame_index]" in source,
    "depth-dependent sprite scale": "var depth_scale := lerpf(0.82, 1.0" in source,
    "mascots face player at close range": "if closing_distance and mascot_front_textures.size() > index" in source,
    "mascot side views use the release PNG pose loader": 'mascot_side_textures.append(_load_sprite_texture(base_path + "_side"))' in source and "_load_full_release_pose_texture(base_path)" in source,
    "mascots have independent depth coordinates": "var enemy_y: Array[float]" in source,
    "mascot pursuit follows the last known player depth, not live global tracking": "enemy_y[index] = move_toward(enemy_y[index], enemy_last_known_y[index]" in source and "enemy_last_known_y[index]" in source,
    "mascot collision checks both axes": "Vector2(enemy_x[i] - player_x, (enemy_y[i] - player_y) * 1.15).length()" in source,
    "mascot views switch by relative depth": "if depth_delta < -3.0 and mascot_front_textures.size() > index" in source and "elif depth_delta > 3.0 and mascot_back_textures.size() > index" in source,
    "mascot depth affects rendered scale": "var depth_scale: float = lerpf(0.82, 1.0, inverse_lerp(105.0, 143.0, y))" in source,
    "night reset restores mascot depth positions": "enemy_y[i] = [125.0, 117.0, 133.0, 121.0, 128.0][i]" in source,
}
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + name)
if not all(checks.values()):
    raise SystemExit(1)
print("Directional character movement checks passed.")
