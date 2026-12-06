"""Minimal local inference server for NEXORA Core checkpoints."""
from __future__ import annotations

import argparse
import json
import os
import threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import torch

from model import ModelConfig, NexoraCore, tokenizer_from_metadata


def load_checkpoint(path: str, device: str):
    payload = torch.load(path, map_location=device, weights_only=True)
    if payload.get("format") != "nexora-core-v1":
        raise ValueError("Unsupported checkpoint format")
    config = ModelConfig(**payload["model_config"])
    model = NexoraCore(config).to(device)
    model.load_state_dict(payload["model_state_dict"])
    model.eval()
    tokenizer = tokenizer_from_metadata(payload.get("tokenizer", {}))
    if tokenizer.vocab_size != config.vocab_size:
        raise ValueError("Checkpoint tokenizer vocabulary does not match model config")
    return model, tokenizer


def make_handler(checkpoint_path, device, api_key):
    checkpoint = Path(checkpoint_path)
    state_lock = threading.Lock()
    initial_model, initial_tokenizer = load_checkpoint(str(checkpoint), device)
    state = {"model": initial_model, "tokenizer": initial_tokenizer,
             "signature": (checkpoint.stat().st_mtime_ns, checkpoint.stat().st_size)}

    def current_model():
        try:
            stat = checkpoint.stat()
            signature = (stat.st_mtime_ns, stat.st_size)
        except OSError:
            return state["model"], state["tokenizer"]
        if signature != state["signature"]:
            with state_lock:
                if signature != state["signature"]:
                    try:
                        replacement_model, replacement_tokenizer = load_checkpoint(str(checkpoint), device)
                    except Exception as exc:
                        print(f"NEXORA checkpoint reload failed; keeping previous model: {exc}", flush=True)
                    else:
                        state["model"] = replacement_model
                        state["tokenizer"] = replacement_tokenizer
                        state["signature"] = signature
                        print("NEXORA checkpoint hot-reloaded successfully", flush=True)
        return state["model"], state["tokenizer"]

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status, body):
            raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            if self.path == "/health":
                model, tokenizer = current_model()
                return self._send(200, {"status": "ok", "model": "nexora-core",
                                        "weights": "first-party-checkpoint",
                                        "tokenizer": tokenizer.metadata()["type"],
                                        "vocab_size": tokenizer.vocab_size,
                                        "context_length": model.config.context_length,
                                        "parameters": sum(p.numel() for p in model.parameters())})
            return self._send(404, {"error": "not_found"})

        def do_POST(self):
            if self.path != "/v1/chat/completions":
                return self._send(404, {"error": "not_found"})
            if api_key and self.headers.get("Authorization") != f"Bearer {api_key}":
                return self._send(401, {"error": "unauthorized"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > 65536:
                    return self._send(413, {"error": "invalid_request_size"})
                request = json.loads(self.rfile.read(length))
                messages = request.get("messages", [])
                turns = []
                for message in messages:
                    if not isinstance(message, dict):
                        continue
                    role = message.get("role", "user")
                    content = message.get("content", "")
                    label = "Инструкция" if role == "system" else ("РИН" if role == "assistant" else "Пользователь")
                    turns.append(f"{label}: {content}")
                if not turns:
                    return self._send(400, {"error": "messages_required"})
                prompt = "\n".join(turns) + "\nРИН:"
                if not prompt:
                    return self._send(400, {"error": "messages_required"})
                max_tokens = max(1, min(int(request.get("max_tokens", 96)), 2048))
                temperature = max(0.0, min(float(request.get("temperature", 0.8)), 2.0))
                model, tokenizer = current_model()
                input_ids = torch.tensor([tokenizer.encode(prompt, add_eos=False)], dtype=torch.long, device=device)
                with torch.inference_mode():
                    generated = model.generate(input_ids, max_new_tokens=max_tokens, temperature=temperature)
                answer = tokenizer.decode(generated[0, input_ids.shape[1]:].tolist())
                return self._send(200, {
                    "id": "nexora-core-local", "object": "chat.completion",
                    "choices": [{"index": 0, "message": {"role": "assistant", "content": answer},
                                 "finish_reason": "stop"}],
                    "model": "nexora-core",
                })
            except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
                return self._send(400, {"error": "invalid_request", "message": str(exc)})

        def log_message(self, fmt, *args):
            print("NEXORA inference:", fmt % args)

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8088)
    parser.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda", "mps"])
    args = parser.parse_args()
    device = args.device
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")
    if device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA requested but unavailable")
    load_checkpoint(args.checkpoint, device)
    server = ThreadingHTTPServer((args.host, args.port),
        make_handler(args.checkpoint, device, os.environ.get("NEXORA_MODEL_API_KEY", "")))
    print(f"NEXORA Core serving on http://{args.host}:{args.port} ({device}); use /health")
    server.serve_forever()


if __name__ == "__main__":
    main()
