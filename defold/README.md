# PERERABOTKA — Defold migration

This directory is the parallel Defold implementation. The Godot baseline remains intact in the backup branch and is not deleted or overwritten.

## BETA visual direction
- Keep the existing PERERABOTKA atmosphere, story, character designs, locations, props, UI and gameplay unchanged. Only the rendering language changes.
- Visual reference is the technical presentation of classic low-resolution horror minigames: clear block-shaped pixel clusters, compact palettes, hard silhouettes and economical frame animation. This is not a request to copy FNaF mood, composition, characters or environments.
- Background SVGs remain editable on the 320×180 authoring canvas. Runtime backgrounds are consolidated onto a 160×90 effective pixel grid, quantized to 32 colours without dithering, then enlarged to 960×540 with nearest-neighbour (6×). This makes the pixels visibly larger while retaining the existing room compositions and mood.
- Character, item, prop and logo sprites are rasterized at half of their existing frame dimensions, quantized to 32 colours without dithering, and enlarged back to their original atlas dimensions using nearest-neighbour. Transparency is retained. Atlas frame dimensions and runtime coordinates do not change.
- Character and prop frame dimensions remain controlled by the existing generators and atlases. Do not alter gameplay coordinates, hitboxes, room graph, animation event timing or save data for this art pass.

## Engine and render target
- Defold **1.14.2**.
- Native 2D GUI/sprite pipeline; no 3D renderer.
- 640×360 viewport; room backgrounds retain editable 320×180 source compositions, are consolidated onto a 160×90 effective pixel grid with a 32-colour palette and no dithering, then enlarged to 960×540 using nearest-neighbour scaling. Characters, items, props and branding use half-resolution rasterization and nearest-neighbour upscaling while keeping their existing atlas dimensions. This gives the BETA a deliberately chunky retro-minigame pixel treatment while preserving the game’s own dark atmosphere, colour identity and room designs. No FNaF assets, characters, locations or story elements are copied.
- Android arm64 test target.
- Original SVG art generators remain editable source; the build deterministically converts them to PNG atlases.

