import test from "node:test";
import assert from "node:assert/strict";
import { getNaturalSmallTalkReply } from "../../../craftoryx-nexus.js";

test("combined Russian greeting and activity question is answered locally", () => {
  const answer = getNaturalSmallTalkReply("Как дела что делаешь?");
  assert.match(answer, /нормально/i);
  assert.match(answer, /с тобой болтаю/i);
});

test("combined greeting with punctuation is answered locally", () => {
  const answer = getNaturalSmallTalkReply("Как дела, чем занимаешься?");
  assert.match(answer, /с тобой болтаю/i);
});

test("unrelated messages are not treated as small talk", () => {
  assert.equal(getNaturalSmallTalkReply("Объясни устройство трансформера"), "");
});

import { getFastChatFallback } from "../../../craftoryx-nexus.js";

test("workability test gets an immediate meaningful fallback", () => {
  const answer = getFastChatFallback("Тестирую твою работоспособность");
  assert.match(answer, /проверка прошла/i);
  assert.match(answer, /задачей посложнее/i);
});

test("unknown prompts still receive a non-technical fast acknowledgement", () => {
  const answer = getFastChatFallback("Объясни квантовую запутанность");
  assert.match(answer, /запрос получил/i);
  assert.doesNotMatch(answer, /лимит времени|локальная модель достигла/i);
});

test("workability check is answered locally without waiting for Qwen", () => {
  const answer = getNaturalSmallTalkReply("Тестирую твою работоспособность");
  assert.match(answer, /проверка прошла/i);
  assert.match(answer, /задачей посложнее/i);
});
