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
RUN python import_oasst1.py --out /opt/nexora/public-data

ARG NEXORA_BUILD_TRAIN_STEPS=1000

# Train the first tiny checkpoint from the curated public corpus during image build.
# Background fine-tuning continues separately after the inference server starts.
RUN python train.py --data /opt/nexora/public-data/train.jsonl \
    --validation-data /opt/nexora/public-data/validation.jsonl \
    --out /opt/nexora/bootstrap.pt --steps ${NEXORA_BUILD_TRAIN_STEPS} --batch-size 4 \
    --context 256 --width 32 --layers 2 --heads 4 \
    --tokenizer-vocab-size 1024 --eval-every 200 --device cpu \
    && python evaluate.py --checkpoint /opt/nexora/bootstrap.pt \
       --data /opt/nexora/public-data/test.jsonl \
       --out /opt/nexora/bootstrap-evaluation.json --device cpu

# Reuse the accepted first-party Vision Lite checkpoint when available; otherwise train it from scratch.
RUN python - <<'PY'
from pathlib import Path
import subprocess, sys, urllib.request, torch
from vision_model import ConditionedShapeGenerator, ShapeVisionClassifier
checkpoint = Path("/opt/nexora/nexora-vision.pt")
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
        "--samples", "12000", "--epochs", "8", "--batch-size", "64",
        "--threads", "1", "--device", "cpu",
    ], check=True)
PY

COPY NEXORA-AI/own-model/render-start.sh /usr/local/bin/render-start
RUN chmod +x /usr/local/bin/render-start

EXPOSE 8088
CMD ["render-start"]
