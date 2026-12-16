#!/usr/bin/env python3
"""Safely import manifest-listed graphics from one or more ZIP parts."""
from __future__ import annotations
import argparse, hashlib, json, shutil, zipfile
from pathlib import Path, PurePosixPath

def safe_relative_path(value: str) -> Path:
    posix = PurePosixPath(value)
    if (not value or "\\" in value or posix.is_absolute()
        or any(part in {"", ".", ".."} for part in posix.parts)
        or (posix.parts and ":" in posix.parts[0])):
        raise SystemExit(f"Unsafe archive path: {value!r}")
    return Path(*posix.parts)

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def main() -> None:
    parser = argparse.ArgumentParser(description="Import all manifest-listed graphics assets from ZIP parts.")
    parser.add_argument("archives", type=Path, nargs="+")
    parser.add_argument("--destination", type=Path, default=Path("defold/assets/graphics_pack/imported"))
    args = parser.parse_args()
    opened = []
    try:
        for archive in args.archives:
            if not archive.is_file():
                raise SystemExit(f"Archive not found: {archive}")
            zf = zipfile.ZipFile(archive)
            bad = zf.testzip()
            if bad is not None:
                raise SystemExit(f"Corrupt ZIP member in {archive}: {bad}")
            opened.append((archive, zf, set(zf.namelist())))
        manifest_zip = next((zf for _, zf, names in opened if "manifest.json" in names), None)
        if manifest_zip is None:
            raise SystemExit("No archive part contains manifest.json")
        try:
            manifest = json.loads(manifest_zip.read("manifest.json"))
        except json.JSONDecodeError as exc:
            raise SystemExit(f"Invalid manifest.json: {exc}") from exc
        if not isinstance(manifest, list):
            raise SystemExit("manifest.json must contain a list of assets")
        sources = {}
        for _, zf, names in opened:
            for name in names:
                if name in sources and name != "PARTS.txt":
                    raise SystemExit(f"Duplicate path across archive parts: {name}")
                sources[name] = zf
        entries, seen = [], set()
        for item in manifest:
            if not isinstance(item, dict) or not isinstance(item.get("path"), str):
                raise SystemExit("Every manifest entry must contain a string path")
            name = item["path"]
            relative = safe_relative_path(name)
            if name not in sources:
                raise SystemExit(f"Manifest asset is missing from all ZIP parts: {name}")
            if name in seen:
                raise SystemExit(f"Duplicate manifest path: {name}")
            seen.add(name)
            entries.append((item, relative, sources[name]))
        destination = args.destination
        destination.mkdir(parents=True, exist_ok=True)
        imported = unchanged = 0
        for item, relative, source_zip in entries:
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                with source_zip.open(item["path"]) as source:
                    incoming_hash = hashlib.sha256(source.read()).hexdigest()
                if sha256_file(target) != incoming_hash:
                    raise SystemExit(f"Refusing to overwrite different existing asset: {target}")
                unchanged += 1
                continue
            with source_zip.open(item["path"]) as source, target.open("xb") as output:
                shutil.copyfileobj(source, output)
            imported += 1
        manifest_path = destination / "manifest.imported.json"
        manifest_text = json.dumps(manifest, ensure_ascii=False, indent=2) + "\\n"
        if manifest_path.exists() and manifest_path.read_text(encoding="utf-8") != manifest_text:
            raise SystemExit(f"Refusing to overwrite different import manifest: {manifest_path}")
        manifest_path.write_text(manifest_text, encoding="utf-8")
        print(f"Imported {imported} assets; {unchanged} identical assets already existed.")
        print(f"Manifest entries processed: {len(entries)}")
        print(f"Destination: {destination}")
        print("Original asset bytes and relative paths are preserved.")
    finally:
        for _, zf, _ in opened:
            zf.close()

if __name__ == "__main__":
    main()
