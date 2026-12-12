# PERERABOTKA — content art pack

This branch contains original additions for the HOPPER facility and mascot cast. These are source-generation patches and assets, not a finished APK.

## Included content

- `patches/pererabotka_character_art_pass.py`: generates six seamless 256×256 character surface maps and adds costume seams, rivets, Hopper suit inner-ear panels, Ping dials and Madam Saldo feather details.
- `patches/pererabotka_hide_lockers.py`: replaces the six east-wing locker props with interactable hide spots, adds a mobile-friendly exit overlay and makes nearby mascots search a locker before catching the player.
- `patches/pererabotka_wall_art_gallery.py` and `art/posters/`: five framed original HOPPER recruitment, safety, park and shift posters.
- `patches/pererabotka_facility_dressing.py`: reception CRT/phone/keyboard, office desk details, mugs, paper, wall clock, noticeboard, workshop tool wall, emergency cabinet, plants and waste bins.
- `patches/pererabotka_park_dressing.py`: separate park perimeter, entrance sign, animated swing, second bench, path lights, litter and abandoned toy.
- `patches/pererabotka_soundscape_expansion.py`: generated park wind/bird ambience and enclosed-locker low hum/heartbeat loops, connected to the intro and hiding transitions.

## Intended application order

Apply these patches to the extracted Godot project after the existing environment, mascot-model, mascot-animation and architecture content patches:

1. Character art pass after mascot model and animation generation.
2. Facility dressing after the room-furniture and east/west-wing geometry exists.
3. Functional lockers after the east-wing locker row exists.
4. Wall-art gallery after the expanded wings and poster SVG files are present.
5. Park dressing after the separate cinematic park and its camera set are created.
6. Soundscape expansion after the locker methods and intro/night transitions exist.

The pack is intentionally not connected to the Android build workflow yet. Per the project decision, finish the content additions first and only then run the next complete build. Godot rendering and in-game behavior remain unverified until that final build/test pass.
