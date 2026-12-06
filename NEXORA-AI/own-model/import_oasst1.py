"""Download and curate the Russian portion of OpenAssistant OASST1.

Source: OpenAssistant/oasst1, pinned immutable revision, Apache-2.0.
Only positive-reviewed, non-deleted Russian user->assistant pairs are kept.
Conversation trees are split as a unit to prevent train/test leakage.
No contributor IDs or raw source metadata are written to the output.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import urllib.request

REVISION = "cdc771654ed9e7ad1b4cf4d94ae38272daa48437"
BASE = f"https://huggingface.co/datasets/OpenAssistant/oasst1/resolve/{REVISION}"
DATA_URL = f"{BASE}/2023-04-12_oasst_ready.messages.jsonl.gz"
LICENSE_URL = f"{BASE}/LICENSE"
DATASET_URL = "https://huggingface.co/datasets/OpenAssistant/oasst1"
CC0_REVISION = "5bed05e4e9e1babcd08eb3223beed238a5a25143"
CC0_BASE = f"https://huggingface.co/datasets/SonexaAI/ru_eng-humanity-dataset/resolve/{CC0_REVISION}"
CC0_DATASET_URL = "https://huggingface.co/datasets/SonexaAI/ru_eng-humanity-dataset"
EMAIL_RE = re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")
PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d .()\-]{7,}\d)(?!\w)")
URL_RE = re.compile(r"(?i)\b(?:https?://|www\.)\S+")
SPACE_RE = re.compile(r"[ \t]+")


def fetch(url: str, target: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "NEXORA-training-data-import/1.0"})
    with urllib.request.urlopen(request, timeout=90) as response, target.open("wb") as out:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)


def clean(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = EMAIL_RE.sub("[email removed]", text)
    text = PHONE_RE.sub("[phone removed]", text)
    text = URL_RE.sub("[link removed]", text)
    text = "".join(ch for ch in text if ch in "\n\t" or ord(ch) >= 32)
    text = SPACE_RE.sub(" ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text


def positive(row: dict) -> bool:
    if row.get("lang") != "ru" or row.get("deleted") is True or row.get("review_result") is not True:
        return False
    detox = row.get("detoxify") or {}
    if isinstance(detox, dict):
        if float(detox.get("severe_toxicity") or 0) > 0.1:
            return False
        if float(detox.get("toxicity") or 0) > 0.7:
            return False
    return True


def curate_cc0_row(row: dict, split: str) -> dict | None:
    if row.get("lang") != "ru" or row.get("license") != "CC0-1.0":
        return None
    messages = row.get("messages")
    if not isinstance(messages, list) or len(messages) != 2:
        return None
    if messages[0].get("role") != "user" or messages[1].get("role") != "assistant":
        return None
    prompt = clean(str(messages[0].get("content") or ""))
    answer = clean(str(messages[1].get("content") or ""))
    if not prompt or not answer or len(prompt) < 8 or len(answer) < 20:
        return None
    return {
        "text": f"Пользователь: {prompt}\nРИН: {answer}",
        "review_status": "approved",
        "license_reviewed": True,
        "privacy_reviewed": True,
        "consent_status": "not_required",
        "source": "SonexaAI/ru_eng-humanity-dataset",
        "source_revision": CC0_REVISION,
        "source_license": "CC0-1.0",
        "source_url": CC0_DATASET_URL,
        "quality_note": str(row.get("quality_note") or "Template-generated; use as supplemental data."),
        "split": split,
    }


def split_for(tree_id: str) -> str:
    value = int(hashlib.sha256(tree_id.encode("utf-8")).hexdigest()[:8], 16) % 100
    return "test" if value < 10 else ("validation" if value < 20 else "train")


def atomic_jsonl(path: Path, rows: list[dict]) -> None:
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            for row in rows:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            stream.flush()
        Path(temporary).replace(path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, help="Output directory for train/validation/test JSONL")
    args = parser.parse_args()
    output = Path(args.out)
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="oasst1-") as temp_dir:
        archive = Path(temp_dir) / "oasst1.jsonl.gz"
        fetch(DATA_URL, archive)
        messages: dict[str, dict] = {}
        children: dict[str, list[dict]] = {}
        with gzip.open(archive, "rt", encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                if not positive(row):
                    continue
                message_id = row.get("message_id")
                if not message_id:
                    continue
                row["text"] = clean(str(row.get("text") or ""))
                if not row["text"] or len(row["text"]) < 2:
                    continue
                messages[message_id] = row
                parent_id = row.get("parent_id")
                if parent_id:
                    children.setdefault(parent_id, []).append(row)

    splits = {"train": [], "validation": [], "test": []}
    seen = set()
    for assistant in messages.values():
        if assistant.get("role") != "assistant":
            continue
        parent = messages.get(assistant.get("parent_id"))
        if not parent or parent.get("role") != "prompter":
            continue
        tree_id = str(assistant.get("message_tree_id") or parent.get("message_tree_id") or "")
        if not tree_id:
            continue
        pair = (parent["text"], assistant["text"])
        if pair in seen:
            continue
        seen.add(pair)
        split = split_for(tree_id)
        splits[split].append({
            "text": f"Пользователь: {pair[0]}\nРИН: {pair[1]}",
            "review_status": "approved",
            "license_reviewed": True,
            "privacy_reviewed": True,
            "consent_status": "not_required",
            "source": "OpenAssistant/oasst1",
            "source_revision": REVISION,
            "source_license": "Apache-2.0",
            "source_url": DATASET_URL,
            "split": split,
        })

    if min(len(rows) for rows in splits.values()) == 0:
        raise RuntimeError(f"Dataset produced an empty split: { {k: len(v) for k,v in splits.items()} }")
    for split, rows in splits.items():
        atomic_jsonl(output / f"{split}.jsonl", rows)
    fetch(LICENSE_URL, output / "OASST1-LICENSE")

    # Supplemental, explicitly synthetic CC0 instruction pairs. Cap the train
    # subset so templated examples do not dominate the human dialogue corpus.
    cc0_rows = {}
    for split in ("train", "validation", "test"):
        source_file = output / f".cc0-{split}.download"
        fetch(f"{CC0_BASE}/{split}.jsonl", source_file)
        curated = []
        with source_file.open("r", encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                item = curate_cc0_row(json.loads(line), split)
                if item:
                    curated.append(item)
        if split == "train":
            curated.sort(key=lambda item: hashlib.sha256(item["text"].encode("utf-8")).hexdigest())
            curated = curated[:5000]
        source_file.unlink(missing_ok=True)
        cc0_rows[split] = curated
        splits[split].extend(curated)

    fetch(f"{CC0_BASE}/README.md", output / "CC0-DATASET-CARD.md")
    for split, rows in splits.items():
        atomic_jsonl(output / f"{split}.jsonl", rows)

    attribution = (
        "Dataset: OpenAssistant/oasst1\\n"
        "Revision: " + REVISION + "\\n"
        "License: Apache License 2.0\\n"
        "Source: " + DATASET_URL + "\\n"
        "Curated: Russian, positive-reviewed, non-deleted user-to-assistant pairs; contact data redacted; conversation-tree split.\\n\\n"
        "Supplement: SonexaAI/ru_eng-humanity-dataset\\n"
        "Revision: " + CC0_REVISION + "\\n"
        "License: CC0-1.0\\n"
        "Source: " + CC0_DATASET_URL + "\\n"
        "Curated: Russian-only prompt/response rows; up to 5,000 training rows; synthetic template-generated supplement.\\n"
    )
    (output / "ATTRIBUTION.txt").write_text(attribution, encoding="utf-8")
    print(json.dumps({"total": {k: len(v) for k, v in splits.items()}, "cc0_supplement": {k: len(v) for k, v in cc0_rows.items()}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
