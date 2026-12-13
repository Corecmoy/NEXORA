#!/usr/bin/env python3
"""Release gate: every sound referenced by the 2D game must exist in the generated audio pack."""
from pathlib import Path
import re
import sys

audio_root = Path(sys.argv[1])
source = Path(sys.argv[2]).read_text(encoding="utf-8")
required = set(re.findall(r'["\']([a-zA-Z0-9_]+\.wav)["\']', source))
# This is a suffix concatenated to each mascot name, not a standalone file.
required.discard("_jumpscare.wav")

# Track names are assembled with a .wav suffix at runtime.
room_tracks_match = re.search(r'var room_tracks\s*:=\s*\[(.*?)\]', source, re.S)
if room_tracks_match:
    required.update(name + ".wav" for name in re.findall(r'["\']([a-zA-Z0-9_]+)["\']', room_tracks_match.group(1)))
required.update(("hum.wav", "car_drive.wav", "locker_inside.wav"))

# Mascot and dialogue sounds are selected dynamically, so enumerate their full contracts.
mascots = ("bublik", "miss_murr", "madam_saldo", "ping", "hopper")
for mascot in mascots:
    for kind in ("idle", "alert", "chase", "search", "jumpscare", "servo"):
        required.add(f"mascot_{mascot}_{kind}.wav")
for person in ("ivan", "asya", "boris", "cafe_owner", "arkady"):
    required.add(f"voice_{person}.wav")

# "silence" is a transport state, not an audio file. It must stop the current music.
music_silence = re.search(
    r'func _set_music\(track_name: String\).*?(?=\nfunc )', source, re.S
)
if not music_silence or 'if track_name == "silence":' not in music_silence.group(0):
    raise SystemExit('FAIL: _set_music("silence") must stop playback without loading silence.wav')

missing = sorted(name for name in required if not (audio_root / name).is_file() or (audio_root / name).stat().st_size < 44)
if missing:
    raise SystemExit("FAIL: missing runtime audio assets:\n  " + "\n  ".join(missing))

print(f"PASS: {len(required)} referenced/dynamic audio assets exist; silent finale state is handled without a missing file.")
