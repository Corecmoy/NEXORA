"""Export only reviewed training examples from the approved NEXORA table."""
from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile

import psycopg


def main() -> int:
    database_url = os.environ.get("DATABASE_URL", "").strip()
    if not database_url:
        print("[export] DATABASE_URL is not configured; no data exported", flush=True)
        return 0
    output = Path(os.environ.get("NEXORA_TRAINING_DIR", "/var/data/training"))
    output.mkdir(parents=True, exist_ok=True)
    total = 0
    with psycopg.connect(database_url, connect_timeout=10) as connection:
        connection.execute("SET TRANSACTION READ ONLY")
        for split in ("train", "validation", "test"):
            rows = connection.execute(
                """SELECT id::text, task_type, language, instruction, input_text, ideal_output,
                          split, license_reviewed, privacy_reviewed, consent_status
                   FROM nexora_approved_training_examples
                   WHERE split = %s
                   ORDER BY id""",
                (split,),
            ).fetchall()
            lines = []
            for row in rows:
                context = f"\nКонтекст: {row[4]}" if row[4] else ""
                text = (
                    f"Задача: {row[1]}\nЯзык: {row[2]}\n"
                    f"Пользователь: {row[3]}{context}\nРИН: {row[5]}"
                )
                lines.append(json.dumps({
                    "id": row[0],
                    "split": row[6],
                    "review_status": "approved",
                    "license_reviewed": row[7],
                    "privacy_reviewed": row[8],
                    "consent_status": row[9],
                    "text": text,
                }, ensure_ascii=False))
            target = output / f"{split}.jsonl"
            fd, temporary = tempfile.mkstemp(prefix=f".{split}.", suffix=".tmp", dir=output)
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as stream:
                    if lines:
                        stream.write("\n".join(lines) + "\n")
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(temporary, target)
            finally:
                if os.path.exists(temporary):
                    os.unlink(temporary)
            total += len(lines)
            print(f"[export] {split}: {len(lines)} approved rows", flush=True)
    print(f"[export] complete: {total} rows", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
