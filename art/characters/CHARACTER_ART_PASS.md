# PERERABOTKA — Character Art Pass v1

This is a **staged art update**. It is stored on the `art/mascot-visual-pass` branch and is deliberately not connected to the Android build workflow.

## Included work

- Six seamless 256×256 PBR maps generated deterministically with Python's standard library: fabric albedo/normal/roughness and worn-enamel albedo/normal/roughness.
- A character surface pass for the five existing mascots: additional stitched costume seams, metal fasteners, Hopper's rabbit-suit inner-ear panels, Ping's control dials, and Madam Saldo's feather-tip details.
- Lightweight secondary motion for the new costume details, layered on top of the existing idle/walk/chase animation. No skeleton or heavy runtime dependency is introduced.
- Material assignments in `mascot.gd` are redirected to the generated character maps when the patch is applied.

## Apply later (not part of current APK build)

From the repository root, after extracting `pererabotka_godot_godot_project.zip` to a project directory:

```bash
python3 patches/pererabotka_character_art_pass.py /path/to/extracted/godot/project
```

The patch is idempotent and creates `art/characters/` maps in the extracted Godot project. It does not alter story, navigation, AI, gameplay balance, or Android export settings.

## Validation status

- Patch Python syntax: checked.
- Applied to a working copy of the current extracted project: checked.
- Existing project content validator: passed (15 chapters, 5 mascots, 48 dialogue IDs).
- Godot import/runtime rendering: not yet checked; this is intentionally staged for a later dedicated art integration and build pass.
