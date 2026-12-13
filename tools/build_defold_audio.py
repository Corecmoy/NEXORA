#!/usr/bin/env python3
"""Build Defold sound resources and a sound bank from the original procedural audio pack."""
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"defold"
AUDIO=OUT/"audio"
subprocess.run([sys.executable,str(ROOT/"patches"/"pererabotka_original_audio.py"),str(OUT),"--assets-only"],check=True)
wav_files=sorted(AUDIO.glob("*.wav"))
if not wav_files:
    raise SystemExit("No generated WAV audio assets found")
components=[]
for wav in wav_files:
    name=wav.stem
    looping=name.endswith("_theme") or name.endswith("_ambience") or name.endswith("_hum") or name in {
        "hum","car_drive","locker_inside","park_ambience","roof_wind","city_morning","home_morning","cafe_morning"
    }
    sound_file=AUDIO/f"{name}.sound"
    sound_file.write_text(
        f'sound: "/audio/{name}.wav"\\nlooping: {str(looping).lower()}\\nloopcount: 0\\ngain: 1.0\\npan: 0.0\\nspeed: 1.0\\n',
        encoding="utf-8"
    )
    component_id=("music_" if name.endswith("_theme") else "amb_" if looping else "sfx_")+name
    components.append(f'''components {{
  id: "{component_id}"
  component: "/audio/{name}.sound"
  position {{ x: 0.0 y: 0.0 z: 0.0 }}
  rotation {{ x: 0.0 y: 0.0 z: 0.0 w: 1.0 }}
}}
''')
go=OUT/"audio"/"audio.go"
go.write_text("".join(components),encoding="utf-8")
print(f"Generated {len(wav_files)} WAV files and {len(components)} Defold sound components.")
