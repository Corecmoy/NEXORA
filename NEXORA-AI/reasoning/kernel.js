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
    .replace(/^(?:сколько будет|посчитай|вычисли|реши|чему равно|найди значение)\s*/i, "")
    .replace(/[?=]/g, "")
    .trim();
  const percent = text.match(/^(-?\d+(?:\.\d+)?)\s*%\s*(?:от|of)\s*(-?\d+(?:\.\d+)?)$/);
  if (percent) {
    const a = Number(percent[1]), b = Number(percent[2]), result = a / 100 * b;
    return { answer: `${fmt(a)}% от ${fmt(b)} = ${fmt(result)}`, steps: [`Переводим процент в дробь: ${fmt(a)} / 100 = ${fmt(a / 100)}`, `Умножаем на число: ${fmt(a / 100)} × ${fmt(b)} = ${fmt(result)}`] };
  }
  const compact = text.replace(/\s+/g, "");
  if (!/[0-9][+*/^%()-]|[+*/^%()-][0-9]/.test(compact) && !/^\d+(?:\.\d+)?$/.test(compact)) return null;
  const value = evaluateExpression(text);
  if (value === null) return null;
  return {
    answer: `Ответ: ${fmt(value)}`,
    steps: ["Сначала выполняются действия в скобках и степени.", "Затем умножение, деление и остаток от деления.", "В конце сложение и вычитание.", `Результат выражения: ${fmt(value)}.`]
  };
}

function makePlan(prompt) {
  const text = String(prompt || "").trim();
  if (!/(составь план|как мне|как сделать|с чего начать|помоги спланировать|разбей на шаги|план действий)/i.test(text)) return null;
  const topic = text.replace(/^(пожалуйста[, ]*)?/i, "")
    .replace(/(составь план|как мне|как сделать|с чего начать|помоги спланировать|разбей на шаги|план действий)/ig, "")
    .replace(/[?!.]+$/g, "").trim();
  const subject = topic || "эту задачу";
  return `Разберём задачу: **${subject}**

1. **Определи результат.** Запиши, что должно получиться и как понять, что задача выполнена.
2. **Проверь исходные условия.** Собери доступные данные, ограничения, сроки и ресурсы.
3. **Раздели работу.** Выдели небольшие этапы, каждый из которых можно проверить отдельно.
4. **Выполни первый безопасный шаг.** Не начинай с необратимых действий и расходов.
5. **Проверь результат.** Сравни фактический итог с целью, найди ошибки.
6. **Скорректируй план.** Если проверка не пройдена, исправь конкретный этап и повтори её.

**Что ещё нужно уточнить:** конкретные условия и доступные ресурсы. Пока это универсальный план, а не утверждение, что задача уже выполнена.`;
}

function compareOptions(prompt) {
  const match = String(prompt || "").match(/(?:сравни|что лучше выбрать|что лучше)\s+(.+?)\s+(?:и|или|против)\s+(.+)/i);
  if (!match) return null;
  const a = match[1].trim().replace(/[?.!]+$/g, "");
  const b = match[2].trim().replace(/[?.!]+$/g, "");
  if (!a || !b || a.length > 100 || b.length > 100) return null;
  return `Сравним **${a}** и **${b}** по одинаковым критериям:

- **Цель:** какой вариант лучше решает именно твою задачу?
- **Цена:** учитывай не только покупку, но и обслуживание.
- **Риски:** что может сломаться или ограничить использование?
- **Время:** какой вариант быстрее запустить и поддерживать?
- **Обратимость:** насколько легко поменять решение позже?

Пока я не знаю твоих приоритетов и фактических характеристик вариантов, поэтому честно объявить победителя нельзя. Если дашь критерии или характеристики, я сравню их по пунктам.`;
}

