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


test("Telegram memory commands are opt-in and support user deletion", async () => {
  const server = await readFile(new URL("../../../server.js", import.meta.url), "utf8");
  assert.match(server, /CREATE TABLE IF NOT EXISTS rin_memory_settings/);
  assert.match(server, /CREATE TABLE IF NOT EXISTS rin_long_term_memories/);
  assert.match(server, /command === "\/memory"/);
  assert.match(server, /command === "\/remember"/);
  assert.match(server, /command === "\/forget"/);
  assert.match(server, /rinmem_enable/);
  assert.match(server, /rinmem_disable/);
  assert.match(server, /rinmem_clear_yes/);
  assert.match(server, /loadRinMemoryContext/);
});

test("RIN receives saved notes only through an explicit memory context", async () => {
  const nexus = await readFile(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.match(nexus, /rinSettings\.long_term_memory/);
  assert.match(nexus, /memoryInstruction/);
  assert.match(nexus, /не утверждай, что помнишь личные сведения/);
});


test("personal memory is unavailable in group chats", async () => {
  const server = await readFile(new URL("../../../server.js", import.meta.url), "utf8");
  assert.match(server, /loadRinMemoryContext = async \(userId, chatType\) => \{\s*if\(chatType!==\"private\"\) return \"\"/);
  assert.match(server, /message\.chat\?\.type!==\"private\"/);
  assert.match(server, /q\.message\.chat\.type!==\"private\"/);
});


test("offline fallback can recall user-approved memory notes", async () => {
  const nexus = await readFile(new URL("../../../craftoryx-nexus.js", import.meta.url), "utf8");
  assert.match(nexus, /function generateLocalBasicReply\(chatId, prompt, mode = "chat", rinSettings = \{\}\)/);
  assert.match(nexus, /savedMemoryItems/);
  assert.match(nexus, /что ты помнишь обо мне/);
});
