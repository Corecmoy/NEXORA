"""Minimal local inference server for NEXORA Core checkpoints."""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import os
import shutil
import threading
import urllib.request
import time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import torch
from PIL import Image

from model import ModelConfig, NexoraCore, tokenizer_from_metadata
from train import DEFAULT_SYSTEM_PROMPT, DEFAULT_SYSTEM_PROMPT_EN
from vision_model import ConditionedShapeGenerator, ShapeVisionClassifier, analyze_image, generate_image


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


def load_vision_checkpoint(path: str | None, device: str):
    if not path or not Path(path).is_file():
        return None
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



def _fit_text_prefix(tokenizer, text: str, budget: int, add_bos: bool = False):
    if budget <= 0 or not text:
        return []
    encode = lambda value: tokenizer.encode(value, add_bos=add_bos, add_eos=False)
    if len(encode(text)) <= budget:
        return encode(text)
    low, high = 0, len(text)
    while low < high:
        middle = (low + high + 1) // 2
        if len(encode(text[:middle])) <= budget:
            low = middle
        else:
            high = middle - 1
    while low > 0 and len(encode(text[:low])) > budget:
        low -= 1
    return encode(text[:low])

def _fit_text_suffix(tokenizer, text: str, budget: int):
    if budget <= 0 or not text:
        return []
    encode = lambda value: tokenizer.encode(value, add_bos=False, add_eos=False)
    if len(encode(text)) <= budget:
        return encode(text)
    low, high = 0, len(text)
    while low < high:
        middle = (low + high + 1) // 2
        if len(encode(text[len(text) - middle:])) <= budget:
            low = middle
        else:
            high = middle - 1
    while low > 0 and len(encode(text[len(text) - low:])) > budget:
        low -= 1
    return encode(text[len(text) - low:])

