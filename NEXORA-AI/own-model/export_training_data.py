"""Combine the pinned, curated public corpus with separately approved NEXORA examples.

The database connection is read-only. This exporter never queries Telegram chat memory.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile

import psycopg


def write_atomic(path: Path, lines: list[str]) -> None:
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            if lines:
                stream.write("\\n".join(lines) + "\\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main() -> int:
    output = Path(os.environ.get("NEXORA_TRAINING_DIR", "/var/data/training"))
    public_dir = Path(os.environ.get("NEXORA_PUBLIC_TRAINING_DIR", "/opt/nexora/public-data"))
    output.mkdir(parents=True, exist_ok=True)
    database_url = os.environ.get("DATABASE_URL", "").strip()
    connection = None
    if database_url:
        connection = psycopg.connect(database_url, connect_timeout=10)
        connection.execute("SET TRANSACTION READ ONLY")

    total = 0
    try:
        for split in ("train", "validation", "test"):
            lines: list[str] = []
            public_file = public_dir / f"{split}.jsonl"
            if public_file.is_file():
                for line_number, line in enumerate(public_file.read_text(encoding="utf-8").splitlines(), 1):
                    if not line.strip():
                        continue
                    row = json.loads(line)
                    if (row.get("review_status") == "approved"
                            and row.get("license_reviewed") is True
                            and row.get("privacy_reviewed") is True
                            and row.get("consent_status") in {"not_required", "granted"}
                            and row.get("split") == split):
                        lines.append(json.dumps(row, ensure_ascii=False))
                    else:
                        raise ValueError(f"Unreviewed public dataset row in {public_file}:{line_number}")

            if connection is not None:
                rows = connection.execute(
                    """SELECT id::text, task_type, language, instruction, input_text, ideal_output,
                              split, license_reviewed, privacy_reviewed, consent_status
                       FROM nexora_approved_training_examples
                       WHERE split = %s
                       ORDER BY id""",
                    (split,),
                ).fetchall()
                for row in rows:
                    context = f"\\nКонтекст: {row[4]}" if row[4] else ""
                    text = (
                        f"Задача: {row[1]}\\nЯзык: {row[2]}\\n"
                        f"Пользователь: {row[3]}{context}\\nРИН: {row[5]}"
                    )
                    lines.append(json.dumps({
                        "id": row[0],
                        "split": row[6],
                        "review_status": "approved",
                        "license_reviewed": row[7],
                        "privacy_reviewed": row[8],
                        "consent_status": row[9],
                        "text": text,
                        "source": "nexora_approved_training_examples",
                    }, ensure_ascii=False))
            write_atomic(output / f"{split}.jsonl", lines)
            total += len(lines)
            print(f"[export] {split}: {len(lines)} reviewed rows (public + approved)", flush=True)
    finally:
        if connection is not None:
            connection.close()
    print(f"[export] complete: {total} rows", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
