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
