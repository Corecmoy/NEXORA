# PERERABOTKA — gameplay and presentation overhaul

## Intent
Turn the current 2D pixel-horror prototype into a coherent six-night game with deliberate mascot escalation. The office is a base, not the whole game: Ivan explores all sixteen connected locations and completes investigation, maintenance and survival tasks.

## Goals
- Hiding works only at the authored, visible locker point in the staff changing room (room 10), never from arbitrary positions in the office or another room.
- Night 1 has no roaming or active mascot AI.
- Unlock mascots one at a time: Bublik night 2, Miss Murr night 3, Ping night 4, Madam Saldo night 5, Hopper night 6. Night 7 remains the scripted finale.
- Mascots patrol the sixteen-room adjacency graph. They walk to an exit, change only to a directly connected room, and enter from its reciprocal doorway. No remote room changes or player-coordinate teleporting.
- Each mascot has distinct route priorities, speed, sensory bias, investigation duration, search pattern and attack window.
- Local perception uses same-room sight and sound plus limited adjacent-room noise; a mascot investigates the last known room/position, searches, then returns to patrol.
- Improve visual consistency and readability across menu, HUD, room backgrounds, character sprites, archive, maps and effects, using original assets.
- Produce an original PERERABOTKA icon and wire it into the Android launcher configuration.

## Story escalation
- Night 1: the building tour and first shift are quiet; no mascot walks. Environmental sounds, odd camera frames and the night-three Boris clue foreshadow danger.
- Night 2: Bublik is first active. Small sounds, misplaced objects and short, readable patrol sightings teach room-to-room movement.
- Night 3: Miss Murr joins after the restroom discovery. She uses workshop, storage, lockers, restroom and corridor; flashlight exposure briefly interrupts her.
- Night 4: Ping activates around generator and service tunnel. He prioritizes power infrastructure and sabotages only after physically reaching the generator room.
- Night 5: Madam Saldo appears through public park, roof access and service routes. She reacts to running/noise and uses decoy audio.
- Night 6: Hopper becomes the primary threat. He patrols archive/security/reception/office routes, freezes when watched, and investigates the player's last known position rather than detecting him remotely.
- Night 7: retain the story-led springlock finale; no conventional boss fight.

## AI model
Each active mascot uses PATROL, INVESTIGATE, SEARCH, CHASE and RETURN states. It stores a route waypoint, current and next room, doorway markers, suspicion, last-known player room/position, search timer and per-character cooldowns.

Movement is edge-based. A mascot approaches its exit marker before changing room, then appears at the reciprocal entry marker. Route waypoints are reached through breadth-first paths over the room-neighbor graph; all edges must be valid. Decision updates are bounded and path results cached.

Perception is local:
- Vision: same room, character-specific radius and facing; no global player tracking.
- Hearing: same room by default; loud actions can carry only into directly connected rooms.
- Bublik favors movement noise; Miss Murr reacts to flashlight and nearby sound; Ping reacts to generator activity and power events; Madam Saldo prioritizes running/noisy movement; Hopper has longer but local visual search and freezes under observation.
- After losing the player, move to the last-known room by the graph, search nearby lanes for a bounded time, then resume patrol.

## Hiding
The only hide point in the current 2D layout is the designated numbered staff locker in room 10, near its visible prop. The office fallback is removed. Entering/exiting is explicit, blocks movement, updates prompts and plays sounds. Hiding is not global invulnerability: only a mascot that physically reaches room 10 can search the locker and force an exit if its character-specific search succeeds.

## Visual and interaction pass
- Keep the 320x180 logical viewport and nearest-neighbour scaling for Android performance.
- Use coherent room palettes, layered silhouettes, foreground occlusion, lighting falloff, readable signs and deliberate negative space.
- Keep text legible at phone scale; avoid overlapping controls, prompts and status panels.
- Characters use original front/back/side art, clear silhouettes and state-readable animation; no generic placeholder shapes as final assets.
- Preserve story, tasks, psyche/fatigue, generator, CCTV, wristwatch-only time and mobile controls.
- Optimize draw/update work for low-end Android.

## Game icon
Create a square original pixel-art icon: the worn HOPPER springlock rabbit head emerging from deep near-black teal, one dim amber eye, exposed spring/metal detail and restrained red accent, with no text. It must remain readable at Android launcher sizes. Wire the asset into Godot project and Android launcher icon fields.

## Constraints / non-goals
- Native 2D Godot project; no Blender dependency for this overhaul.
- No copied FNAF graphics, music or character designs; FNAF: Into the Pit is a quality/readability reference only.
- No teleporting, instant global aggro, all-mascots-at-once unlock, unrestricted hiding or conventional final boss.
- Preserve sixteen rooms and the public park as municipal land outside HOPPER Inc.
- No promise of perfection in one hour; acceptance is based on behavior tests, Godot import/startup/export checks and a real Android playtest before release claims.
