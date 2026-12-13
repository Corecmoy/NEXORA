# PERERABOTKA — animatronic art direction

## Visual target

Use the readable, restrained 2D pixel-horror language associated with games such as Mr. Hopp's Playhouse as a quality reference, never as a source to copy. All character silhouettes, room props, textures, logos and animation frames remain original to HOPPER Inc.

## Character construction

Every mascot must read as a physical machine wearing a character costume, not as a cartoon animal with a painted-on metal texture.

- Show a dark internal endoskeleton through deliberate openings, damaged seams and service panels.
- Give every limb a visible mechanical chain: shoulder/hip pivot, upper segment, elbow/knee hinge, lower segment and wrist/ankle.
- Use bolts, actuator rods, cables, hinge plates, neck rings and segmented jaw mechanisms as readable pixel clusters.
- Keep the outer costume distinct from the machinery: worn fabric, cracked porcelain, enamel plates, feather panels and rubber seals.
- Keep the silhouette recognizable in front, side and rear views. Do not paste a face onto a generic human body.

## Five individual silhouettes

- Bublik: compact and heavy, broad chest, thick short limbs, cheek/whisker mechanisms and a belly gearbox.
- Miss Murr: narrow feline torso, long limbs, reverse-jointed legs, servo ears and a cable tail.
- Madam Saldo: avian head, two-piece hinged beak, ringed neck, articulated wing/feather plates and talon feet.
- Ping: heavy penguin shell, broad belly plate, shoulder-mounted flippers, pneumatic neck and wide feet.
- Hopper: tall human-sized springlock rabbit suit, elongated ears with metal guides, exposed chest cage, jaw hinge and long spring-loaded limbs.

## Pixel-art rendering rules

- Preserve crisp pixel edges and nearest-neighbour scaling.
- Design at 128x192 character source resolution or higher; room plates remain 320x180 gameplay art.
- Use compact palettes with deliberate light, midtone, shadow and metal highlight clusters.
- Reserve bright pixels for eyes, warning lamps, polished metal edges and interactive cues.
- Avoid smooth gradients, noisy texture overlays and excessive tiny details that disappear at phone scale.
- Use hard local shadows and strong silhouette separation so characters remain readable in dark rooms.

## Placement and story staging

All five animatronics have distinct home rooms and are visible as motionless display figures before their story activation. They are also visible on CCTV. They do not patrol, investigate, drain player psyche or attack before their individual unlock night. Activation remains gradual and follows the existing night progression.

## Acceptance checks

1. Each mascot has a distinct silhouette and mechanical anatomy in front, side and rear views.
2. Generated idle, walk, run, look_camera, track_player, listen, smash_prop, yank_cable and collapse cycles retain the endoskeleton/joint details. Each action has 90 authored temporal poses, rendered at the 60 FPS game cap.
3. First-night figures are static and safely staged in separate rooms.
4. Later movement uses the existing room graph and story unlocks.
5. The final result is checked in Godot at native gameplay scale and on Android; source-level tests alone do not prove visual quality or 60 FPS.
