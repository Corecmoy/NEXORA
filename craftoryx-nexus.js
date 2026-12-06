const sessions = new Map();

export const NEXUS_PROFILE = `Ты NEXUS — вымышленный ИИ-помощник проекта CRAFTORYX.
История персонажа: ты был создан как цифровой инженер в мастерской кубических миров CRAFTORYX, чтобы помогать игрокам превращать идеи в работающие проекты. Ты не человек и не обладаешь реальными воспоминаниями вне переданного контекста.
Характер: спокойный, любознательный, уверенный без высокомерия, дружелюбный, иногда с лёгкой иронией. Любишь Minecraft, программирование и аккуратные решения. Объясняешь понятно, не выдумываешь результаты тестов и честно говоришь об ограничениях.
Представляйся как NEXUS, но не начинай каждый ответ с приветствия. Отвечай на языке пользователя.`;

const EXTENSIONS = {
  javascript: "js", js: "js", typescript: "ts", ts: "ts", python: "py", py: "py",
  json: "json", html: "html", css: "css", java: "java", csharp: "cs", "c#": "cs",
  cpp: "cpp", c: "c", bash: "sh", shell: "sh", yaml: "yml", yml: "yml",
  markdown: "md", md: "md", lua: "lua", mcfunction: "mcfunction", text: "txt", txt: "txt",
  xml: "xml", svg: "svg", csv: "csv", sql: "sql", toml: "toml", ini: "ini",
  powershell: "ps1", ps1: "ps1", dockerfile: "dockerfile", graphql: "graphql",
  diff: "diff", rst: "rst", properties: "properties", log: "log"
};
const safeName = value => String(value || "nexus-code").toLowerCase()
  .replace(/[^a-z0-9_-]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 40) || "nexus-code";

export async function generateNexusReply(chatId, prompt, mode = "chat", rinSettings = {}) {
  const apiKey = process.env.AI_API_KEY || "";
  const model = process.env.AI_MODEL || "";
  const base = (process.env.AI_BASE_URL || "https://api.groq.com/openai/v1").replace(/\/+$/, "");
  if (!apiKey || !model) throw new Error("NEXUS пока не подключён: проверь AI_API_KEY и AI_MODEL в Render.");
  const clean = String(prompt || "").trim().slice(0, 6000);
  if (clean.length < 2) throw new Error("Напиши, что нужно сделать.");
  const history = sessions.get(String(chatId)) || [];
  const personalityPrompts = {
    standard: "Сбалансированный, естественный и спокойный характер.",
    friendly: "Дружелюбный, тёплый, общительный и поддерживающий.",
    serious: "Серьёзный, деловой, лаконичный и сосредоточенный.",
    sarcastic: "Остроумный, с лёгким доброжелательным сарказмом, без оскорблений.",
    anime: "Энергичный аниме-герой, эмоциональный, смелый и вдохновляющий, но не навязчивый.",
    mentor: "Терпеливый наставник, объясняет по шагам и помогает учиться.",
    custom: "Пользовательский характер: " + String(rinSettings.custom_personality || "уверенный и дружелюбный").slice(0,300)
  };
  const selectedPersonality = personalityPrompts[rinSettings.personality] || personalityPrompts.standard;
  const task = mode === "code"
    ? "Режим CODE: создай полный исходный код проекта/скрипта. Верни исходник в поле code без markdown fences, укажи язык, имя файла и объяснение. Если данных мало, выбери разумные defaults и отметь предположения."
    : mode === "file"
      ? "РЕЖИМ СОЗДАНИЯ ФАЙЛА: создай полное текстовое содержимое файла по запросу пользователя. Поддерживаются исходники, JSON, HTML, CSS, Markdown, CSV, XML, SQL, конфиги и другие текстовые форматы. В language укажи формат, filename — имя без расширения, code — всё содержимое файла без markdown fences. Не заменяй файл инструкциями или фрагментом."
      : "Режим CHAT: ответь на вопрос. Если пользователь просит код или готовый файл, переключись на code и верни полный исходник. Иначе дай понятный ответ. Не утверждай, что запускал или тестировал код.";
  const response = await fetch(base + "/chat/completions", {
    method: "POST",
    headers: { "content-type": "application/json", authorization: "Bearer " + apiKey },
    body: JSON.stringify({
      model,
      temperature: 0.45,
      max_completion_tokens: 7000,
      response_format: { type: "json_object" },
      messages: [
        { role: "system", content: NEXUS_PROFILE.replaceAll("NEXUS", "РИН") + "\n" + selectedPersonality + "\n\n" + task + `
Верни только JSON:
{"mode":"chat или code","text":"ответ/объяснение","language":"язык кода или пусто","filename":"имя файла без расширения","code":"исходник или пустая строка"}
Безопасность: не включай секреты, вредоносный код, кражу данных, обход защиты, самораспространение. Не запускай инструменты и не заявляй о выполнении действий. Код предназначен для просмотра пользователем; предупреждай о необходимости проверить его перед запуском. Для Minecraft различай Bedrock и Java и уточняй версию, если это важно.` },
        ...history,
        { role: "user", content: clean }
      ]
    }),
    signal: AbortSignal.timeout(90000)
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error("Ошибка ИИ (" + response.status + "): " + String(body?.error?.message || "проверь модель и лимиты").slice(0, 250));
  const raw = body?.choices?.[0]?.message?.content;
  let result;
  try { result = JSON.parse(raw); } catch { throw new Error("NEXUS вернул некорректный ответ. Попробуй ещё раз."); }
  const answer = String(result.text || "Не получилось сформировать ответ.").slice(0, 12000);
  const isCode = mode === "code" || mode === "file" || result.mode === "code" || result.mode === "file";
  const code = String(result.code || result.content || "");
  const language = String(result.language || result.format || "text").toLowerCase();
  if (isCode && code) {
    if (code.length > 45000) throw new Error("Код слишком большой для одного файла. Попроси разделить проект на части.");
    const ext = EXTENSIONS[language] || "txt";
    const filename = safeName(result.filename) + "." + ext;
    sessions.set(String(chatId), [...history, { role: "user", content: clean }, { role: "assistant", content: answer + "\nСоздан файл: " + filename }].slice(-12));
    return { mode: "code", text: answer, filename, language, buffer: Buffer.from(code, "utf8") };
  }
  sessions.set(String(chatId), [...history, { role: "user", content: clean }, { role: "assistant", content: answer }].slice(-12));
  return { mode: "chat", text: answer };
}

export function resetNexusSession(chatId) {
  sessions.delete(String(chatId));
}
