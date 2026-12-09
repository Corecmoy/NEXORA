export function loadLocalModelConfig(env = process.env) {
  const port = Number(env.NEXORA_LLAMA_PORT || 8081);
  const contextSize = Math.max(1024, Math.min(5120, Number(env.NEXORA_LLAMA_CONTEXT || 5120)));
  const threads = Math.max(1, Math.min(2, Number(env.NEXORA_LLAMA_THREADS || 1)));
  return {
    modelPath: env.NEXORA_QWEN_MODEL_PATH || "/opt/models/Qwen3-0.6B-Q2_K.gguf",
    modelName: env.NEXORA_QWEN_MODEL_NAME || "qwen3-0.6b",
    host: "127.0.0.1",
    port: Number.isInteger(port) && port > 0 && port < 65536 ? port : 8081,
    contextSize: Number.isFinite(contextSize) ? contextSize : 5120,
    threads: Number.isFinite(threads) ? threads : 1
  };
}

export function buildLlamaServerArgs(config) {
  return [
    "--model", config.modelPath,
    "--alias", config.modelName,
    "--host", config.host,
    "--port", String(config.port),
    "--ctx-size", String(config.contextSize),
    "--threads", String(config.threads),
    "--threads-batch", String(config.threads),
    "--parallel", "1",
    "--batch-size", "32",
    "--ubatch-size", "32",
    "--n-gpu-layers", "0",
    "--reasoning-budget", "0",
    "--cache-type-k", "q4_0",
    "--cache-type-v", "q4_0",
    "--flash-attn", "on",
    "--no-webui"
  ];
}

export function buildBotEnvironment(parentEnv = process.env, config = loadLocalModelConfig(parentEnv)) {
  return {
    ...parentEnv,
    AI_BASE_URL: "",
    AI_MODEL: "",
    AI_API_KEY: "",
    NEXORA_LOCAL_AI_URL: `http://${config.host}:${config.port}/v1`,
    NEXORA_LOCAL_AI_MODEL: config.modelName,
    NEXORA_LOCAL_AI_KEY: "",
    NEXORA_FORCE_LOCAL_MODEL: "true",
    NEXORA_QWEN_MODEL_NAME: config.modelName
  };
}
