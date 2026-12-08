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
  assert.match(NEXORA_CHAT_STYLE, /Общайся как живой собеседник/);
  assert.match(NEXORA_CHAT_STYLE, /не повторяй один и тот же шаблонный ответ/);
  assert.match(NEXORA_CHAT_STYLE, /безопасность и честность всегда выше/);
});

test("safety and persona policies are wired into the production reply path", async () => {
  const source = await readFile(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.ok(source.includes("const localSystemPrompt = ["));
  assert.ok(source.includes("NEXORA_SAFETY_POLICY"));
  assert.ok(source.includes("NEXORA_CHAT_STYLE"));
  assert.ok(source.includes("NEXORA_REASONING_PROTOCOL"));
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
  assert.ok(source.includes('authorization: "Bearer " + apiKey'));
  assert.ok(source.includes("Собственная языковая модель NEXORA пока не подключена"));
  assert.doesNotMatch(source, /базовый автономный режим|автономный режим NEXORA/i);
  assert.match(source, /function getChatCompletionsUrl/);
  assert.match(source, /max_tokens:/);
});

test("RIN production path is text-only and uses one configured completion endpoint", async () => {
  const source = await readFile(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  const runtime = await readFile(new URL("../../runtime.js", import.meta.url), "utf8");
  assert.doesNotMatch(source, /OPENROUTER_API_KEY|NEXORA_PROVIDER_URL|hostedProvider/);
  assert.equal(source.includes("openrouter/free"), false);
  assert.match(source, /NEXORA_SAFETY_POLICY/);
  assert.match(source, /NEXORA_CHAT_STYLE/);
  assert.match(source, /NEXORA_REASONING_PROTOCOL/);
  assert.ok(source.includes("const endpoint = getChatCompletionsUrl(base)"));
  assert.doesNotMatch(source, /isVisionRequest|localVisionProvider|images\/generations/);
  assert.doesNotMatch(runtime, /OPENROUTER_API_KEY|NEXORA_PROVIDER_URL/);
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


test("RIN conversation policy includes natural short replies and contextual follow-ups", () => {
  assert.match(NEXORA_CHAT_STYLE, /Короткие ответы/);
  assert.match(NEXORA_CHAT_STYLE, /не заканчивай каждый ответ вопросом/i);
  assert.match(NEXORA_CHAT_STYLE, /Да ничем особенным/);
  assert.match(NEXORA_CHAT_STYLE, /сначала отреагируй на эмоцию/);
});

test("failed RIN requests refund the NEXORA daily quota", async () => {
  const server = await readFile(new URL("../../../server.js", import.meta.url), "utf8");
  const plans = await readFile(new URL("../../../craftoryx-plans.js", import.meta.url), "utf8");
  assert.match(server, /const quota=await consumePlanUsage\(pool,message\.from\?\.id,"chat"/);
  assert.match(server, /await refundPlanUsage\(pool,message\.from\?\.id,"chat"\)/);
  assert.match(plans, /export async function refundPlanUsage/);
  assert.match(plans, /GREATEST\(used - 1, 0\)/);
});

test("numeric Telegram IDs correctly activate NEXORA plan overrides", async () => {
  const { getPlan } = await import("../../../craftoryx-plans.js");
  const previous = process.env.STUDIO_TELEGRAM_IDS;
  process.env.STUDIO_TELEGRAM_IDS = "123456789, 987654321";
  try {
    assert.equal(getPlan("123456789"), "MAX");
    assert.equal(getPlan("987654321"), "MAX");
    assert.equal(getPlan("not-a-number"), "FREE");
  } finally {
    if (previous === undefined) delete process.env.STUDIO_TELEGRAM_IDS;
    else process.env.STUDIO_TELEGRAM_IDS = previous;
  }
});
