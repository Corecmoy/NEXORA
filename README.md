# ПЕРЕРАБОТКА — 2D pixel-art horror game

This repository is dedicated exclusively to the Android horror game **ПЕРЕРАБОТКА**.

## Project

- Engine: Godot 4.4.1
- Format: native 2D pixel art; the active game scene is `Node2D`
- Logical render size: 320×180 with nearest-neighbour scaling\n- Character animation: 60 authored frames per second; engine render cap: 60 FPS
- Main source archive: `pererabotka_godot_godot_project.zip`
- Android build workflow: `.github/workflows/build-godot-android.yml`
- Game source and visual generators: `scripts/`, `tools/`, `patches/`

## Non-negotiable art direction

- Keep the game fully 2D. Do not introduce Blender, GLB models, 3D character rigs, or 3D prop pipelines.
- Use original pixel-art character sprites with front, side and rear views, plus readable idle and walk poses.
- Preserve the established story and character identities.
- Keep the HOPPER office and the outdoor public park as separate locations. The park is not part of the company.
- Hopper is a human character wearing a rabbit suit; he is not an animal mascot.
- Build atmosphere through readable silhouettes, room-specific palettes, practical light pools, environmental storytelling, restrained animation and sound.
- Keep controls, effects and rendering efficient for Android devices.

## Release gate

Run the gameplay regression checks, generate and validate all character and room art, import Godot resources, validate scripts, run a headless startup smoke test, and export the Android APK before calling a build ready.

Only game source, original assets, build configuration, and game-related development tools belong in this repository.
