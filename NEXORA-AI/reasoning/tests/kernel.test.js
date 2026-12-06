import test from "node:test";
import assert from "node:assert/strict";
import { reasonLocally } from "../kernel.js";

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
  assert.match(reasonLocally("Что такое токенизатор?"), /UTF-8 byte tokenizer/);
  assert.match(reasonLocally("Что такое Docker?"), /контейнер/);
});

test("uses recent dialogue context for a follow-up", () => {
  const answer = reasonLocally("Почему?", [{ role: "assistant", content: "Ответ: 42" }]);
  assert.match(answer, /вычисление/);
});
