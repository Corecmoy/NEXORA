"""Turn reviewed structured knowledge cards into traceable RIN SFT examples and a retrieval index.

This deliberately accepts curated cards, not arbitrary scraped pages or private chats.
Every generated answer is grounded only in fields present in the source card.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import tempfile
from pathlib import Path

ALLOWED_LANGUAGES = {"ru", "en"}
SECRET_PATTERNS = [
    re.compile(r"(?i)\b(?:sk-[a-z0-9_-]{16,}|gh[pousr]_[a-z0-9]{20,}|xox[baprs]-[a-z0-9-]{10,})\b"),
    re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"),
    re.compile(r"(?<!\w)(?:\+?\d[\d .()\-]{7,}\d)(?!\w)"),
]


def clean(value: object) -> str:
    text = str(value or "").replace("\r\n", "\n").replace("\r", "\n")
    text = "".join(ch for ch in text if ch in "\n\t" or ord(ch) >= 32)
    return re.sub(r"[ \t]+", " ", text).strip()


def atomic_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with open(fd, "w", encoding="utf-8", closefd=True) as stream:
            for row in rows:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            stream.flush()
        Path(temp_name).replace(path)
    finally:
        Path(temp_name).unlink(missing_ok=True)


def validate_card(row: dict, line_number: int) -> dict:
    required = ("id", "language", "concept", "domain", "definition", "why_it_matters", "example")
    if any(not clean(row.get(key)) for key in required):
        raise ValueError(f"Knowledge card {line_number}: missing required field")
    if row["language"] not in ALLOWED_LANGUAGES:
        raise ValueError(f"Knowledge card {line_number}: unsupported language")
    if row.get("review_status") != "approved" or row.get("license_reviewed") is not True:
        raise ValueError(f"Knowledge card {line_number}: card is not approved/licensed")
    if row.get("privacy_reviewed") is not True or row.get("consent_status") not in {"not_required", "granted"}:
        raise ValueError(f"Knowledge card {line_number}: privacy review/consent missing")
    if not clean(row.get("source")) or not clean(row.get("source_revision")) or not clean(row.get("source_license")):
        raise ValueError(f"Knowledge card {line_number}: provenance is incomplete")
    for key in required:
        value = clean(row.get(key))
        if any(pattern.search(value) for pattern in SECRET_PATTERNS):
            raise ValueError(f"Knowledge card {line_number}: possible personal data or secret in {key}")
        if len(value) > 5000:
            raise ValueError(f"Knowledge card {line_number}: field {key} is too long")
        row[key] = value
    return row


def build_knowledge_corpus(input_path: Path, sft_path: Path, index_path: Path) -> dict:
    cards, sft_rows, index_rows = [], [], []
    seen_ids, seen_pairs = set(), set()
    for line_number, line in enumerate(input_path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = validate_card(json.loads(line), line_number)
        if row["id"] in seen_ids:
            raise ValueError(f"Duplicate knowledge card id: {row['id']}")
        seen_ids.add(row["id"])
        language = row["language"]
        concept, domain = row["concept"], row["domain"]
        definition, why, example = row["definition"], row["why_it_matters"], row["example"]
        if language == "ru":
            prompts = [
                (f"Что такое «{concept}»?", definition),
                (f"Почему важно понимать «{concept}»?", why),
                (f"Приведи пример, связанный с «{concept}».", example),
                (f"Объясни «{concept}» простыми словами и укажи пример.", f"{definition} {example}"),
            ]
            heading = f"{domain}: {concept}"
        else:
            prompts = [
                (f"What is {concept}?", definition),
                (f"Why does {concept} matter?", why),
                (f"Give an example related to {concept}.", example),
                (f"Explain {concept} simply and give an example.", f"{definition} {example}"),
            ]
            heading = f"{domain}: {concept}"
        card_text = "\n".join((heading, definition, f"Why it matters: {why}", f"Example: {example}"))
        digest = hashlib.sha256(card_text.casefold().encode("utf-8")).hexdigest()
        index_rows.append({
            "id": row["id"], "language": language, "domain": domain, "concept": concept,
            "text": card_text, "content_sha256": digest, "source": row["source"],
            "source_revision": row["source_revision"], "source_license": row["source_license"],
            "source_url": row.get("source_url", ""), "review_status": "approved",
        })
        for prompt, answer in prompts:
            pair_key = hashlib.sha256((language + "\n" + prompt.casefold() + "\n" + answer.casefold()).encode("utf-8")).hexdigest()
            if pair_key in seen_pairs:
                continue
            seen_pairs.add(pair_key)
            if language == "ru":
                text = ("Ты РИН, мужской персонаж NEXORA; отвечай на русском языке. "
                        "Используй только подтверждённые сведения из примера; не выдумывай детали.\n"
                        f"Пользователь: {prompt}\nРИН: {answer}")
            else:
                text = ("You are RIN, the NEXORA assistant. Reply in English. "
                        "Use only the supported information in this example; do not invent details.\n"
                        f"User: {prompt}\nРИН: {answer}")
            sft_rows.append({
                "text": text, "language": language, "review_status": "approved",
                "license_reviewed": True, "privacy_reviewed": True, "consent_status": "not_required",
                "source": row["source"], "source_revision": row["source_revision"],
                "source_license": row["source_license"], "source_url": row.get("source_url", ""),
                "quality_note": f"Grounded question-answer pair generated only from approved card {row['id']}.",
                "split": "train", "knowledge_card_id": row["id"],
            })
        cards.append(row)
    if not cards:
        raise ValueError("No approved knowledge cards found; refusing to create an empty corpus")
    atomic_jsonl(sft_path, sft_rows)
    atomic_jsonl(index_path, index_rows)
    return {"cards": len(cards), "sft_examples": len(sft_rows), "index_records": len(index_rows)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--sft-out", type=Path, required=True)
    parser.add_argument("--index-out", type=Path, required=True)
    args = parser.parse_args()
    result = build_knowledge_corpus(args.input, args.sft_out, args.index_out)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
