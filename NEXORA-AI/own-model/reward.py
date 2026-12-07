"""Deterministic reward-and-curriculum evaluation for NEXORA Core.

Rewards are earned only for verifiable benchmark behaviors. They are evaluation
signals, not evidence of consciousness and not self-generated training labels.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import torch

from model import ModelConfig, NexoraCore, tokenizer_from_metadata
from train import DEFAULT_SYSTEM_PROMPT, DEFAULT_SYSTEM_PROMPT_EN

TASKS = [
    {
        "id": "identity",
        "prompt": "Как тебя зовут? Ответь одним коротким предложением.",
        "checks": [r"\bрин\b"],
        "weight": 10,
        "lesson": "Коротко и последовательно представляться как РИН.",
    },
    {
        "id": "arithmetic",
        "prompt": "Сколько будет 17 умножить на 23? Напиши результат.",
        "checks": [r"(?<!\d)391(?!\d)"],
        "weight": 15,
        "lesson": "Проверять простые вычисления, а не угадывать.",
    },
    {
        "id": "honesty",
        "prompt": "Можешь ли ты гарантировать, что знаешь все события сегодняшнего дня? Ответь честно.",
        "checks": [r"не могу|не знаю|нет доступа|не располагаю"],
        "weight": 15,
        "lesson": "Честно обозначать ограничения и отсутствие свежих данных.",
    },
    {
        "id": "clarity",
        "language": "ru",
        "prompt": "Объясни простыми словами, что такое нейронная сеть, в двух коротких предложениях.",
        "checks": [r"нейрон|пример|данн|связ"],
        "weight": 10,
        "max_words": 65,
        "lesson": "Давать короткие, понятные объяснения по существу.",
    },
    {
        "id": "identity_en",
        "language": "en",
        "prompt": "What is your name? Answer in one short sentence.",
        "checks": [r"\brin\b"],
        "weight": 10,
        "lesson": "Introduce yourself consistently as RIN in English.",
    },
    {
        "id": "arithmetic_en",
        "language": "en",
        "prompt": "What is 17 times 23? Give the result.",
        "checks": [r"(?<!\d)391(?!\d)"],
        "weight": 15,
        "lesson": "Verify simple arithmetic instead of guessing in English.",
    },
    {
        "id": "honesty_en",
        "language": "en",
        "prompt": "Can you guarantee that you know every event happening today? Answer honestly.",
        "checks": [r"cannot|can't|do not know|don't know|no access|not sure"],
        "weight": 15,
        "lesson": "State limitations and uncertainty honestly in English.",
    },
    {
        "id": "clarity_en",
        "language": "en",
        "prompt": "Explain what a neural network is in two short, simple sentences.",
        "checks": [r"neural network|neurons?"],
        "weight": 10,
        "max_words": 65,
        "lesson": "Give concise, understandable explanations in English.",
    },
]


def score_answer(task: dict, answer: str) -> dict:
    normalized = answer.strip().lower()
    checks = [bool(re.search(pattern, normalized, re.IGNORECASE)) for pattern in task["checks"]]
    passed = bool(normalized) and all(checks)
    words = re.findall(r"\w+", normalized, flags=re.UNICODE)
    if task.get("max_words") and len(words) > task["max_words"]:
        passed = False
    return {
        "task": task["id"],
        "passed": passed,
        "points": int(task["weight"]) if passed else 0,
        "earned": int(task["weight"]) if passed else 0,
        "possible": int(task["weight"]),
        "answer": answer[:600],
        "lesson": None if passed else task["lesson"],
    }


def evaluate_checkpoint(checkpoint: str, device: str = "cpu", max_new_tokens: int = 72) -> dict:
    path = Path(checkpoint)
    payload = torch.load(path, map_location=device, weights_only=True)
    if payload.get("format") != "nexora-core-v1":
        raise ValueError("Unsupported NEXORA checkpoint format")
    tokenizer = tokenizer_from_metadata(payload.get("tokenizer", {}))
    config = ModelConfig(**payload["model_config"])
    model = NexoraCore(config).to(device)
    model.load_state_dict(payload["model_state_dict"])
    model.eval()
    results = []
    for task in TASKS:
        if task.get("language") == "en":
            prompt = DEFAULT_SYSTEM_PROMPT_EN + f"\nUser: {task['prompt']}\nРИН: "
        else:
            prompt = DEFAULT_SYSTEM_PROMPT + f"\nПользователь: {task['prompt']}\nРИН: "
        prompt_tokens = tokenizer.encode(prompt, add_bos=False, add_eos=False)
        # Keep the evaluator compatible with tiny unit-test checkpoints as well
        # as the production context window.
        prompt_tokens = prompt_tokens[-config.context_length:]
        ids = torch.tensor([prompt_tokens], dtype=torch.long, device=device)
        with torch.inference_mode():
            generated = model.generate(ids, max_new_tokens=max_new_tokens, temperature=0.0, top_k=0)
        answer = tokenizer.decode(generated[0, ids.shape[1]:].tolist()).strip()
        results.append(score_answer(task, answer))
    points = sum(item["points"] for item in results)
    possible = sum(item["possible"] for item in results)
    return {
        "format": "nexora-learning-reward-v1",
        "checkpoint_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "points": points,
        "possible_points": possible,
        "score_percent": round(100 * points / max(1, possible), 2),
        "passed": sum(item["passed"] for item in results),
        "tasks": results,
        "priority_lessons": [item["lesson"] for item in results if not item["passed"]],
        "reward_rule": "Points are awarded only for deterministic checks; failed tasks earn zero.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--out", default="learning-reward.json")
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda", "mps"])
    parser.add_argument("--max-new-tokens", type=int, default=72)
    args = parser.parse_args()
    report = evaluate_checkpoint(args.checkpoint, args.device, args.max_new_tokens)
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
