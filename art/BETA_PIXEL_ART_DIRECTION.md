# PERERABOTKA — BETA pixel-art direction

## What changes
Only the visual rendering technique changes. The game remains PERERABOTKA: keep its own atmosphere, story, characters, character identities, room layouts, props, interface, horror pacing, sound, interactions, AI, investigations, endings and save system.

The visual technique takes inspiration from the readability and chunky pixel clusters of classic low-resolution horror minigames. This is a technical/art-direction reference, not a request to copy Five Nights at Freddy's mood, colour identity, characters, scenes, layouts, sprites or assets.

## BETA look
- Use a deliberately low-resolution pixel-art presentation with clearly visible square pixel clusters.
- Prefer bold, readable silhouettes and simple clusters over tiny decorative detail.
- Keep hard pixel edges. Use nearest-neighbour scaling only.
- Use compact per-scene palettes; the current room-background pipeline targets 32 colours without dithering.
- Keep the existing PERERABOTKA lighting, shadows, colour mood and environmental storytelling. Simplify the shapes, not the atmosphere.
- Keep character designs recognisable. Do not redesign costumes, faces, proportions or signature details.
- Use a small number of distinct poses/frames where that is enough, but preserve every gameplay action and required animation state.
- Maintain consistent pixel scale between characters, props, room backgrounds and UI.
- No blur, antialiasing, bilinear filtering, photorealism, 3D rendering, generic FNaF-like purple/black palette, or copied assets.

## Technical rules
- Editable room authoring canvas: 320×180.
- Effective room pixel grid: 160×90; runtime texture: 960×540, nearest-neighbour ×6.
- Room palette target: 32 colours, no dithering.
- Character, item, prop and logo sprites are rasterized at half native frame size and enlarged back to their existing atlas dimensions with nearest-neighbour. Their atlas dimensions and gameplay alignment remain unchanged.
- Character, item and prop frame sizes remain defined by the current generators and Defold atlases. Do not arbitrarily resize frames or change atlas identifiers.
- Preserve all gameplay coordinates, collision/hitbox geometry, interaction points, animation timing, save fields and scene transitions.
- Keep the existing mobile-conscious 2D pipeline. Do not increase texture dimensions or load all animation frames into memory.
- Keep original editable source assets. Do not delete the previous source art; new BETA art must remain reversible.

## Order of work
1. Establish one representative room, Ivan sprite and one mascot as the style sample.
2. Apply the same pixel scale and palette discipline to the other rooms.
3. Apply the same half-resolution pixel treatment to every generated character, prop, inventory and branding sprite while preserving their identities and functions. Keep the existing square-node UI layout and use the same compact palette for future UI artwork.
4. Review the complete game visually at normal phone display size.
5. Only after the art conversion is complete, proceed to build or runtime validation when explicitly requested.

## BETA acceptance criteria
- A player can still recognise every existing character, room and interactive object.
- The game's atmosphere remains distinctly PERERABOTKA.
- The pixel clusters are visibly chunky and consistent at normal display size.
- No gameplay feature, story branch, item, interaction, room, enemy behaviour or save progression is removed.
- No final-release polish is required yet; this is a coherent, playable BETA art direction.
