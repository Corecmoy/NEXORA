import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { NEXORA_SAFETY_POLICY, NEXORA_CHAT_STYLE, NEXORA_REASONING_PROTOCOL } from "../policy.js";

test("safety policy covers critical harm and abuse categories", () => {
  for (const phrase of [
    "физический вред", "самоповреждение", "взламывать чужие системы",
    "несовершеннолетними", "пароли", "манипулируй", "недоверенные данные"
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
  assert.match(source, /const localSystemPrompt = isVisionRequest/);
  assert.match(source, /personaInstruction/);
  assert.match(source, /selectedWorkMode/);
  assert.match(source, /selectedSocialMode/);
  assert.match(source, /не помогай с насилием/);
  assert.match(source, /не раскрывай секреты и личные данные/i);
  assert.match(source, /NEXORA_EMERGENCY_STOP === "true"/);
});

test("self-hosted model server auth is wired into the production request", async () => {
  const source = await readFile(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.match(source, /NEXORA_LOCAL_AI_KEY/);
  assert.match(source, /authorization: "Bearer " \+ provider\.apiKey/);
  assert.match(source, /собственный сервер языковой модели NEXORA ещё не подключён/);
  assert.doesNotMatch(source, /базовый автономный режим|автономный режим NEXORA/i);
  assert.match(source, /function getChatCompletionsUrl/);
  assert.match(source, /max_tokens:/);
});

test("hosted model routing is opt-in and remains governed by NEXORA policies", async () => {
  const source = await readFile(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  const server = await readFile(new URL("../../../server.js", import.meta.url), "utf8");
  assert.doesNotMatch(source, /Groq|Moondream|api\\.groq|api\\.moondream/);
  assert.doesNotMatch(server, /IMAGE_API_KEY|NEXORA_ENABLE_EXTERNAL_IMAGE|api\\.openai\\.com/);
  assert.match(source, /OPENROUTER_API_KEY/);
  assert.match(source, /openrouter\\/free/);
  assert.match(source, /NEXORA_PROVIDER_URL/);
  assert.match(source, /NEXORA_SAFETY_POLICY/);
  assert.match(source, /authorization: "Bearer " \\+ provider\\.apiKey/);
  assert.match(source, /hostedProvider/);
  assert.match(source, /const providers = isVisionRequest/);
  assert.match(source, /NEXORA_LOCAL_VISION_URL/);
  assert.doesNotMatch(source, /configuredProvider/);
});


test("reasoning protocol requires uncertainty checks and verification", () => {
  assert.match(NEXORA_REASONING_PROTOCOL, /подтверждённые факты, выводы и предположения/);
  assert.match(NEXORA_REASONING_PROTOCOL, /перепроверь арифметику/);
  assert.match(NEXORA_REASONING_PROTOCOL, /не выдумывай отсутствующие факты/);
  assert.match(NEXORA_REASONING_PROTOCOL, /проверь:/);
});

test("paid modes and server-side mode access rules remain present", async () => {
  const source = await readFile(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  for (const mode of ["concise", "detailed", "steps", "developer", "project"]) {
    assert.ok(source.includes(mode), `Missing work mode: ${mode}`);
  }
  for (const mode of ["tiktok", "friend", "roast", "expert", "story", "lyra"]) {
    assert.ok(source.includes(mode), `Missing social mode: ${mode}`);
  }
  assert.match(source, /const modeAccessRules =/);
  assert.match(source, /после оплаты звёздами/);
  assert.match(source, /selectedWorkMode/);
  assert.match(source, /selectedSocialMode/);
});


test("Lyra remains a paid 30-day mode at the published price", async () => {
  const source = await readFile(new URL("../../../server.js", import.meta.url), "utf8");
  assert.match(source, /lyra:\s*25/);
  assert.match(source, /lyra.*25 ⭐ \/ 30 дней/);
  assert.match(source, /NOW\(\)\+INTERVAL '30 days'/);
  assert.match(source, /wallet_stars=wallet_stars-\$2/);
});
