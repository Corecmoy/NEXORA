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
  assert.match(reasonLocally("Что такое токенизатор?"), /BPE-токенизатор/);
  assert.match(reasonLocally("Что такое Docker?"), /контейнер/);
});

test("explains the NEXORA project without claiming unsupported capabilities", () => {
  assert.match(reasonLocally("Что такое NEXORA?"), /NEXORA Core/);
  assert.match(reasonLocally("Что такое NEXORA?"), /геометрическими фигурами/);
});
test("answers first-party model identity and ownership accurately", () => {
  assert.match(reasonLocally("Кто ты?"), /РИН/);
  assert.match(reasonLocally("Используешь чужие модели?"), /собственные веса/);
});

test("describes the actual Vision Lite capability limits", () => {
  assert.match(reasonLocally("Что умеет Vision Lite?"), /геометрических фигур/);
  assert.match(reasonLocally("Можешь распознавать людей на фото?"), /не предназначена для идентификации людей/);
  assert.match(reasonLocally("Можешь создать фотореалистичное изображение?"), /фотореалистичная генерация ещё не реализована/);
});
test("uses recent dialogue context for a follow-up", () => {
  const answer = reasonLocally("Почему?", [{ role: "assistant", content: "Ответ: 42" }]);
  assert.match(answer, /вычисление/);
});

test("solves natural-language Russian arithmetic", () => {
  assert.match(reasonLocally("Сколько будет 17 умножить на 23?"), /Ответ: 391/);
  assert.match(reasonLocally("Сколько будет 48 разделить на 6?"), /Ответ: 8/);
  assert.match(reasonLocally("Сколько будет 17 плюс 23 минус 5?"), /Ответ: 35/);
});
