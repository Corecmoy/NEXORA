import test from "node:test";
import assert from "node:assert/strict";
import { loadLocalModelConfig, buildLlamaServerArgs, buildBotEnvironment } from "../../model-server/config.js";

test("local Qwen3 configuration defaults to the bundled GGUF model and loopback endpoint", () => {
  const config = loadLocalModelConfig({});
  assert.equal(config.modelPath, "/opt/models/Qwen3-0.6B-Q2_K.gguf");
  assert.equal(config.modelName, "qwen3-0.6b");
  assert.equal(config.host, "127.0.0.1");
  assert.equal(config.port, 8081);
  assert.equal(config.contextSize, 5120);
  assert.equal(config.threads, 1);
});

test("llama.cpp starts CPU-only with expanded bounded context and one parallel slot", () => {
  const config = loadLocalModelConfig({});
  const args = buildLlamaServerArgs(config);
  assert.deepEqual(args.slice(0, 2), ["--model", config.modelPath]);
  assert.ok(args.includes("--alias") && args[args.indexOf("--alias") + 1] === config.modelName);
  assert.ok(args.includes("--n-gpu-layers") && args[args.indexOf("--n-gpu-layers") + 1] === "0");
  assert.ok(args.includes("--ctx-size") && args[args.indexOf("--ctx-size") + 1] === "5120");
  assert.ok(args.includes("--parallel") && args[args.indexOf("--parallel") + 1] === "1");
  assert.ok(args.includes("--reasoning-budget"));
  assert.equal(args[args.indexOf("--reasoning-budget") + 1], "0");
  assert.ok(args.includes("--cache-type-k"));
  assert.equal(args[args.indexOf("--cache-type-k") + 1], "q4_0");
  assert.ok(args.includes("--cache-type-v"));
  assert.equal(args[args.indexOf("--cache-type-v") + 1], "q4_0");
  const flashAttentionIndex = args.indexOf("--flash-attn");
  assert.notEqual(flashAttentionIndex, -1);
  assert.equal(args[flashAttentionIndex + 1], "--no-webui");
});

test("bot environment routes inference to the local Qwen3 server, not a remote provider", () => {
  const config = loadLocalModelConfig({});
  const env = buildBotEnvironment({}, config);
  assert.equal(env.NEXORA_LOCAL_AI_URL, "http://127.0.0.1:8081/v1");
  assert.equal(env.NEXORA_LOCAL_AI_MODEL, "qwen3-0.6b");
  assert.equal(env.NEXORA_FORCE_LOCAL_MODEL, "true");
  assert.equal(env.AI_BASE_URL, "");
  assert.equal(env.AI_MODEL, "");
  assert.equal(env.AI_API_KEY, "");
});
