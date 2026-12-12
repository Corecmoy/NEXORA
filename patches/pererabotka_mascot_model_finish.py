from pathlib import Path
import sys

root = Path(sys.argv[1])
path = root / "scripts" / "mascot.gd"
s = path.read_text(encoding="utf-8")
if "HOPPER FINAL SILHOUETTE DETAIL PASS" in s:
    print("Mascot model finish already applied.")
    raise SystemExit(0)

anchor = "\tfor side in [-1.0, 1.0]:\n\t\tvar arm := CapsuleMesh.new()"
if anchor not in s:
    raise SystemExit("Mascot limb assembly anchor not found; refusing unsafe edit.")

detail = r'''
	# HOPPER FINAL SILHOUETTE DETAIL PASS: separate costume shapes and readable profiles.
	match mascot_id:
		"Hopper":
			var coat := BoxMesh.new()
			coat.size = Vector3(1.02, 0.88, 0.18)
			_part(root_visual, coat, Vector3(0, 0.94, -0.34), _mat(Color("393a37"), 0.82), Vector3(1.0, 1.0, 0.72))
			for side in [-1.0, 1.0]:
				var shoulder := SphereMesh.new()
				shoulder.radius = 0.30
				_part(root_visual, shoulder, Vector3(side * 0.59, 1.42, 0.0), _mat(Color("4a4b46"), 0.78), Vector3(1.0, 0.8, 0.8))
				var fastener := SphereMesh.new()
				fastener.radius = 0.055
				_part(root_visual, fastener, Vector3(side * 0.39, 1.18, -0.48), _mat(Color("b65b42"), 0.3, 0.45))
			var tie := BoxMesh.new()
			tie.size = Vector3(0.13, 0.48, 0.055)
			_part(root_visual, tie, Vector3(0, 1.20, -0.47), _mat(Color("8c3d32"), 0.5))
			var nameplate := BoxMesh.new()
			nameplate.size = Vector3(0.34, 0.15, 0.035)
			_part(root_visual, nameplate, Vector3(0.28, 1.48, -0.47), _mat(Color("b6a47e"), 0.32, 0.55))
			for i in range(4):
				var tooth := BoxMesh.new()
				tooth.size = Vector3(0.07, 0.055, 0.04)
				_part(root_visual, tooth, Vector3(-0.18 + float(i) * 0.12, 1.50, -0.67), _mat(Color("d2c8ae"), 0.35))
		"Miss Murr":
			# Cat muzzle, nose bridge and a dark eye-mask make the feline face legible at distance.
			var mask := SphereMesh.new()
			mask.radius = 0.39
			_part(root_visual, mask, Vector3(0, 2.04, -0.40), _mat(Color("5a4948"), 0.9), Vector3(1.0, 0.42, 0.18))
			for side in [-1.0, 1.0]:
				var cheek := SphereMesh.new()
				cheek.radius = 0.20
				_part(root_visual, cheek, Vector3(side * 0.20, 1.78, -0.62), _mat(Color("d0c4b5"), 0.86), Vector3(1.0, 0.68, 0.48))
				var eye_glint := SphereMesh.new()
				eye_glint.radius = 0.035
				_part(root_visual, eye_glint, Vector3(side * 0.20, 2.08, -0.66), _mat(Color("f0c77b"), 0.22, 0.0, Color("9b6829")))
			var nose := SphereMesh.new()
			nose.radius = 0.07
			_part(root_visual, nose, Vector3(0, 1.84, -0.82), _mat(Color("9e5e62"), 0.3))
			var tail_ring := TorusMesh.new()
			tail_ring.inner_radius = 0.075
			tail_ring.outer_radius = 0.115
			var ring_node := _part(root_visual, tail_ring, Vector3(0, 0.68, 0.84), _mat(Color("d1bda9"), 0.8))
			ring_node.rotation.x = PI * 0.5
		"Madam Saldo":
			# A tailored coat/dress silhouette with lapels, cuffs and a rigid handbag.
			var skirt := CylinderMesh.new()
			skirt.top_radius = 0.42
			skirt.bottom_radius = 0.62
			skirt.height = 0.78
			_part(root_visual, skirt, Vector3(0, 0.63, 0), _mat(Color("51413b"), 0.88))
			for side in [-1.0, 1.0]:
				var lapel := BoxMesh.new()
				lapel.size = Vector3(0.18, 0.55, 0.07)
				var lapel_node := _part(root_visual, lapel, Vector3(side * 0.18, 1.34, -0.42), _mat(Color("b18c68"), 0.7))
				lapel_node.rotation.z = side * -0.22
				var cuff := TorusMesh.new()
				cuff.inner_radius = 0.11
				cuff.outer_radius = 0.15
				var cuff_node := _part(root_visual, cuff, Vector3(side * 0.58, 0.70, 0), _mat(Color("b59a72"), 0.48, 0.28))
				cuff_node.rotation.x = PI * 0.5
			var bag := BoxMesh.new()
			bag.size = Vector3(0.34, 0.30, 0.18)
			_part(root_visual, bag, Vector3(0.62, 0.86, -0.04), _mat(Color("392d2a"), 0.55))
			var handle := TorusMesh.new()
			handle.inner_radius = 0.10
			handle.outer_radius = 0.13
			var handle_node := _part(root_visual, handle, Vector3(0.62, 1.07, -0.04), _mat(Color("b79b70"), 0.3, 0.45))
			handle_node.rotation.x = PI * 0.5
		"Ping":
			# Industrial monitor casing, side vents and heavy base.
			for side in [-1.0, 1.0]:
				for i in range(4):
					var vent := BoxMesh.new()
					vent.size = Vector3(0.045, 0.20, 0.025)
					_part(root_visual, vent, Vector3(side * 0.49, 1.82 + float(i) * 0.12, -0.54), _mat(Color("89918b"), 0.42, 0.45))
				var side_bumper := BoxMesh.new()
				side_bumper.size = Vector3(0.10, 0.62, 0.28)
				_part(root_visual, side_bumper, Vector3(side * 0.50, 1.96, -0.22), _mat(Color("1d292b"), 0.52, 0.38))
			var base_plate := BoxMesh.new()
			base_plate.size = Vector3(0.72, 0.14, 0.42)
			_part(root_visual, base_plate, Vector3(0, 0.32, 0), _mat(Color("263033"), 0.5, 0.55))
		"Bublik":
			# Worn mascot uniform: belly panel, paw pads and stitched collar tag.
			var belly := SphereMesh.new()
			belly.radius = 0.34
			_part(root_visual, belly, Vector3(0, 0.93, -0.36), _mat(Color("c5b49a"), 0.9), Vector3(0.95, 1.18, 0.24))
			for side in [-1.0, 1.0]:
				var paw := SphereMesh.new()
				paw.radius = 0.13
				_part(root_visual, paw, Vector3(side * 0.57, 0.55, -0.10), _mat(Color("b99c7d"), 0.9))
'''
s = s.replace(anchor, detail + "\n" + anchor, 1)
path.write_text(s, encoding="utf-8")
print("Added distinct costume silhouettes and close-up details for all five mascots.")