## Playable migration build scope
- Title screen with keyboard-selectable new/continue/gallery/settings/credits actions and restored saved-game continuation.
- Ivan movement, room transitions and the original 22-room adjacency graph.
- Starter flashlight/tablet, canisters and generator interaction.
- Five-tab inventory (gear, resources, evidence, case progress, readable notes) and tablet-gated interactive 22-room map with current position, destination selection, shortest-route highlighting and next-door guidance; CCTV panels with fifteen feeds.
- Psyche, fatigue, power and evidence counters; one meal and one medicine use per shift, with the original +38 psyche / -42 fatigue values and saved stock state.
- Save/load persists investigation flags, readable notes, mascot state, mid-commute scare progress and the timed office-cleanup event across app restarts.
- Locker hiding only in the designated locker room.
- First night deliberately has no roaming mascots; later mascot catches use a timed full-screen jumpscare beat with chase audio before the death/retry screen. Bublik, Miss Murr, Ping, Madam Saldo and Hopper unlock progressively from nights 2–6.
- Original room backgrounds, character poses, item icons and 115 distinct world props are generated from editable source tools. Ivan has dedicated side-profile and rear-facing idle/walk/run animation atlases (24 frames per action) selected automatically from movement direction; the front-facing atlas remains the default. Every room receives five size-aware props; the room layouts use 60 distinct props across 110 placements.
- The character generator defines 180-frame source cycles for ten characters; the asset pipeline samples 60-frame idle/walk/run/turn/breathe/glance/listen loops for mobile atlases.
- The source action generator defines 180 frames for each of 49 mascot actions and 51 human actions (90,000 character-action source frames total), including breathing, head turns, glances, flinches, listening, door handles, item use, type, sit/stand, eye direction/blinks, crouch, reach, push/pull, tool use, damage, death and finale actions. The asset pipeline samples 24 or 60 frames for runtime atlases to control memory.
- The item generator defines 24-frame idle, pickup, use, inspect, drop, damaged, open and close animations for all twelve inventory items; the asset pipeline emits 2,304 item frames as 96 native atlas animations. Room-specific prop actions select the matching held item/pose and sounds.
- Original twelve story chapters compiled from JSON into a native Lua module; dialogue progress is saved and can be resumed.
- Evidence-dependent finale with three outcomes and distinct, save-restored epilogues; Boris dies holding the failing fire door so Ivan can escape, then Arkady's damaged H-01 springlock suit catastrophically fails during his attempt to escape. There is no boss fight. The secret ending exposes forged personnel records, hidden trials and the H-01 voice archive after the full investigation.
- Dedicated finale actions for Boris and Arkady are defined in the 180-frame source library and sampled into the human-action atlas; the runtime atlases contain 8,040 mascot action frames across 245 action groups and 8,280 human action frames across 255 action groups.
- Mascot AI adapts to repeated player habits: sustained running gradually increases hearing awareness, while repeated flashlight use reduces the stun window against Miss Murr.
- Timed office-cleanup side task: debris appears unpredictably during a night shift, can be collected at three floor positions, and has a 78-second deadline with power reward/penalty.
- Boris phone calls: one briefing near the start of each night plus a night-specific mid-shift call; the player answers with Q or the on-screen wristwatch, with timed line progression while movement is paused. The wristwatch also shows shift time, power, psyche, fatigue and collected evidence.
- Night commute between the daytime investigation and the next shift, including the three staged street scares on night four and a journal entry for the final encounter.
- Five-stage opening cinematic: Ivan’s call about the job, the trip through the city, arrival at Hopper Inc., Boris greeting Ivan at reception, and the first office briefing; phases advance automatically on the original timings and can also be skipped by input.
- Main-menu panels for character dossiers, controls/settings and credits, with a ten-character gallery, animated idle/signature-action previews, blinking/gaze-shifting mascot eyes and keyboard/touch navigation. The original pixel-art HOPPER springlock icon is generated into a dedicated branding atlas and displayed above the title.
- Daytime investigation tasks and return-home transitions between night shifts; the five daytime objectives follow the original cafe/park route.
- The asset pipeline is configured to generate and validate 35,040 world-prop source animation frames across 115 prop types without preloading the full library into mobile memory; the combined source-art target is 128,544 frames across character actions, item actions, base poses and props.
- Door, locker, cabinet, case and vehicle interactions animate in the scene; office shutter states and handle interactions are wired, with their dedicated visual overlays deferred to the graphics pass. Opened prop states are room-scoped, saved immediately and restored after room changes or continuing a saved run.
- Two-stage evidence investigations across all ten interior locations, with physical interaction hotspots, story-gated availability and a persistent readable-note journal; parts-storage inventory, the cafe-owner backstory and the night-five old-toy-shop investigation preserve their original clues and progression.
- Fifteen fixed CCTV feeds with monochrome tint, animated scanlines, recording/status HUD, power-loss interference, motion alerts, all visible mascots rendered in their live positions and Ivan visible when the selected feed covers his room; player four-direction movement, a limited H-04 locker hide point, office shutters, flashlight, generator, fatigue and psyche systems.
- Original procedural soundtrack, 22 room ambience beds, location-specific ambience events, distinct player/mascot footsteps, low-psyche/fatigue cues and interaction/horror sound effects are generated and bundled as Defold sound components.
- Room-specific lighting tint, flickering practical lamps, power-failure red pulse, edge vignette, flashlight beam and held flashlight/tablet sprites are rendered in the 2D GUI pipeline.
- Dialogue lines and the five-stage opening cinematic use timed progression; 24-frame speaker portraits loop while each character speaks.

## Build
The GitHub Actions workflow `.github/workflows/defold-android.yml` is **manual-only (`workflow_dispatch`)**. Source-port commits do not package an APK. Do not start the workflow until the user explicitly requests a build; it generates atlases and builds a debug APK with Defold Bob 1.14.2.

## Porting rules
1. Keep the backup branch `backup/pererabotka-2d-rework-2026-12-13 unchanged.
2. Do not remove the Godot source until Defold passes feature parity and Android device testing.
3. Convert gameplay systems deliberately into Lua modules; do not claim GDScript files have been automatically translated.
4. Keep room art, character frames and item art in separate atlases. Load only the required content in each gameplay phase.
5. The current Lua script is a playable migration implementation, not a finished parity port. The source generators now define 180-frame cycles across 49 mascot and 51 human actions (90,000 character-action source frames), 24-frame cycles for twelve inventory items, and a 96-frame action library for 115 world props. The asset pipeline is configured for 128,544 source frames in total: 90,000 character actions, 1,200 base idle/walk frames, 2,304 item frames and 35,040 world-prop frames. It samples mobile atlases to 60-frame movement/eye loops and 24-frame one-shots. The 22 room layouts place five size-aware props each. Persistent door/cabinet states, separate left/right archive lockers, consumed canisters/medicine/meal visibility, and player facing are saved and restored. The secret ending concerns forged personnel files, hidden trials and the H-01 voice archive. Opening/commute scenes, menu gallery/settings, CCTV feeds, mascot eye gaze/blinking, interactive map route selection, item interactions and finale character actions are implemented in source. CI generates temporary atlases and audio for validation only; no generated assets or APK are committed to the repository. Do not build an APK or begin device profiling until the user explicitly requests the build. Continue the source-to-Defold audit across every room interaction, day/night transition, save field, mascot edge case, story branch and ending. Do not build an APK or begin device profiling until the user explicitly requests the build.
