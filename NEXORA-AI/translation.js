const PROTECTED_PATTERN = /(\x60{3}[\s\S]*?\x60{3}|\x60[^\x60\n]+\x60|https?:\/\/[^\s)\]]+|\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b|@[A-Za-z0-9_]+|\/[A-Za-z0-9_]+)/gi;

export function detectLanguage(text) {
  const value = String(text || "").replace(PROTECTED_PATTERN, " ");
  const latin = (value.match(/[A-Za-z]/g) || []).length;
  const cyrillic = (value.match(/[А-Яа-яЁё]/g) || []).length;
  if (cyrillic === 0 && latin === 0) return "unknown";
  return cyrillic > latin ? "ru" : "en";
}

function splitByUtf8Bytes(value, maxBytes = 430) {
  const chunks = [];
  let rest = String(value || "");
  while (Buffer.byteLength(rest, "utf8") > maxBytes) {
    let end = 0;
    let bytes = 0;
    for (const char of rest) {
      const size = Buffer.byteLength(char, "utf8");
      if (bytes + size > maxBytes) break;
      bytes += size;
      end += char.length;
    }
    let cut = Math.max(rest.lastIndexOf(". ", end), rest.lastIndexOf("! ", end), rest.lastIndexOf("? ", end), rest.lastIndexOf(" ", end));
    if (cut < Math.floor(end * 0.55)) cut = end;
    else if (rest[cut] === " ") cut += 1;
    chunks.push(rest.slice(0, cut));
    rest = rest.slice(cut);
  }
  if (rest) chunks.push(rest);
  return chunks;
}

function decodeEntities(value) {
  return String(value || "")
    .replace(/&amp;/g, "&")
    .replace(/&quot;/g, '"')
    .replace(/&#39;|&#x27;/gi, "'")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">");
}

async function translateChunk(text, source, target, options) {
  const fetchImpl = options.fetch || globalThis.fetch;
  if (typeof fetchImpl !== "function") throw new Error("Fetch недоступен для перевода.");
  const timeoutMs = options.timeoutMs || 12000;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const configuredUrl = String(options.url || process.env.RIN_TRANSLATOR_URL || "").trim();
    const provider = String(options.provider || process.env.RIN_TRANSLATOR_PROVIDER || (configuredUrl ? "libretranslate" : "mymemory")).toLowerCase();
    if (provider === "libretranslate" || provider === "libre") {
      if (!configuredUrl) throw new Error("Не задан RIN_TRANSLATOR_URL.");
      const base = configuredUrl.replace(/\/+$/, "");
      const endpoint = base.endsWith("/translate") ? base : base + "/translate";
      const key = String(options.apiKey || process.env.RIN_TRANSLATOR_API_KEY || "");
      const response = await fetchImpl(endpoint, {
        method: "POST",
        headers: { "content-type": "application/json", ...(key ? { authorization: "Bearer " + key } : {}) },
        body: JSON.stringify({ q: text, source, target, format: "text" }),
        signal: controller.signal
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok || typeof body.translatedText !== "string" || !body.translatedText.trim()) {
        throw new Error("LibreTranslate: " + String(body.error || response.status).slice(0, 160));
      }
      return body.translatedText;
    }
    if (provider !== "mymemory") throw new Error("Неизвестный переводчик: " + provider);
    const params = new URLSearchParams({ q: text, langpair: source + "|" + target, mt: "1" });
    const response = await fetchImpl("https://api.mymemory.translated.net/get?" + params.toString(), {
      method: "GET",
      headers: { accept: "application/json" },
      signal: controller.signal
    });
    const body = await response.json().catch(() => ({}));
    if (!response.ok || Number(body.responseStatus) !== 200 || typeof body.responseData?.translatedText !== "string") {
      throw new Error("MyMemory: " + String(body.responseDetails || body.responseStatus || response.status).slice(0, 160));
    }
    return decodeEntities(body.responseData.translatedText);
  } finally {
    clearTimeout(timer);
  }
}

export async function translateText(input, source, target, options = {}) {
  const original = String(input ?? "");
  if (!original.trim() || source === target) return original;
  if (!["ru", "en"].includes(source) || !["ru", "en"].includes(target)) {
    throw new Error("Поддерживаются только пары ru/en.");
  }
  const pieces = original.split(PROTECTED_PATTERN);
  const output = [];
  for (const piece of pieces) {
    if (!piece) continue;
    PROTECTED_PATTERN.lastIndex = 0;
    if (PROTECTED_PATTERN.test(piece)) {
      output.push(piece);
      continue;
    }
    const chunks = splitByUtf8Bytes(piece, options.maxBytes || 430);
    for (const chunk of chunks) {
      if (!chunk.trim()) {
        output.push(chunk);
        continue;
      }
      const leading = chunk.match(/^\s*/)?.[0] || "";
      const trailing = chunk.match(/\s*$/)?.[0] || "";
      const core = chunk.slice(leading.length, trailing ? -trailing.length : undefined);
      output.push(core ? leading + await translateChunk(core, source, target, options) + trailing : chunk);
    }
  }
  return output.join("");
}
