# ПЕРЕРАБОТКА — 2D pixel-art horror game

The original Godot 4.4.1 implementation is preserved as the rollback baseline. The parallel migration target is **Defold 1.14.2**, selected for a lean native 2D runtime and Android support.

- Godot rollback snapshot: `backup/pererabotka-2d-rework-2026-12-13`
- Defold migration branch: `engine/defold-port-from-pixel-2d`
- Defold project: `defold/game.project`
- Android migration build: `.github/workflows/defold-android.yml`

The Defold branch is a playable migration build but is not yet a feature-complete replacement. It now includes the 22-room day/night flow, staged mascot AI, two-stage investigation hotspots, inventory/map/15-feed CCTV, saving, timed story and opening cinematic, Boris calls, springlock finale with the gated Ivan-origin reveal, room lighting, flashlight/item sprites, ambience and character action animation. Original SVG generators remain the editable art source and are compiled into PNG atlases.

Godot is not to be deleted until the Defold build passes the complete feature-parity audit and Android device testing. See `defold/README.md` for current scope and remaining work.
