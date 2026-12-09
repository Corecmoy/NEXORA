import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { reasonLocally } from "../kernel.js";
import { generateNexusReply, shouldRetrieveNexoraContext } from "../../../craftoryx-nexus.js";
import { looksLikeBrokenChatOutput, looksLikeGenericRefusal } from "../../response-quality.js";
import { shouldSearchWeb, searchWeb, getNexoraContext } from "../../retrieval.js";

test("solves expressions using operator precedence", () => {
  assert.match(reasonLocally("Сколько будет 2 + 3 * 4?"), /Ответ: 14/);
});

test("solves percentages with an explanation", () => {
  const answer = reasonLocally("Сколько будет 15% от 200?");
  assert.match(answer, /30/);
  assert.match(answer, /процент/);
});

test("does not invent a result for division by zero", () => {
  assert.equal(reasonLocally("1 / 0"), null);
});

test("creates a bounded step plan for planning requests", () => {
  const answer = reasonLocally("Составь план запуска проекта");
  assert.match(answer, /Определи результат/);
  assert.match(answer, /Проверь результат/);
});

test("compares options without inventing a winner", () => {
  const answer = reasonLocally("Сравни Python и JavaScript");
  assert.match(answer, /критериям/);
  assert.match(answer, /нельзя/);
});

test("answers basic technical definitions in Russian", () => {
  assert.match(reasonLocally("Что такое webhook?"), /HTTP-запросом/);
  assert.match(reasonLocally("Что такое токенизатор?"), /BPE-токенизатор/);
  assert.match(reasonLocally("Что такое Docker?"), /контейнер/);
});

test("explains the NEXORA project without claiming unsupported capabilities", () => {
  assert.match(reasonLocally("Что такое NEXORA?"), /собственными правилами/);
  assert.match(reasonLocally("Что такое NEXORA?"), /геометрическими фигурами/);
});
test("answers first-party model identity and ownership accurately", () => {
  assert.match(reasonLocally("Кто ты?"), /РИН/);
  assert.match(reasonLocally("Используешь чужие модели?"), /сторонние модели не вызываются/);
});

test("describes the actual Vision Lite capability limits", () => {
  assert.match(reasonLocally("Что умеет Vision Lite?"), /геометрических фигур/);
  assert.match(reasonLocally("Можешь распознавать людей на фото?"), /не предназначена для идентификации людей/);
  assert.match(reasonLocally("Можешь создать фотореалистичное изображение?"), /фотореалистичная генерация ещё не реализована/);
});
test("uses recent dialogue context for a follow-up", () => {
  const answer = reasonLocally("Почему?", [{ role: "assistant", content: "Ответ: 42" }]);
  assert.match(answer, /вычисление/);
});

test("solves natural-language Russian arithmetic", () => {
  assert.match(reasonLocally("Сколько будет 17 умножить на 23?"), /Ответ: 391/);
  assert.match(reasonLocally("Сколько будет 48 разделить на 6?"), /Ответ: 8/);
  assert.match(reasonLocally("Сколько будет 17 плюс 23 минус 5?"), /Ответ: 35/);
});

