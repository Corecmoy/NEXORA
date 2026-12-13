# ПЕРЕРАБОТКА — Defold migration target

This is a parallel migration target. The existing Godot source remains untouched until the Defold port passes feature parity and Android validation.

## Why Defold
- 2D-focused workflow with sprite, tilemap, animation, atlas and GUI support.
- Small runtime footprint and Android export support.
- Free/open-source engine with no runtime royalty.

## Migration contract
The port must preserve:
- all 22 locations and their transitions;
- Ivan movement, interactions, touch controls and first-person/item overlays;
- all inventory/evidence objects, tasks, saves and story progression;
- psyche/fatigue, power/fuel/generator, CCTV and night systems;
- five mascot AI personalities, night unlock schedule, pathfinding, search and locker counterplay;
- all existing character animation frames, room art, soundscapes, dialogue and endings.

## Architecture target
- Lua modules: game_state, save_data, player, inventory, interaction, room_graph, mascot_ai, audio_bus, story, ui.
- Sprite atlases grouped by character, room and UI; load only the active room and required shared UI.
- Animation state machines preserve source frame order and timings.
- Room transitions are explicit; no global preload of all 22 rooms or every animation frame.
- Nearest-neighbour sampling; 640x360 logical viewport with pixel-perfect scaling.
- Android touch controls are a first-class input path.

## Current status
This branch contains only the Defold bootstrap scaffold. It is not yet a playable port and must not replace the Godot build. The next stage is asset extraction and inventory, followed by a vertical slice (menu → first room → movement/interactions → save/load → Android test build). Only after that slice passes will the remaining game systems be ported and the old engine retired.
