import test from "node:test";
import assert from "node:assert/strict";
import { parseRinMemoryHistory, getRinRecentHistory, isRepeatedRinReply, buildRinHistoryMessages, summarizeRinMemory, stripRinPresentationHeader } from "../rin-context.js";

test("parses persisted Russian conversation memory in chronological order", () => {
  assert.deepEqual(parseRinMemoryHistory("Участник: Привет\nРИН: Привет 😼\nУчастник: Как дела"), [
    { role: "user", content: "Привет" },
    { role: "assistant", content: "Привет 😼" },
    { role: "user", content: "Как дела" }
  ]);
});

test("prefers live session history and keeps only the latest turns", () => {
  const history = Array.from({length: 8}, (_, i) => ({role: i % 2 ? "assistant" : "user", content: String(i)}));
  assert.deepEqual(getRinRecentHistory(history, "Участник: old", 4).map(x => x.content), ["4","5","6","7"]);
});

test("uses database memory after process/session restart", () => {
  assert.deepEqual(getRinRecentHistory([], "Участник: Мне 15\nРИН: Понял", 6), [
    { role: "user", content: "Мне 15" },
    { role: "assistant", content: "Понял" }
  ]);
});

test("detects repeated assistant answers without flagging a new response", () => {
  const history = [{role:"assistant", content:"Приятно поговорить! Как у тебя дела?"}];
  assert.equal(isRepeatedRinReply("Приятно поговорить! Как у тебя дела?", history), true);
  assert.equal(isRepeatedRinReply("Ну и отлично, рад за тебя 😼", history), false);
});

test("builds bounded model messages with correct roles", () => {
  const messages = buildRinHistoryMessages([{role:"user",content:"x".repeat(300)}], "", 4, 80);
  assert.equal(messages.length, 1);
  assert.equal(messages[0].role, "user");
  assert.equal(Array.from(messages[0].content).length, 80);
});

test("summarizes older user turns so context survives beyond the latest exchange", () => {
  const memory = [
    "Участник: Делаю проект Minecraft с названием PortalLab",
    "РИН: Понял, это твой аддон",
    "Участник: Хочу лёгкую графику для Android",
    "РИН: Учту ограничение",
    "Участник: Сейчас тестирую локальную Qwen",
    "РИН: Контекст принят",
    "Участник: А теперь продолжим"
  ].join("\n");
  const digest = summarizeRinMemory(memory, 80);
  assert.match(digest, /PortalLab|Minecraft/);
  assert.match(digest, /Android|графику/);
});

test("removes RIN display headers from persisted and live assistant history", () => {
  assert.equal(stripRinPresentationHeader("**РИН МОДЕЛЬ -**\\nНормально, а ты?"), "Нормально, а ты?");
  assert.equal(stripRinPresentationHeader("RIN МОДЕЛЬ -\\n**РИН МОДЕЛЬ -**\\nОтвет"), "Ответ");
  assert.deepEqual(parseRinMemoryHistory("Участник: Ты еблан?\\nРИН: **РИН МОДЕЛЬ -**\\nРИН: Нет, просто устал от твоих тестов 😼"), [
    { role: "user", content: "Ты еблан?" },
    { role: "assistant", content: "Нет, просто устал от твоих тестов 😼" }
  ]);
  assert.deepEqual(getRinRecentHistory([{role:"assistant",content:"**РИН МОДЕЛЬ -**\\nОтвет"}], "", 4), [
    {role:"assistant",content:"Ответ"}
  ]);
});
