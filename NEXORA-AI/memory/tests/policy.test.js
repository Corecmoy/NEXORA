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
