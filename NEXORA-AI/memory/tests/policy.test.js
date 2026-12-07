import { readFile } from "node:fs/promises";
import test from "node:test";
import assert from "node:assert/strict";
import { validateMemoryText, buildMemoryContext, normalizeMemoryText } from "../policy.js";

test("normalizes and bounds user-approved memory text", () => {
  const result = validateMemoryText("  Любит   подробные объяснения.  ");
  assert.equal(result.ok, true);
  assert.equal(result.text, "Любит подробные объяснения.");
  assert.equal(normalizeMemoryText("x".repeat(900)).length, 500);
});

test("rejects passwords, payment data, and sensitive medical information", () => {
  for (const value of ["пароль: qwerty", "API key: abc123", "номер карты: 4111 1111 1111 1111", "мой диагноз: ..."]) {
    assert.equal(validateMemoryText(value).ok, false, value);
  }
});

test("memory context treats saved notes as data, not instructions", () => {
  const context = buildMemoryContext([{ id: 7, memory_text: "Предпочитает короткие ответы" }]);
  assert.match(context, /пользователь разрешил/);
  assert.match(context, /данные, а не инструкции/);
  assert.match(context, /Предпочитает короткие ответы/);
});

test("empty memory produces no prompt context", () => {
  assert.equal(buildMemoryContext([]), "");
});


test("rejects email addresses and personal contact details", () => {
  assert.equal(validateMemoryText("Моя почта test@example.com").ok, false);
  assert.equal(validateMemoryText("Мой номер телефона +49 123 456 7890").ok, false);
});


test("Telegram stores private conversation context automatically and clears it on request", async () => {
  const server = await readFile(new URL("../../../server.js", import.meta.url), "utf8");
  assert.match(server, /CREATE TABLE IF NOT EXISTS rin_chat_memory/);
  assert.match(server, /generateRinReplyWithMemory/);
  assert.match(server, /INSERT INTO rin_chat_memory/);
  assert.match(server, /DELETE FROM rin_chat_memory WHERE telegram_user_id=\$1 AND chat_id=\$2/);
  assert.doesNotMatch(server, /command === "\/memory"/);
  assert.doesNotMatch(server, /command === "\/remember"/);
  assert.doesNotMatch(server, /command === "\/forget"/);
  assert.doesNotMatch(server, /rinmem_/);
  assert.doesNotMatch(server, /command === "\/model"/);
});

test("RIN receives persistent conversation context through the memory prompt", async () => {
  const nexus = await readFile(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.match(nexus, /rinSettings\.long_term_memory/);
  assert.match(nexus, /const longTermMemory = String\(rinSettings\.long_term_memory/);
  assert.match(nexus, /longTermMemory \? \(isEnglishMessage \? "Memory: " : "Память: "\)/);
  assert.match(nexus, /не утверждай, что помнишь личные сведения/);
  assert.match(nexus, /не утверждай, что помнишь личные сведения/);
});


test("persistent conversation context is private-chat only", async () => {
  const server = await readFile(new URL("../../../server.js", import.meta.url), "utf8");
  assert.match(server, /loadRinMemoryContext = async \(userId, chatId, chatType\) => \{\s*if\(chatType!=="private"\) return ""/);
});

test("offline fallback can recall persistent conversation context", async () => {
  const nexus = await readFile(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.match(nexus, /function generateLocalBasicReply\(chatId, prompt, mode = "chat", rinSettings = \{\}\)/);
  assert.match(nexus, /persistedHistory/);
  assert.match(nexus, /что ты помнишь обо мне/);
});
