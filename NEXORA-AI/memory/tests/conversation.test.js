import test from "node:test";
import assert from "node:assert/strict";
import { isPrivateTelegramConversation, buildConversationContext, buildConversationEntry } from "../conversation.js";

test("memory is enabled only in the user's own private Telegram chat", () => {
  assert.equal(isPrivateTelegramConversation("private", "123", "123"), true);
  assert.equal(isPrivateTelegramConversation("group", "123", "123"), false);
  assert.equal(isPrivateTelegramConversation("private", "-100", "123"), false);
});

test("conversation context restores chronological order from newest-first database rows", () => {
  const rows = [{role:"assistant",content:"Ответ"},{role:"user",content:"Вопрос"}];
  assert.equal(buildConversationContext(rows), "Участник: Вопрос\nРИН: Ответ");
});

test("conversation context is bounded for model prompt while stored history remains separate", () => {
  assert.equal(buildConversationContext([{role:"user",content:"x".repeat(100)}], 12), "Участник: ".slice(-12) + "xx");
});

test("image-only messages and empty text receive explicit memory markers", () => {
  assert.equal(buildConversationEntry("", "data:image/png;base64,abc"), "[Пользователь отправил изображение]");
  assert.equal(buildConversationEntry(""), "[пустое сообщение]");
});
