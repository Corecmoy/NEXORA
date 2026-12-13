#!/usr/bin/env python3
"""Extract importable source assets and inventory the original Godot game for Defold."""
from __future__ import annotations
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

archive = Path(sys.argv[1])
project_root = Path(sys.argv[2])
project_root.mkdir(parents=True, exist_ok=True)
asset_root = project_root / "assets" / "imported"
report_path = project_root / "migration" / "asset_inventory.json"
report_path.parent.mkdir(parents=True, exist_ok=True)

IMAGE = {".png", ".jpg", ".jpeg", ".webp"}
AUDIO = {".ogg", ".wav", ".mp3"}
FONT = {".ttf", ".otf"}
IMPORTABLE = IMAGE | AUDIO | FONT
IGNORE_PARTS = {".godot", ".import", "__MACOSX"}

def values_after(lines, prefix):
    return [line.strip()[len(prefix):].strip() for line in lines if line.strip().startswith(prefix)]

with zipfile.ZipFile(archive) as zf:
    members = [i for i in zf.infolist() if not i.is_dir()]
    project_files = [i for i in members if PurePosixPath(i.filename).name == "project.godot"]
    if not project_files:
        raise SystemExit("ERROR: project.godot missing from source archive")
    project_dir = PurePosixPath(project_files[0].filename).parent
    if str(project_dir) == ".":
        project_dir = PurePosixPath("")

    relevant = []
    for info in members:
        p = PurePosixPath(info.filename)
        if p.is_absolute() or ".." in p.parts or any(part in IGNORE_PARTS for part in p.parts):
            continue
        try:
            rel = p.relative_to(project_dir) if project_dir.parts else p
        except ValueError:
            continue
        if rel.parts:
            relevant.append((info, rel))

    ext_counts = Counter(PurePosixPath(rel.as_posix()).suffix.lower() or "[none]" for _, rel in relevant)
    dirs = Counter(rel.parts[0] if len(rel.parts) > 1 else "[root]" for _, rel in relevant)
    gd_scripts, scenes, imported_assets = [], [], []
    total_bytes = sum(info.file_size for info, _ in relevant)

    for info, rel in relevant:
        suffix = PurePosixPath(rel.as_posix()).suffix.lower()
        if suffix == ".gd":
            raw = zf.read(info).decode("utf-8", "replace")
            lines = raw.splitlines()
            gd_scripts.append({
                "path": rel.as_posix(),
                "extends": values_after(lines, "extends "),
                "class_name": values_after(lines, "class_name "),
                "signals": values_after(lines, "signal "),
                "functions": [line.strip()[4:].split("(", 1)[0] for line in lines if line.strip().startswith("func ")],
                "resource_paths": [part.split("res://", 1)[1].split(chr(34), 1)[0].split(chr(39), 1)[0] for part in raw.split("res://")[1:]],
                "lines": len(lines),
            })
        elif suffix == ".tscn":
            raw = zf.read(info).decode("utf-8", "replace")
            lines = raw.splitlines()
            scenes.append({
                "path": rel.as_posix(),
                "node_count": sum(1 for line in lines if line.startswith("[node ")),
                "external_resources": [line.split(chr(34), 2)[1] for line in lines if line.startswith("path=") and chr(34) in line],
            })
        if suffix in IMPORTABLE:
            target = asset_root / Path(*rel.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            data = zf.read(info)
            target.write_bytes(data)
            imported_assets.append({
                "source": rel.as_posix(),
                "destination": target.relative_to(project_root).as_posix(),
                "type": "image" if suffix in IMAGE else "audio" if suffix in AUDIO else "font",
                "bytes": len(data),
            })

report = {
    "source_archive": archive.name,
    "source_project_root": project_dir.as_posix() or ".",
    "source_file_count": len(relevant),
    "source_uncompressed_bytes": total_bytes,
    "extension_counts": dict(sorted(ext_counts.items(), key=lambda x: (-x[1], x[0]))),
    "top_level_directories": dict(sorted(dirs.items())),
    "gdscript_count": len(gd_scripts),
    "gdscript": gd_scripts,
    "scene_count": len(scenes),
    "scenes": scenes,
    "imported_asset_count": len(imported_assets),
    "imported_asset_bytes": sum(x["bytes"] for x in imported_assets),
    "imported_assets": imported_assets,
    "migration_note": "Images/audio/fonts are copied byte-for-byte as source assets. GDScript, scenes and Godot resources require deliberate Lua/Defold conversion; they are not falsely presented as auto-converted."
}
report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({
    "source_file_count": report["source_file_count"],
    "extension_counts": report["extension_counts"],
    "gdscript_count": report["gdscript_count"],
    "scene_count": report["scene_count"],
    "imported_asset_count": report["imported_asset_count"],
    "imported_asset_bytes": report["imported_asset_bytes"],
    "report": str(report_path),
}, ensure_ascii=False, indent=2))
if not imported_assets:
    raise SystemExit("ERROR: no importable source assets were extracted")
