from pathlib import Path
import sys

root = Path(sys.argv[1])
art = root / "art" / "materials"
art.mkdir(parents=True, exist_ok=True)

maps = {
"rust": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512"><rect width="512" height="512" fill="#554d43"/><g fill="#9b5638" opacity=".58"><path d="M0 35 Q70 4 120 48 T240 36 T360 60 T512 30 V90 Q440 110 360 82 T210 100 T0 86Z"/><path d="M0 360 Q90 320 180 370 T340 350 T512 375 V455 Q430 480 340 440 T150 462 T0 440Z"/></g><g fill="#b8794e" opacity=".45"><circle cx="55" cy="130" r="13"/><circle cx="110" cy="160" r="6"/><circle cx="420" cy="125" r="17"/><circle cx="330" cy="410" r="12"/><circle cx="225" cy="270" r="8"/></g><g stroke="#c58b5c" opacity=".35" stroke-width="2"><path d="M20 20 L120 80 M300 120 L370 180 M160 350 L230 420 M400 300 L480 350"/></g></svg>""",
"stained_tile": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512"><rect width="512" height="512" fill="#b9b8aa"/><g stroke="#777b74" stroke-width="4" opacity=".65"><path d="M0 0 H512 M0 256 H512 M0 512 H512 M0 0 V512 M256 0 V512 M512 0 V512"/></g><g fill="#77766b" opacity=".20"><ellipse cx="92" cy="110" rx="56" ry="23"/><ellipse cx="375" cy="330" rx="70" ry="32"/><ellipse cx="250" cy="470" rx="35" ry="12"/></g><g fill="#d9d4c2" opacity=".34"><circle cx="210" cy="80" r="22"/><circle cx="430" cy="190" r="18"/><circle cx="80" cy="390" r="26"/></g></svg>""",
"peeling_paint": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512"><rect width="512" height="512" fill="#8b897f"/><g fill="#c1bba9" opacity=".62"><path d="M24 50 L110 38 L128 86 L82 112 L30 92Z M230 160 L300 138 L326 194 L276 222 L220 205Z M390 30 L480 42 L466 100 L412 116 L372 78Z M60 320 L130 298 L154 352 L104 390 L48 372Z M320 390 L408 365 L444 422 L390 460 L330 438Z"/></g><g stroke="#4c4e49" opacity=".34" stroke-width="3"><path d="M30 118 L84 104 L120 124 M218 218 L270 230 L322 205 M370 120 L425 130 L470 108 M50 385 L112 404 L158 380 M320 450 L380 468 L440 440"/></g></svg>""",
"grease": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512"><rect width="512" height="512" fill="#696d69"/><g fill="#282d2b" opacity=".28"><ellipse cx="100" cy="120" rx="70" ry="26"/><ellipse cx="370" cy="95" rx="46" ry="20"/><ellipse cx="280" cy="310" rx="85" ry="34"/><ellipse cx="80" cy="430" rx="48" ry="22"/></g><g fill="#b3ad98" opacity=".12"><circle cx="50" cy="220" r="26"/><circle cx="440" cy="260" r="32"/><circle cx="190" cy="470" r="18"/></g><g stroke="#222725" opacity=".22" stroke-width="5"><path d="M0 180 Q80 160 150 190 T300 185 T512 175 M0 360 Q100 345 180 370 T360 360 T512 350"/></g></svg>""",
"scratched_metal": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512"><rect width="512" height="512" fill="#777e7d"/><g stroke="#d4d7d0" opacity=".45"><path d="M0 42 L512 22 M0 96 L512 76 M0 180 L512 160 M0 288 L512 268 M0 410 L512 390" stroke-width="2"/><path d="M48 0 L18 512 M170 0 L145 512 M390 0 L365 512" stroke-width="1"/></g><g stroke="#303735" opacity=".42"><path d="M32 130 L150 120 M250 230 L400 210 M90 350 L260 338 M330 470 L480 450" stroke-width="3"/></g><g fill="#b75e43" opacity=".30"><circle cx="20" cy="20" r="8"/><circle cx="490" cy="490" r="10"/><circle cx="480" cy="110" r="6"/></g></svg>"""
}
for name, svg in maps.items():
    (art / (name + ".svg")).write_text(svg, encoding="utf-8")

game_path = root / "scripts" / "game.gd"
game = game_path.read_text(encoding="utf-8")
old = """func _mat(color: Color, rough := 0.86, metallic := 0.0, emission := Color.BLACK) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	m.metallic = metallic
	if emission != Color.BLACK:
		m.emission_enabled = true
		m.emission = emission
		m.emission_energy_multiplier = 1.4
	return m
"""
new = """func _mat(color: Color, rough := 0.86, metallic := 0.0, emission := Color.BLACK) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	m.metallic = metallic
	# Texture variation for props: aged paint, stained ceramic, scratched steel and wood.
	if metallic >= 0.62:
		m.albedo_texture = load("res://art/materials/scratched_metal.svg")
		m.uv1_scale = Vector3(2.0, 2.0, 1.0)
	elif rough <= 0.28:
		m.albedo_texture = load("res://art/materials/stained_tile.svg")
		m.uv1_scale = Vector3(2.0, 2.0, 1.0)
	elif rough >= 0.78 and color.r < 0.72 and color.g < 0.72:
		m.albedo_texture = load("res://art/materials/rust.svg")
		m.uv1_scale = Vector3(2.0, 2.0, 1.0)
	elif rough >= 0.78:
		m.albedo_texture = load("res://art/materials/peeling_paint.svg")
		m.uv1_scale = Vector3(2.0, 2.0, 1.0)
	else:
		m.albedo_texture = load("res://art/materials/grease.svg")
		m.uv1_scale = Vector3(2.0, 2.0, 1.0)
	if emission != Color.BLACK:
		m.emission_enabled = true
		m.emission = emission
		m.emission_energy_multiplier = 1.4
	return m
"""
if old not in game:
    raise SystemExit("Game material factory changed; refusing unsafe texture override.")
game = game.replace(old, new, 1)
game_path.write_text(game, encoding="utf-8")

mascot_path = root / "scripts" / "mascot.gd"
mascot = mascot_path.read_text(encoding="utf-8")
needle = "	m.metallic = metallic\n"
if needle not in mascot:
    raise SystemExit("Mascot material factory anchor missing.")
replace = """	m.metallic = metallic
	if metallic >= 0.45:
		m.albedo_texture = load("res://art/materials/scratched_metal.svg")
		m.uv1_scale = Vector3(2.0, 2.0, 1.0)
	elif rough >= 0.58:
		m.albedo_texture = load("res://art/materials/fabric.svg")
		m.uv1_scale = Vector3(2.0, 2.0, 1.0)
	else:
		m.albedo_texture = load("res://art/materials/peeling_paint.svg")
		m.uv1_scale = Vector3(2.0, 2.0, 1.0)
"""
mascot = mascot.replace(needle, replace, 1)
mascot_path.write_text(mascot, encoding="utf-8")
print("Added five aged surface maps and assigned them to props and character materials.")
