const TIERS = {
  FREE: { chat: 10, code: 2, addon: 2, label: "🆓 FREE" },
  CREATOR: { chat: 40, code: 12, addon: 8, label: "✨ CREATOR" },
  "PRO FORGE": { chat: 120, code: 40, addon: 25, label: "⚡ PRO FORGE" },
  STUDIO: { chat: 250, code: 80, addon: 50, label: "🏢 STUDIO" }
};
const usage = new Map();

function idsFromEnv(name) {
  return new Set(String(process.env[name] || "").split(",").map(x => x.trim()).filter(x => /^\d+$/.test(x)));
}

export function getPlan(userId) {
  const id = String(userId || "");
  if (idsFromEnv("STUDIO_TELEGRAM_IDS").has(id)) return "STUDIO";
  if (idsFromEnv("PRO_FORGE_TELEGRAM_IDS").has(id)) return "PRO FORGE";
  if (idsFromEnv("CREATOR_TELEGRAM_IDS").has(id)) return "CREATOR";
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
    const labels = { chat: "сообщений NEXUS", code: "генераций кода", addon: "генераций Add-On" };
    return {
      ok: false,
      message: `⏳ Дневной лимит ${labels[kind]} для ${limits.label} исчерпан (${limits[kind]}). Счётчик обновится в 00:00 UTC. Уровень можно посмотреть командой /plan.`
    };
  }
  entry[kind] += 1;
  return { ok: true, used: entry[kind], limit: limits[kind], plan };
}

export function planSummary(plan) {
  const limits = TIERS[plan] || TIERS.FREE;
  return `⭐ NEXORA — ТВОЙ УРОВЕНЬ\n\n${limits.label}\n\nЛимиты в сутки (UTC):\n• Диалоги с NEXUS: ${limits.chat}\n• Генерация файлов: ${limits.code}\n• Minecraft Add-On: ${limits.addon}\n\nПлатные тарифы на 30 дней:\n✨ CREATOR — 299 ⭐\n⚡ PRO FORGE — 699 ⭐\n🏢 STUDIO — 1499 ⭐\n\nПокупка: /premium\nОтключить автопродление: /cancelpremium.`;
}