test("RIN retries generic refusals while preserving the safety policy", async () => {
  const source = readFileSync(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.match(source, /looksLikeGenericRefusal\(answer\)/);
  assert.match(source, /policy-aware recovery/);
  assert.match(source, /If the latest request is allowed, answer it directly/);
  assert.match(source, /preserving model response/);
});

test("RIN chat generation stays within a small-context response budget", () => {
  const source = readFileSync(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.match(source, /const maxOutputTokens = mode === "code" \|\| mode === "file"/);
  assert.match(source, /const chatHistory = history\.slice\(-2\)\.map/);
  assert.match(source, /RIN_CHAT_OUTPUT_TOKENS_PAID = 96/);
  assert.match(source, /buildRinHistoryMessages\(history, rinSettings\.long_term_memory, 4, 120\)/);
  assert.match(source, /AbortSignal\.timeout\(process\.env\.NEXORA_FORCE_LOCAL_MODEL === "true" \? 45000 : 12000\)/);
  assert.match(source, /slice\(0, 14000\)/);
  assert.match(source, /естественным современным русским языком/);
  assert.match(source, /natural, grammatical contemporary English/);
});

test("reviewed Russian and English writing guidance is available to retrieval", () => {
  const ru = readFileSync(new URL("../../data/knowledge_expansion_ru.jsonl", import.meta.url), "utf8")
    .trim().split(/\r?\n/).map(line => JSON.parse(line));
  const en = readFileSync(new URL("../../data/knowledge_expansion_en.jsonl", import.meta.url), "utf8")
    .trim().split(/\r?\n/).map(line => JSON.parse(line));
  for (const id of ["ru-writing-003", "ru-writing-004", "ru-writing-005", "ru-writing-006"]) {
    assert.ok(ru.some(item => item.id === id && item.review_status === "reviewed" && item.content));
  }
  for (const id of ["en-writing-003", "en-writing-004", "en-writing-005", "en-writing-006"]) {
    assert.ok(en.some(item => item.id === id && item.review_status === "reviewed" && item.content));
  }
});

test("flags severely incoherent Russian output without blocking normal prose", () => {
  const broken = "Первым шагом на подготовке на свет на своем бизнес-зеленый свет и за ваш бол. Когда вы можете посмотрить с ними с помощью инструментов и отслеживайте за с помощью за ваши запах и убедитесь, что вы можете использовать сосредоточиться на себя для вашего раза своих инструментов. Кроме того, вы можете попробовать использовать для упражнения с помощью упражнения и убедитесь";
  const good = "Я сначала уточню цель, затем предложу понятный план. Каждый шаг будет связан с предыдущим, а в конце я проверю, что ответ действительно решает задачу пользователя.";
  assert.equal(looksLikeBrokenChatOutput(broken, "ru"), true);
  assert.equal(looksLikeBrokenChatOutput(good, "ru"), false);
});

test("detects generic refusals in Russian and English without classifying specific safety explanations", () => {
  assert.equal(looksLikeGenericRefusal("Извините, но я не могу помочь с этим запросом."), true);
  assert.equal(looksLikeGenericRefusal("Извините, но я не могу помочь с этим запросом. Если у вас есть еще вопросы, пожалуйста, задавайте их."), true);
  assert.equal(looksLikeGenericRefusal("I'm sorry, but I cannot help with this request."), true);
  assert.equal(looksLikeGenericRefusal("Я не могу помочь с созданием оружия, но могу объяснить правила безопасности."), false);
  assert.equal(looksLikeGenericRefusal("А, я здесь. Чего хотел?"), false);
});

test("does not flag coherent English output", () => {
  const good = "I will answer the question directly, explain the main reason, and give a practical example. If important information is missing, I will ask one clear question rather than inventing details.";
  assert.equal(looksLikeBrokenChatOutput(good, "en"), false);
});

test("catches repeated phrase loops in short model responses", () => {
  const looped = "Я не могу помочь вам в Интернете и в Интернете. Я могу помочь вам помочь вам начать с изучения языка. Я могу помочь вам начать с изучения языка, чтобы помочь вам начать с изучения языка и улучшить ваши языковые навыки.";
  const natural = "Я могу помочь тебе разобраться в теме. Сначала объясню основу, затем покажу пример и предложу упражнение для проверки понимания.";
  assert.equal(looksLikeBrokenChatOutput(looped, "ru"), true);
  assert.equal(looksLikeBrokenChatOutput(natural, "ru"), false);
});


test("detects repeated sentence loops even in short replies", () => {
  assert.equal(looksLikeBrokenChatOutput("Я могу помочь с этим вопросом. Я могу помочь с этим вопросом.", "ru"), true);
  assert.equal(looksLikeBrokenChatOutput("Да ничем особенным. Сижу, отдыхаю. А ты чего хотел?", "ru"), false);
});


test("chat prompt prioritizes natural short conversation and contextual repair", () => {
  const source = readFileSync(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.match(source, /обычно 1–3 короткими предложениями/);
  assert.match(source, /не превращай болтовню в интервью/);
  assert.ok(source.includes("looksLikeBrokenChatOutput(raw"));
  assert.ok(source.includes("retryResponse"));
  assert.ok(source.includes("temperature: 0.1"));
  assert.match(source, /longTermMemory\.slice\(-1800\)/);
});


test("fallback chat handles common small-talk messages without a generic error", () => {
  const source = readFileSync(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.match(source, /Doing alright — still running/);
  assert.match(source, /Да вот, общаюсь с тобой/);
  assert.match(source, /Тогда давай хоть как-то спасать этот вечер/);
  assert.match(source, /const isEnglishMessage = \(clean\.match/);
});


test("RIN persona allows natural reciprocal questions without interrogating the user", () => {
  const source = readFileSync(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.match(source, /один короткий встречный вопрос/);
  assert.match(source, /не превращай разговор в интервью/);
});


test("fallback restores persisted dialogue using real newline separators", () => {
  const source = readFileSync(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.match(source, /memoryContext\.split\(\/\\r\?\\n\/\)/);
});

test("RIN answers everyday small talk naturally before calling a weak language model", async () => {
  const keys = ["AI_BASE_URL", "AI_MODEL", "AI_API_KEY", "NEXORA_LOCAL_AI_URL", "NEXORA_LOCAL_AI_MODEL", "NEXORA_LOCAL_AI_KEY"];
  const saved = Object.fromEntries(keys.map(key => [key, process.env[key]]));
  for (const key of keys) delete process.env[key];
  try {
    const answer = await generateNexusReply("small-talk-test", "Как ты дела? Правильно!", "chat", {});
    assert.match(answer.text, /Да нормально, живой, на месте/);
    assert.doesNotMatch(answer.text, /Правильно! Я здесь, чтобы помочь/);
  } finally {
    for (const key of keys) {
      if (saved[key] === undefined) delete process.env[key];
      else process.env[key] = saved[key];
    }
  }
});

test("RIN stays responsive with first-party fallback when no model endpoint is configured", async () => {
  const keys = ["AI_BASE_URL", "AI_MODEL", "AI_API_KEY", "NEXORA_LOCAL_AI_URL", "NEXORA_LOCAL_AI_MODEL", "NEXORA_LOCAL_AI_KEY", "NEXORA_DISPLAY_MODEL"];
  const saved = Object.fromEntries(keys.map(key => [key, process.env[key]]));
  for (const key of keys) delete process.env[key];
  try {
    const greeting = await generateNexusReply("fallback-test", "Привет", "chat", {});
    assert.match(greeting.text, /привет/i);
    const math = await generateNexusReply("fallback-test", "Сколько будет 17 умножить на 23?", "chat", {});
    assert.match(math.text, /391/);
    const englishGreeting = await generateNexusReply("fallback-test-en", "Hello", "chat", {});
    assert.match(englishGreeting.text, /Hey!/);
    const englishMath = await generateNexusReply("fallback-test-en", "What is 17 * 23?", "chat", {});
    assert.match(englishMath.text, /391/);
  } finally {
    for (const key of keys) {
      if (saved[key] === undefined) delete process.env[key];
      else process.env[key] = saved[key];
    }
  }
});

test("roleplay knowledge base contains reviewed guidance for player agency and continuity", () => {
  const rows = readFileSync(new URL("../../data/roleplay_playbook_ru.jsonl", import.meta.url), "utf8")
    .trim().split(/\r?\n/).map(line => JSON.parse(line));
  assert.equal(rows.length, 48);
  for (const id of ["rp-001","rp-003","rp-005","rp-011","rp-024","rp-031","rp-032","rp-048"]) {
    assert.ok(rows.some(item => item.id === id && item.review_status === "reviewed" && item.content));
  }
  assert.ok(rows.find(item => item.id === "rp-003").content.includes("Не описывай мысли"));
});

test("RIN skips knowledge retrieval for ordinary chat but keeps it for factual questions and roleplay", () => {
  assert.equal(shouldRetrieveNexoraContext("Привет, как настроение?"), false);
  assert.equal(shouldRetrieveNexoraContext("Ты сейчас чем занимаешься?"), false);
  assert.equal(shouldRetrieveNexoraContext("Объясни устройство трансформера"), true);
  assert.equal(shouldRetrieveNexoraContext("Найди свежую документацию по Node.js"), true);
  assert.equal(shouldRetrieveNexoraContext("Продолжим сцену", { social_mode: "story" }), true);
});

test("web research is triggered for explicit lookups and complex factual questions", () => {
  assert.equal(shouldSearchWeb("Найди свежую документацию по Node.js"), true);
  assert.equal(shouldSearchWeb("Сравни последние изменения и объясни, почему они важны для проекта. ".repeat(2)), true);
  assert.equal(shouldSearchWeb("Привет, как настроение?"), false);
});

test("welcome bonus SQL uses independent typed parameters", () => {
  const source = readFileSync(new URL("../../../server.js", import.meta.url), "utf8");
  assert.match(source, /VALUES\(\$1,25,'welcome_bonus','welcome_bonus:' \|\| \$2::text\)/);
});

test("welcome wallet credit is one-time, ledger-backed, and non-cash", () => {
  const source = readFileSync(new URL("../../../server.js", import.meta.url), "utf8");
  assert.match(source, /welcome_bonus:/);
  assert.match(source, /ON CONFLICT\(reference\) DO NOTHING/);
  assert.match(source, /wallet_stars=c\.wallet_stars\+granted\.amount_stars/);
  assert.match(source, /внутренним балансом доступные режимы, тарифы и товары/);
  assert.match(source, /не выводятся в деньги/);
});

test("live web search falls back to public DuckDuckGo results without an API key", async () => {
  const previousKey = process.env.NEXORA_WEB_SEARCH_API_KEY;
  const previousFetch = globalThis.fetch;
  delete process.env.NEXORA_WEB_SEARCH_API_KEY;
  globalThis.fetch = async (url) => {
    assert.match(String(url), /html\.duckduckgo\.com\/html/);
    return {
      ok: true,
      status: 200,
      text: async () => '<a class="result__a" href="https://example.org/docs">Official docs</a><a class="result__snippet">Current documentation and release notes.</a>'
    };
  };
  try {
    const results = await searchWeb("Найди свежую документацию");
    assert.equal(results.length, 1);
    assert.equal(results[0].title, "Official docs");
    assert.equal(results[0].url, "https://example.org/docs");
    assert.match(results[0].content, /Current documentation/);
  } finally {
    globalThis.fetch = previousFetch;
    if (previousKey === undefined) delete process.env.NEXORA_WEB_SEARCH_API_KEY;
    else process.env.NEXORA_WEB_SEARCH_API_KEY = previousKey;
  }
});

test("story mode automatically retrieves roleplay guidance even for short follow-ups", async () => {
  const context = await getNexoraContext("Продолжим сцену", { social_mode: "story" });
  assert.match(context, /ПРОВЕРЕННАЯ БАЗА/);
  assert.match(context, /ролев|персонаж/i);
});

test("RIN avoids exposing model timeout errors and keeps a fast fallback", () => {
  const source = readFileSync(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.match(source, /context \(5120 tokens\)/);
  assert.doesNotMatch(source, /достигла лимита времени и не успела закончить ответ/);
  assert.match(source, /getFastChatFallback/);
  assert.match(source, /If \[cut\]/);
});
