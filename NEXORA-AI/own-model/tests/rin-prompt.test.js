import test from "node:test";
import assert from "node:assert/strict";
import { buildCompactChatMessages } from "../../../craftoryx-nexus.js";

test("compact chat prompt preserves RIN persona and paid depth instructions", () => {
  const [system, user] = buildCompactChatMessages("Объясни, почему не работает мой код", {
    social_mode: "expert",
    plan_tier: "PRO"
  });
  assert.match(system.content, /Ты РИН/);
  assert.match(system.content, /мужском роде/);
  assert.match(system.content, /Платный тариф/);
  assert.match(system.content, /точно/);
  assert.match(user.content, /почему не работает мой код/);
});

test("compact chat prompt keeps Lyra as a separate female character", () => {
  const [system] = buildCompactChatMessages("Привет", { social_mode: "lyra", plan_tier: "PLUS" });
  assert.match(system.content, /Ты Лира/);
  assert.match(system.content, /женском роде/);
  assert.match(system.content, /Оставайся Лирой/);
});

test("free plan gets concise instructions without paid-tier wording", () => {
  const [system] = buildCompactChatMessages("Привет", { social_mode: "normal", plan_tier: "FREE" });
  assert.match(system.content, /Бесплатный тариф/);
  assert.doesNotMatch(system.content, /Платный тариф/);
});
