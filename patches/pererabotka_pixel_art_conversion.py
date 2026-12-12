#!/usr/bin/env python3
"""Add a low-resolution, limited-palette pixel-art presentation layer to PERERABOTKA."""
from pathlib import Path
import sys

root = Path(sys.argv[1])
project = root / "project.godot"
if not project.exists():
    raise SystemExit("project.godot not found")
shader_dir = root / "art" / "shaders"
script_dir = root / "scripts"
shader_dir.mkdir(parents=True, exist_ok=True)
script_dir.mkdir(parents=True, exist_ok=True)

shader = r"""shader_type canvas_item;
uniform sampler2D screen_texture : hint_screen_texture, filter_nearest, repeat_disable;
uniform vec2 pixel_grid = vec2(480.0, 270.0);
uniform vec3 palette_steps = vec3(5.0, 6.0, 5.0);
uniform float dither_strength : hint_range(0.0, 0.3) = 0.075;
uniform float contrast : hint_range(0.8, 1.5) = 1.12;

float bayer4(vec2 p) {
    int x = int(mod(p.x, 4.0));
    int y = int(mod(p.y, 4.0));
    int index = x + y * 4;
    float values[16] = float[16](
        0.0, 8.0, 2.0, 10.0,
        12.0, 4.0, 14.0, 6.0,
        3.0, 11.0, 1.0, 9.0,
        15.0, 7.0, 13.0, 5.0
    );
    return (values[index] / 16.0) - 0.5;
}
void fragment() {
    vec2 grid = max(pixel_grid, vec2(160.0, 90.0));
    vec2 snapped_uv = (floor(SCREEN_UV * grid) + vec2(0.5)) / grid;
    vec3 color = textureLod(screen_texture, snapped_uv, 0.0).rgb;
    color = (color - vec3(0.5)) * contrast + vec3(0.5);
    color *= vec3(0.94, 0.98, 0.93);
    color.r += 0.018 * color.g;
    color.b *= 0.94;
    float dither = bayer4(floor(SCREEN_UV * grid)) * dither_strength;
    color = clamp(color + vec3(dither), vec3(0.0), vec3(1.0));
    vec3 steps = max(palette_steps, vec3(2.0));
    color = floor(color * (steps - vec3(1.0)) + vec3(0.5)) / (steps - vec3(1.0));
    COLOR = vec4(color, 1.0);
}
"""
(shader_dir / "pixel_art_screen.gdshader").write_text(shader, encoding="utf-8")

gd = """extends CanvasLayer
## Screen-space pixel-art presentation for the complete 3D scene and HUD.
const PIXEL_SHADER: Shader = preload("res://art/shaders/pixel_art_screen.gdshader")

func _ready() -> void:
    layer = 120
    var overlay := ColorRect.new()
    overlay.name = "PixelArtOverlay"
    overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
    var material := ShaderMaterial.new()
    material.shader = PIXEL_SHADER
    material.set_shader_parameter("pixel_grid", Vector2(480.0, 270.0))
    material.set_shader_parameter("palette_steps", Vector3(5.0, 6.0, 5.0))
    material.set_shader_parameter("dither_strength", 0.075)
    material.set_shader_parameter("contrast", 1.12)
    overlay.material = material
    add_child(overlay)
"""
(script_dir / "pixel_art_style.gd").write_text(gd, encoding="utf-8")

config = project.read_text(encoding="utf-8")
entry = 'PixelArtStyle="*res://scripts/pixel_art_style.gd"'
if entry not in config:
    if "[autoload]" not in config:
        config += "\n[autoload]\n" + entry + "\n"
    else:
        pos = config.index("[autoload]") + len("[autoload]")
        config = config[:pos] + "\n" + entry + config[pos:]
project.write_text(config, encoding="utf-8")
if entry not in project.read_text(encoding="utf-8"):
    raise SystemExit("Pixel-art autoload registration failed")
print("Installed pixel-art screen shader: 480x270 sampling, nearest filtering, ordered dithering and limited horror palette.")
