# ПЕРЕРАБОТКА — 2D pixel-art horror game

The original Godot 4.4.1 implementation is preserved as the rollback baseline. The parallel migration target is **Defold 1.14.2**, selected for a lean native 2D runtime and Android support.

- Godot rollback snapshot: `backup/pererabotka-2d-rework-2026-12-13`
- Defold migration branch: `engine/defold-port-from-pixel-2d`
- Defold project: `defold/game.project`
- Android migration build: `.github/workflows/defold-android.yml`

The Defold branch is not yet a feature-complete replacement. Its current vertical slice ports the menu, 22-room graph, player movement, starter equipment, inventory/map/CCTV panels, meters, saving, restricted locker hiding and staged mascot unlocks. Original SVG art generators are reused to create compact PNG atlases.

Godot is not to be deleted until the Defold build installs and passes feature-parity checks on an Android device. See `defold/README.md` for current scope and remaining work.
