# Repository cleanup audit — PERERABOTKA

This branch is the isolated cleanup workspace for the 2D Android game. It is based on the preserved `backup/pererabotka-2d-rework-2026-12-13` snapshot.

## Safety rules

- Do not delete or rewrite the preserved backup branch.
- Do not merge unrelated RIN, Telegram bot, Qwen/model-serving, or old NEXORA application branches into this game branch.
- Keep the game's story data, room art, character art, gameplay scripts, and regression validators until their references have been checked.
- Do not claim the project is a clean native 2D Godot project until the archive and all build-time patch scripts have been inspected and validated.

## Findings from the current source snapshot

1. The repository has many unrelated branches named for RIN, Telegram, Qwen, model routing, and the former NEXORA AI application. These are not part of the PERERABOTKA game source. They remain untouched as historical branches; the cleanup branch is isolated from them.
2. The selected game snapshot contains a Godot project ZIP, game story data, room artwork, a large GDScript source file, art-generation tools, and regression validators. These are potentially game-critical and are not safe to bulk-delete.
3. The Android workflow contains a step named `Repair known Godot 4 GDScript source errors` which inserts `MeshInstance3D`, `Vector3`, `MeshInstance3D.new()`, and other 3D constructs into the game script. This conflicts with the documented 2D-only requirement and must be removed or replaced only after comparing the actual project archive and its scene/script structure.
4. The workflow currently creates/generated art during CI and applies a long chain of Python patches. This makes the build hard to reproduce manually on Android. A later cleanup should make the Godot project itself the source of truth and keep CI limited to validation/export.
5. The root README describes the game, but the project ZIP is stored as the main source artifact. The next packaging step should expose a normal project folder with `project.godot`, scenes, scripts, assets, and export settings so it can be opened directly in Godot.

## Next safe actions

- Inspect the archive contents and determine the authoritative playable project.
- Compare the archive's project scripts/scenes against the root-level `scripts/pixel_game.gd` and patch chain.
- Reconcile the 2D-only requirement with the current workflow's 3D patch before changing build logic.
- Produce a clean Android export guide and a reproducible project package.
- Only then remove obsolete patch scripts, duplicate assets, and unrelated root files after reference checks.

## Not done yet

No gameplay files, assets, branches, releases, or workflow files have been deleted in this audit commit.
