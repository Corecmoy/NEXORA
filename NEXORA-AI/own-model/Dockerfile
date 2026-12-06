FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    OMP_NUM_THREADS=1 \
    MKL_NUM_THREADS=1

WORKDIR /opt/nexora

RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY NEXORA-AI/own-model/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu "torch>=2.2,<3" \
    && pip install --no-cache-dir "psycopg[binary]>=3.2,<4" "numpy>=1.26,<3" "Pillow>=10,<13"

COPY NEXORA-AI/own-model/ ./

# Download and curate the licensed Russian OASST1 conversation subset at build time.
ARG NEXORA_SKIP_CORPUS_IMPORT=0
RUN if [ "$NEXORA_SKIP_CORPUS_IMPORT" = "1" ]; then mkdir -p /opt/nexora/public-data; else python import_oasst1.py --out /opt/nexora/public-data; fi

ARG NEXORA_BUILD_TRAIN_STEPS=1000

# Reuse the accepted first-party text checkpoint when it exists; otherwise bootstrap from the reviewed corpus.
RUN python - <<'PY'
from pathlib import Path
import os, subprocess, sys, urllib.request, torch
from model import ModelConfig, NexoraCore, tokenizer_from_metadata
checkpoint = Path("/opt/nexora/bootstrap.pt")
url = "https://raw.githubusercontent.com/Corecmoy/NEXORA/model-state/checkpoints/nexora-core.pt"
try:
    urllib.request.urlretrieve(url, checkpoint)
    payload = torch.load(checkpoint, map_location="cpu", weights_only=True)
    assert payload.get("format") == "nexora-core-v1"
    config = ModelConfig(**payload["model_config"])
    tokenizer = tokenizer_from_metadata(payload.get("tokenizer", {}))
    assert tokenizer.vocab_size == config.vocab_size
    model = NexoraCore(config)
    model.load_state_dict(payload["model_state_dict"])
    print("Using accepted first-party NEXORA Core checkpoint from model-state.")
except Exception as error:
    checkpoint.unlink(missing_ok=True)
    print("No compatible accepted text checkpoint; training a fresh bootstrap:", error)
    subprocess.run([
        sys.executable, "train.py", "--data", "/opt/nexora/public-data/train.jsonl",
        "--validation-data", "/opt/nexora/public-data/validation.jsonl",
        "--out", str(checkpoint), "--steps", str(int(os.environ.get("NEXORA_BUILD_TRAIN_STEPS", "1000"))),
        "--batch-size", "4", "--context", "256", "--width", "32",
        "--layers", "2", "--heads", "4", "--tokenizer-vocab-size", "1024",
        "--eval-every", "200", "--device", "cpu",
    ], check=True)
PY

RUN if [ "$NEXORA_SKIP_CORPUS_IMPORT" = "1" ]; then \
      printf '%s\n' '{"status":"skipped","reason":"CI build uses the separately validated corpus"}' > /opt/nexora/bootstrap-evaluation.json; \
    else \
      python evaluate.py --checkpoint /opt/nexora/bootstrap.pt \
        --data /opt/nexora/public-data/test.jsonl \
        --out /opt/nexora/bootstrap-evaluation.json --device cpu --max-windows 200; \
    fi

ARG NEXORA_BUILD_VISION_SMOKE=0

# CI and production reuse the accepted quality-gated checkpoint; optional smoke mode is available for local wiring tests.
RUN NEXORA_BUILD_VISION_SMOKE="$NEXORA_BUILD_VISION_SMOKE" python - <<'PY'
from pathlib import Path
import os, subprocess, sys, urllib.request, torch
from vision_model import ConditionedShapeGenerator, ShapeVisionClassifier

checkpoint = Path("/opt/nexora/nexora-vision.pt")
smoke = os.environ.get("NEXORA_BUILD_VISION_SMOKE") == "1"
if smoke:
    subprocess.run([
        sys.executable, "train_vision.py", "--out", str(checkpoint),
        "--samples", "1000", "--classifier-epochs", "1", "--generator-epochs", "1",
        "--batch-size", "64", "--threads", "1", "--min-classifier-accuracy", "0",
        "--max-generator-l1", "2.0", "--device", "cpu",
    ], check=True)
else:
    url = "https://raw.githubusercontent.com/Corecmoy/NEXORA/model-state/checkpoints/nexora-vision.pt"
    try:
        urllib.request.urlretrieve(url, checkpoint)
        payload = torch.load(checkpoint, map_location="cpu", weights_only=True)
        assert payload.get("format") == "nexora-vision-v1"
        metrics = payload.get("metrics", {})
        assert min(metrics[k] for k in ("held_out_shape_accuracy", "held_out_color_accuracy", "held_out_background_accuracy")) >= 0.90
        assert metrics["held_out_generator_l1"] <= 0.25
        ConditionedShapeGenerator().load_state_dict(payload["generator_state_dict"])
        ShapeVisionClassifier().load_state_dict(payload["classifier_state_dict"])
        print("Using accepted first-party Vision Lite checkpoint from model-state.")
    except Exception as error:
        checkpoint.unlink(missing_ok=True)
        print("No compatible accepted Vision Lite checkpoint; training a new one:", error)
        subprocess.run([
            sys.executable, "train_vision.py", "--out", str(checkpoint),
            "--samples", "12000", "--epochs", "8", "--classifier-epochs", "16",
            "--generator-epochs", "8", "--batch-size", "64", "--threads", "1", "--device", "cpu",
        ], check=True)
PY

COPY NEXORA-AI/own-model/render-start.sh /usr/local/bin/render-start
RUN chmod +x /usr/local/bin/render-start

EXPOSE 8088
CMD ["render-start"]
