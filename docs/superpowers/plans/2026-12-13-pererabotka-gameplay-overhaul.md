# PERERABOTKA gameplay and presentation overhaul — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax.

**Goal:** Replace unrestricted hiding and teleport-like mascot movement with story-gated, room-by-room AI, then polish the pixel-art game and ship an original Android icon.

**Architecture:** Keep the existing 320x180 Godot 2D game. Add explicit helpers for locker eligibility, mascot unlock progression, graph path selection and doorway traversal; keep runtime arrays compatible with save/reset logic. Add Python source validators to CI, then revise room/character/menu visuals and icon integration without heavy dependencies.

**Tech Stack:** Godot 4.4.1 GDScript, Python 3 validators/asset generation, GitHub Actions Android export.

**Spec:** docs/superpowers/specs/2026-12-13-pererabotka-gameplay-overhaul-design.md

## Global Constraints
- Keep the 320x180 logical viewport and nearest-neighbour scaling.
- Preserve all 16 rooms and the separate municipal park.
- Night 1 has no active roaming mascots.
- Unlock order: Bublik N2, Miss Murr N3, Ping N4, Madam Saldo N5, Hopper N6.
- No long-range player detection, direct player-coordinate teleporting, or non-adjacent room transitions.
- Hiding only at the designated locker in room 10.
- Preserve story, tasks, audio, psyche/fatigue, CCTV, wristwatch and Android touch support.
- Original art only; no FNAF asset copying.

## Review Focus
- A mascot already in transit when the player enters a room must not appear at the player or jump rooms.
- A locked mascot on night 1 must not create danger, chase music or drain psyche.
- An unreachable waypoint must use a valid BFS path or be skipped safely.
- Hopper observation on CCTV must freeze movement without resetting room or waypoint.
- Hiding while a mascot is already in the changing room must not make Ivan permanently safe.

---

### Task 1: Reproduce and close the unrestricted locker exploit

**Files:** Modify scripts/pixel_game.gd and .github/workflows/build-godot-android.yml; create tools/validate_locker_access.py.

**Interfaces:** _can_hide_at_current_position() -> bool; _enter_locker() -> void; _exit_locker() -> void.

- [ ] Write a failing validator proving the office fallback no longer enters a locker and only room 10 at the designated coordinates can call _enter_locker.
- [ ] Run it against current source and confirm failure on the office else branch.
- [ ] Implement explicit eligibility: room 10 only, narrow x/y radius around the visible locker; replace office fallback with a clear no-hiding-place message; add room-10 locker interaction before exit handling.
- [ ] Run validator and confirm only guarded entry remains.
- [ ] Add validator to CI and commit.

### Task 2: Add graph-based mascot navigation and doorway travel

**Files:** Modify scripts/pixel_game.gd and workflow; create tools/validate_mascot_navigation.py.

**Interfaces:** _mascot_route_waypoints(index); _mascot_next_hop(index, from_room, goal_room); _mascot_exit_x(from_room, to_room); _mascot_entry_x(into_room, from_room); _advance_mascot_room(index, delta).

- [ ] Write failing tests for reciprocal adjacency, shortest-path hops, route waypoint validity and no room change before reaching doorway.
- [ ] Run them and observe failure against current snap-to-center implementation.
- [ ] Implement BFS over _room_neighbors, routes covering the full building, and per-mascot doorway markers. Mascots walk to exit before changing room and enter from the reciprocal side.
- [ ] Verify every route edge is adjacent and every room is reachable.
- [ ] Commit navigation.

### Task 3: Implement story-gated perception and mascot personalities

**Files:** Modify scripts/pixel_game.gd and workflow; extend tools/validate_mascot_navigation.py.

**Interfaces:** _mascot_unlock_night(index); _update_mascot_perception(index, delta); _update_mascot_state(index, delta).

- [ ] Add failing tests for unlock schedule, local-only sight/hearing, last-known-position investigation, bounded search and Hopper CCTV freeze.
- [ ] Confirm failures against current night-one Bublik activation and global same-room snap-chase.
- [ ] Implement N1 none; N2 Bublik; N3 Miss Murr; N4 Ping; N5 Madam Saldo; N6 Hopper. Use PATROL/INVESTIGATE/SEARCH/CHASE/RETURN; keep each personality's route, speed, sensory bias and search duration distinct.
- [ ] Verify distant rooms cannot trigger chase, investigation follows graph hops, and losing the player returns the mascot to patrol after search.
- [ ] Commit AI behavior.

### Task 4: Integrate authored hiding counterplay and story feedback

**Files:** Modify scripts/pixel_game.gd and workflow; extend tools/validate_mascot_navigation.py.

- [ ] Add failing tests for hiding only at the changing-room locker, explicit exit, room-local search and mascot-specific locker detection.
- [ ] Implement mascot search behavior: Bublik follows movement noise; Miss Murr checks locker sounds; Ping prioritizes generator and does not magically detect a silent player; Saldo checks noisy rooms; Hopper searches last-known room but can be stalled by direct/CCTV observation.
- [ ] Verify hiding is a tactical pause, not invulnerability; only a mascot physically in room 10 can discover Ivan there.
- [ ] Commit counterplay.

### Task 5: Full pixel-art and presentation polish

**Files:** Modify tools/generate_pererabotka_room_art.py, tools/generate_pixel_mascot_art.py, tools/generate_ivan_pixel_sprites.py, tools/generate_human_pixel_sprites.py, scripts/pixel_game.gd and workflow; create tools/validate_pererabotka_visuals.py.

- [ ] Add visual regression checks for 16 room plates, directional character poses, contrast/readability and missing resources.
- [ ] Run checks against current art and record gaps.
- [ ] Polish room-specific layers, sprite silhouettes/poses/animation, HUD/menu spacing, character archive and CCTV while keeping mobile performance bounded.
- [ ] Verify generated dimensions, references, readability rules and all sixteen room files.
- [ ] Commit visual pass.

### Task 6: Create and wire the Android game icon

**Files:** Create assets/pererabotka_icon.svg or PNG; modify patches/pererabotka_activate_2d.py, visual validator and workflow.

- [ ] Create an original square icon featuring the worn springlock rabbit head, readable at launcher size.
- [ ] Add failing checks for Godot project icon and Android launcher icon references.
- [ ] Copy icon into exported project and set project/export preset fields.
- [ ] Verify files exist and Android export preset references them.
- [ ] Commit icon integration.

### Task 7: Full validation and Android export

**Files:** Modify workflow only if verification exposes a concrete failure.

- [ ] Run every existing and new Python validator.
- [ ] Run Godot headless import and script parse.
- [ ] Run headless game startup smoke test.
- [ ] Export APK and inspect artifact metadata.
- [ ] Report exact build status and limitations; do not call it release-ready without Android playtest.
