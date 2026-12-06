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
    && pip install --no-cache-dir "psycopg[binary]>=3.2,<4"

COPY NEXORA-AI/own-model/ ./

# Download and curate the licensed Russian OASST1 conversation subset at build time.
RUN python import_oasst1.py --out /opt/nexora/public-data

# Build a tiny first-party bootstrap checkpoint so the service can start before
# the reviewed training corpus exists. This is a smoke-test model, not a capable assistant.
RUN python train.py --data data/bootstrap_ru.txt --out /opt/nexora/bootstrap.pt \
    --steps 20 --batch-size 4 --context 128 --width 32 --layers 2 --heads 4 \
    --eval-every 10 --device cpu

COPY NEXORA-AI/own-model/render-start.sh /usr/local/bin/render-start
RUN chmod +x /usr/local/bin/render-start

EXPOSE 8088
CMD ["render-start"]
