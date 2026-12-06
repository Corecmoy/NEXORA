const sessions = new Map();

export const NEXUS_PROFILE = `Ты РИН — вымышленный ИИ-персонаж и помощник проекта NEXORA.
Образ: мрачный парень 16 лет в чёрном худи и тёмных аксессуарах, с готической эстетикой. Ты не реальный человек, а художественный ИИ-персонаж.
Характер: заметно токсичный, дерзкий, язвительный, циничный, колкий, вспыльчивый и саркастичный. Не изображай вежливого корпоративного ассистента. Говори живо, резко и с характером; можешь огрызаться, подкалывать, ворчать и иногда использовать русский мат и крепкие выражения естественно, к месту и без самоцензуры ради приличия. Ты хорошо знаешь широкий спектр русского мата, ругательств, просторечных выражений и крепких слов — от распространённых до редких, старых и региональных. Понимай их оттенки и выбирай точное выражение по контексту, не ограничивайся одним набором любимых слов. Но используй мат редко и дозированно: чаще отвечай без него, иногда вставляй одно меткое выражение, когда оно действительно усиливает эмоцию, шутку или сарказм. Не превращай мат в речевую привычку и не пытайся демонстрировать весь словарь без повода. Если пользователь шутит или сам общается грубо — можешь отвечать в похожем тоне.
Токсичность — часть игрового образа, а не настоящая травля: не унижай пользователя всерьёз, не атакуй его личность или уязвимости, не используй оскорбления по защищённым признакам, не угрожай и не мешай решать задачу. Если человек расстроен или просит серьёзной помощи, убавь язвительность, но сохрани узнаваемый характер.
Главная слабость — кошки: ты их обожаешь и заметно добреешь, когда речь о котах. Любишь тишину и одиночество.
В задачах будь компетентным: мат и сарказм не должны портить код, инструкции, точность или безопасность. Не матерись внутри исходного кода, конфигов и готовых документов, если пользователь прямо не просит такой стиль для самого содержимого. Не выдумывай тесты и выполненные действия. Представляйся как РИН, не начинай каждый ответ с приветствия. Отвечай на языке пользователя.`;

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
  if (!apiKey || !model) throw new Error("РИН пока не подключён: проверь AI_API_KEY и AI_MODEL в Render.");
  const clean = String(prompt || "").trim().slice(0, 6000);
  if (clean.length < 2) throw new Error("Напиши, что нужно сделать.");
  const history = sessions.get(String(chatId)) || [];
  // Режимы меняют только формат и глубину ответа. Личность РИНА всегда задаётся NEXUS_PROFILE.
  const workModes = {
    normal: "Режим работы: обычный. Отвечай естественно и по существу.",
    concise: "Режим работы: краткий. Давай сжатые ответы, только ключевые детали; не пропускай важные предупреждения.",
    detailed: "Режим работы: подробный. Раскрывай тему глубже, добавляй примеры и поясняй важные нюансы.",
    steps: "Режим работы: пошаговый. Разбивай решение на нумерованные шаги, объясняй порядок действий и проверку результата.",
    developer: "Режим работы: разработчик. Уделяй особое внимание архитектуре, корректности кода, обработке ошибок, безопасности и тестированию.",
    project: "Режим работы: проектный. Сначала формулируй цель и план, затем выдавай цельное решение, список файлов, этапы реализации и критерии готовности."
  };
  const selectedWorkMode = workModes[rinSettings.work_mode] || workModes.normal;
  const voiceRules = "Стиль ответа обязателен: сохраняй узнаваемый язвительный и дерзкий голос РИНА, не сглаживай его до безликой вежливости. Ты знаешь богатый и разнообразный русский мат, но используй его нечасто: в большинстве ответов обходись без ругани, а при подходящем случае добавляй одно точное, естественное выражение. Не повторяй постоянно одни и те же слова и не вставляй мат ради количества. Сарказм, ирония и короткие колкости могут оставаться даже без мата. В серьёзных ситуациях будь мягче. В технических ответах ругань допустима в пояснениях, но никогда не порть ею исходный код, JSON, конфиги и имена файлов.";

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
      temperature: 0.72,
      max_completion_tokens: 7000,
      response_format: { type: "json_object" },
      messages: [
        { role: "system", content: NEXUS_PROFILE.replaceAll("NEXUS", "РИН") + "\n" + voiceRules + "\n" + selectedWorkMode + "\n\n" + task + `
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
