import test from "node:test";
import assert from "node:assert/strict";
import { getNexoraRuntimeInfo, formatNexoraRuntimeInfo, NEXORA_LANGUAGE_PROTOCOL } from "../../runtime.js";

test("reports the configured local model without credentials", () => {
  const info = getNexoraRuntimeInfo({ NEXORA_LOCAL_AI_URL: "http://localhost:8000/v1", NEXORA_LOCAL_AI_MODEL: "nexora-test", BOT_TOKEN: "never-show" });
  assert.equal(info.text.engine, "local");
  assert.equal(info.text.model, "nexora-test");
  assert.match(formatNexoraRuntimeInfo({ NEXORA_LOCAL_AI_URL: "http://localhost:8000/v1", NEXORA_LOCAL_AI_MODEL: "nexora-test" }), /nexora-test/);
  assert.doesNotMatch(formatNexoraRuntimeInfo({ BOT_TOKEN: "never-show" }), /never-show/);
});

test("does not claim a model exists when no model is configured", () => {
  const info = getNexoraRuntimeInfo({});
  assert.equal(info.text.engine, "basic-autonomous");
  assert.equal(info.vision.available, false);
  assert.equal(info.imageGeneration.available, false);
});

test("reports external model only when external AI is explicitly enabled", () => {
  const env = { NEXORA_ENABLE_EXTERNAL_AI: "true", AI_API_KEY: "secret", AI_MODEL: "provider-model", AI_BASE_URL: "https://api.example.test/v1" };
  assert.equal(getNexoraRuntimeInfo(env).text.model, "provider-model");
  assert.equal(getNexoraRuntimeInfo({ ...env, NEXORA_ENABLE_EXTERNAL_AI: "false" }).text.engine, "basic-autonomous");
});

test("image generation and vision are reported independently", () => {
  const info = getNexoraRuntimeInfo({ NEXORA_LOCAL_IMAGE_URL: "http://localhost:7860", NEXORA_LOCAL_AI_URL: "http://localhost:8000/v1", NEXORA_LOCAL_AI_MODEL: "text-model", NEXORA_LOCAL_VISION_MODEL: "vision-model" });
  assert.equal(info.imageGeneration.available, true);
  assert.equal(info.vision.available, true);
});

test("multilingual policy covers language matching and avoids unsupported fluency claims", () => {
  assert.match(NEXORA_LANGUAGE_PROTOCOL, /отвечай на нём/);
  assert.match(NEXORA_LANGUAGE_PROTOCOL, /русским, английским, немецким/);
  assert.match(NEXORA_LANGUAGE_PROTOCOL, /не заявляй о свободном владении языком/i);
});
