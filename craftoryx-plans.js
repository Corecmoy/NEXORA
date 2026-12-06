const TIERS = {
  FREE: { chat: 10, code: 2, addon: 1, label: "FREE" },
  STARTER: { chat: 25, code: 5, addon: 2, label: "STARTER · 25 ⭐" },
  BASIC: { chat: 60, code: 15, addon: 5, label: "BASIC · 99 ⭐" },
  PLUS: { chat: 150, code: 40, addon: 15, label: "PLUS · 249 ⭐" },
  PRO: { chat: 350, code: 100, addon: 40, label: "PRO · 499 ⭐" },
  MAX: { chat: 800, code: 250, addon: 100, label: "MAX · 999 ⭐" },
  CREATOR: { chat: 60, code: 15, addon: 5, label: "BASIC · 99 ⭐" },
  "PRO FORGE": { chat: 350, code: 100, addon: 40, label: "PRO · 499 ⭐" },
  STUDIO: { chat: 800, code: 250, addon: 100, label: "MAX · 999 ⭐" }
};
const usage = new Map();

function idsFromEnv(name) {
  return new Set(String(process.env[name] || "").split(",").map(x => x.trim()).filter(x => /^\d+$/.test(x)));
}

export function getPlan(userId) {
  const id = String(userId || "");
  if (idsFromEnv("STUDIO_TELEGRAM_IDS").has(id)) return "MAX";
  if (idsFromEnv("PRO_FORGE_TELEGRAM_IDS").has(id)) return "PRO";
  if (idsFromEnv("CREATOR_TELEGRAM_IDS").has(id)) return "BASIC";
  return "FREE";
}

function currentUsage(userId) {
  const key = String(userId || "unknown");
  const day = new Date().toISOString().slice(0, 10);
  let entry = usage.get(key);
  if (!entry || entry.day !== day) {
    entry = { day, chat: 0, code: 0, addon: 0 };
    usage.set(key, entry);
  }
  return entry;
}

export function consumePlanUsage(userId, kind, planOverride) {
  const plan = TIERS[planOverride] ? planOverride : getPlan(userId);
  const limits = TIERS[plan];
  if (!Object.hasOwn(limits, kind)) return { ok: false, message: "Неизвестный тип запроса." };
  const entry = currentUsage(userId);
  if (entry[kind] >= limits[kind]) {
    const labels = { chat: "сообщений с РИН", code: "генераций кода/файлов", addon: "генераций Add-On" };
    return {
      ok: false,
      message: `⏳ Дневной лимит ${labels[kind]} для ${limits.label} исчерпан (${limits[kind]}). Счётчик обновится в 00:00 UTC. Посмотреть тарифы: /premium.`
    };
  }
  entry[kind] += 1;
  return { ok: true, used: entry[kind], limit: limits[kind], plan };
}

export function refundPlanUsage(userId, kind) {
  if (!["chat","code","addon"].includes(kind)) return false;
  const entry=currentUsage(userId);
  if (entry[kind] <= 0) return false;
  entry[kind]-=1;
  return true;
}

export function planSummary(plan) {
  const limits = TIERS[plan] || TIERS.FREE;
  return `⭐ NEXORA — ЛИМИТЫ РИН

${limits.label}

Лимиты в сутки (UTC):
• Диалоги: ${limits.chat}
• Код и файлы: ${limits.code}
• Minecraft Add-On: ${limits.addon}

Платные тарифы на 30 дней:
STARTER — 25 ⭐
BASIC — 99 ⭐
PLUS — 249 ⭐
PRO — 499 ⭐
MAX — 999 ⭐

Покупка: /premium
Отключить автопродление: /cancelpremium.`;
}
