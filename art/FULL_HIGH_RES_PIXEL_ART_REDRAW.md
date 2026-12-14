# PERERABOTKA — Full High-Resolution Pixel-Art Redraw

## Intent

Replace the temporary generic lighting overlay approach with a real, asset-by-asset redraw of the complete game's 2D art. This is not a global upscale filter. Every silhouette, material, pixel cluster, highlight, shadow, and readable detail must be deliberately authored for its target size.

The art direction remains dark, hand-crafted pixel horror. The quality benchmark is the layered, expressive 2D pixel presentation of **Five Nights at Freddy's: Into the Pit**: dense but readable environments, strong character silhouettes, material-specific sprite detail, and expressive frame-by-frame animation. This is a quality reference only; all characters, props, layouts, and assets remain original. No 3D conversion, blurry gradients, AI-noise textures, or copied assets.

## Authoring resolution targets

These are minimum source-art targets, not a command to stretch the old 320x180 game canvas:

| Asset class | Minimum native source size |
| --- | ---: |
| Tiny UI glyphs and small inventory icons | 64x64 |
| Handheld props, evidence, keys, tools | 96x96; 128x128 preferred |
| Small/medium furniture and room props | 128x128 |
| Large furniture, doors, lockers, machines | 256x256 |
| Full-body character frame | 128x192; 192x256 preferred for complex mascots |
| Character archive portrait | 512x512 |
| Room / location background plate | 1280x720 |
| Full-screen illustration, title art, ending art | 1024x1024 minimum; 1280x720 for widescreen scenes |
| Texture maps for fabric, metal, plastic, wood | 512x512 minimum; 1024x1024 for hero assets |

For wide/tall props, preserve their natural aspect ratio while meeting the corresponding minimum pixel dimension. Do not force every asset into a square.

## Complete scope — no category is exempt

1. Player: Ivan, all directional poses, hands, flashlight, wristwatch, reflections and archive portrait.
2. Humans: Boris, Asya, café owner, Arkady and every supporting human; all directions and animation poses.
3. Mascots: Bublik, Miss Murr, Madam Saldo, Ping, Hopper and all other character variants, suits, endoskeletons and damaged states.
4. Animation: every existing frame, direction, action and transition. Preserve frame count, frame order, animation timing, event markers and gameplay references. Redraw the actual art in every frame; do not replace animation with a static portrait or a single repeated frame.
5. Inventory and evidence: every item, notebook/evidence icon, pickup, inspect, use, damage and drop state.
6. World props: furniture, lockers, doors, windows, shutters, lights, signs, posters, CCTV, machines, tools, toys, cables, pipes, trash, plants and all interactive objects.
7. Locations: every room, corridor, office, workshop, park, café, street, home, tunnels, roof, archive, springlock room and every cinematic/background plate.
8. UI: title/menu, buttons, settings, dialogue panels, archive, inventory pages, evidence notebook, quest prompts, map/CCTV screens, watch display, mobile controls, loading and ending screens.
9. Effects: light pools, cast/contact shadows, flashlight beam, reflections, dust, smoke, sparks, rain, screen interference and other 2D effects.
10. Typography and signage: redraw/replace low-resolution labels and signs so text stays crisp and legible on a phone.

## Pixel-art quality requirements

- Use deliberate pixel clusters and a consistent pixel grid. Preserve hard edges and nearest-neighbour sampling.
- Use material-specific palettes and value separation: warm/cool light, occlusion, cast shadows, contact shadows, edge highlights, roughness cues and restrained specular pixels.
- Each character must have a recognizable silhouette and consistent anatomy/costume proportions in front, side and rear views.
- Details must follow the shape and lighting of the object; never lay the same generic diagonal highlight/shadow across every sprite.
- Keep faces, eyes, costume seams, joints, hands, footwear and signature props readable at gameplay scale.
- Room plates must have layered depth, coherent perspective, readable navigation, motivated light sources and shadows that agree with the scene.
- Keep text and UI crisp; do not rasterize small text into a blurry high-resolution texture.
- Do not claim a higher resolution merely because an SVG declares a larger width/height or because a small raster was upscaled. The underlying artwork must contain genuinely authored detail at the target resolution.

## Runtime and Redmi 15C constraints

- Keep the project 2D-only.
- Do not switch the entire game renderer to 1K/4K. High-resolution source assets and the game's internal render resolution are separate decisions.
- The active rendering target is a 640x360 viewport. Existing gameplay coordinates remain 320x180 and are drawn at 2x scale with nearest-neighbour filtering; this preserves the existing layout and interaction geometry. Room plates are authored at 1280x720 and the Defold asset pipeline renders them to 960x540 runtime textures for additional detail without forcing a 1K+ texture into every mobile draw.
- Evaluate a 960x540 option only after frame-time and memory tests on Android.
- Use texture atlases/streaming and room-local loading where appropriate. Avoid loading every animation and every room's large textures into memory simultaneously.
- Keep a mobile quality tier that can use 512x288 or the existing low-cost path if thermal or memory tests show a problem.
- Do not trade away animation count, room access, quest logic, evidence interactions, saves, or story content to make the art pass easier.

## Validation / release gates

- Inventory the complete asset set and record per-category counts before replacing anything.
- Every source asset must meet its category's native resolution target; any exception must be documented and justified.
- Generate and retain the complete 90,000-frame source library (180 frames for each of 49 mascot actions across five mascots and 51 human actions across five human/player characters). Runtime atlases sample 24 or 60 frames per action to avoid loading the entire archive into mobile memory at once.
- Verify every mascot's front/side/rear silhouette and every existing action cycle.
- Verify all 22 room plates and all interactive prop families are present.
- Run Godot resource import, script validation, headless startup, Android export and APK artifact checks.
- Compare representative frames and rooms at native display size, not only zoomed-in.
- Treat CI success as import/export validation, not proof of a complete real-device playthrough. Android performance still needs device testing.

## Workflow order

1. Inventory source art, runtime references, animation metadata, scene/UI assets and current source dimensions.
2. Establish character model sheets and material palettes before mass frame redraw.
3. Redraw hero characters and validate silhouettes across directions and animation poses.
4. Redraw inventory, evidence and reusable props.
5. Add material-specific detailing to each character family and item family; verify that overlays remain aligned in every directional/action frame.
6. Redraw every room/background and its lighting layers.
7. Redraw UI, signage, typography and effects.
8. Integrate with nearest-neighbour settings and mobile texture streaming.
9. Run full regression, Godot import and Android performance/export gates.

Do not mark the game "fully redrawn" until every category above has been audited and the release gates pass.
