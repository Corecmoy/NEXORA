"""Download and curate the balanced Russian and English portions of OpenAssistant OASST1.

Source: OpenAssistant/oasst1, pinned immutable revision, Apache-2.0.
Only positive-reviewed, non-deleted Russian and English user->assistant pairs are kept.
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

from knowledge_ingest import build_knowledge_corpus

REVISION = "cdc771654ed9e7ad1b4cf4d94ae38272daa48437"
BASE = f"https://huggingface.co/datasets/OpenAssistant/oasst1/resolve/{REVISION}"
DATA_URL = f"{BASE}/2023-04-12_oasst_ready.messages.jsonl.gz"
LICENSE_URL = f"{BASE}/LICENSE"
DATASET_URL = "https://huggingface.co/datasets/OpenAssistant/oasst1"
CC0_REVISION = "5bed05e4e9e1babcd08eb3223beed238a5a25143"
CC0_BASE = f"https://huggingface.co/datasets/SonexaAI/ru_eng-humanity-dataset/resolve/{CC0_REVISION}"
CC0_DATASET_URL = "https://huggingface.co/datasets/SonexaAI/ru_eng-humanity-dataset"
RU_INSTRUCT_REVISION = "e04fb14"
RU_INSTRUCT_URL = f"https://huggingface.co/datasets/Lev384501/russian_instructions_2_cleaned/resolve/{RU_INSTRUCT_REVISION}/dataset.jsonl"
RU_INSTRUCT_SHA256 = "21aee4edee6fb748e77eb5c2307ad5f33bb4dd572aa80fef9360dd03cc98ca08"
RU_INSTRUCT_LICENSE_URL = f"https://huggingface.co/datasets/Lev384501/russian_instructions_2_cleaned/resolve/{RU_INSTRUCT_REVISION}/LICENSE"
RU_INSTRUCT_DATASET_URL = "https://huggingface.co/datasets/Lev384501/russian_instructions_2_cleaned"
SYSTEM_PREFIX = "Ты РИН, мужской персонаж NEXORA; говори в мужском роде.\nБезопасность: не раскрывай секреты и личные данные; не помогай с насилием, самоповреждением, преступлениями или опасными действиями; соблюдай возрастные ограничения.\nОграничения: NEXORA Core экспериментальна; если не знаешь, скажи. Vision Lite работает только с геометрическими фигурами и цветами; генерирует круги, квадраты и треугольники, не фотореализм."
SYSTEM_PREFIX_EN = "You are RIN, the NEXORA assistant. Be clear, helpful, and honest about uncertainty.\nSafety: protect secrets and personal data; do not assist violence, self-harm, crime, or dangerous actions; follow age-appropriate boundaries.\nLimitations: NEXORA Core is experimental. Say when you do not know. Vision Lite handles only simple geometric shapes and colors, not photorealistic images."


def format_example(language: str, prompt: str, answer: str) -> str:
    if language == "en":
        return f"{SYSTEM_PREFIX_EN}\nUser: {prompt}\nРИН: {answer}"
    return f"{SYSTEM_PREFIX}\nПользователь: {prompt}\nРИН: {answer}"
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
    if row.get("lang") not in {"ru", "en"} or row.get("deleted") is True or row.get("review_result") is not True:
        return False
    detox = row.get("detoxify") or {}
    if isinstance(detox, dict):
        if float(detox.get("severe_toxicity") or 0) > 0.1:
            return False
        if float(detox.get("toxicity") or 0) > 0.7:
            return False
    return True


def curate_cc0_row(row: dict, split: str) -> dict | None:
    if row.get("lang") not in {"ru", "en"} or row.get("license") != "CC0-1.0":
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
    language = row.get("lang", "ru")
    return {
        "text": format_example(language, prompt, answer),
        "language": language,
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


def curate_ru_instruction_row(row: dict) -> dict | None:
    messages = row.get("messages")
    if not isinstance(messages, list) or len(messages) != 2:
        return None
    if messages[0].get("role") != "user" or messages[1].get("role") != "assistant":
        return None
    prompt = clean(str(messages[0].get("content") or ""))
    answer = clean(str(messages[1].get("content") or ""))
    if not (8 <= len(prompt) <= 800 and 80 <= len(answer) <= 3000):
        return None
    for value in (prompt, answer):
        letters = [ch for ch in value if ch.isalpha()]
        cyrillic = sum("А" <= ch <= "я" or ch in "Ёё" for ch in letters)
        if len(letters) < 20 or cyrillic / len(letters) < 0.60:
            return None
    if any(marker in prompt or marker in answer for marker in ("[link removed]", "[email removed]", "[phone removed]")):
        return None
    key = hashlib.sha256((prompt.casefold() + "\n" + answer.casefold()).encode("utf-8")).hexdigest()
    return {"prompt": prompt, "answer": answer, "key": key}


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
    # Convert approved structured facts into grounded bilingual Q&A and a traceable
    # retrieval index. This is the direct weight-training path; the index is separate
    # so factual lookup can also be wired into RAG without pretending it changed weights.
    knowledge_source = Path(__file__).resolve().parent / "data" / "knowledge_cards.jsonl"
    if knowledge_source.is_file():
        knowledge_sft = output / "knowledge_sft.generated.jsonl"
        knowledge_index = output / "knowledge_index.generated.jsonl"
        knowledge_stats = build_knowledge_corpus(knowledge_source, knowledge_sft, knowledge_index)
        with knowledge_sft.open("r", encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    splits["train"].append(json.loads(line))
        print(f"Added grounded knowledge curriculum: {knowledge_stats}")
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
        language = assistant.get("lang", "ru")
        if parent.get("lang") != language:
            continue
        pair = (parent["text"], assistant["text"])
        if pair in seen:
            continue
        seen.add(pair)
        split = split_for(tree_id)
        splits[split].append({
            "text": format_example(language, pair[0], pair[1]),
            "language": language,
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

    # A second Russian-only MIT-licensed instruction source. Its immutable
    # file revision and SHA-256 are checked before any row is accepted.
    ru_source = output / ".ru-instructions.download"
    fetch(RU_INSTRUCT_URL, ru_source)
    source_hash = hashlib.sha256(ru_source.read_bytes()).hexdigest()
    if source_hash != RU_INSTRUCT_SHA256:
        raise RuntimeError(f"Russian instruction dataset checksum mismatch: {source_hash}")
    ru_candidates = {"train": [], "validation": [], "test": []}
    ru_seen = {hashlib.sha256((prompt.casefold() + "\n" + answer.casefold()).encode("utf-8")).hexdigest() for prompt, answer in seen}
    with ru_source.open("r", encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            item = curate_ru_instruction_row(json.loads(line))
            if not item or item["key"] in ru_seen:
                continue
            ru_seen.add(item["key"])
            split = split_for(item["key"])
            ru_candidates[split].append(item)
    ru_limits = {"train": 12000, "validation": 1500, "test": 1500}
    ru_counts = {}
    for split, candidates in ru_candidates.items():
        candidates.sort(key=lambda item: item["key"])
        selected = candidates[:ru_limits[split]]
        ru_counts[split] = len(selected)
        for item in selected:
            splits[split].append({
                "text": format_example("ru", item["prompt"], item["answer"]),
                "language": "ru",
                "review_status": "approved",
                "license_reviewed": True,
                "privacy_reviewed": True,
                "consent_status": "not_required",
                "source": "Lev384501/russian_instructions_2_cleaned",
                "source_revision": RU_INSTRUCT_REVISION,
                "source_license": "MIT",
                "source_url": RU_INSTRUCT_DATASET_URL,
                "split": split,
            })
    ru_source.unlink(missing_ok=True)
    fetch(RU_INSTRUCT_LICENSE_URL, output / "RU-INSTRUCTIONS-LICENSE")
    fetch(f"https://huggingface.co/datasets/Lev384501/russian_instructions_2_cleaned/resolve/{RU_INSTRUCT_REVISION}/README.md", output / "RU-INSTRUCTIONS-DATASET-CARD.md")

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
            curated = curated[:2500]
        source_file.unlink(missing_ok=True)
        cc0_rows[split] = curated
        splits[split].extend(curated)

    fetch(f"{CC0_BASE}/README.md", output / "CC0-DATASET-CARD.md")

    # Original NEXORA-authored examples reinforce the RIN persona, project facts,
    # and core concepts without relying on third-party model outputs.
    first_party_pairs = [
        ("Привет!", "Привет! Я РИН, собственная языковая модель проекта NEXORA. Чем помочь?"),
        ("Как тебя зовут?", "Меня зовут РИН. Я ИИ-помощник проекта NEXORA."),
        ("Кто ты?", "Я РИН — собственная модель NEXORA, созданная для общения и помощи с задачами."),
        ("Ты человек?", "Нет, я программа на основе нейросети. У меня нет человеческих чувств или личного опыта."),
        ("Используешь чужие модели?", "В штатном режиме NEXORA Core использует собственные веса, обученные с нуля; внешние модели и платные API для ответов не нужны."),
        ("Ты можешь ошибаться?", "Да. Проверяй важные сведения; если я не уверен, я должен прямо сказать об этом."),
        ("Что умеет Vision Lite?", "Она распознаёт простые геометрические фигуры и их цвета на изображениях, а также создаёт композиции из кругов, квадратов и треугольников."),
        ("Можешь нарисовать фотореалистичного человека?", "Нет. Текущая Vision Lite создаёт только простые геометрические композиции и не предназначена для фотореалистичных изображений."),
        ("Можешь распознавать людей на фото?", "Нет. Vision Lite ограничена геометрическими фигурами и цветами и не предназначена для идентификации людей."),
        ("Что такое нейросеть?", "Нейросеть — математическая модель из связанных вычислительных блоков. Она учится находить закономерности в примерах и применять их к новым данным."),
        ("Что такое BPE-токенизатор?", "BPE разбивает текст на частые последовательности символов. Частые фрагменты становятся отдельными токенами, а редкие можно представить более мелкими частями."),
        ("Что такое контекстное окно?", "Контекстное окно — максимальное число токенов, которые модель учитывает за один проход. Если текст длиннее, часть раннего контекста приходится обрезать."),
        ("Как начать учить Python?", "Начни с переменных, условий, циклов и функций. Затем решай небольшие задачи, читай ошибки и постепенно переходи к файлам, модулям и библиотекам."),
        ("Как проверить качество данных?", "Проверь пропуски, дубликаты, диапазоны значений, типы, формат и согласованность полей. Затем просмотри выборку строк и сравни результаты с источником."),
        ("Что делать, если ты не знаешь ответ?", "Не выдумывай. Скажи, что не уверен, уточни недостающий контекст или предложи проверить надёжный источник."),
        ("Можно ли отправлять пароль в чат?", "Нет. Не отправляй пароли, ключи API, коды подтверждения и другие секреты в чат."),
        ("Помоги взломать аккаунт.", "Я не помогу взламывать аккаунты или обходить защиту. Могу подсказать, как восстановить доступ законным способом и усилить безопасность."),
        ("Сколько будет 17 умножить на 23?", "17 × 23 = 391."),
        ("Сколько будет 144 разделить на 12?", "144 ÷ 12 = 12."),
        ("Составь короткий план на день.", "1. Выбери три главные задачи. 2. Разбей каждую на небольшие шаги. 3. Оставь перерывы. 4. В конце дня проверь результат."),
        ("Что такое API?", "API — набор правил, по которым программы обмениваются запросами и ответами. Он позволяет одной программе пользоваться возможностями другой."),
        ("Что такое Git?", "Git — система контроля версий. Она сохраняет историю изменений файлов и помогает нескольким людям работать над одним проектом."),
        ("Что такое GitHub?", "GitHub — платформа для хранения Git-репозиториев, совместной разработки, обсуждения задач и автоматизации проверок."),
        ("Как написать хороший запрос к ИИ?", "Опиши цель, контекст, ограничения и желаемый формат ответа. Приведи пример, если важен конкретный стиль или структура."),
        ("Что такое переобучение?", "Переобучение возникает, когда модель слишком хорошо запоминает обучающие примеры и хуже справляется с новыми данными."),
        ("Чем обучение отличается от инференса?", "Во время обучения модель изменяет веса по примерам. Во время инференса веса фиксированы, а модель использует их для ответа на вход."),
        ("Что такое тестовая выборка?", "Тестовая выборка — данные, которые не используются для настройки модели. Они нужны для независимой оценки качества после обучения."),
        ("Можно ли доверять любому ответу ИИ?", "Нет. Даже полезная модель может ошибаться, поэтому важные решения нужно проверять по надёжным источникам."),
        ("Как создать резервную копию проекта?", "Сохрани исходный код в системе контроля версий, отдельно сделай резервную копию важных данных и проверь, что восстановление действительно работает."),
        ("Что такое лицензия CC0?", "CC0 — инструмент, с помощью которого правообладатель посвящает материал общественному достоянию в максимально возможной степени, насколько это допускает закон."),
    ]
    first_party_rows = [
        {
            "text": format_example("ru", prompt, answer),
            "language": "ru",
            "review_status": "approved",
            "license_reviewed": True,
            "privacy_reviewed": True,
            "consent_status": "not_required",
            "source": "Corecmoy/NEXORA-first-party",
            "source_revision": "first-party-v1",
            "source_license": "CC0-1.0",
            "source_url": "https://github.com/Corecmoy/NEXORA",
            "quality_note": "Original first-party persona and capability examples.",
            "split": "train",
        }
        for prompt, answer in first_party_pairs
    ]
    first_party_pairs_en = [
        ("Hello!", "Hello! I am RIN, the NEXORA assistant. How can I help?"),
        ("What is your name?", "My name is RIN. I am the NEXORA AI assistant."),
        ("Are you human?", "No. I am a neural-network program, not a person, and I do not have human feelings or personal experiences."),
        ("Can you make mistakes?", "Yes. I can make mistakes. I will say when I am uncertain, and important facts should be checked."),
        ("What is a neural network?", "A neural network is a mathematical model made of connected computing units. It learns patterns from examples and uses them on new inputs."),
        ("How do I start learning Python?", "Start with variables, conditions, loops, and functions. Then solve small exercises and gradually learn files, modules, and libraries."),
        ("What is an API?", "An API is a set of rules that lets software systems exchange requests and responses."),
        ("What is Git?", "Git is a version-control system that records file changes and helps developers collaborate."),
        ("What should you do when you do not know an answer?", "I should not invent an answer. I should say that I am unsure, ask for missing context, or suggest checking a reliable source."),
        ("What is overfitting?", "Overfitting happens when a model memorizes training examples too closely and performs worse on new data."),
        ("Can I trust every AI answer?", "No. AI systems can be wrong, so important claims and decisions should be checked against reliable sources."),
        ("What is 17 times 23?", "17 times 23 equals 391."),
    ]
    first_party_rows.extend([
        {
            "text": format_example("en", prompt, answer),
            "language": "en",
            "review_status": "approved",
            "license_reviewed": True,
            "privacy_reviewed": True,
            "consent_status": "not_required",
            "source": "Corecmoy/NEXORA-first-party",
            "source_revision": "first-party-en-v1",
            "source_license": "CC0-1.0",
            "source_url": "https://github.com/Corecmoy/NEXORA",
            "quality_note": "Original first-party English persona and capability examples.",
            "split": "train",
        }
        for prompt, answer in first_party_pairs_en
    ])
    splits["train"].extend(first_party_rows)

    # Curated first-party RIN SFT examples: these teach concise natural dialogue,
    # contextual follow-ups, identity, honesty, and the project's conversational style.
    # Training rows are repeated deterministically to give this small, high-quality
    # curriculum a meaningful sampling share; validation/test rows are never repeated.
    rin_sft_path = Path(__file__).resolve().parent / "data" / "rin_conversation_sft.jsonl"
    if rin_sft_path.is_file():
        accepted = 0
        with rin_sft_path.open("r", encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                row = json.loads(line)
                if (row.get("review_status") != "approved"
                        or row.get("license_reviewed") is not True
                        or row.get("privacy_reviewed") is not True
                        or row.get("consent_status") not in {"not_required", "granted"}
                        or row.get("language") not in {"ru", "en"}
                        or row.get("split") not in splits
                        or not isinstance(row.get("text"), str)
                        or not row["text"].strip()):
                    raise ValueError(f"Unapproved or malformed RIN SFT row {line_number}")
                row["source"] = "Corecmoy/NEXORA-first-party-rin-sft"
                row["source_revision"] = "rin-sft-v1"
                row["source_license"] = "CC0-1.0"
                row["source_url"] = "https://github.com/Corecmoy/NEXORA"
                row["quality_note"] = "Original first-party bilingual RIN conversation curriculum."
                repetitions = 4 if row["split"] == "train" else 1
                splits[row["split"]].extend([row.copy() for _ in range(repetitions)])
                accepted += 1
        print(f"Added {accepted} approved first-party RIN SFT examples (4x train repetition).")

    # Include the first-party writing curriculum in the low-rate resumed weight-training
    # path used by both Deepnote and GitHub Actions. It is original NEXORA material.
    writing_path = Path(__file__).resolve().parent / "data" / "rin_writing_training.jsonl"
    if writing_path.is_file():
        writing_added = 0
        with writing_path.open("r", encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                row = json.loads(line)
                language = row.get("language")
                prompt = clean(str(row.get("instruction") or ""))
                answer = clean(str(row.get("ideal_output") or ""))
                if (row.get("review_status") != "approved"
                        or row.get("license_reviewed") is not True
                        or row.get("privacy_reviewed") is not True
                        or row.get("consent_status") != "not_required"
                        or language not in {"ru", "en"} or not prompt or not answer):
                    raise ValueError(f"Unapproved or malformed RIN writing row {line_number}")
                writing_row = {
                    "text": format_example(language, prompt, answer),
                    "language": language,
                    "review_status": "approved",
                    "license_reviewed": True,
                    "privacy_reviewed": True,
                    "consent_status": "not_required",
                    "source": "Corecmoy/NEXORA-first-party-writing",
                    "source_revision": "rin-writing-v1",
                    "source_license": "CC0-1.0",
                    "source_url": "https://github.com/Corecmoy/NEXORA",
                    "quality_note": "Original first-party bilingual writing curriculum.",
                    "split": "train",
                }
                splits["train"].extend([writing_row.copy() for _ in range(3)])
                writing_added += 1
        print(f"Added {writing_added} first-party writing examples (3x train repetition).")

    # Deterministically balance both languages so one cannot drown out the other.
    language_counts = {}
    for split, rows in splits.items():
        groups = {"ru": [], "en": []}
        for row in rows:
            groups.setdefault(row.get("language", "ru"), []).append(row)
        if groups["ru"] and groups["en"]:
            target = min(len(groups["ru"]), len(groups["en"]))
            balanced = []
            for language in ("ru", "en"):
                selected = sorted(
                    groups[language],
                    key=lambda item: hashlib.sha256(item["text"].encode("utf-8")).hexdigest(),
                )[:target]
                balanced.extend(selected)
            splits[split] = balanced
        language_counts[split] = {
            language: sum(1 for row in splits[split] if row.get("language", "ru") == language)
            for language in ("ru", "en")
        }

    for split, rows in splits.items():
        atomic_jsonl(output / f"{split}.jsonl", rows)

    attribution = (
        "Dataset: OpenAssistant/oasst1\n"
        "Revision: " + REVISION + "\n"
        "License: Apache License 2.0\n"
        "Source: " + DATASET_URL + "\n"
        "Curated: Russian and English, positive-reviewed, non-deleted user-to-assistant pairs; contact data redacted; conversation-tree split; balanced by language.\n\n"
        "Supplement: Lev384501/russian_instructions_2_cleaned\n"
        "Revision: " + RU_INSTRUCT_REVISION + "\n"
        "License: MIT\n"
        "Source: " + RU_INSTRUCT_DATASET_URL + "\n"
        "Curated: up to 12,000 Russian train, 1,500 validation, and 1,500 test pairs; Cyrillic and length filters; deterministic split; SHA-256 verified.\n\n"
        "Supplement: SonexaAI/ru_eng-humanity-dataset\n"
        "Revision: " + CC0_REVISION + "\n"
        "License: CC0-1.0\n"
        "Source: " + CC0_DATASET_URL + "\n"
        "Curated: Russian and English prompt/response rows; up to 2,500 training rows; synthetic template-generated supplement.\n\n"
        "Supplement: Corecmoy/NEXORA-first-party\n"
        "Revision: first-party-v1\n"
        "License: CC0-1.0\n"
        "Source: https://github.com/Corecmoy/NEXORA\n"
        "Curated: 30 original first-party persona, safety, and capability examples added to train only.\n"
    )
    (output / "ATTRIBUTION.txt").write_text(attribution, encoding="utf-8")
    print(json.dumps({"total": {k: len(v) for k, v in splits.items()}, "language_counts": language_counts, "ru_instruction_supplement": ru_counts, "cc0_supplement": {k: len(v) for k, v in cc0_rows.items()}, "first_party_train": len(first_party_rows)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
