const TIERS = {
  FREE: { chat: 12, code: 2, addon: 1, label: "FREE" },
  STARTER: { chat: 30, code: 5, addon: 2, label: "STARTER · 25 ⭐" },
  BASIC: { chat: 72, code: 15, addon: 5, label: "BASIC · 99 ⭐" },
  PLUS: { chat: 180, code: 40, addon: 15, label: "PLUS · 249 ⭐" },
  PRO: { chat: 420, code: 100, addon: 40, label: "PRO · 499 ⭐" },
  MAX: { chat: 960, code: 250, addon: 100, label: "MAX · 999 ⭐" },
  CREATOR: { chat: 72, code: 15, addon: 5, label: "BASIC · 99 ⭐" },
  "PRO FORGE": { chat: 420, code: 100, addon: 40, label: "PRO · 499 ⭐" },
  STUDIO: { chat: 960, code: 250, addon: 100, label: "MAX · 999 ⭐" }
};

let usageTableReady;
async function ensureUsageTable(pool) {
  if (!usageTableReady) {
    usageTableReady = pool.query(`
      CREATE TABLE IF NOT EXISTS nexora_daily_usage (
        telegram_user_id BIGINT NOT NULL,
        usage_date DATE NOT NULL,
        usage_kind TEXT NOT NULL CHECK (usage_kind IN ('chat','code','addon')),
        used INTEGER NOT NULL DEFAULT 0 CHECK (used >= 0),
        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        PRIMARY KEY (telegram_user_id, usage_date, usage_kind)
      )
    `).catch(error => { usageTableReady = null; throw error; });
  }
  await usageTableReady;
}

function idsFromEnv(name) {
  return new Set(String(process.env[name] || "").split(",").map(x => x.trim()).filter(x => /^\\d+$/.test(x)));
}

export function getPlan(userId) {
  const id = String(userId || "");
  if (idsFromEnv("STUDIO_TELEGRAM_IDS").has(id)) return "MAX";
  if (idsFromEnv("PRO_FORGE_TELEGRAM_IDS").has(id)) return "PRO";
  if (idsFromEnv("CREATOR_TELEGRAM_IDS").has(id)) return "BASIC";
  return "FREE";
}

export async function consumePlanUsage(pool, userId, kind, planOverride) {
  if (!pool) return { ok: false, message: "Учёт лимитов NEXORA временно недоступен. Попробуй позже." };
  const plan = TIERS[planOverride] ? planOverride : getPlan(userId);
  const limit = TIERS[plan][kind];
  if (!Number.isInteger(limit)) return { ok: false, message: "Неизвестный тип запроса." };
  try {
    await ensureUsageTable(pool);
    const result = await pool.query(`
      INSERT INTO nexora_daily_usage (telegram_user_id, usage_date, usage_kind, used)
      VALUES ($1, (NOW() AT TIME ZONE 'UTC')::date, $2, 1)
      ON CONFLICT (telegram_user_id, usage_date, usage_kind)
      DO UPDATE SET used = nexora_daily_usage.used + 1, updated_at = NOW()
      WHERE nexora_daily_usage.used < $3
      RETURNING used
    `, [String(userId), kind, limit]);
    if (result.rowCount) return { ok: true, used: Number(result.rows[0].used), limit, plan };
    const current = await pool.query(
      "SELECT used FROM nexora_daily_usage WHERE telegram_user_id=$1 AND usage_date=(NOW() AT TIME ZONE 'UTC')::date AND usage_kind=$2",
      [String(userId), kind]
    );
    const labels = { chat: "сообщений с РИН", code: "генераций кода/файлов", addon: "генераций Add-On" };
    return {
      ok: false,
      message: `⏳ Дневной лимит NEXORA для тарифа ${TIERS[plan].label} исчерпан: ${limit} ${labels[kind]}. Счётчик обновится в 00:00 UTC. Посмотреть тарифы: /premium.`,
      used: Number(current.rows[0]?.used || limit), limit, plan
    };
  } catch (error) {
    console.error("[NEXORA] Daily quota storage failed:", String(error?.message || error).slice(0, 180));
    return { ok: false, message: "Не удалось проверить лимит NEXORA. Запрос не выполнен, попробуй позже." };
  }
}


export async function refundPlanUsage(pool, userId, kind) {
  if (!pool || !userId || !["chat", "code", "addon"].includes(kind)) return false;
  try {
    await ensureUsageTable(pool);
    const result = await pool.query(`
      UPDATE nexora_daily_usage
      SET used = GREATEST(used - 1, 0), updated_at = NOW()
      WHERE telegram_user_id = $1
        AND usage_date = (NOW() AT TIME ZONE 'UTC')::date
        AND usage_kind = $2
        AND used > 0
      RETURNING used
    `, [String(userId), kind]);
    return result.rowCount > 0;
  } catch (error) {
    console.error("[NEXORA] Daily quota refund failed:", String(error?.message || error).slice(0, 180));
    return false;
  }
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
Автопродления нет.`;
}
