# PERERABOTKA — Defold migration

This directory is the parallel Defold implementation. The Godot baseline remains intact in the backup branch and is not deleted or overwritten.

## Engine and render target
- Defold **1.14.2**.
- Native 2D GUI/sprite pipeline; no 3D renderer.
- 640×360 viewport; room SVGs are rasterized at 640×360 for 1:1 background detail.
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
- Original room backgrounds, character poses, item icons and 91 distinct world props are generated from editable source tools. Every room receives five size-aware props; the room layouts use 60 distinct props across 110 placements.
- 150-frame source animation cycles for all ten characters, with 60-frame runtime idle/walk/run/turn/eye loops sampled for mobile atlases.
- 150-frame source action libraries for all ten characters: 39 mascot actions and 41 human/player actions, including eye direction/blinks, crouch, reach, push/pull, listen, peek, use-switch, tool use, damage, death and the finale actions. Runtime one-shot atlases sample 24 frames to control memory.
- All twelve inventory items include 24-frame idle, pickup, use, inspect, drop, damaged, open and close animations; 2,304 item frames are bundled as 96 native atlas animations. Room-specific prop actions select the correct held item/pose and play matching sounds.
- Original twelve story chapters compiled from JSON into a native Lua module; dialogue progress is saved and can be resumed.
- Evidence-dependent finale with three outcomes and distinct, save-restored epilogues; Boris dies holding the failing fire door so Ivan can escape, then Arkady's damaged H-01 springlock suit catastrophically fails during his attempt to escape. There is no boss fight. The secret ending exposes forged personnel records, hidden trials and the H-01 voice archive after the full investigation.
- Dedicated finale actions for Boris and Arkady are included in the 150-frame source library and sampled into the human-action atlas; the runtime contains 6,180 human action frames across 205 action groups.
- Mascot AI adapts to repeated player habits: sustained running gradually increases hearing awareness, while repeated flashlight use reduces the stun window against Miss Murr.
- Timed office-cleanup side task: debris appears unpredictably during a night shift, can be collected at three floor positions, and has a 78-second deadline with power reward/penalty.
- Boris phone calls: one briefing near the start of each night plus a night-specific mid-shift call; the player answers with Q or the on-screen wristwatch, with timed line progression while movement is paused. The wristwatch also shows shift time, power, psyche, fatigue and collected evidence.
- Night commute between the daytime investigation and the next shift, including the three staged street scares on night four and a journal entry for the final encounter.
- Five-stage opening cinematic: Ivan’s call about the job, the trip through the city, arrival at Hopper Inc., Boris greeting Ivan at reception, and the first office briefing; phases advance automatically on the original timings and can also be skipped by input.
- Main-menu panels for character dossiers, controls/settings and credits, with a nine-character gallery, animated idle/signature-action previews, blinking/gaze-shifting mascot eyes and keyboard/touch navigation.
- Daytime investigation tasks and return-home transitions between night shifts; the five daytime objectives follow the original cafe/park route.
- 35,040 additional 96-frame world-prop source animations are generated and validated without preloading the full library into mobile memory; the combined source-art target is 98,544 frames across character actions, item actions, base poses and props.
- Door, locker, cabinet, case, vehicle and shutter interactions animate in the scene; opened states are room-scoped, saved immediately and restored after room changes or continuing a saved run.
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
5. The current Lua script is a playable migration implementation, not a finished parity port. Character source art now defines 150-frame cycles across 39 mascot and 41 human actions; all 22 rooms also receive five size-aware props from a 91-object geometry library. The mobile atlases sample high-frequency movement/eye actions at 60 frames and one-shot actions at 24 frames. Item interactions use 24-frame animation sets. The build pipeline also generates and validates a separate 35,040-frame vector world-prop animation library without loading that entire library into phone memory; only the 91 compact idle prop images are packed into the runtime atlas. The secret ending concerns forged personnel files, hidden trials and the H-01 voice archive. Opening/commute scenes, menu gallery/settings, CCTV feeds, mascot eye gaze/blinking, interactive map route selection, item animations and the finale character actions are implemented. Continue the source-to-Defold audit across every room interaction, day/night transition, save field, mascot edge case, story branch and ending. Do not build an APK or begin device profiling until the user explicitly requests the build.
