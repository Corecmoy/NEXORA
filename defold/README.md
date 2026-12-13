# ПЕРЕРАБОТКА — Defold port

## Source of truth and backup
- Original playable baseline: commit `c7adaad77bf99afc23712732c8a060b55e1092db`.
- Immutable source snapshot branch: `backup/pererabotka-godot-2026-12-13`.
- This migration branch starts from the same source commit; the Godot ZIP remains preserved in the repository.
- Do not modify the backup branch or remove the Godot archive.

## Migration status
The Defold runtime bootstrap is being established in parallel. This is not yet a playable port. Existing Godot code, scenes, resources and game logic must be inspected and ported, not blindly translated.

## Target architecture
- Defold 1.14.x / Bob command-line build.
- Lua modules for game state, save data, player, inventory, interaction, room graph, mascot AI, audio, story and UI.
- 640x360 logical canvas, nearest-neighbour pixel art.
- Android arm64 as the primary target; 32-bit Android can be added if the resulting binary and memory cost justify it.
- Room collections loaded/unloaded through collection proxies; only active room and shared UI should occupy runtime memory.
- Assets grouped into atlases by character, room and UI; source frame timing and animation order retained.
- Touch controls treated as first-class input.

## Required feature parity
Preserve all original rooms, character identities, dialogue, sound, story and endings; player movement and interactions; inventory and evidence; objectives; saves; psyche/fatigue; CCTV; power systems; night progression; mascot behaviour and hiding restrictions.

## Release gate
The Godot source remains the playable fallback until the Defold Android build passes:
1. Bob resource compilation.
2. Android APK bundle and installation.
3. Menu -> first room -> movement/interactions -> save/load smoke test.
4. Feature parity checks and memory/performance profiling on an Android device.
Only then may Godot be retired.
