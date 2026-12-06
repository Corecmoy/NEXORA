// Deterministic, key-free reasoning helpers for the NEXORA Telegram bot.
// This is a symbolic reasoning layer, not a trained language model.

function tokenize(source) {
  const tokens = source.match(/\d+(?:\.\d+)?|[()+*/^%-]/g);
  if (!tokens || tokens.join("") !== source.replace(/\s+/g, "")) return null;
  return tokens;
}

function evaluateExpression(source) {
  const tokens = tokenize(source);
  if (!tokens) return null;
  let index = 0;
  const peek = () => tokens[index];
  const take = () => tokens[index++];

  function primary() {
    const token = take();
    if (token === "+") return unary();
    if (token === "-") return -unary();
    if (token === "(") {
      const value = sum();
      if (take() !== ")") throw new Error("missing )");
      return value;
    }
    if (token === undefined || !/^\d+(?:\.\d+)?$/.test(token)) throw new Error("number expected");
    return Number(token);
  }
  function power() {
    let value = primary();
    if (peek() === "^") { take(); value = value ** unary(); }
    return value;
  }
  function unary() { return power(); }
  function product() {
    let value = unary();
    while (["*", "/", "%"].includes(peek())) {
      const op = take(), right = unary();
      if ((op === "/" || op === "%") && right === 0) throw new Error("division by zero");
      value = op === "*" ? value * right : op === "/" ? value / right : value % right;
    }
    return value;
  }
  function sum() {
    let value = product();
    while (peek() === "+" || peek() === "-") {
      const op = take(), right = product();
      value = op === "+" ? value + right : value - right;
    }
    return value;
  }
  try {
    const value = sum();
    if (index !== tokens.length || !Number.isFinite(value)) return null;
    return value;
  } catch { return null; }
}

const fmt = n => Number.isInteger(n) ? String(n) : String(Number(n.toFixed(8)));

function solveMath(prompt) {
  const text = String(prompt || "").trim().toLowerCase()
    .replace(/,/g, ".")
    .replace(/[×х]/g, "*")
    .replace(/[÷]/g, "/")
    .replace(/\b(сколько будет|посчитай|вычисли|реши|чему равно|найди значение)\b/g, "")
    .replace(/[?=]/g, "")
    .trim();
  const percent = text.match(/^(-?\d+(?:\.\d+)?)\s*%\s*(?:от|of)\s*(-?\d+(?:\.\d+)?)$/);
  if (percent) {
    const a = Number(percent[1]), b = Number(percent[2]), result = a / 100 * b;
    return { answer: `${fmt(a)}% от ${fmt(b)} = ${fmt(result)}`, steps: [`Переводим процент в дробь: ${fmt(a)} / 100 = ${fmt(a / 100)}`, `Умножаем на число: ${fmt(a / 100)} × ${fmt(b)} = ${fmt(result)}`] };
  }
  const compact = text.replace(/\\s+/g, "");
  if (!/[0-9][+*/^%()-]|[+*/^%()-][0-9]/.test(compact) && !/^\\d+(?:\\.\\d+)?$/.test(compact)) return null;
  const value = evaluateExpression(text);
  if (value === null) return null;
  // Explain the order of operations without pretending to expose hidden thoughts.
  return {
    answer: `Ответ: ${fmt(value)}`,
    steps: [`Сначала выполняются действия в скобках и степени.`, `Затем умножение, деление и остаток от деления.`, `В конце сложение и вычитание.`, `Результат выражения: ${fmt(value)}.`]
  };
}

function makePlan(prompt) {
  const text = String(prompt || "").trim();
  if (!/(составь план|как мне|как сделать|с чего начать|помоги спланировать|разбей на шаги|план действий)/i.test(text)) return null;
  const topic = text
    .replace(/^(пожалуйста[, ]*)?/i, "")
    .replace(/(составь план|как мне|как сделать|с чего начать|помоги спланировать|разбей на шаги|план действий)/ig, "")
    .replace(/[?!.]+$/g, "").trim();
  const subject = topic || "эту задачу";
  return `Разберём задачу: **${subject}**\n\n1. **Определи результат.** Запиши, что должно получиться и как понять, что задача выполнена.\n2. **Проверь исходные условия.** Собери доступные данные, ограничения, сроки и ресурсы.\n3. **Раздели работу.** Выдели небольшие этапы, каждый из которых можно проверить отдельно.\n4. **Выполни первый безопасный шаг.** Не начинай с необратимых действий и расходов.\n5. **Проверь результат.** Сравни фактический итог с целью, найди ошибки.\n6. **Скорректируй план.** Если проверка не пройдена, исправь конкретный этап и повтори её.\n\n**Что ещё нужно уточнить:** конкретные условия и доступные ресурсы. Пока это универсальный план, а не утверждение, что задача уже выполнена.`;
}

function compareOptions(prompt) {
  const match = String(prompt || "").match(/(?:сравни|что лучше выбрать|что лучше)\s+(.+?)\s+(?:и|или|против)\s+(.+)/i);
  if (!match) return null;
  const a = match[1].trim().replace(/[?.!]+$/g, "");
  const b = match[2].trim().replace(/[?.!]+$/g, "");
  if (!a || !b || a.length > 100 || b.length > 100) return null;
  return `Сравним **${a}** и **${b}** по одинаковым критериям:\n\n- **Цель:** какой вариант лучше решает именно твою задачу?\n- **Цена:** учитывай не только покупку, но и обслуживание.\n- **Риски:** что может сломаться или ограничить использование?\n- **Время:** какой вариант быстрее запустить и поддерживать?\n- **Обратимость:** насколько легко поменять решение позже?\n\nПока я не знаю твоих приоритетов и фактических характеристик вариантов, поэтому честно объявить победителя нельзя. Если дашь критерии или характеристики, я сравню их по пунктам.`;
}

function answerFollowup(prompt, history) {
  const q = String(prompt || "").trim().toLowerCase();
  if (!/^(почему|зачем|как именно|объясни|подробнее|и что дальше|что дальше)\??$/.test(q)) return null;
  const previous = [...history].reverse().find(item => item.role === "assistant")?.content;
  if (!previous) return null;
  if (/ответ:|% от/i.test(previous)) return "Могу пояснить вычисление: сначала определяется порядок операций, затем выполняются действия по приоритету. Напиши «покажи решение» и я разложу пример по действиям.";
  return "Я связываю этот вопрос с предыдущим сообщением. Чтобы не приписать тебе неверный смысл, уточни, какую именно мысль нужно разобрать.";
}

export function reasonLocally(prompt, history = []) {
  const math = solveMath(prompt);
  if (math) return math.answer + "\n\nХод решения:\n" + math.steps.map((step, i) => `${i + 1}. ${step}`).join("\n");
  const plan = makePlan(prompt);
  if (plan) return plan;
  const comparison = compareOptions(prompt);
  if (comparison) return comparison;
  const followup = answerFollowup(prompt, history);
  if (followup) return followup;
  return null;
}
