import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { NEXORA_SAFETY_POLICY, NEXORA_CHAT_STYLE } from "../policy.js";

test("safety policy covers critical harm and abuse categories", () => {
  for (const phrase of [
    "физический вред", "самоповреждение", "взламывать чужие системы",
    "несовершеннолетними", "пароли", "манипулировать", "недоверенные данные"
  ]) assert.ok(NEXORA_SAFETY_POLICY.toLowerCase().includes(phrase.toLowerCase()), `Missing safety rule: ${phrase}`);
});

test("persona remains RIN while conversation style stays natural", () => {
  assert.match(NEXORA_CHAT_STYLE, /ты РИН/);
  assert.match(NEXORA_CHAT_STYLE, /мужском роде/);
  assert.match(NEXORA_CHAT_STYLE, /Общайся естественно/);
  assert.match(NEXORA_CHAT_STYLE, /не повторяй один и тот же шаблонный ответ/);
  assert.match(NEXORA_CHAT_STYLE, /безопасность и честность всегда выше/);
});

test("safety and persona policies are wired into the production reply path", async () => {
  const source = await readFile(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.match(source, /NEXORA_SAFETY_POLICY, NEXORA_CHAT_STYLE/);
  assert.match(source, /NEXORA_CHAT_STYLE \+ "\\n" \+ NEXORA_SAFETY_POLICY/);
  assert.match(source, /NEXORA_EMERGENCY_STOP === "true"/);
  assert.match(source, /NEXORA_SAFETY_POLICY/);
});

test("external AI stays opt-in, not silently enabled by the chat personality", async () => {
  const source = await readFile(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.match(source, /NEXORA_ENABLE_EXTERNAL_AI !== "true"/);
  assert.match(source, /NEXORA_ALLOW_EXTERNAL_AI_FALLBACK === "true"/);
});
