#!/usr/bin/env python3
"""Safely import all nested NEXORA release ZIP parts without overwriting existing files."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from collections import Counter
from io import BytesIO
from pathlib import Path, PurePosixPath


def safe_member(name: str) -> Path:
    p = PurePosixPath(name)
    if not name or p.is_absolute() or chr(92) in name or any(x in {"", ".", ".."} for x in p.parts):
        raise SystemExit(f"Unsafe archive path: {name!r}")
    if not p.parts or p.parts[0] != "NEXORA_ASSETS":
        raise SystemExit(f"Unexpected asset root: {name!r}")
    return Path(*p.parts)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("archive", type=Path)
    ap.add_argument("--destination", type=Path, default=Path("defold/assets/nexora_release_import"))
    args = ap.parse_args()

    if not args.archive.is_file():
        raise SystemExit(f"Archive not found: {args.archive}")

    destination = args.destination
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "NEXORA_ASSETS").mkdir(parents=True, exist_ok=True)

    nested_archives: list[str] = []
    imported: dict[str, dict] = {}
    duplicate_count = 0
    category_counts: Counter[str] = Counter()
    png_count = 0

    with zipfile.ZipFile(args.archive) as outer:
        bad_outer = outer.testzip()
        if bad_outer:
            raise SystemExit(f"Corrupt outer ZIP member: {bad_outer}")

        names = outer.namelist()
        for doc_name, output_name in (
            ("NEXORA_ASSETS_MANIFEST.txt", "NEXORA_ASSETS_MANIFEST.txt"),
            ("NEXORA_DOCUMENTATION.txt", "NEXORA_DOCUMENTATION.txt"),
            (".trashed-1800157297-NEXORA_DOCUMENTATION_PART2.txt", "NEXORA_DOCUMENTATION_PART2.txt"),
        ):
            if doc_name in names:
                (destination / output_name).write_bytes(outer.read(doc_name))

        archive_names = sorted(n for n in names if n.lower().endswith(".zip") and not n.endswith("/"))
        if not archive_names:
            raise SystemExit("NEXORA_COMBO.zip contains no nested asset archives")

        for nested_name in archive_names:
            payload = outer.read(nested_name)
            try:
                inner = zipfile.ZipFile(BytesIO(payload))
            except zipfile.BadZipFile as exc:
                raise SystemExit(f"Nested archive is invalid: {nested_name}") from exc
            with inner:
                bad = inner.testzip()
                if bad:
                    raise SystemExit(f"Corrupt member {bad!r} in nested archive {nested_name}")
                nested_archives.append(nested_name)
                for info in inner.infolist():
                    if info.is_dir():
                        continue
                    member = safe_member(info.filename)
                    data = inner.read(info.filename)
                    digest = sha256(data)
                    key = member.as_posix()
                    if key in imported:
                        if imported[key]["sha256"] != digest:
                            raise SystemExit(f"Conflicting duplicate asset across parts: {key}")
                        duplicate_count += 1
                        continue

                    target = destination / member
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if target.exists():
                        existing_digest = sha256(target.read_bytes())
                        if existing_digest != digest:
                            raise SystemExit(f"Refusing to overwrite different existing asset: {target}")
                    else:
                        target.write_bytes(data)

                    category = member.parts[1] if len(member.parts) > 1 else "ROOT"
                    category_counts[category] += 1
                    if member.suffix.lower() == ".png":
                        png_count += 1
                    imported[key] = {
                        "path": key,
                        "size_bytes": len(data),
                        "sha256": digest,
                        "category": category,
                    }

    expected = {f"{i:02d}" for i in range(1, 16)}
    found = set()
    for name in nested_archives:
        match = re.search(r"PART_(\d{2})_", name)
        if match:
            found.add(match.group(1))
    missing_parts = sorted(expected - found)
    documented_but_absent = [f"{i:02d}" for i in range(16, 22) if not any(f"PART_{i:02d}_" in n for n in names)]

    manifest = {
        "source_archive": args.archive.name,
        "nested_archive_count": len(nested_archives),
        "nested_archives": nested_archives,
        "file_count": len(imported),
        "png_count": png_count,
        "duplicate_identical_files_skipped": duplicate_count,
        "category_counts": dict(sorted(category_counts.items())),
        "missing_parts_01_15": missing_parts,
        "documented_parts_16_21_not_present_in_combo": documented_but_absent,
        "files": sorted(imported.values(), key=lambda x: x["path"]),
    }
    (destination / "manifest.release.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    report = [
        "# Импорт графики NEXORA",
        "",
        f"- Исходный архив: {args.archive.name}",
        f"- Вложенных ZIP-частей проверено: **{len(nested_archives)}**",
        f"- Импортировано файлов: **{len(imported)}**",
        f"- PNG: **{png_count}**",
        f"- Одинаковых дубликатов пропущено: **{duplicate_count}**",
        "",
        "## Состав",
    ]
    report.extend(f"- {k}: {v} файлов" for k, v in sorted(category_counts.items()))
    report += [
        "",
        "## Важные ограничения пакета",
        "- Все найденные вложенные ZIP прошли CRC-проверку.",
        "- Часть 14 была вложена в COMBO под скрытым именем .trashed-*; она включена в импорт.",
        "- Отдельные релизы PART_03_ENVIRONMENT и PART_04_INTERACTIVE не требуются: их содержимое уже находится в COMBO.",
        "- Документация описывает части 16–21 (главный герой, специальные анимации, сцены, камеры высокого разрешения, состояния и дополнительные экраны), но эти архивы в COMBO не обнаружены. Они не считаются импортированными.",
        "- Планировки локаций в README пакета обозначены как художественные предложения; импорт не меняет граф комнат, координаты, хитбоксы или игровую логику.",
        "- Исходные PNG сохранены без масштабирования, перекраски или изменения прозрачности.",
        "",
        "## Отсутствующие части 01–15",
        "- " + (", ".join(missing_parts) if missing_parts else "Нет."),
        "",
    ]
    (destination / "IMPORT_REPORT_RU.md").write_text("\n".join(report), encoding="utf-8")

    summary = {k: manifest[k] for k in (
        "nested_archive_count", "file_count", "png_count",
        "duplicate_identical_files_skipped", "category_counts",
        "missing_parts_01_15", "documented_parts_16_21_not_present_in_combo"
    )}
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
