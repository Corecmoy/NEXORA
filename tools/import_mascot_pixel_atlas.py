#!/usr/bin/env python3
"""Retired legacy importer.

The old generated atlas contained duplicated and mirrored cells and is intentionally
not part of the build. Character frames are now authored deterministically by
generate_mascot_animation_frames.py; this guard prevents accidental reintroduction.
"""
raise SystemExit(
    "Legacy sprite-atlas import is disabled. Use tools/generate_mascot_animation_frames.py; "
    "no external atlas or fal.media download is permitted."
)
