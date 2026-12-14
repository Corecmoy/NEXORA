# PERERABOTKA — Complete BETA pixel-art conversion

> This document supersedes the earlier high-resolution redraw direction. The current BETA target is chunky low-resolution 2D pixel art, not high-resolution illustration or PBR/3D rendering. See also [BETA_PIXEL_ART_DIRECTION.md](BETA_PIXEL_ART_DIRECTION.md).

## Intent
Convert the complete existing game's visual presentation to a consistent, chunky pixel-art style inspired only by the technical readability of classic low-resolution horror minigames. Preserve PERERABOTKA's own atmosphere, colour identity, character designs, locations, story, interface, horror pacing and gameplay. Do not copy Five Nights at Freddy's characters, scenes, palette, composition, assets or narrative.

This is a visual conversion, not a remake. Do not remove, simplify away or rewrite any game content to reduce the art workload.

## Global BETA rendering standard
- 2D only. Keep the 640×360 Defold viewport and all existing gameplay coordinates.
- Room SVG authoring remains 320×180. Runtime backgrounds use an effective 160×90 pixel grid, 32 colours without dithering, and nearest-neighbour scaling to 960×540.
- Character, item, prop and branding sprites keep their existing atlas frame dimensions. The pipeline reduces each raster to half-size, quantizes to a 32-colour palette without dithering, then scales it back using nearest-neighbour. Preserve alpha.
- Texture minification and magnification remain nearest-neighbour.
- Use bold silhouettes, compact clusters, simple readable shapes, strong value separation and restrained highlights.
- Preserve PERERABOTKA's scene-specific lighting and colours. Simplify the geometry, not the atmosphere.
- No blur, antialiasing, bilinear filtering, photorealism, 3D rendering, PBR maps in the Defold 2D runtime, generic purple/black FNaF imitation or noisy AI textures.
- Do not change atlas IDs, filenames, animation names, hitboxes, pivots, interaction positions, timings, room links, story data or save fields.

## Complete conversion scope
1. All 22 rooms and cinematic/background plates.
2. Ivan, all five mascots and all four other human characters; retain their established designs and signature features.
3. All existing character actions, directional views, transitions, jumpscares and special story poses.
4. Every inventory/evidence item and all existing item states.
5. Every world prop, furniture item, door, locker, machine, camera, sign, poster, plant, tool and interactive object.
6. All UI: title/menu, settings, dialogue, archive/gallery, inventory, evidence notebook, map, CCTV, watch display, prompts, mobile controls, loading and ending screens.
7. All effects: light pools, shadows, flashlight, reflections, dust, smoke, sparks, rain, interference and interaction feedback.
8. All typography and signage must remain readable at phone display size. Existing dynamic text and UI layout must not be rasterized into blurry full-screen images.

## Animation requirements
- Preserve every gameplay-referenced animation and state.
- Keep the existing source animation libraries and frame metadata; runtime sampling can remain optimized for mobile.
- Distinct actions must have meaningful pose changes. Do not fill an animation with identical repeated frames.
- Preserve separate silhouettes for each mascot's jumpscare and signature movements.
- Keep all animation timing and event hooks unchanged unless a separate gameplay change is explicitly requested.

## Mobile constraints
- Do not increase atlas frame dimensions or preload every source frame.
- Keep room-local and action-local resource usage where already implemented.
- Keep the current compact atlas strategy and nearest-neighbour sampling.
- Do not trade away rooms, characters, quests, evidence, interactions, endings, saves or enemy behaviours to reduce memory.
- Any future quality tiers must preserve the same content and use only alternate texture quality, not removed features.

## Integration order
1. Keep original SVG generators and source art reversible.
2. Apply the shared pixel pipeline to room plates.
3. Apply the shared pixel pipeline to every character action and directional sprite.
4. Apply it to all inventory, evidence, prop, car-loop and branding resources.
5. Retain the current square-node GUI layout and existing dynamic text. Keep GUI textures nearest-filtered and maintain the established muted PERERABOTKA palette.
6. Regenerate atlases only after the entire migration/art pass is complete and the user authorizes build/validation.

## Completion criteria
- All existing rooms, characters, items, props, effects and UI remain present.
- The complete game reads as one consistent chunky pixel-art BETA at normal phone display size.
- PERERABOTKA remains visually distinct; only the rendering technique borrows from retro minigame presentation.
- Original sources remain available for rollback.
- Do not call the art pass complete merely because the conversion pipeline exists. Generated outputs must actually be produced and integrated before completion is claimed.
- Do not start APK builds, automated tests, profiling or runtime validation before the migration and full art conversion are complete and the user authorizes that stage.