def build_prompt_ids(tokenizer, messages, context_length: int) -> list[int]:
    """Fit system instructions, recent history, and the latest turn into the model context."""
    system_parts = []
    dialogue_parts = []
    latest_user_is_english = False
    for message in messages:
        if not isinstance(message, dict):
            continue
        role = str(message.get("role", "user"))
        content = message.get("content", "")
        if isinstance(content, list):
            content = " ".join(
                str(part.get("text", ""))
                for part in content
                if isinstance(part, dict) and part.get("type") == "text"
            )
        content = str(content)
        if role == "system":
            system_parts.append(content)
        else:
            latin_letters = sum(ch.isascii() and ch.isalpha() for ch in content)
            cyrillic_letters = sum(ch.isalpha() and not ch.isascii() for ch in content)
            is_english = latin_letters > cyrillic_letters
            if role == "user":
                latest_user_is_english = is_english
            label = "РИН" if role == "assistant" else ("User" if is_english else "Пользователь")
            dialogue_parts.append(f"{label}: {content}")
    if not dialogue_parts:
        raise ValueError("messages_required")

    system_text = "\n".join(system_parts) or (DEFAULT_SYSTEM_PROMPT_EN if latest_user_is_english else DEFAULT_SYSTEM_PROMPT)
    latest_text = dialogue_parts[-1] + "\nРИН: "
    history_text = "\n".join(dialogue_parts[:-1][-2:])
    system_ids = tokenizer.encode(system_text, add_bos=True, add_eos=False)
    latest_ids = tokenizer.encode(latest_text, add_bos=False, add_eos=False)
    system_budget = min(len(system_ids), max(1, context_length // 2))
    latest_budget = min(len(latest_ids), max(1, context_length * 2 // 5))
    if system_budget + latest_budget > context_length:
        latest_budget = context_length - system_budget
    if latest_budget < 1:
        system_budget = context_length - 1
        latest_budget = 1
    history_budget = max(0, context_length - system_budget - latest_budget)
    system_slice = _fit_text_prefix(tokenizer, system_text, system_budget, add_bos=True)
    history_slice = _fit_text_suffix(tokenizer, history_text, history_budget)
    if len(latest_ids) > latest_budget:
        separator = tokenizer.encode(" … ", add_bos=False, add_eos=False)
        if len(separator) >= latest_budget:
            separator = []
        available = max(1, latest_budget - len(separator))
        head_budget = max(1, available * 3 // 4)
        tail_budget = max(0, available - head_budget)
        latest_slice = (
            _fit_text_prefix(tokenizer, latest_text, head_budget)
            + separator
            + _fit_text_suffix(tokenizer, latest_text, tail_budget)
        )
    else:
        latest_slice = latest_ids
    prompt_ids = system_slice + history_slice + latest_slice
    return prompt_ids[-context_length:]

def format_structured_output(answer: str, mode: str, messages=None) -> str:
    """Wrap code/file output in the JSON contract expected by the Telegram bot."""
    if mode not in {"code", "file"}:
        return answer
    original = str(answer or "").strip()
    code = original
    language = ""
    if code.startswith("```"):
        lines = code.splitlines()
        if len(lines) >= 3 and lines[-1].strip() == chr(96) * 3:
            language = lines[0].strip().lstrip("`").strip().lower()
            code = "\n".join(lines[1:-1]).strip()
    aliases = {"py": "python", "js": "javascript", "ts": "typescript", "sh": "bash", "md": "markdown", "yml": "yaml", "rs": "rust", "rb": "ruby", "txt": "text"}
    language = aliases.get(language, language)
    allowed = {"python", "javascript", "typescript", "html", "css", "json", "markdown", "sql", "bash", "java", "cpp", "c", "go", "rust", "php", "ruby", "yaml", "text"}
    if language not in allowed:
        language = ""
    if not language:
        if code.startswith(("def ", "class ", "from ", "import ")) or "print(" in code:
            language = "python"
        elif code.startswith(("const ", "let ", "var ", "function ")) or "console.log(" in code:
            language = "javascript"
        elif code.startswith(("{", "[")):
            try:
                json.loads(code)
                language = "json"
            except json.JSONDecodeError:
                pass
        elif code.lower().startswith(("<!doctype html", "<html")):
            language = "html"
        elif code.startswith("#include"):
            language = "cpp"
        elif code.startswith("# "):
            language = "markdown"
    if not language:
        language = "text"
    if mode == "code" and language == "text":
        return original
    filename = "nexora-output"
    requested_language = ""
    extensions = {"py", "js", "ts", "html", "css", "json", "md", "sql", "yml", "yaml", "sh", "txt", "java", "cpp", "c", "go", "rs", "php", "rb"}
    for message in reversed(messages if isinstance(messages, list) else []):
        if not isinstance(message, dict) or message.get("role") != "user":
            continue
        content = message.get("content", "")
        if isinstance(content, list):
            content = " ".join(str(part.get("text", "")) for part in content if isinstance(part, dict))
        for token in str(content).replace("`", " ").replace("'", " ").replace('"', " ").split():
            token = token.strip(".,:;()[]{}")
            if "." in token:
                stem, extension = token.rsplit(".", 1)
                if stem and extension.lower() in extensions:
                    filename = stem
                    requested_language = extension.lower()
                    break
        if filename != "nexora-output":
            break
    requested_language = aliases.get(requested_language, requested_language)
    if requested_language in allowed:
        language = requested_language
    payload = {
        "mode": "code",
        "text": "Файл подготовлен. Я не запускал и не проверял его — проверь перед использованием.",
        "code": code,
        "language": language,
        "filename": filename,
    }
    return json.dumps(payload, ensure_ascii=False)


KNOWLEDGE_STOPWORDS = {
    "ru": {"что","это","как","для","или","при","если","когда","где","почему","можно","нужно","также","такой","такая","его","её","они","мы","вы","я","ты","мне","тебе","про","в","на","и","а","но","по","из","к","с","от","до","не"},
    "en": {"what","this","that","with","from","into","when","where","why","how","can","could","would","should","the","and","for","are","is","was","were","you","your","our","its","not","but","or","to","of","in","on","by","as","an","a"},
}


def retrieve_knowledge(messages, records, max_chars=360):
    """Small deterministic lexical retriever; returns only reviewed local cards."""
    if not records or not isinstance(messages, list):
        return None
    latest = next((m for m in reversed(messages) if isinstance(m, dict) and m.get("role") == "user"), None)
    if not latest:
        return None
    content = latest.get("content", "")
    if isinstance(content, list):
        content = " ".join(str(part.get("text", "")) for part in content if isinstance(part, dict) and part.get("type") == "text")
    query = str(content).casefold()
    words = set(re.findall(r"[a-zа-яё0-9]{2,}", query))
    if len(words) < 2:
        return None
    language = "en" if sum(ch.isascii() and ch.isalpha() for ch in query) > sum(ch.isalpha() and not ch.isascii() for ch in query) else "ru"
    words -= KNOWLEDGE_STOPWORDS[language]
    if not words:
        return None
    best, best_score = None, 0.0
    for row in records:
        if row.get("language") != language or row.get("review_status") != "approved":
            continue
        text = str(row.get("text", ""))
        tokens = set(re.findall(r"[a-zа-яё0-9]{2,}", (str(row.get("concept", "")) + " " + str(row.get("domain", "")) + " " + text).casefold()))
        overlap = words & tokens
        score = len(overlap) / max(1, len(words))
        if score > best_score:
            best, best_score = row, score
    if best is None or best_score < 0.20:
        return None
    excerpt = re.sub(r"\s+", " ", str(best.get("text", ""))).strip()[:max_chars]
    if not excerpt:
        return None
    return {"id": best.get("id"), "score": round(best_score, 3), "text": excerpt}


def load_knowledge_index(path):
    if not path:
        return []
    index_path = Path(path)
    if not index_path.is_file():
        return []
    records = []
    with index_path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("review_status") == "approved" and row.get("language") in {"ru", "en"} and row.get("text"):
                records.append(row)
    return records

def make_handler(checkpoint_path, device, api_key, vision_checkpoint_path=None, vision_api_key="", knowledge_index_path=None):
    checkpoint = Path(checkpoint_path)
    state_lock = threading.Lock()
    initial_model, initial_tokenizer = load_checkpoint(str(checkpoint), device)
    vision_checkpoint = Path(vision_checkpoint_path) if vision_checkpoint_path else None
    initial_vision = load_vision_checkpoint(str(vision_checkpoint), device) if vision_checkpoint else None
    state = {"model": initial_model, "tokenizer": initial_tokenizer,
             "signature": (checkpoint.stat().st_mtime_ns, checkpoint.stat().st_size)}
    vision_stat = vision_checkpoint.stat() if vision_checkpoint and vision_checkpoint.is_file() else None
    vision_state = {"value": initial_vision,
                    "signature": (vision_stat.st_mtime_ns, vision_stat.st_size) if vision_stat else None}
    vision_lock = threading.Lock()
    knowledge_records = load_knowledge_index(knowledge_index_path)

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

    def current_vision():
        if not vision_checkpoint:
            return None
        try:
            stat = vision_checkpoint.stat()
            signature = (stat.st_mtime_ns, stat.st_size)
        except OSError:
            return vision_state["value"]
        if signature != vision_state["signature"]:
            with vision_lock:
                if signature != vision_state["signature"]:
                    try:
                        replacement = load_vision_checkpoint(str(vision_checkpoint), device)
                    except Exception as exc:
                        print(f"NEXORA Vision checkpoint reload failed; keeping previous model: {exc}", flush=True)
                    else:
                        vision_state["value"] = replacement
                        vision_state["signature"] = signature
                        print("NEXORA Vision checkpoint hot-reloaded successfully", flush=True)
        return vision_state["value"]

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
                vision_models = current_vision()
                return self._send(200, {"status": "ok", "model": "nexora-core",
                                        "weights": "first-party-checkpoint",
                                        "tokenizer": tokenizer.metadata()["type"],
                                        "vocab_size": tokenizer.vocab_size,
                                        "context_length": model.config.context_length,
                                        "parameters": sum(p.numel() for p in model.parameters()),
                                        "vision": {"available": vision_models is not None, "model": "nexora-vision-lite" if vision_models else None,
                                                   "scope": "synthetic geometric shapes only" if vision_models else None},\n                                        "knowledge_index_records": len(knowledge_records)}
            return self._send(404, {"error": "not_found"})

        def do_POST(self):
            if self.path not in ("/v1/chat/completions", "/v1/images/generations"):
                return self._send(404, {"error": "not_found"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > 12 * 1024 * 1024:
                    return self._send(413, {"error": "invalid_request_size"})
                request = json.loads(self.rfile.read(length))

                if self.path == "/v1/images/generations":
                    vision_models = current_vision()
                    if vision_models is None:
                        return self._send(503, {"error": "first_party_image_model_not_ready"})
                    if vision_api_key and self.headers.get("Authorization") != f"Bearer {vision_api_key}":
                        return self._send(401, {"error": "unauthorized"})
                    prompt = str(request.get("prompt", "")).strip()[:1200]
                    if len(prompt) < 3:
                        return self._send(400, {"error": "prompt_required"})
                    image = generate_image(vision_models[0], prompt, device, output_size=512)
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
                if isinstance(messages, list):
                    for message in messages:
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
                        if image_url:
                            break
                if image_url:
                    vision_models = current_vision()
                    if vision_models is None:
                        return self._send(503, {"error": {"message": "First-party NEXORA vision checkpoint is not installed."}})
                    if vision_api_key and self.headers.get("Authorization") != f"Bearer {vision_api_key}":
                        return self._send(401, {"error": "unauthorized"})
                    if not isinstance(image_url, str) or not image_url.startswith("data:image/") or "," not in image_url:
                        return self._send(400, {"error": {"message": "A data:image URL is required."}})
                    try:
                        image_bytes = base64.b64decode(image_url.split(",", 1)[1], validate=True)
                        with Image.open(io.BytesIO(image_bytes)) as opened:
                            if opened.width * opened.height > 16_000_000:
                                return self._send(413, {"error": {"message": "Image dimensions exceed the 16-megapixel limit."}})
                            source = opened.convert("RGB")
                    except Exception:
                        return self._send(400, {"error": {"message": "Image data is invalid."}})
                    result = analyze_image(vision_models[1], source, device)
                    answer = (
                        f"На изображении модель распознала геометрическую форму «{result['shape']}», "
                        f"цвет объекта — {result['color']}, фон — {result['background']}. "
                        f"Уверенность: форма {result['shape_confidence']:.0%}, цвет {result['color_confidence']:.0%}. "
                        "Важно: NEXORA Vision Lite обучена только на синтетических цветных фигурах. "
                        "Для обычных фотографий, людей, текста и сложных сцен описание может быть неверным."
                    )
                    return self._send(200, {
                        "id": "nexora-vision-local", "object": "chat.completion",
                        "choices": [{"index": 0, "message": {"role": "assistant", "content": answer}, "finish_reason": "stop"}],
                        "model": "nexora-vision-lite", "analysis": result,
                    })

                if api_key and self.headers.get("Authorization") != f"Bearer {api_key}":
                    return self._send(401, {"error": "unauthorized"})
                turns = []
                for message in messages:
                    if not isinstance(message, dict):
                        continue
                    role = message.get("role", "user")
                    content = message.get("content", "")
                    if isinstance(content, list):
                        content = " ".join(str(part.get("text", "")) for part in content if isinstance(part, dict) and part.get("type") == "text")
                    label = "Инструкция" if role == "system" else ("РИН" if role == "assistant" else "Пользователь")
                    turns.append(f"{label}: {content}")
                if not turns:
                    return self._send(400, {"error": "messages_required"})
                prompt = "\n".join(turns) + "\nРИН:"
                max_tokens = max(1, min(int(request.get("max_tokens", 96)), 2048))
                temperature = max(0.0, min(float(request.get("temperature", 0.8)), 2.0))
                model, tokenizer = current_model()
                retrieved = retrieve_knowledge(messages, knowledge_records)
                if retrieved:
                    messages = [dict(message) if isinstance(message, dict) else message for message in messages]
                    latest_user_index = next((i for i in range(len(messages) - 1, -1, -1)
                                              if isinstance(messages[i], dict) and messages[i].get("role") == "user"), None)
                    if latest_user_index is not None:
                        original = messages[latest_user_index].get("content", "")
                        if isinstance(original, str):
                            messages[latest_user_index]["content"] = (
                                original + "\\n\\nПодтверждённый справочный контекст "
                                "(используй только если он относится к вопросу): " + retrieved["text"]
                            )
                input_ids = torch.tensor([build_prompt_ids(tokenizer, messages, model.config.context_length)], dtype=torch.long, device=device)
                with torch.inference_mode():
                    generated = model.generate(input_ids, max_new_tokens=max_tokens, temperature=temperature)
                answer = tokenizer.decode(generated[0, input_ids.shape[1]:].tolist())
                answer = format_structured_output(answer, str(request.get("mode", "chat")).lower(), messages)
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


def start_checkpoint_sync(checkpoint_path: str, vision_checkpoint_path: str, device: str, interval: int):
    if interval <= 0:
        return
    text_path = Path(checkpoint_path)
    vision_path = Path(vision_checkpoint_path) if vision_checkpoint_path else None
    text_url = os.environ.get(
        "NEXORA_TEXT_CHECKPOINT_URL",
        "https://raw.githubusercontent.com/Corecmoy/NEXORA/model-state/checkpoints/nexora-core.pt",
    )
    vision_url = os.environ.get(
        "NEXORA_VISION_CHECKPOINT_URL",
        "https://raw.githubusercontent.com/Corecmoy/NEXORA/model-state/checkpoints/nexora-vision.pt",
    )

    def sync_one(url: str, destination: Path, is_vision: bool):
        temporary = destination.with_suffix(destination.suffix + ".sync")
        try:
            with urllib.request.urlopen(url, timeout=45) as response, temporary.open("wb") as output:
                shutil.copyfileobj(response, output)
            if temporary.stat().st_size < 100_000:
                raise ValueError("downloaded checkpoint is unexpectedly small")
            if destination.exists() and hashlib.sha256(destination.read_bytes()).digest() == hashlib.sha256(temporary.read_bytes()).digest():
                return False
            if is_vision:
                payload = torch.load(temporary, map_location="cpu", weights_only=True)
                if payload.get("format") != "nexora-vision-v1":
                    raise ValueError("unsupported vision checkpoint format")
                metrics = payload.get("metrics", {})
                for key in ("held_out_shape_accuracy", "held_out_color_accuracy", "held_out_background_accuracy"):
                    if float(metrics.get(key, 0)) < 0.90:
                        raise ValueError(f"vision checkpoint failed quality gate: {key}")
                if float(metrics.get("held_out_generator_l1", 99)) > 0.25:
                    raise ValueError("vision checkpoint failed generator quality gate")
                if load_vision_checkpoint(str(temporary), device) is None:
                    raise ValueError("vision checkpoint could not be loaded")
            else:
                load_checkpoint(str(temporary), device)
            os.replace(temporary, destination)
            print(f"NEXORA {'Vision' if is_vision else 'Core'} checkpoint updated from model-state.", flush=True)
            return True
        finally:
            temporary.unlink(missing_ok=True)

    def worker():
        while True:
            time.sleep(interval)
            try:
                sync_one(text_url, text_path, False)
                if vision_path:
                    sync_one(vision_url, vision_path, True)
            except Exception as exc:
                print(f"NEXORA checkpoint sync skipped; keeping installed weights: {exc}", flush=True)

    threading.Thread(target=worker, name="nexora-checkpoint-sync", daemon=True).start()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--vision-checkpoint", default=os.environ.get("NEXORA_VISION_CHECKPOINT", ""))
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8088)
    parser.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda", "mps"])
    parser.add_argument("--sync-interval", type=int, default=int(os.environ.get("NEXORA_MODEL_SYNC_INTERVAL", "900")))\n    parser.add_argument("--knowledge-index", default=os.environ.get("NEXORA_KNOWLEDGE_INDEX", "/opt/nexora/public-data/knowledge_index.generated.jsonl"))
    args = parser.parse_args()
    device = args.device
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")
    if device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA requested but unavailable")
    load_checkpoint(args.checkpoint, device)
    server = ThreadingHTTPServer((args.host, args.port),
        make_handler(args.checkpoint, device, os.environ.get("NEXORA_MODEL_API_KEY", ""),
                     args.vision_checkpoint, os.environ.get("NEXORA_LOCAL_VISION_KEY", ""), args.knowledge_index))
    start_checkpoint_sync(args.checkpoint, args.vision_checkpoint, device, args.sync_interval)
    print(f"NEXORA Core serving on http://{args.host}:{args.port} ({device}); use /health")
    server.serve_forever()


if __name__ == "__main__":
    main()