const KNOWLEDGE = [
  [/^(?:что такое )?(?:искусственный интеллект|ии|ai)\??$/i, "Искусственный интеллект — область информатики, где создают системы для задач вроде распознавания, поиска закономерностей, планирования и генерации текста. Не всякая программа с автоматическими ответами является обученной нейросетью."],
  [/^(?:что такое )?(?:нейросеть|нейронная сеть)\??$/i, "Нейронная сеть — вычислительная модель из связанных слоёв параметров. Во время обучения она меняет веса, чтобы уменьшать ошибку на примерах. После обучения использует эти веса для обработки новых входных данных."],
  [/^(?:что такое )?(?:трансформер|transformer)\??$/i, "Transformer — архитектура нейросетей, которая использует механизм внимания (attention), чтобы учитывать связи между элементами последовательности. Она лежит в основе многих современных языковых моделей."],
  [/^(?:что такое )?(?:языковая модель|llm|большая языковая модель)\??$/i, "Языковая модель учится предсказывать продолжение текста по контексту. Большие языковые модели обучаются на больших корпусах и могут генерировать ответы, но всё равно способны ошибаться и уверенно выдумывать факты."],
  [/^(?:что такое )?(?:токенизатор|tokenizer)\??$/i, "Токенизатор преобразует текст в последовательность числовых идентификаторов, с которыми работает модель. В NEXORA Core используется собственный обучаемый BPE-токенизатор: он объединяет частые последовательности байтов в токены и сохраняет побайтовый fallback для неизвестного текста."],
  [/^(?:что такое )?(?:api|апи)\??$/i, "API — интерфейс, через который программы обмениваются данными и вызывают функции друг друга. Например, Telegram Bot API позволяет серверу отправлять сообщения и получать обновления бота."],
  [/^(?:что такое )?(?:webhook|вебхук)\??$/i, "Webhook — способ получать события HTTP-запросом на заранее настроенный URL. Для Telegram это позволяет боту получать обновления сразу, без постоянного опроса сервера."],
  [/^(?:что такое )?(?:json)\??$/i, "JSON — текстовый формат обмена структурированными данными. Он поддерживает объекты, массивы, строки, числа, логические значения и null."],
  [/^(?:что такое )?(?:python|питон)\??$/i, "Python — универсальный язык программирования с простым синтаксисом. Его используют для автоматизации, веб-сервисов, анализа данных и машинного обучения."],
  [/^(?:что такое )?(?:javascript|js)\??$/i, "JavaScript — язык программирования, который широко используется в браузерах и на сервере через Node.js. На нём можно создавать интерфейсы, API и Telegram-ботов."],
  [/^(?:что такое )?(?:html)\??$/i, "HTML — язык разметки, который задаёт структуру веб-страницы: заголовки, абзацы, ссылки, изображения и формы."],
  [/^(?:что такое )?(?:css)\??$/i, "CSS — язык стилей для оформления HTML-страниц: цвета, размеры, расположение элементов, адаптивность и анимации."],
  [/^(?:что такое )?(?:docker)\??$/i, "Docker упаковывает приложение и его зависимости в контейнер, чтобы запускать его более одинаково на разных машинах. Контейнер не равен полноценной виртуальной машине."],
  [/^(?:что такое )?(?:git|гит)\??$/i, "Git — распределённая система контроля версий. Она хранит историю изменений файлов, позволяет создавать ветки и возвращаться к предыдущим версиям."],
  [/^(?:что такое )?(?:telegram bot|телеграм-бот|бот в телеграме)\??$/i, "Telegram-бот — программа, которая общается с пользователями через Telegram Bot API. Сервер получает обновления, обрабатывает команды и отправляет ответы."],
  [/^(?:что такое )?(?:nexora|нексора)\??$/i, "NEXORA — независимый проект с Telegram-ботом @craftoryxbot и персонажем РИН. В репозитории есть собственная экспериментальная архитектура NEXORA Core; её качество зависит от обученных весов, а не только от наличия кода."]
];

function answerKnowledge(prompt) {
  const q = String(prompt || "").trim().replace(/[.!]+$/g, "");
  for (const [pattern, answer] of KNOWLEDGE) {
    if (pattern.test(q)) return answer;
  }
  return null;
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
  const knowledge = answerKnowledge(prompt);
  if (knowledge) return knowledge;
  const followup = answerFollowup(prompt, history);
  if (followup) return followup;
  return null;
}
