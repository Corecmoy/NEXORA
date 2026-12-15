#!/usr/bin/env python3
"""Import every manifest-listed asset from the PERERABOTKA graphics pack.

Usage:
  python tools/import_pererabotka_graphics.py /path/to/pererabotka_art_lean.zip

All manifest entries are imported without character allowlists or denylists.
Original file bytes, dimensions, and relative paths are preserved. Assets are
kept in an isolated imported/ directory; runtime files and references are not
modified. Existing identical files are accepted; conflicting files are never
silently overwritten. No build or tests are run by this importer.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path, PurePosixPath


def safe_relative_path(value: str) -> Path:
    """Validate a ZIP/manifest path before using it on the filesystem."""
    posix = PurePosixPath(value)
    if (
        not value
        or "\\" in value
        or posix.is_absolute()
        or any(part in {"", ".", ".."} for part in posix.parts)
        or (posix.parts and ":" in posix.parts[0])
    ):
        raise SystemExit(f"Unsafe archive path: {value!r}")
    return Path(*posix.parts)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Import all manifest-listed graphics-pack assets."
    )
    parser.add_argument("archive", type=Path)
    parser.add_argument(
        "--destination",
        type=Path,
        default=Path("defold/assets/graphics_pack/imported"),
    )
    args = parser.parse_args()

    if not args.archive.is_file():
        raise SystemExit(f"Archive not found: {args.archive}")

    with zipfile.ZipFile(args.archive) as zf:
        bad_member = zf.testzip()
        if bad_member is not None:
            raise SystemExit(f"Corrupt ZIP member: {bad_member}")

        try:
            manifest = json.loads(zf.read("manifest.json"))
        except (KeyError, json.JSONDecodeError) as exc:
            raise SystemExit(f"Invalid or missing manifest.json: {exc}") from exc

        if not isinstance(manifest, list):
            raise SystemExit("manifest.json must contain a list of assets")

        archive_names = set(zf.namelist())
        entries: list[tuple[dict, Path]] = []
        seen: set[str] = set()

        for item in manifest:
            if not isinstance(item, dict) or not isinstance(item.get("path"), str):
                raise SystemExit("Every manifest entry must contain a string path")

            archive_path = item["path"]
            relative_path = safe_relative_path(archive_path)
            if archive_path not in archive_names:
                raise SystemExit(f"Manifest asset is missing from ZIP: {archive_path}")
            if archive_path in seen:
                raise SystemExit(f"Duplicate manifest path: {archive_path}")
            seen.add(archive_path)
            entries.append((item, relative_path))

        destination = args.destination
        destination.mkdir(parents=True, exist_ok=True)

        imported = 0
        unchanged = 0
        for item, relative_path in entries:
            target = destination / relative_path
            target.parent.mkdir(parents=True, exist_ok=True)

            if target.exists():
                with zf.open(item["path"]) as source:
                    existing_hash = sha256_file(target)
                    incoming_hash = hashlib.sha256(source.read()).hexdigest()
                if existing_hash != incoming_hash:
                    raise SystemExit(
                        f"Refusing to overwrite different existing asset: {target}"
                    )
                unchanged += 1
                continue

            with zf.open(item["path"]) as source, target.open("xb") as output:
                shutil.copyfileobj(source, output)
            imported += 1

        manifest_path = destination / "manifest.imported.json"
        manifest_path.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    print(f"Imported {imported} assets; {unchanged} identical assets already existed.")
    print(f"Manifest entries processed: {len(entries)}")
    print(f"Destination: {destination}")
    print("Original asset bytes and relative paths are preserved.")
    print("Runtime references and existing game assets were not changed.")


if __name__ == "__main__":
    main()
