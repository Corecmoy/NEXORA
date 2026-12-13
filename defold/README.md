# PERERABOTKA — Defold migration

This directory is the parallel Defold implementation. The Godot baseline remains intact in the backup branch and is not deleted or overwritten.

## Engine and render target
- Defold **1.14.2**.
- Native 2D GUI/sprite pipeline; no 3D renderer.
- 640×360 viewport; source room plates are rasterized to 320×180 and scaled with nearest-neighbour filtering.
- Android arm64 test target.
- Original SVG art generators remain editable source; the build deterministically converts them to PNG atlases.

## First playable port slice
- Title screen and new/continue flow.
- Ivan movement, room transitions and the original 22-room adjacency graph.
- Starter flashlight/tablet, canisters and generator interaction.
- Inventory, map and CCTV panels.
- Psyche, fatigue, power and evidence counters.
- Save/load.
- Locker hiding only in the designated locker room.
- First night deliberately has no roaming mascots. Bublik, Miss Murr, Ping, Madam Saldo and Hopper unlock progressively from nights 2–6.
- Original room backgrounds, character poses, item icons and world props are generated from the repository's existing source tools.
- 24-frame idle and walk cycles for all ten characters.
- 24-frame attack, jumpscare and locker-search cycles for all five mascots.
- Original twelve story chapters compiled from JSON into a native Lua module; dialogue progress is saved and can be resumed.
- Daytime investigation tasks and return-home transitions between night shifts; the five daytime objectives follow the original cafe/park route.

## Build
The GitHub Actions workflow `.github/workflows/defold-android.yml` generates atlases and builds a debug APK with Defold Bob 1.14.2.

## Porting rules
1. Keep the backup branch `backup/pererabotka-2d-rework-2026-12-13) unchanged.
2. Do not remove the Godot source until Defold passes feature parity and Android device testing.
3. Convert gameplay systems deliberately into Lua modules; do not claim GDScript files have been automatically translated.
4. Keep room art, character frames and item art in separate atlases. Load only the required content in each gameplay phase.
5. The current Lua script is a playable vertical slice, not yet a full parity port. Remaining work includes the complete 17-action character libraries, additional eye/head-specific motion, full investigation stage logic, more advanced per-mascot perception/pathing, original audio playback and soundscape routing, richer CCTV, detailed settings and device profiling.
