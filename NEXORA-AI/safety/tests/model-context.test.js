import test from "node:test";
import assert from "node:assert/strict";
import { buildCompactChatMessages } from "../../../craftoryx-nexus.js";

test("RIN chat payload stays inside a 1024-token byte-oriented context budget", () => {
  const longPrompt = "А".repeat(1800) + " ВАЖНО: ответь на последний вопрос и не теряй его.";
  const messages = buildCompactChatMessages(longPrompt, { social_mode: "normal" });
  assert.equal(messages.length, 2);
  assert.equal(messages[0].role, "system");
  assert.equal(messages[1].role, "user");
  const promptBytes = messages.reduce((total, item) => total + Buffer.byteLength(item.content, "utf8"), 0);
  assert.ok(promptBytes + 160 + 32 <= 1024, `Prompt plus output budget exceeds 1024: ${promptBytes + 160 + 32}`);
  assert.ok(Buffer.byteLength(messages[1].content, "utf8") <= 340);
  assert.match(messages[1].content, /последний вопрос/);
  assert.match(messages[1].content, /\[cut\]/);
});

test("RIN compact chat prompt preserves language and paid character mode", () => {
  const english = buildCompactChatMessages("Explain this simply", { social_mode: "expert" });
  assert.match(english[0].content, /English/);
  assert.match(english[0].content, /precise/i);
  const lyra = buildCompactChatMessages("Привет", { social_mode: "lyra" });
  assert.match(lyra[0].content, /Lyra, female/);
  assert.match(lyra[0].content, /Russian/);
  assert.match(lyra[0].content, /Stay as Lyra/);
  const paid = buildCompactChatMessages("Объясни подробнее", { social_mode: "expert", plan_tier: "PRO" });
  assert.match(paid[0].content, /Paid: fuller answers/);
  assert.match(paid[0].content, /RIN, male/);
});

test("compact roleplay prompt protects player agency and states real limits", () => {
  const [system] = buildCompactChatMessages("Продолжим сцену", { social_mode: "story", plan_tier: "PRO" });
  assert.match(system.content, /user controls their character/i);
  assert.match(system.content, /context\/output\/time\/web limits/i);
  assert.match(system.content, /Paid: fuller answers/);
  const purchasedMode = buildCompactChatMessages("Начни сцену", { social_mode: "story", plan_tier: "FREE" });
  assert.match(purchasedMode[0].content, /Paid: fuller answers/);
});

test("compact context preserves retrieved web source snippets and URLs", () => {
  const [system, user] = buildCompactChatMessages(
    "Объясни, что изменилось в последней версии",
    { social_mode: "expert" },
    "ИНТЕРНЕТ-ИСТОЧНИКИ: Release notes. Исправлены ошибки. URL: https://example.org/release"
  );
  assert.match(system.content, /https:\/\/example\.org\/release/);
  assert.match(user.content, /последней версии/);
});
