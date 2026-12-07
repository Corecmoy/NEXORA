"""Evaluate a NEXORA Core checkpoint on a held-out reviewed test corpus."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import torch
import torch.nn.functional as F

from model import ModelConfig, NexoraCore, tokenizer_from_metadata
from train import DEFAULT_SYSTEM_PROMPT, DEFAULT_SYSTEM_PROMPT_EN, load_text, load_examples, encode_examples, make_valid_starts, validate_corpus_manifest


def evaluate_loss(model: NexoraCore, token_ids: torch.Tensor, device: str, max_windows: int = 1000,
                  loss_mask: torch.Tensor | None = None, valid_starts: torch.Tensor | None = None) -> dict:
    context = model.config.context_length
    if len(token_ids) < context + 2:
        raise ValueError(f"Test corpus needs at least {context + 2} tokens; got {len(token_ids)}")
    total_loss = 0.0
    total_tokens = 0
    windows = 0
    model.eval()
    if loss_mask is not None and valid_starts is None:
        valid_starts = make_valid_starts(loss_mask, context)
    if loss_mask is None:
        starts = range(0, len(token_ids) - context - 1, context)
    else:
        if len(valid_starts) > max_windows:
            positions = torch.linspace(0, len(valid_starts) - 1, steps=max_windows).round().long()
            starts = valid_starts[positions].tolist()
        else:
            starts = valid_starts.tolist()
    with torch.inference_mode():
        for start in starts:
            x = token_ids[start:start + context].unsqueeze(0).to(device)
            y = token_ids[start + 1:start + context + 1].unsqueeze(0).to(device)
            target_count = y.numel()
            if loss_mask is not None:
                mask = loss_mask[start + 1:start + context + 1].to(device).unsqueeze(0)
                y = y.masked_fill(~mask, -100)
                target_count = int(mask.sum().item())
                if target_count == 0:
                    continue
            logits, _ = model(x)
            loss = F.cross_entropy(
                logits.reshape(-1, logits.size(-1)), y.reshape(-1),
                ignore_index=-100, reduction="sum",
            )
            total_loss += float(loss.item())
            total_tokens += target_count
            windows += 1
            if windows >= max_windows:
                break
    average = total_loss / max(1, total_tokens)
    return {
        "windows": windows,
        "tokens": total_tokens,
        "loss": average,
        "perplexity": math.exp(min(average, 20)),
        "target_scope": "assistant_responses" if loss_mask is not None else "all_tokens",
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--data", required=True, help="Held-out .txt or approved/reviewed .jsonl test corpus")
    parser.add_argument("--manifest", help="Required provenance manifest for prepared test.txt corpora")
    parser.add_argument("--out", default="nexora-evaluation.json")
    parser.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda", "mps"])
    parser.add_argument("--max-windows", type=int, default=1000)
    parser.add_argument("--prompt", action="append", default=[], help="Optional prompt to generate a qualitative sample; repeatable")
    parser.add_argument("--max-new-tokens", type=int, default=120)
    args = parser.parse_args()
    if args.max_windows < 1 or args.max_new_tokens < 1:
        parser.error("--max-windows and --max-new-tokens must be positive")

    device = args.device
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")
    if device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA requested but unavailable")
    if device == "mps" and not torch.backends.mps.is_available():
        parser.error("MPS requested but unavailable")

    checkpoint_path = Path(args.checkpoint)
    data_path = Path(args.data)
    if data_path.suffix.lower() in {".txt", ".text"}:
        if not args.manifest:
            parser.error("--manifest is required for held-out test.txt corpora")
        try:
            validate_corpus_manifest(Path(args.manifest), data_path, "test")
        except (OSError, ValueError) as error:
            parser.error(str(error))
    payload = torch.load(checkpoint_path, map_location=device, weights_only=True)
    if payload.get("format") != "nexora-core-v1":
        parser.error("Unsupported checkpoint format")
    try:
        tokenizer = tokenizer_from_metadata(payload.get("tokenizer", {}))
    except ValueError as error:
        parser.error(str(error))
    config = ModelConfig(**payload["model_config"])
    model = NexoraCore(config).to(device)
    model.load_state_dict(payload["model_state_dict"])
    test_text = load_text(data_path)
    test_examples = load_examples(data_path)
    token_ids, loss_mask = encode_examples(tokenizer, test_examples)
    valid_starts = make_valid_starts(loss_mask, config.context_length)
    metrics = evaluate_loss(model, token_ids, device, args.max_windows, loss_mask, valid_starts)
    samples = []
    for prompt in args.prompt:
        is_english = sum(ch.isascii() and ch.isalpha() for ch in prompt) > sum(ch.isalpha() and not ch.isascii() for ch in prompt)
        if is_english:
            formatted_prompt = DEFAULT_SYSTEM_PROMPT_EN + f"\nUser: {prompt}\nРИН: "
        else:
            formatted_prompt = DEFAULT_SYSTEM_PROMPT + f"\nПользователь: {prompt}\nРИН: "
        prompt_ids = torch.tensor([tokenizer.encode(formatted_prompt, add_eos=False)], dtype=torch.long, device=device)
        with torch.inference_mode():
            generated = model.generate(prompt_ids, max_new_tokens=args.max_new_tokens, temperature=0.8)
        samples.append({"prompt": prompt, "completion": tokenizer.decode(generated[0, prompt_ids.shape[1]:].tolist())})

    report = {
        "format": "nexora-core-evaluation-v1",
        "checkpoint": str(checkpoint_path),
        "checkpoint_sha256": hashlib.sha256(checkpoint_path.read_bytes()).hexdigest(),
        "test_data": str(data_path),
        "test_data_sha256": hashlib.sha256(test_text.encode("utf-8")).hexdigest(),
        "device": device,
        "model_config": model.config_dict(),
        "tokenizer": {"type": tokenizer.metadata()["type"], "vocab_size": tokenizer.vocab_size},
        "metrics": metrics,
        "qualitative_samples": samples,
        "warning": "Perplexity is a language-modeling metric, not proof of conversational quality or safety.",
    }
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
