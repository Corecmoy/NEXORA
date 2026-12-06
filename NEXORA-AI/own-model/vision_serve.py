"""Local HTTP API for NEXORA's first-party geometric vision models."""
from __future__ import annotations

import argparse
import base64
import io
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import torch
from PIL import Image

from vision_model import ConditionedShapeGenerator, ShapeVisionClassifier, analyze_image, generate_image


def load_checkpoint(path: str, device: str):
    payload = torch.load(path, map_location=device, weights_only=True)
    if payload.get("format") != "nexora-vision-v1":
        raise ValueError("Unsupported NEXORA vision checkpoint")
    generator = ConditionedShapeGenerator().to(device)
    classifier = ShapeVisionClassifier().to(device)
    generator.load_state_dict(payload["generator_state_dict"])
    classifier.load_state_dict(payload["classifier_state_dict"])
    generator.eval()
    classifier.eval()
    return generator, classifier, payload.get("metrics", {})


def make_handler(checkpoint_path: str, device: str, api_key: str):
    generator, classifier, metrics = load_checkpoint(checkpoint_path, device)

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, body: dict):
            raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _authorized(self):
            return not api_key or self.headers.get("Authorization") == "Bearer " + api_key

        def do_GET(self):
            if self.path == "/health":
                return self._send(200, {
                    "status": "ok",
                    "model": "nexora-vision-lite",
                    "weights": "first-party-from-scratch",
                    "scope": "synthetic geometric shapes only",
                    "metrics": metrics,
                })
            return self._send(404, {"error": "not_found"})

        def do_POST(self):
            if not self._authorized():
                return self._send(401, {"error": "unauthorized"})
            if self.path not in ("/v1/images/generations", "/v1/chat/completions"):
                return self._send(404, {"error": "not_found"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > 12 * 1024 * 1024:
                    return self._send(413, {"error": "invalid_request_size"})
                request = json.loads(self.rfile.read(length))
                if self.path == "/v1/images/generations":
                    prompt = str(request.get("prompt", "")).strip()
                    if len(prompt) < 3:
                        return self._send(400, {"error": "prompt_required"})
                    image = generate_image(generator, prompt, device, output_size=512)
                    output = io.BytesIO()
                    image.save(output, format="PNG", optimize=True)
                    encoded = base64.b64encode(output.getvalue()).decode("ascii")
                    return self._send(200, {
                        "created": int(time.time()),
                        "data": [{"b64_json": encoded}],
                        "model": "nexora-vision-lite",
                        "disclaimer": "First-party geometric-shape research model; not photorealistic generation.",
                    })

                messages = request.get("messages", [])
                image_url = None
                for message in messages if isinstance(messages, list) else []:
                    content = message.get("content") if isinstance(message, dict) else None
                    if not isinstance(content, list):
                        continue
                    for part in content:
                        if not isinstance(part, dict) or part.get("type") != "image_url":
                            continue
                        value = part.get("image_url", {})
                        image_url = value.get("url") if isinstance(value, dict) else value
                        if image_url:
                            break
                if not isinstance(image_url, str) or not image_url.startswith("data:image/") or "," not in image_url:
                    return self._send(400, {"error": {"message": "A data:image URL is required."}})
                try:
                    image_bytes = base64.b64decode(image_url.split(",", 1)[1], validate=True)
                    with Image.open(io.BytesIO(image_bytes)) as opened:
                        source = opened.convert("RGB")
                except Exception:
                    return self._send(400, {"error": {"message": "Image data is invalid."}})
                result = analyze_image(classifier, source, device)
                answer = (
                    f"На изображении модель распознала геометрическую форму «{result['shape']}», "
                    f"цвет объекта — {result['color']}, фон — {result['background']}. "
                    f"Уверенность: форма {result['shape_confidence']:.0%}, "
                    f"цвет {result['color_confidence']:.0%}. "
                    "Важно: NEXORA Vision Lite обучена только на синтетических цветных фигурах. "
                    "Для обычных фотографий, людей, текста и сложных сцен описание может быть неверным."
                )
                return self._send(200, {
                    "id": "nexora-vision-local",
                    "object": "chat.completion",
                    "choices": [{"index": 0, "message": {"role": "assistant", "content": answer}, "finish_reason": "stop"}],
                    "model": "nexora-vision-lite",
                    "analysis": result,
                })
            except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
                return self._send(400, {"error": {"message": str(exc)}})

        def log_message(self, fmt, *args):
            print("NEXORA Vision:", fmt % args, flush=True)

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8089)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    args = parser.parse_args()
    device = args.device
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA requested but unavailable")
    torch.set_num_threads(max(1, int(os.environ.get("OMP_NUM_THREADS", "1"))))
    server = ThreadingHTTPServer(
        (args.host, args.port),
        make_handler(args.checkpoint, device, os.environ.get("NEXORA_LOCAL_VISION_KEY", "")),
    )
    print(f"NEXORA Vision Lite serving on http://{args.host}:{args.port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
