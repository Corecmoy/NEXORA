#!/usr/bin/env python3
"""Inventory the existing Godot archive before a safe Defold asset migration."""
from __future__ import annotations
import json
import sys
import zipfile
from collections import Counter
from pathlib import PurePosixPath

archive = sys.argv[1]
counts = Counter()
samples = {}
total_uncompressed = 0
with zipfile.ZipFile(archive) as zf:
    for info in zf.infolist():
        if info.is_dir():
            continue
        path = PurePosixPath(info.filename)
        ext = path.suffix.lower() or "[no extension]"
        counts[ext] += 1
        total_uncompressed += info.file_size
        samples.setdefault(ext, [])
        if len(samples[ext]) < 8:
            samples[ext].append(info.filename)

report = {
    "archive": archive,
    "file_count": sum(counts.values()),
    "uncompressed_bytes": total_uncompressed,
    "extensions": dict(sorted(counts.items(), key=lambda item: (-item[1], item[0]))),
    "samples": samples,
}
print(json.dumps(report, ensure_ascii=False, indent=2))
if not any(ext in counts for ext in (".png", ".webp", ".jpg", ".jpeg")):
    raise SystemExit("No raster image assets found in the Godot archive; stop before porting.")
if not any(ext in counts for ext in (".ogg", ".wav", ".mp3")):
    print("WARNING: no common audio files detected; verify audio is stored externally or in another format.")
