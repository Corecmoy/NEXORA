"""Prepare a reviewed plain-text corpus with deterministic source-group splits."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import unicodedata


def normalize_document(raw: str) -> str:
    text = unicodedata.normalize("NFC", raw.replace("\r\n", "\n").replace("\r", "\n"))
    text = "".join(ch for ch in text if ch in "\n\t" or unicodedata.category(ch)[0] != "C")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def source_group(relative_path: Path) -> str:
    # Top-level folder groups documents by author/collection; flat files group by stem.
    return relative_path.parts[0] if len(relative_path.parts) > 1 else relative_path.stem


def assign_group_splits(groups: list[str], validation_percent: int = 10, test_percent: int = 10) -> dict[str, str]:
    if not 1 <= validation_percent <= 40 or not 1 <= test_percent <= 40:
        raise ValueError("validation/test percentages must be between 1 and 40")
    if validation_percent + test_percent >= 80:
        raise ValueError("validation and test percentages must leave at least 20% for training")
    ordered = sorted(set(groups), key=lambda group: hashlib.sha256(group.encode("utf-8")).hexdigest())
    if len(ordered) < 3:
        raise ValueError("At least three independent source groups are required for train/validation/test splits")
    validation_count = max(1, round(len(ordered) * validation_percent / 100))
    test_count = max(1, round(len(ordered) * test_percent / 100))
    if validation_count + test_count >= len(ordered):
        validation_count = test_count = 1
    result = {}
    for index, group in enumerate(ordered):
        if index < test_count:
            result[group] = "test"
        elif index < test_count + validation_count:
            result[group] = "validation"
        else:
            result[group] = "train"
    return result


def prepare(args) -> dict:
    if not args.rights_reviewed:
        raise ValueError("Rights review is required; pass --rights-reviewed only after verifying the source terms")
    input_dir = Path(args.input_dir).resolve()
    output_dir = Path(args.output_dir).resolve()
    if not input_dir.is_dir():
        raise ValueError(f"Input directory does not exist: {input_dir}")
    files = sorted(path for path in input_dir.rglob("*.txt") if path.is_file())
    if not files:
        raise ValueError("No .txt files found in input directory")

    documents = []
    seen_hashes = set()
    skipped = {"empty_or_short": 0, "duplicate": 0}
    groups = []
    for path in files:
        relative = path.relative_to(input_dir)
        text = normalize_document(path.read_text(encoding="utf-8", errors="strict"))
        if len(text) < args.min_chars:
            skipped["empty_or_short"] += 1
            continue
        digest = sha256_text(text)
        if digest in seen_hashes:
            skipped["duplicate"] += 1
            continue
        seen_hashes.add(digest)
        group = source_group(relative)
        groups.append(group)
        documents.append({
            "path": relative.as_posix(),
            "group": group,
            "text": text,
            "sha256": digest,
            "bytes": len(text.encode("utf-8")),
            "characters": len(text),
        })

    if len(documents) < 3:
        raise ValueError("At least three non-duplicate documents are required")
    splits = assign_group_splits(groups, args.validation_percent, args.test_percent)
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest_documents = []
    split_counts = {}
    for split in ("train", "validation", "test"):
        selected = [doc for doc in documents if splits[doc["group"]] == split]
        payload = "\n\n".join(doc["text"] for doc in selected)
        file_payload = payload + ("\n" if payload else "")
        (output_dir / f"{split}.txt").write_text(file_payload, encoding="utf-8")
        split_counts[split] = {"documents": len(selected), "bytes": len(file_payload.encode("utf-8")), "sha256": sha256_text(file_payload)}
        for doc in selected:
            manifest_documents.append({
                "path": doc["path"], "group": doc["group"], "split": split,
                "sha256": doc["sha256"], "bytes": doc["bytes"], "characters": doc["characters"],
            })

    manifest = {
        "format": "nexora-corpus-manifest-v1",
        "source_name": args.source_name,
        "source_url": args.source_url,
        "license": args.license,
        "rights_reviewed": True,
        "rights_review_notes": args.rights_review_notes,
        "normalization": "Unicode NFC; remove control chars; normalize whitespace",
        "deduplication": "exact SHA-256 after normalization",
        "split_strategy": "deterministic source-group split; groups never cross splits",
        "split_counts": split_counts,
        "skipped": skipped,
        "documents": manifest_documents,
    }
    (output_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", required=True, help="Directory containing one .txt file per work/document")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--source-name", required=True)
    parser.add_argument("--source-url", required=True)
    parser.add_argument("--license", required=True)
    parser.add_argument("--rights-review-notes", default="")
    parser.add_argument("--rights-reviewed", action="store_true", help="Confirm that source rights and dataset terms were checked")
    parser.add_argument("--min-chars", type=int, default=200)
    parser.add_argument("--validation-percent", type=int, default=10)
    parser.add_argument("--test-percent", type=int, default=10)
    args = parser.parse_args()
    if args.min_chars < 1:
        parser.error("--min-chars must be positive")
    try:
        manifest = prepare(args)
    except (OSError, UnicodeError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps({"split_counts": manifest["split_counts"], "skipped": manifest["skipped"],
                      "manifest": str(Path(args.output_dir).resolve() / "manifest.json")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
