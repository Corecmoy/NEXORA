FROM node:22-bookworm-slim
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-venv ca-certificates curl libgomp1 \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m venv /opt/nexora-venv
ENV PATH="/opt/nexora-venv/bin:${PATH}" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    OMP_NUM_THREADS=1 \
    MKL_NUM_THREADS=1 \
    OPENBLAS_NUM_THREADS=1 \
    NEXORA_MODEL_SYNC_INTERVAL=900 \
    NEXORA_LOCAL_AI_URL=http://127.0.0.1:8088 \
    NEXORA_LOCAL_AI_MODEL=nexora-core \
    NEXORA_LOCAL_VISION_URL=http://127.0.0.1:8088 \
    NEXORA_LOCAL_VISION_MODEL=nexora-vision-lite \
    NEXORA_LOCAL_IMAGE_URL=http://127.0.0.1:8088

COPY NEXORA-AI/own-model/requirements.txt /tmp/nexora-requirements.txt
RUN pip install --no-cache-dir --upgrade pip setuptools wheel \
    && pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch==2.4.1 \
    && pip install --no-cache-dir "numpy>=1.26,<3" "Pillow>=10,<13"

COPY package*.json ./
RUN npm install --omit=dev
COPY . .

RUN mkdir -p /app/checkpoints \
    && python - <<'PY'
from pathlib import Path
import sys
import urllib.request
sys.path.insert(0, "/app/NEXORA-AI/own-model")
from serve import load_checkpoint, load_vision_checkpoint

root = Path("/app/checkpoints")
sources = {
    "nexora-core.pt": "https://raw.githubusercontent.com/Corecmoy/NEXORA/model-state/checkpoints/nexora-core.pt",
    "nexora-vision.pt": "https://raw.githubusercontent.com/Corecmoy/NEXORA/model-state/checkpoints/nexora-vision.pt",
}
for name, url in sources.items():
    target = root / name
    with urllib.request.urlopen(url, timeout=60) as response, target.open("wb") as output:
        output.write(response.read())
    if target.stat().st_size < 100_000:
        raise RuntimeError(f"Incomplete checkpoint: {name}")
load_checkpoint(str(root / "nexora-core.pt"), "cpu")
if load_vision_checkpoint(str(root / "nexora-vision.pt"), "cpu") is None:
    raise RuntimeError("NEXORA Vision Lite checkpoint did not load")
print("Validated first-party text and geometric Vision Lite checkpoints.")
PY
RUN chmod +x /app/start.sh
EXPOSE 3000
CMD ["/app/start.sh"]
