# Build a CPU-only llama.cpp server in a separate stage.
FROM debian:bookworm-slim AS llama-build
ARG LLAMA_CPP_TAG=b5600
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential cmake git ca-certificates libcurl4-openssl-dev \
    && rm -rf /var/lib/apt/lists/*
RUN git clone --depth 1 --branch ${LLAMA_CPP_TAG} https://github.com/ggml-org/llama.cpp /src/llama.cpp \
    && cmake -S /src/llama.cpp -B /src/llama.cpp/build \
       -DCMAKE_BUILD_TYPE=Release \
       -DGGML_NATIVE=OFF \
       -DGGML_OPENMP=ON \
       -DGGML_CUDA=OFF \
       -DLLAMA_BUILD_SERVER=ON \
       -DLLAMA_BUILD_TESTS=OFF \
       -DLLAMA_BUILD_EXAMPLES=ON \
       -DLLAMA_CURL=OFF \
    && cmake --build /src/llama.cpp/build --target llama-server -j2
RUN mkdir -p /runtime-libs \
    && find /src/llama.cpp/build -type f -name 'lib*.so*' -print | while IFS= read -r lib; do cp -a "$lib" /runtime-libs/; done \
    && test -n "$(find /runtime-libs -name 'libllama.so*' -print -quit)"

# The model is baked into this same Render service image; no remote inference API is used.
FROM node:22-bookworm-slim
ENV NODE_ENV=production \
    NEXORA_QWEN_MODEL_PATH=/opt/models/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf \
    NEXORA_QWEN_MODEL_NAME=qwen2.5-0.5b-instruct \
    NEXORA_LLAMA_CONTEXT=5120 \
    NEXORA_LLAMA_THREADS=1 \
    LD_LIBRARY_PATH=/usr/local/lib
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl libcurl4 libgomp1 libstdc++6 \
    && rm -rf /var/lib/apt/lists/*
COPY --from=llama-build /src/llama.cpp/build/bin/llama-server /usr/local/bin/llama-server
# Copy the shared runtime libraries collected in the builder stage.
COPY --from=llama-build /runtime-libs/ /usr/local/lib/
RUN ldconfig \
    && mkdir -p /opt/models \
    && curl -L --fail --retry 5 --retry-delay 2 \
       "https://huggingface.co/second-state/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf?download=true" \
       -o /opt/models/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf \
    && echo "f4367efbfe662893372a747982d7fdfcf03907780efbc56ce85405fdd69a7236  /opt/models/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf" | sha256sum -c - \
    && ldd /usr/local/bin/llama-server \
    && if ldd /usr/local/bin/llama-server | grep -q "not found"; then echo "Missing llama.cpp runtime dependency" >&2; exit 1; fi
COPY package*.json ./
RUN npm install --omit=dev
COPY . .
EXPOSE 3000
CMD ["sh", "/app/start.sh"]
