import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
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
  assert.equal(buildConversationContext([{role:"user",content:"x".repeat(100)}], 12), "x".repeat(12));
});

test("image-only messages and empty text receive explicit memory markers", () => {
  assert.equal(buildConversationEntry("", "data:image/png;base64,abc"), "[Пользователь отправил изображение]");
  assert.equal(buildConversationEntry(""), "[пустое сообщение]");
});


test("Telegram loads previous turns before storing the current user message", async () => {
  const source = await readFile(new URL("../../../server.js", import.meta.url), "utf8");
  const start = source.indexOf("const generateRinReplyWithMemory");
  const end = source.indexOf("const rinPlayerContext", start);
  const handler = source.slice(start, end);
  const loadIndex = handler.indexOf("loadRinMemoryContext(userId,chatId,\"private\")");
  const insertIndex = handler.indexOf("INSERT INTO rin_chat_memory");
  assert.ok(loadIndex >= 0 && insertIndex >= 0 && loadIndex < insertIndex,
    "previous history must be loaded before inserting the current prompt");
});
