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

# Train separate first-party geometric image-analysis and image-generation models from scratch.
RUN python train_vision.py --out /opt/nexora/nexora-vision.pt \
    --samples 12000 --epochs 8 --batch-size 64 --threads 1 --device cpu

COPY NEXORA-AI/own-model/render-start.sh /usr/local/bin/render-start
RUN chmod +x /usr/local/bin/render-start

EXPOSE 8088
CMD ["render-start"]
