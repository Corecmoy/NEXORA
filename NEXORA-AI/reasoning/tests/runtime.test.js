import test from "node:test";
import assert from "node:assert/strict";
import { getNexoraRuntimeInfo, formatNexoraRuntimeInfo, NEXORA_LANGUAGE_PROTOCOL } from "../../runtime.js";

test("reports the configured local model without credentials", () => {
  const info = getNexoraRuntimeInfo({ NEXORA_LOCAL_AI_URL: "http://localhost:8000/v1", NEXORA_LOCAL_AI_MODEL: "nexora-test", BOT_TOKEN: "never-show" });
  assert.equal(info.text.engine, "self-hosted");
  assert.equal(info.text.model, "nexora-test");
  assert.match(formatNexoraRuntimeInfo({ NEXORA_LOCAL_AI_URL: "http://localhost:8000/v1", NEXORA_LOCAL_AI_MODEL: "nexora-test" }), /nexora-test/);
  assert.doesNotMatch(formatNexoraRuntimeInfo({ BOT_TOKEN: "never-show" }), /never-show/);
});

test("reports the hosted OpenRouter model without exposing its key", () => {
  const env = { OPENROUTER_API_KEY: "private-test-key" };
  const info = getNexoraRuntimeInfo(env);
  assert.equal(info.text.engine, "hosted");
  assert.equal(info.text.provider, "OpenRouter");
  assert.equal(info.text.model, "openrouter/free");
  const description = formatNexoraRuntimeInfo(env);
  assert.match(description, /OpenRouter/);
  assert.match(description, /openrouter\\/free/);
  assert.doesNotMatch(description, /private-test-key/);
});

test("does not claim a model exists when no model is configured", () => {
  const info = getNexoraRuntimeInfo({});
  assert.equal(info.text.engine, "not-configured");
  assert.equal(info.vision.available, false);
  assert.equal(info.imageGeneration.available, false);
});

test("ignores external provider credentials and flags", () => {
  const env = { NEXORA_ENABLE_EXTERNAL_AI: "true", AI_API_KEY: "secret", AI_MODEL: "provider-model" };
  const info = getNexoraRuntimeInfo(env);
  assert.equal(info.text.engine, "not-configured");
  assert.doesNotMatch(formatNexoraRuntimeInfo(env), /provider-model|secret/);
});

test("vision and image generation require their own first-party endpoints", () => {
  const info = getNexoraRuntimeInfo({
    NEXORA_LOCAL_IMAGE_URL: "http://localhost:8089/v1",
    NEXORA_LOCAL_AI_URL: "http://localhost:8000/v1",
    NEXORA_LOCAL_AI_MODEL: "text-model",
    NEXORA_LOCAL_VISION_MODEL: "vision-model"
  });
  assert.equal(info.imageGeneration.available, true);
  assert.equal(info.vision.available, false);
  const visionReady = getNexoraRuntimeInfo({
    NEXORA_LOCAL_VISION_URL: "http://localhost:8089/v1",
    NEXORA_LOCAL_VISION_MODEL: "nexora-vision-lite"
  });
  assert.equal(visionReady.vision.available, true);
  assert.equal(visionReady.imageGeneration.available, true);
});

test("multilingual policy covers language matching and avoids unsupported fluency claims", () => {
  assert.match(NEXORA_LANGUAGE_PROTOCOL, /отвечай на языке последнего сообщения/i);
  assert.match(NEXORA_LANGUAGE_PROTOCOL, /переключай язык/i);
  assert.match(NEXORA_LANGUAGE_PROTOCOL, /не заявляй о свободном владении языком/i);
});
