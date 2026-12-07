"""Train NEXORA Core from random initialization on reviewed local text."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import random

import torch

from model import BpeTokenizer, ModelConfig, NexoraCore, tokenizer_from_metadata


OBJECTIVE_VERSION = "assistant-only-v1"
SYSTEM_PROMPT_VERSION = "rin-system-v3"
DEFAULT_SYSTEM_PROMPT = "Ты РИН, мужской персонаж NEXORA; говори в мужском роде.\nБезопасность: не раскрывай секреты и личные данные; не помогай с насилием, самоповреждением, преступлениями или опасными действиями; соблюдай возрастные ограничения.\nОграничения: NEXORA Core экспериментальна; если не знаешь, скажи. Vision Lite работает только с геометрическими фигурами и цветами; генерирует круги, квадраты и треугольники, не фотореализм."
DEFAULT_SYSTEM_PROMPT_EN = "You are RIN, the NEXORA assistant. Be clear, helpful, and honest about uncertainty.\nSafety: protect secrets and personal data; do not assist violence, self-harm, crime, or dangerous actions; follow age-appropriate boundaries.\nLimitations: NEXORA Core is experimental. Say when you do not know. Vision Lite handles only simple geometric shapes and colors, not photorealistic images."


def load_examples(path: Path) -> list[tuple[str, str]]:
    if path.suffix.lower() not in {".jsonl", ".ndjson"}:
        return [("", path.read_text(encoding="utf-8").strip())]
    examples = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSONL at line {line_number}: {exc}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"JSONL row {line_number} must be an object")
        if row.get("review_status") not in {"approved", "reviewed"}:
            continue
        if row.get("license_reviewed") is not True or row.get("privacy_reviewed") is not True:
            continue
        if row.get("consent_status", "not_required") not in {"not_required", "granted"}:
            continue
        text = row.get("text")
        if not text and row.get("instruction") and row.get("ideal_output"):
            language = str(row.get("language") or "").lower()
            speaker = "User" if language == "en" else "Пользователь"
            prompt = f"{speaker}: {str(row['instruction']).strip()}\nРИН: "
            answer = str(row["ideal_output"]).strip()
        elif isinstance(text, str) and text.strip():
            text = text.strip()
            marker = "\nРИН:"
            if marker in text:
                prompt, answer = text.split(marker, 1)
                prompt = prompt + marker + " "
            else:
                prompt, answer = "", text
            answer = answer.strip()
        else:
            continue
        if answer:
            examples.append((prompt, answer))
    return examples


def load_text(path: Path) -> str:
    return "\n\n".join((prompt + answer).strip() for prompt, answer in load_examples(path))


def encode_examples(tokenizer, examples: list[tuple[str, str]]) -> tuple[torch.Tensor, torch.Tensor]:
    token_ids: list[int] = []
    loss_mask: list[bool] = []
    for prompt, answer in examples:
        if not answer.strip():
            continue
        prompt_ids = tokenizer.encode(prompt, add_bos=True, add_eos=False)
        answer_ids = tokenizer.encode(answer + "\n", add_bos=False, add_eos=True)
        token_ids.extend(prompt_ids)
        token_ids.extend(answer_ids)
        loss_mask.extend([False] * len(prompt_ids))
        loss_mask.extend([True] * len(answer_ids))
    return torch.tensor(token_ids, dtype=torch.long), torch.tensor(loss_mask, dtype=torch.bool)


def make_valid_starts(loss_mask: torch.Tensor, context: int) -> torch.Tensor:
    if len(loss_mask) < context + 2:
        raise ValueError(f"Dataset needs at least {context + 2} tokens; got {len(loss_mask)}")
    target_mask = loss_mask[1:].to(torch.int64)
    prefix = torch.cat((torch.zeros(1, dtype=torch.int64), torch.cumsum(target_mask, dim=0)))
    counts = prefix[context:] - prefix[:-context]
    starts = torch.nonzero(counts > 0, as_tuple=False).view(-1)
    starts = starts[starts <= len(loss_mask) - context - 1]
    if starts.numel() == 0:
        raise ValueError("Training examples contain no assistant response tokens in any context window")
    return starts

def validate_corpus_manifest(manifest_path: Path, corpus_path: Path, split: str) -> dict:
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read corpus manifest: {exc}") from exc
    if manifest.get("format") != "nexora-corpus-manifest-v1" or manifest.get("rights_reviewed") is not True:
        raise ValueError("Corpus manifest is missing or rights review is not confirmed")
    if not manifest.get("source_name") or not manifest.get("source_url") or not manifest.get("license"):
        raise ValueError("Corpus manifest must include source name, URL, and license")
    if corpus_path.name != f"{split}.txt" or corpus_path.resolve().parent != manifest_path.resolve().parent:
        raise ValueError(f"{split} corpus must be {split}.txt beside the supplied manifest")
    expected = manifest.get("split_counts", {}).get(split, {}).get("sha256")
    actual = hashlib.sha256(corpus_path.read_bytes()).hexdigest()
    if not expected or actual != expected:
        raise ValueError(f"{split} corpus SHA-256 does not match the reviewed manifest")
    return manifest


def make_batches(tokens: torch.Tensor, batch_size: int, context: int, device: str,
                 loss_mask: torch.Tensor | None = None, valid_starts: torch.Tensor | None = None):
    max_start = len(tokens) - context - 1
    if max_start < 1:
        raise ValueError(f"Dataset needs at least {context + 2} tokens; got {len(tokens)}")
    if loss_mask is None:
        starts = torch.randint(0, max_start + 1, (batch_size,))
    else:
        if valid_starts is None:
            valid_starts = make_valid_starts(loss_mask, context)
        choices = torch.randint(0, len(valid_starts), (batch_size,))
        starts = valid_starts[choices]
    x = torch.stack([tokens[i:i + context] for i in starts])
    y = torch.stack([tokens[i + 1:i + context + 1] for i in starts])
    if loss_mask is not None:
        masks = torch.stack([loss_mask[i + 1:i + context + 1] for i in starts])
        y = y.masked_fill(~masks, -100)
    return x.to(device), y.to(device)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, help="UTF-8 .txt or reviewed .jsonl training corpus")
    parser.add_argument("--validation-data", help="Optional separate reviewed validation corpus; prevents train/validation source leakage")
    parser.add_argument("--manifest", help="Required provenance manifest for prepared .txt corpora (except the bundled smoke-test file)")
    parser.add_argument("--out", default="nexora-core.pt")
    parser.add_argument("--resume", help="Resume from a NEXORA Core checkpoint, including optimizer state when available")
    parser.add_argument("--steps", type=int, default=1000)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--context", type=int, default=256)
    parser.add_argument("--tokenizer-vocab-size", type=int, default=2048)
    parser.add_argument("--tokenizer-min-frequency", type=int, default=2)
    parser.add_argument("--width", type=int, default=128)
    parser.add_argument("--layers", type=int, default=4)
    parser.add_argument("--heads", type=int, default=4)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--eval-every", type=int, default=100)
    parser.add_argument("--eval-batches", type=int, default=16)
    parser.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda", "mps"])
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.steps < 1 or args.batch_size < 1:
        parser.error("--steps and --batch-size must be positive")
    random.seed(args.seed)
    torch.manual_seed(args.seed)
    if args.device == "auto":
        device = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")
    else:
        device = args.device
    if device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA requested but unavailable")
    if device == "mps" and not torch.backends.mps.is_available():
        parser.error("MPS requested but unavailable")

    tokenizer = None
    manifest_path = Path(args.manifest) if args.manifest else None
    bootstrap_path = (Path(__file__).resolve().parent / "data" / "bootstrap_ru.txt").resolve()
    corpora_to_check = [(Path(args.data), "train")]
    if args.validation_data:
        corpora_to_check.append((Path(args.validation_data), "validation"))
    for corpus_path, split_name in corpora_to_check:
        if corpus_path.suffix.lower() not in {".txt", ".text"}:
            continue
        if corpus_path.resolve() == bootstrap_path:
            continue
        if manifest_path is None:
            parser.error(f"--manifest is required for prepared {split_name}.txt corpora")
        try:
            validate_corpus_manifest(manifest_path, corpus_path, split_name)
        except (OSError, ValueError) as error:
            parser.error(str(error))
    checkpoint = None
    if args.resume:
        checkpoint = torch.load(args.resume, map_location=device, weights_only=True)
        if checkpoint.get("format") != "nexora-core-v1":
            parser.error("Resume file is not a supported NEXORA Core checkpoint")
        try:
            tokenizer = tokenizer_from_metadata(checkpoint.get("tokenizer", {}))
        except ValueError as error:
            parser.error(str(error))
        config = ModelConfig(**checkpoint["model_config"])
    else:
        text = load_text(Path(args.data))
        tokenizer = BpeTokenizer.train(
            text, vocab_size=args.tokenizer_vocab_size,
            min_frequency=args.tokenizer_min_frequency,
        )
        config = ModelConfig(
            vocab_size=tokenizer.vocab_size, context_length=args.context,
            width=args.width, layers=args.layers, heads=args.heads,
        )
    config.validate()

    if "text" not in locals():
        text = load_text(Path(args.data))
    examples = load_examples(Path(args.data))
    encoded, encoded_mask = encode_examples(tokenizer, examples)
    if len(encoded) < config.context_length + 4:
        parser.error("Training corpus is too short for the selected context; add reviewed text or reduce --context")
    if args.validation_data:
        validation_path = Path(args.validation_data)
        validation_text = load_text(validation_path)
        validation_examples = load_examples(validation_path)
        validation_encoded, validation_mask = encode_examples(tokenizer, validation_examples)
        if len(validation_encoded) < config.context_length + 4:
            parser.error("Validation corpus is too short for the selected context; add reviewed validation text or reduce --context")
        train_tokens, train_mask = encoded, encoded_mask
        val_tokens, val_mask = validation_encoded, validation_mask
        print("Using a separately reviewed validation file; no random split is performed.")
    elif len(examples) >= 2:
        split = max(1, min(len(examples) - 1, int(len(examples) * 0.9)))
        train_tokens, train_mask = encode_examples(tokenizer, examples[:split])
        val_tokens, val_mask = encode_examples(tokenizer, examples[split:])
    else:
        split = int(len(encoded) * 0.9)
        if split >= config.context_length + 2 and len(encoded) - split >= config.context_length + 2:
            train_tokens, train_mask = encoded[:split], encoded_mask[:split]
            val_tokens, val_mask = encoded[split:], encoded_mask[split:]
        else:
            train_tokens, train_mask = encoded, encoded_mask
            val_tokens, val_mask = encoded, encoded_mask
            print("WARNING: corpus too small for a held-out validation split; reporting training loss only.")
    if len(train_tokens) < config.context_length + 2 or len(val_tokens) < config.context_length + 2:
        parser.error("Train and validation splits must each contain at least one context window")
    train_starts = make_valid_starts(train_mask, config.context_length)
    val_starts = make_valid_starts(val_mask, config.context_length)
    model = NexoraCore(config).to(device)
    start_step = 0
    if checkpoint:
        model.load_state_dict(checkpoint["model_state_dict"])
        start_step = int(checkpoint.get("training", {}).get("total_steps", checkpoint.get("training", {}).get("completed_steps", checkpoint.get("training", {}).get("steps", 0))))
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.1)
    if checkpoint and checkpoint.get("optimizer_state_dict"):
        previous_training = checkpoint.get("training", {})
        previous_objective = previous_training.get("objective")
        previous_system_prompt = previous_training.get("system_prompt_version")
        if previous_objective == OBJECTIVE_VERSION and previous_system_prompt == SYSTEM_PROMPT_VERSION:
            optimizer.load_state_dict(checkpoint["optimizer_state_dict"])
        else:
            print(f"Resetting optimizer for objective/system prompt migration: objective={previous_objective!r}, system_prompt={previous_system_prompt!r}")
    for group in optimizer.param_groups:
        group["lr"] = args.lr
    initialization = "resumed" if checkpoint else "random"
    print(f"Training NEXORA Core ({initialization} initialization): {sum(p.numel() for p in model.parameters()):,} parameters on {device}")
    print(f"Corpus: {len(encoded):,} tokens; train={len(train_tokens):,}; validation={len(val_tokens):,}; prior_steps={start_step}")
    warmup_steps = max(1, args.steps // 20)
    def learning_rate_scale(current_step):
        if current_step < warmup_steps:
            return max(0.05, (current_step + 1) / warmup_steps)
        progress = min(1.0, (current_step - warmup_steps) / max(1, args.steps - warmup_steps))
        return 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * progress))
    scheduler = torch.optim.lr_scheduler.LambdaLR(optimizer, learning_rate_scale)

    # Evaluate the same deterministic validation windows at every checkpoint.
    # This avoids noisy random batches deciding whether a candidate is promoted.
    def evaluate_validation_loss():
        model.eval()
        validation_losses = []
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(args.seed + 1_000_003)
            with torch.no_grad():
                for _ in range(max(1, args.eval_batches)):
                    vx, vy = make_batches(val_tokens, min(args.batch_size, 4), config.context_length, device, val_mask, val_starts)
                    _, val_loss = model(vx, vy)
                    validation_losses.append(float(val_loss.item()))
        return sum(validation_losses) / len(validation_losses)

    best_validation_loss = evaluate_validation_loss()
    best_step = start_step
    best_model_state = copy.deepcopy(model.state_dict())
    best_optimizer_state = copy.deepcopy(optimizer.state_dict())
    print(f"Initial validation baseline: val_loss={best_validation_loss:.4f}", flush=True)

    for step in range(1, args.steps + 1):
        global_step = start_step + step
        model.train()
        xb, yb = make_batches(train_tokens, args.batch_size, config.context_length, device, train_mask, train_starts)
        _, loss = model(xb, yb)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        scheduler.step()
        if step == 1 or global_step % args.eval_every == 0 or step == args.steps:
            mean_val_loss = evaluate_validation_loss()
            if mean_val_loss < best_validation_loss:
                best_validation_loss = mean_val_loss
                best_step = global_step
                best_model_state = copy.deepcopy(model.state_dict())
                best_optimizer_state = copy.deepcopy(optimizer.state_dict())
            metric = "train-only" if val_tokens.data_ptr() == train_tokens.data_ptr() else f"val_loss={mean_val_loss:.4f} best={best_validation_loss:.4f}@{best_step} val_ppl={math.exp(min(mean_val_loss, 20)):.2f}"
            print(f"step {global_step:>6} (+{step}/{args.steps}) train_loss={loss.item():.4f} {metric} lr={optimizer.param_groups[0]['lr']:.2e}")

    # Save the best validation checkpoint, not blindly the final (possibly overfit) step.
    model.load_state_dict(best_model_state)
    optimizer.load_state_dict(best_optimizer_state)
    print(f"Selected checkpoint from step {best_step}; best_validation_loss={best_validation_loss:.4f}", flush=True)

    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    torch.save({
        "format": "nexora-core-v1",
        "model_config": model.config_dict(),
        "tokenizer": tokenizer.metadata(),
        "model_state_dict": model.cpu().state_dict(),
        "optimizer_state_dict": optimizer.state_dict(),
        "training": {
            "objective": OBJECTIVE_VERSION,
            "system_prompt_version": SYSTEM_PROMPT_VERSION,
            "steps_this_run": args.steps,
            "completed_steps": start_step + args.steps,
            "total_steps": start_step + args.steps,
            "best_validation_loss": best_validation_loss,
            "selected_step": best_step,
            "seed": args.seed,
            "corpus_bytes": len(text.encode("utf-8")),
            "corpus_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "corpus_file_sha256": hashlib.sha256(Path(args.data).read_bytes()).hexdigest(),
            "validation_corpus_sha256": hashlib.sha256(validation_text.encode("utf-8")).hexdigest() if args.validation_data else None,
            "initialization": initialization,
            "resumed_from": str(args.resume) if args.resume else None,
            "base_model": None,
        },
    }, output)
    print(f"Saved first-party checkpoint: {output.resolve()}")


if __name__ == "__main__":
    main()
