import express from "express";
import crypto from "node:crypto";
import pg from "pg";
import sharp from "sharp";
import { buildBedrockTexturePack, buildMcAddonFromZip } from "./minecraft.js";
import { generateAiAddon } from "./craftoryx-ai.js";
import { generateNexusReply, resetNexusSession } from "./craftoryx-nexus.js";
import { getPlan, consumePlanUsage, planSummary } from "./craftoryx-plans.js";

const app = express();
const PORT = Number(process.env.PORT || 3000);
const BOT_TOKEN = process.env.BOT_TOKEN || "";
const WEBHOOK_SECRET = process.env.TELEGRAM_WEBHOOK_SECRET || "";
const OWNER_ID = String(process.env.OWNER_TELEGRAM_ID || "");
// Telegram bot mode is isolated per chat: home, nexus, addon, or convert.
const botModes = new Map();
const botLastMessages = new Map();
const TERMS_VERSION = "2026-12-05";
const pool = process.env.DATABASE_URL ? new pg.Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: process.env.DATABASE_URL.includes("localhost") ? false : { rejectUnauthorized: false },
  max: 5,
  idleTimeoutMillis: 30000,
  connectionTimeoutMillis: 10000
}) : null;

app.disable("x-powered-by");
app.set("trust proxy", 1);
app.use((req, res, next) => {
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.setHeader("Referrer-Policy", "strict-origin-when-cross-origin");
  res.setHeader("Permissions-Policy", "camera=(), microphone=(), geolocation=()");
  next();
});
app.use(express.json({ limit: "100kb", strict: true }));
app.get(["/","/index.html"], (_req,res) => res.redirect(302, "https://t.me/NexOraGame7Bot"));
app.use(express.static("public", { extensions: ["html"] }));

const rateBuckets = new Map();
function rateLimit({ windowMs = 60000, max = 30 } = {}) {
  return (req, res, next) => {
    const key = String(req.ip || "unknown");
    const now = Date.now();
    let bucket = rateBuckets.get(key);
    if (!bucket || now - bucket.start > windowMs) bucket = { start: now, count: 0 };
    bucket.count++;
    rateBuckets.set(key, bucket);
    if (rateBuckets.size > 5000) {
      for (const [k, v] of rateBuckets) if (now - v.start > windowMs) rateBuckets.delete(k);
    }
    if (bucket.count > max) return res.status(429).json({ error: "Слишком много запросов. Попробуйте позже." });
    next();
  };
}

function verifyInitData(initData) {
  if (!BOT_TOKEN || typeof initData !== "string" || !initData || initData.length > 8192) return null;
  try {
    const params = new URLSearchParams(initData);
    const hash = params.get("hash");
    if (!hash || !/^[a-f0-9]{64}$/i.test(hash)) return null;
    params.delete("hash");
    const check = [...params.entries()].sort(([a], [b]) => a.localeCompare(b))
      .map(([k, v]) => `${k}=${v}`).join("\n");
    const secret = crypto.createHmac("sha256", "WebAppData").update(BOT_TOKEN).digest();
    const expected = crypto.createHmac("sha256", secret).update(check).digest("hex");
    const a = Buffer.from(expected, "hex"), b = Buffer.from(hash, "hex");
    if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) return null;
    const authDate = Number(params.get("auth_date") || 0);
    const now = Math.floor(Date.now() / 1000);
    if (!Number.isInteger(authDate) || authDate > now + 60 || now - authDate > 86400) return null;
    const user = JSON.parse(params.get("user") || "null");
    if (!user || !Number.isSafeInteger(Number(user.id)) || Number(user.id) <= 0) return null;
    return user;
  } catch { return null; }
}

function requireUser(req, res, next) {
  const user = verifyInitData(req.get("x-telegram-init-data") || "");
  if (!user?.id) return res.status(401).json({ error: "Откройте приложение через Telegram" });
  req.telegramUser = user;
  next();
}
function requireOwner(req, res, next) {
  if (!OWNER_ID || String(req.telegramUser?.id) !== OWNER_ID)
    return res.status(403).json({ error: "Доступ только владельцу" });
  next();
}
function text(value, max = 2000) {
  return typeof value === "string" ? value.trim().slice(0, max) : "";
}
function validId(value) {
  const n = Number(value);
  return Number.isSafeInteger(n) && n > 0 ? n : null;
}

async function ensureDb() {
  if (!pool) throw new Error("DATABASE_URL is not configured");
  await pool.query(`
    CREATE TABLE IF NOT EXISTS products (
      id BIGSERIAL PRIMARY KEY, title TEXT NOT NULL, description TEXT NOT NULL DEFAULT '',
      price_stars INTEGER NOT NULL CHECK(price_stars > 0), image_url TEXT DEFAULT '',
      category TEXT NOT NULL DEFAULT '', is_published BOOLEAN NOT NULL DEFAULT FALSE,
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS customers (
      telegram_user_id BIGINT PRIMARY KEY, username TEXT, first_name TEXT,
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS payment_support_cases (
      id BIGSERIAL PRIMARY KEY,
      telegram_user_id BIGINT NOT NULL,
      username TEXT,
      order_reference TEXT NOT NULL DEFAULT '',
      message TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'open' CHECK(status IN ('open','reviewing','resolved')),
      admin_reply TEXT,
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
      updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS bot_admins (
      telegram_user_id BIGINT PRIMARY KEY,
      added_by BIGINT NOT NULL,
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS plan_subscriptions (
      telegram_user_id BIGINT PRIMARY KEY,
      plan_key TEXT NOT NULL CHECK(plan_key IN ('CREATOR','PRO FORGE','STUDIO')),
      invoice_payload TEXT NOT NULL UNIQUE,
      telegram_payment_charge_id TEXT NOT NULL UNIQUE,
      expires_at TIMESTAMPTZ NOT NULL,
      is_cancelled BOOLEAN NOT NULL DEFAULT FALSE,
      updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE INDEX IF NOT EXISTS plan_subscriptions_expiry_idx ON plan_subscriptions(expires_at);
    CREATE TABLE IF NOT EXISTS rin_user_settings (telegram_user_id BIGINT PRIMARY KEY, personality TEXT NOT NULL DEFAULT 'standard', custom_personality TEXT NOT NULL DEFAULT '', work_mode TEXT NOT NULL DEFAULT 'normal', updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW());
    ALTER TABLE rin_user_settings ADD COLUMN IF NOT EXISTS work_mode TEXT NOT NULL DEFAULT 'normal';
    CREATE TABLE IF NOT EXISTS rin_saved_stickers (telegram_user_id BIGINT NOT NULL, file_id TEXT NOT NULL, file_unique_id TEXT NOT NULL, emoji TEXT NOT NULL DEFAULT '', set_name TEXT NOT NULL DEFAULT '', is_animated BOOLEAN NOT NULL DEFAULT FALSE, is_video BOOLEAN NOT NULL DEFAULT FALSE, updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), PRIMARY KEY(telegram_user_id,file_unique_id));
    CREATE TABLE IF NOT EXISTS rin_personality_access (telegram_user_id BIGINT PRIMARY KEY, plan_key TEXT NOT NULL, expires_at TIMESTAMPTZ NOT NULL, telegram_payment_charge_id TEXT NOT NULL UNIQUE, updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW());
    CREATE TABLE IF NOT EXISTS rin_personality_invoices (invoice_payload TEXT PRIMARY KEY, telegram_user_id BIGINT NOT NULL, plan_key TEXT NOT NULL, amount_stars INTEGER NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW());
    CREATE TABLE IF NOT EXISTS plan_invoice_payloads (
      invoice_payload TEXT PRIMARY KEY,
      telegram_user_id BIGINT NOT NULL,
      plan_key TEXT NOT NULL CHECK(plan_key IN ('CREATOR','PRO FORGE','STUDIO')),
      amount_stars INTEGER NOT NULL CHECK(amount_stars > 0),
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS plan_payment_events (
      telegram_payment_charge_id TEXT PRIMARY KEY,
      telegram_user_id BIGINT NOT NULL,
      plan_key TEXT NOT NULL,
      amount_stars INTEGER NOT NULL,
      expires_at TIMESTAMPTZ NOT NULL,
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE INDEX IF NOT EXISTS payment_support_open_idx ON payment_support_cases(status,created_at DESC);
    CREATE TABLE IF NOT EXISTS orders (
      id BIGSERIAL PRIMARY KEY, telegram_user_id BIGINT NOT NULL REFERENCES customers(telegram_user_id),
      product_id BIGINT REFERENCES products(id), quantity INTEGER NOT NULL CHECK(quantity > 0),
      total_stars INTEGER NOT NULL CHECK(total_stars > 0), invoice_payload TEXT UNIQUE NOT NULL,
      telegram_payment_charge_id TEXT UNIQUE, status TEXT NOT NULL DEFAULT 'pending'
        CHECK(status IN ('pending','paid','refunded','cancelled')),
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), paid_at TIMESTAMPTZ
    );
    ALTER TABLE orders ADD COLUMN IF NOT EXISTS terms_version TEXT;
    ALTER TABLE orders ADD COLUMN IF NOT EXISTS terms_accepted_at TIMESTAMPTZ;
    ALTER TABLE products ADD COLUMN IF NOT EXISTS reward_type TEXT NOT NULL DEFAULT 'none';
    ALTER TABLE products DROP CONSTRAINT IF EXISTS products_reward_type_check;
    ALTER TABLE products ADD CONSTRAINT products_reward_type_check CHECK(reward_type IN ('none','coins','tickets','xp','skin','vip_days','location','skill_points','case'));
    ALTER TABLE products ADD COLUMN IF NOT EXISTS reward_amount INTEGER NOT NULL DEFAULT 0 CHECK(reward_amount>=0);
    ALTER TABLE products ADD COLUMN IF NOT EXISTS reward_skin_id TEXT;
    ALTER TABLE orders ADD COLUMN IF NOT EXISTS fulfilled_at TIMESTAMPTZ;
    ALTER TABLE orders ADD COLUMN IF NOT EXISTS fulfillment_error TEXT;
    CREATE INDEX IF NOT EXISTS orders_user_created_idx ON orders(telegram_user_id, created_at DESC);
    CREATE INDEX IF NOT EXISTS products_published_created_idx ON products(is_published, created_at DESC);
    CREATE TABLE IF NOT EXISTS game_players (
      telegram_user_id BIGINT PRIMARY KEY,
      nickname TEXT NOT NULL DEFAULT 'Новичок',
      level INTEGER NOT NULL DEFAULT 1 CHECK(level BETWEEN 1 AND 1000),
      xp INTEGER NOT NULL DEFAULT 0 CHECK(xp >= 0),
      coins INTEGER NOT NULL DEFAULT 250 CHECK(coins >= 0),
      spin_tickets INTEGER NOT NULL DEFAULT 1 CHECK(spin_tickets >= 0),
      last_daily DATE,
      equipped_skin TEXT NOT NULL DEFAULT 'block_default',
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
      updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
      resources JSONB NOT NULL DEFAULT '{"wood":0,"stone":0,"coal":0,"iron":0,"crystal":0}'::jsonb,
      last_mine_at TIMESTAMPTZ
    );
    ALTER TABLE game_players ADD COLUMN IF NOT EXISTS resources JSONB NOT NULL DEFAULT '{"wood":0,"stone":0,"coal":0,"iron":0,"crystal":0}'::jsonb;
    ALTER TABLE game_players ADD COLUMN IF NOT EXISTS last_mine_at TIMESTAMPTZ;
    ALTER TABLE game_players ADD COLUMN IF NOT EXISTS craft_items JSONB NOT NULL DEFAULT '{}'::jsonb;
    ALTER TABLE game_players ADD COLUMN IF NOT EXISTS base_level INTEGER NOT NULL DEFAULT 1;
    ALTER TABLE game_players ADD COLUMN IF NOT EXISTS pickaxe_level INTEGER NOT NULL DEFAULT 1;
    ALTER TABLE game_players ADD COLUMN IF NOT EXISTS vip_until TIMESTAMPTZ;
    ALTER TABLE game_players ADD COLUMN IF NOT EXISTS game_state JSONB NOT NULL DEFAULT '{"story_step":0,"current_location":"forest","unlocked_locations":["forest"],"skills":{"scout":0,"trade":0,"lore":0},"story_path":[]}'::jsonb;
    ALTER TABLE game_players ADD COLUMN IF NOT EXISTS skill_points INTEGER NOT NULL DEFAULT 0 CHECK(skill_points>=0);
    CREATE TABLE IF NOT EXISTS game_case_inventory (
      telegram_user_id BIGINT NOT NULL REFERENCES game_players(telegram_user_id) ON DELETE CASCADE,
      case_id TEXT NOT NULL CHECK(case_id IN ('supporter','royal','mythic')),
      quantity INTEGER NOT NULL DEFAULT 0 CHECK(quantity>=0), updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
      PRIMARY KEY(telegram_user_id,case_id)
    );
    ALTER TABLE game_case_inventory DROP CONSTRAINT IF EXISTS game_case_inventory_case_id_check;
    CREATE TABLE IF NOT EXISTS game_case_claims (
      telegram_user_id BIGINT NOT NULL REFERENCES game_players(telegram_user_id),
      claim_date DATE NOT NULL DEFAULT CURRENT_DATE, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
      PRIMARY KEY(telegram_user_id, claim_date)
    );
    CREATE TABLE IF NOT EXISTS game_skins (
      id TEXT PRIMARY KEY, name TEXT NOT NULL, rarity TEXT NOT NULL,
      color TEXT NOT NULL, description TEXT NOT NULL DEFAULT '',
      weight INTEGER NOT NULL CHECK(weight > 0), duplicate_coins INTEGER NOT NULL DEFAULT 50
    );
    CREATE TABLE IF NOT EXISTS game_inventory (
      telegram_user_id BIGINT NOT NULL REFERENCES game_players(telegram_user_id) ON DELETE CASCADE,
      skin_id TEXT NOT NULL REFERENCES game_skins(id), quantity INTEGER NOT NULL DEFAULT 1 CHECK(quantity > 0),
      obtained_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), PRIMARY KEY(telegram_user_id, skin_id)
    );
    CREATE TABLE IF NOT EXISTS game_spin_history (
      id BIGSERIAL PRIMARY KEY, telegram_user_id BIGINT NOT NULL REFERENCES game_players(telegram_user_id),
      skin_id TEXT NOT NULL REFERENCES game_skins(id), created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS game_daily_claims (
      telegram_user_id BIGINT NOT NULL REFERENCES game_players(telegram_user_id),
      claim_date DATE NOT NULL DEFAULT CURRENT_DATE, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
      PRIMARY KEY(telegram_user_id, claim_date)
    );
    CREATE TABLE IF NOT EXISTS promo_codes (
      id BIGSERIAL PRIMARY KEY, code TEXT NOT NULL UNIQUE,
      reward_type TEXT NOT NULL CHECK(reward_type IN ('coins','tickets','xp')),
      reward_amount INTEGER NOT NULL CHECK(reward_amount BETWEEN 1 AND 1000000),
      max_uses INTEGER NOT NULL DEFAULT 0 CHECK(max_uses>=0), uses INTEGER NOT NULL DEFAULT 0 CHECK(uses>=0),
      expires_at TIMESTAMPTZ, active BOOLEAN NOT NULL DEFAULT TRUE, created_by BIGINT NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS promo_redemptions (
      promo_id BIGINT NOT NULL REFERENCES promo_codes(id), telegram_user_id BIGINT NOT NULL REFERENCES game_players(telegram_user_id),
      redeemed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), PRIMARY KEY(promo_id,telegram_user_id)
    );
    CREATE TABLE IF NOT EXISTS game_events (
      id BIGSERIAL PRIMARY KEY, title TEXT NOT NULL, description TEXT NOT NULL DEFAULT '',
      starts_at TIMESTAMPTZ NOT NULL, ends_at TIMESTAMPTZ NOT NULL,
      reward_type TEXT NOT NULL DEFAULT 'coins' CHECK(reward_type IN ('coins','tickets','xp')),
      reward_amount INTEGER NOT NULL DEFAULT 0 CHECK(reward_amount BETWEEN 0 AND 1000000),
      active BOOLEAN NOT NULL DEFAULT TRUE, created_by BIGINT NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), CHECK(ends_at>starts_at)
    );
    CREATE TABLE IF NOT EXISTS admin_audit_log (
      id BIGSERIAL PRIMARY KEY, admin_telegram_id BIGINT NOT NULL, action TEXT NOT NULL,
      details JSONB NOT NULL DEFAULT '{}'::jsonb, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE INDEX IF NOT EXISTS promo_redemptions_user_idx ON promo_redemptions(telegram_user_id,redeemed_at DESC);
    CREATE INDEX IF NOT EXISTS game_events_active_idx ON game_events(active,starts_at,ends_at);

    INSERT INTO game_skins(id,name,rarity,color,description,weight,duplicate_coins) VALUES
      ('block_default','Исследователь','Обычный','#91a78a','Классический кубический стиль',4200,40),
      ('moss_guard','Мшистый страж','Обычный','#78966a','Страж древнего леса',3000,40),
      ('copper_miner','Медный шахтёр','Необычный','#c47b4b','Следы шахтёрских экспедиций',1600,80),
      ('ice_wanderer','Ледяной странник','Редкий','#72c8df','Холодный блеск северных земель',750,140),
      ('ember_knight','Рыцарь пепла','Эпический','#e47742','Доспехи из глубин лавовых пещер',350,260),
      ('ender_sentinel','Страж Края','Легендарный','#a77bdf','Фиолетовое сияние измерения',90,600),
      ('void_crown','Корона пустоты','Артефакт','#f2f0dc','Артефакт из забытого мира',10,1500)
    ON CONFLICT(id) DO NOTHING;
    INSERT INTO products(title,description,price_stars,image_url,category,is_published,reward_type,reward_amount,reward_skin_id)
    SELECT v.title,v.description,v.price,'',v.category,TRUE,v.reward_type,v.amount,v.ref
    FROM (VALUES
      ('Набор первопроходца','5 билетов для бесплатных кейсов. Зачисляются на баланс.',60,'Наборы','tickets',5,''),
      ('Кошель исследователя','1200 игровых монет для навыков и открытия локаций.',80,'Наборы','coins',1200,''),
      ('VIP на 7 дней','Семь дней VIP-статуса в профиле.',75,'VIP','vip_days',7,''),
      ('VIP на 30 дней','Месяц VIP-статуса в профиле.',250,'VIP','vip_days',30,''),
      ('Портал: Ледяные земли','Постоянно открывает локацию Ледяные земли.',120,'Наборы','location',1,'glacier'),
      ('Портал: Пепельные пустоши','Постоянно открывает Пепельные пустоши.',180,'Наборы','location',1,'ember'),
      ('Портал: Измерение пустоты','Постоянно открывает Измерение пустоты.',260,'Наборы','location',1,'void'),
      ('Пять очков навыков','5 очков навыков для развития персонажа.',90,'Наборы','skill_points',5,''),
      ('Скин: Страж Края','Легендарный образ. После оплаты появится в коллекции.',300,'Премиум-скины','skin',1,'ender_sentinel'),
      ('Скин: Корона пустоты','Артефактный образ. После оплаты появится в коллекции.',450,'Премиум-скины','skin',1,'void_crown')
    ) AS v(title,description,price,category,reward_type,amount,ref)
    WHERE NOT EXISTS(SELECT 1 FROM products p WHERE p.title=v.title);
  `);
}


// CRAFTORYX game API: all rewards and inventory changes are server-authoritative.
app.get("/api/game/profile", requireUser, rateLimit({ max: 60 }), async (req,res) => {
  try {
    const id=String(req.telegramUser.id);
    await pool.query("INSERT INTO game_players(telegram_user_id,nickname) VALUES($1,$2) ON CONFLICT DO NOTHING",[id,text(req.telegramUser.first_name,32)||"Новичок"]);
    await pool.query("INSERT INTO game_inventory(telegram_user_id,skin_id) VALUES($1,'block_default') ON CONFLICT DO NOTHING",[id]);
    const p=await pool.query("SELECT telegram_user_id,nickname,level,xp,coins,spin_tickets,equipped_skin,last_daily,resources,craft_items,base_level,pickaxe_level,vip_until,game_state,skill_points FROM game_players WHERE telegram_user_id=$1",[id]);
    const inv=await pool.query("SELECT s.id,s.name,s.rarity,s.color,s.description,i.quantity,i.obtained_at FROM game_inventory i JOIN game_skins s ON s.id=i.skin_id WHERE i.telegram_user_id=$1 ORDER BY s.weight ASC",[id]);
    const skins=await pool.query("SELECT id,name,rarity,color,description FROM game_skins ORDER BY weight DESC");
    const recent=await pool.query("SELECT h.created_at,s.name,s.rarity,s.color FROM game_spin_history h JOIN game_skins s ON s.id=h.skin_id WHERE h.telegram_user_id=$1 ORDER BY h.id DESC LIMIT 8",[id]);
    const daily=await pool.query("SELECT EXISTS(SELECT 1 FROM game_daily_claims WHERE telegram_user_id=$1 AND claim_date=CURRENT_DATE) AS claimed",[id]);
    res.setHeader("Cache-Control","no-store");
    res.json({player:p.rows[0],inventory:inv.rows,skins:skins.rows,recent:recent.rows,daily_claimed_today:daily.rows[0].claimed});
  } catch (error) { console.error("[CRAFTORYX] /api/game/profile failed:", error); res.status(503).json({error:"Игровой мир временно недоступен"}); }
});

app.post("/api/game/daily", requireUser, rateLimit({ max: 5 }), async (req,res) => {
  const id=String(req.telegramUser.id), client=await pool.connect();
  try {
    await client.query("BEGIN");
    await client.query("INSERT INTO game_players(telegram_user_id,nickname) VALUES($1,$2) ON CONFLICT DO NOTHING",[id,text(req.telegramUser.first_name,32)||"Новичок"]);
    const claim=await client.query("INSERT INTO game_daily_claims(telegram_user_id,claim_date) VALUES($1,CURRENT_DATE) ON CONFLICT DO NOTHING RETURNING telegram_user_id",[id]);
    if(!claim.rowCount){await client.query("ROLLBACK");return res.status(409).json({error:"Ежедневная награда уже получена"});}
    const p=await client.query("UPDATE game_players SET spin_tickets=spin_tickets+1,coins=coins+75,updated_at=NOW() WHERE telegram_user_id=$1 RETURNING spin_tickets,coins",[id]);
    await client.query("COMMIT");res.json({ok:true,reward:{tickets:1,coins:75},player:p.rows[0]});
  } catch {await client.query("ROLLBACK").catch(()=>{});res.status(500).json({error:"Не удалось получить награду"});}
  finally{client.release();}
});

app.get("/api/game/cases", requireUser, rateLimit({ max: 60 }), async (req,res) => {
  try { const {rows}=await pool.query("SELECT case_id,quantity FROM game_case_inventory WHERE telegram_user_id=$1 ORDER BY case_id",[String(req.telegramUser.id)]); res.setHeader("Cache-Control","no-store"); res.json(rows); }
  catch { res.status(503).json({error:"Инвентарь кейсов временно недоступен"}); }
});

app.get("/api/game/cases/catalog", requireUser, rateLimit({ max: 60 }), async (req,res) => {
  try {
    const {rows}=await pool.query("SELECT reward_skin_id,id,price_stars FROM products WHERE reward_type='case' AND is_published=TRUE");
    const prices=new Map(rows.map(row=>[row.reward_skin_id,{product_id:row.id,price_stars:Number(row.price_stars)}]));
    const owned=await pool.query("SELECT case_id,quantity FROM game_case_inventory WHERE telegram_user_id=$1",[String(req.telegramUser.id)]);
    const counts=new Map(owned.rows.map(row=>[row.case_id,Number(row.quantity)]));
    res.setHeader("Cache-Control","no-store"); res.json(DONATE_CASES.map(item=>({...item,...(prices.get(item.id)||{}),quantity:counts.get(item.id)||0})));
  } catch { res.status(503).json({error:"Каталог кейсов временно недоступен"}); }
});

app.post("/api/game/cases/open", requireUser, rateLimit({ max: 8 }), async (req,res) => {
  const id=String(req.telegramUser.id),caseId=text(req.body?.case_id,32);
  const legacy={supporter:{coins:500,tickets:2,xp:250,skins:["moss_guard"]},royal:{coins:1500,tickets:5,xp:1000,skins:["ice_wanderer","copper_miner"]},mythic:{coins:3000,tickets:10,xp:2500,skins:["ember_knight","ender_sentinel"]}};
  const reward=DONATE_CASES_BY_ID[caseId]||legacy[caseId];
  if(!reward)return res.status(400).json({error:"Неизвестный тип кейса"});
  const client=await pool.connect();
  try {
    await client.query("BEGIN");
    const balance=await client.query("SELECT quantity FROM game_case_inventory WHERE telegram_user_id=$1 AND case_id=$2 FOR UPDATE",[id,caseId]);
    if(!balance.rowCount||Number(balance.rows[0].quantity)<1){await client.query("ROLLBACK");return res.status(409).json({error:"Такого кейса нет в инвентаре. Сначала приобрети его в магазине."});}
    await client.query("UPDATE game_case_inventory SET quantity=quantity-1,updated_at=NOW() WHERE telegram_user_id=$1 AND case_id=$2",[id,caseId]);
    await client.query("UPDATE game_players SET coins=coins+$2,spin_tickets=spin_tickets+$3,xp=xp+$4,updated_at=NOW() WHERE telegram_user_id=$1",[id,reward.coins,reward.tickets,reward.xp]);
    const opened=[];
    for(const skinId of reward.skins){const skin=await client.query("SELECT id,name,rarity,color FROM game_skins WHERE id=$1",[skinId]);if(!skin.rowCount)throw new Error("Case skin reward is not configured: "+skinId);await client.query("INSERT INTO game_inventory(telegram_user_id,skin_id,quantity) VALUES($1,$2,1) ON CONFLICT(telegram_user_id,skin_id) DO UPDATE SET quantity=game_inventory.quantity+1",[id,skinId]);await client.query("INSERT INTO game_spin_history(telegram_user_id,skin_id) VALUES($1,$2)",[id,skinId]);opened.push(skin.rows[0]);}
    const p=await client.query("SELECT coins,spin_tickets,xp FROM game_players WHERE telegram_user_id=$1",[id]);
    await client.query("COMMIT"); res.json({ok:true,case_id:caseId,reward:{coins:reward.coins,tickets:reward.tickets,xp:reward.xp,skins:opened},player:p.rows[0]});
  } catch(e) { await client.query("ROLLBACK").catch(()=>{}); console.error("[CRAFTORYX] case open failed:",e.message); res.status(500).json({error:"Не удалось открыть кейс"}); }
  finally { client.release(); }
});
app.post("/api/game/spin", requireUser, rateLimit({ max: 8 }), async (req,res) => {
  const id=String(req.telegramUser.id), client=await pool.connect();
  try {
    await client.query("BEGIN");
    await client.query("INSERT INTO game_players(telegram_user_id,nickname) VALUES($1,$2) ON CONFLICT DO NOTHING",[id,text(req.telegramUser.first_name,32)||"Новичок"]);
    const p=await client.query("SELECT spin_tickets FROM game_players WHERE telegram_user_id=$1 FOR UPDATE",[id]);
    if(Number(p.rows[0].spin_tickets)<1){await client.query("ROLLBACK");return res.status(409).json({error:"Нет билетов. Заберите ежедневную награду."});}
    const q=await client.query("SELECT id,name,rarity,color,weight,duplicate_coins FROM game_skins ORDER BY id");
    const total=q.rows.reduce((a,x)=>a+Number(x.weight),0);
    let roll=crypto.randomInt(total), chosen=q.rows[q.rows.length-1];
    for(const item of q.rows){roll-=Number(item.weight);if(roll<0){chosen=item;break;}}
    const owned=await client.query("SELECT quantity FROM game_inventory WHERE telegram_user_id=$1 AND skin_id=$2 FOR UPDATE",[id,chosen.id]);
    let duplicate=false,coins=0;
    if(owned.rowCount){duplicate=true;coins=Number(chosen.duplicate_coins);await client.query("UPDATE game_inventory SET quantity=quantity+1 WHERE telegram_user_id=$1 AND skin_id=$2",[id,chosen.id]);await client.query("UPDATE game_players SET coins=coins+$2 WHERE telegram_user_id=$1",[id,coins]);}
    else await client.query("INSERT INTO game_inventory(telegram_user_id,skin_id) VALUES($1,$2)",[id,chosen.id]);
    await client.query("UPDATE game_players SET spin_tickets=spin_tickets-1,updated_at=NOW() WHERE telegram_user_id=$1",[id]);
    await client.query("INSERT INTO game_spin_history(telegram_user_id,skin_id) VALUES($1,$2)",[id,chosen.id]);
    const updated=await client.query("SELECT level,xp,coins,spin_tickets FROM game_players WHERE telegram_user_id=$1",[id]);
    await client.query("COMMIT");
    res.json({ok:true,skin:{id:chosen.id,name:chosen.name,rarity:chosen.rarity,color:chosen.color},duplicate,coins_awarded:coins,player:updated.rows[0]});
  } catch {await client.query("ROLLBACK").catch(()=>{});res.status(500).json({error:"Колесо временно остановлено"});}
  finally{client.release();}
});

app.post("/api/game/mine", requireUser, rateLimit({ max: 90 }), async (req,res) => {
  const allowed={wood:1,stone:1,coal:2,iron:3,crystal:5};
  const resource=String(req.body?.resource||"");
  if(!Object.hasOwn(allowed,resource)) return res.status(400).json({error:"Неизвестный блок"});
  try {
    const result=await pool.query(
      "UPDATE game_players SET resources=jsonb_set(resources,ARRAY[$2],to_jsonb(COALESCE((resources->>$2)::int,0)+1),true),xp=xp+2,last_mine_at=NOW(),updated_at=NOW() WHERE telegram_user_id=$1 AND (last_mine_at IS NULL OR last_mine_at < NOW()-INTERVAL '650 milliseconds') RETURNING resources,xp,level",
      [req.telegramUser.id,resource]
    );
    if(!result.rowCount) return res.status(429).json({error:"Подожди немного перед следующей добычей"});
    res.json({ok:true,resources:result.rows[0].resources,xp:result.rows[0].xp,level:result.rows[0].level});
  } catch { res.status(500).json({error:"Не удалось добыть ресурс"}); }
});

app.post("/api/game/craft", requireUser, rateLimit({ max: 20 }), async (req,res) => {
  const recipes = {
    wooden_pickaxe: {name:"Деревянная кирка",cost:{wood:8,stone:0,coal:0,iron:0,crystal:0},kind:"tool"},
    iron_pickaxe: {name:"Железная кирка",cost:{wood:5,stone:10,coal:4,iron:8,crystal:0},kind:"tool"},
    crystal_lantern: {name:"Кристальный фонарь",cost:{wood:3,stone:4,coal:2,iron:0,crystal:5},kind:"decor"}
  };
  const id=String(req.body?.recipe||"");
  const recipe=recipes[id];
  if(!recipe) return res.status(400).json({error:"Неизвестный рецепт"});
  const client=await pool.connect();
  try {
    await client.query("BEGIN");
    const q=await client.query("SELECT resources,craft_items,pickaxe_level FROM game_players WHERE telegram_user_id=$1 FOR UPDATE",[req.telegramUser.id]);
    if(!q.rowCount) throw new Error("Профиль не найден");
    const row=q.rows[0], resources=row.resources||{}, items=row.craft_items||{};
    if(id==="wooden_pickaxe" && (Number(row.pickaxe_level)>1 || Number(items.wooden_pickaxe||0)>0)) throw new Error("Деревянная кирка уже создана или у тебя есть кирка лучше");
    if(id==="iron_pickaxe" && Number(row.pickaxe_level)>=2) throw new Error("Железная кирка уже создана");
    for(const [key,amount] of Object.entries(recipe.cost)) if(Number(resources[key]||0)<amount) throw new Error("Не хватает ресурсов для: "+recipe.name);
    for(const [key,amount] of Object.entries(recipe.cost)) resources[key]=Number(resources[key]||0)-amount;
    items[id]=Number(items[id]||0)+1;
    const pickaxe=id==="iron_pickaxe"?2:id==="wooden_pickaxe"?1:Number(row.pickaxe_level);
    await client.query("UPDATE game_players SET resources=$2::jsonb,craft_items=$3::jsonb,pickaxe_level=$4,updated_at=NOW() WHERE telegram_user_id=$1",[req.telegramUser.id,JSON.stringify(resources),JSON.stringify(items),pickaxe]);
    await client.query("COMMIT");
    res.json({ok:true,resources,items,pickaxe_level:pickaxe,crafted:recipe.name});
  } catch(e) {
    await client.query("ROLLBACK");
    res.status(400).json({error:e.message||"Не удалось создать предмет"});
  } finally { client.release(); }
});

// Persistent narrative, coin-funded regions and skill progression.
app.post("/api/game/story-action",requireUser,rateLimit({max:30}),async(req,res)=>{
 const action=String(req.body?.action||"");if(!["forest","merchant","ruins"].includes(action))return res.status(400).json({error:"Неизвестный выбор"});
 const id=String(req.telegramUser.id),c=await pool.connect();
 try{await c.query("BEGIN");const q=await c.query("SELECT game_state FROM game_players WHERE telegram_user_id=$1 FOR UPDATE",[id]);if(!q.rowCount)throw Error("Профиль не найден");
 const st=q.rows[0].game_state||{},step=Math.min(100,Number(st.story_step||0)),sk=st.skills||{};
 if(step>=100)throw Error("Ты завершил все 100 глав. Финал уже записан в летопись героя.");
 const flags={clues:0,allies:0,seals:0,villain_awareness:0,...(st.story_flags||{})};
 if(action==="forest"){flags.clues++;flags.villain_awareness++;}
 if(action==="merchant"){flags.allies++;flags.villain_awareness=Math.max(0,flags.villain_awareness-1);}
 if(action==="ruins"){flags.seals++;flags.villain_awareness+=2;}
 const chapter=step+1,act=Math.ceil(chapter/10);
 const xp=Math.round((24+step*4)*(1+Number(sk.scout||0)*.1)),coins=Math.round((28+step*5)*(1+Number(sk.trade||0)*.1)),loreEvery=Math.max(1,3-Number(sk.lore||0)),skillPointReward=step%loreEvery===loreEvery-1?1:0;
 const villain={name:"Моррак, Пожиратель Рассвета",awareness:flags.villain_awareness,seal_strength:flags.seals,allied_factions:flags.allies,known_clues:flags.clues};
 const next={...st,story_step:chapter,current_location:action==="merchant"?"outpost":action==="ruins"?"ruins":"forest",last_choice:action,story_path:[...(st.story_path||[]),action].slice(-100),story_flags:flags,villain,story_act:act,story_finished:chapter===100};
 const p=await c.query("UPDATE game_players SET game_state=$2::jsonb,xp=xp+$3,coins=coins+$4,skill_points=skill_points+$5,updated_at=NOW() WHERE telegram_user_id=$1 RETURNING game_state,xp,coins,skill_points",[id,JSON.stringify(next),xp,coins,skillPointReward]);
 await c.query("COMMIT");res.json({ok:true,state:p.rows[0].game_state,reward:{xp,coins,skill_points:skillPointReward},player:p.rows[0]});
 }catch(e){await c.query("ROLLBACK").catch(()=>{});res.status(400).json({error:e.message||"Не удалось сохранить выбор"});}finally{c.release();}
});

app.post("/api/game/location/unlock",requireUser,rateLimit({max:10}),async(req,res)=>{
 const costs={glacier:300,ember:600,void:1000},loc=String(req.body?.location||""),cost=costs[loc];if(!cost)return res.status(400).json({error:"Неизвестная локация"});
 const id=String(req.telegramUser.id),c=await pool.connect();try{await c.query("BEGIN");const q=await c.query("SELECT coins,game_state FROM game_players WHERE telegram_user_id=$1 FOR UPDATE",[id]);if(!q.rowCount)throw Error("Профиль не найден");
 const st=q.rows[0].game_state||{},unlocked=st.unlocked_locations||["forest"];if(unlocked.includes(loc))throw Error("Локация уже открыта");if(Number(q.rows[0].coins)<cost)throw Error("Не хватает монет. Локацию можно открыть в магазине.");
 const next={...st,unlocked_locations:[...unlocked,loc],current_location:loc};const p=await c.query("UPDATE game_players SET coins=coins-$2,game_state=$3::jsonb,updated_at=NOW() WHERE telegram_user_id=$1 RETURNING coins,game_state",[id,cost,JSON.stringify(next)]);await c.query("COMMIT");res.json({ok:true,coins:p.rows[0].coins,state:p.rows[0].game_state});
 }catch(e){await c.query("ROLLBACK").catch(()=>{});res.status(400).json({error:e.message||"Не удалось открыть локацию"});}finally{c.release();}
});
app.post("/api/game/skill/upgrade",requireUser,rateLimit({max:20}),async(req,res)=>{
 const skill=String(req.body?.skill||"");if(!["scout","trade","lore"].includes(skill))return res.status(400).json({error:"Неизвестный навык"});
 const id=String(req.telegramUser.id),c=await pool.connect();try{await c.query("BEGIN");const q=await c.query("SELECT coins,skill_points,game_state FROM game_players WHERE telegram_user_id=$1 FOR UPDATE",[id]);if(!q.rowCount)throw Error("Профиль не найден");
 const st=q.rows[0].game_state||{},skills={scout:0,trade:0,lore:0,...(st.skills||{})},level=Number(skills[skill]||0),cost=100*(level+1);
 if(level>=5)throw Error("Максимальный уровень");if(Number(q.rows[0].coins)<cost)throw Error("Не хватает монет: "+cost);if(Number(q.rows[0].skill_points)<1)throw Error("Нужно 1 очко навыка — получай их за историю или в магазине.");
 skills[skill]=level+1;const next={...st,skills};const p=await c.query("UPDATE game_players SET coins=coins-$2,skill_points=skill_points-1,game_state=$3::jsonb,updated_at=NOW() WHERE telegram_user_id=$1 RETURNING coins,skill_points,game_state",[id,cost,JSON.stringify(next)]);await c.query("COMMIT");res.json({ok:true,...p.rows[0]});
 }catch(e){await c.query("ROLLBACK").catch(()=>{});res.status(400).json({error:e.message||"Не удалось улучшить навык"});}finally{c.release();}
});

app.post("/api/game/equip", requireUser, rateLimit({ max: 20 }), async (req,res) => {
  const skinId=text(req.body?.skin_id,48);
  try{
    const result=await pool.query("UPDATE game_players SET equipped_skin=$2,updated_at=NOW() WHERE telegram_user_id=$1 AND EXISTS(SELECT 1 FROM game_inventory WHERE telegram_user_id=$1 AND skin_id=$2) RETURNING equipped_skin",[req.telegramUser.id,skinId]);
    if(!result.rowCount)return res.status(400).json({error:"Этот скин ещё не открыт"});
    res.json({ok:true,equipped_skin:result.rows[0].equipped_skin});
  }catch{res.status(500).json({error:"Не удалось надеть скин"});}
});


app.get("/api/game/events",requireUser,async(_req,res)=>{
 try{const q=await pool.query("SELECT id,title,description,starts_at,ends_at,reward_type,reward_amount FROM game_events WHERE active=TRUE AND starts_at<=NOW() AND ends_at>NOW() ORDER BY starts_at ASC LIMIT 20");res.setHeader("Cache-Control","no-store");res.json(q.rows)}
 catch{res.status(503).json({error:"Не удалось загрузить события"});}
});
app.get("/api/owner/dashboard",requireUser,requireOwner,rateLimit({max:30}),async(_req,res)=>{
 try{const [p,o,stars,pc,ev,recent]=await Promise.all([
 pool.query("SELECT COUNT(*)::int total,COUNT(*) FILTER(WHERE updated_at>NOW()-INTERVAL '24 hours')::int active_24h FROM game_players"),
 pool.query("SELECT COUNT(*)::int total FROM orders"),pool.query("SELECT COALESCE(SUM(total_stars),0)::bigint total FROM orders WHERE status='paid'"),
 pool.query("SELECT COUNT(*)::int total,COUNT(*) FILTER(WHERE active)::int active FROM promo_codes"),
 pool.query("SELECT COUNT(*)::int total,COUNT(*) FILTER(WHERE active AND starts_at<=NOW() AND ends_at>NOW())::int live FROM game_events"),
 pool.query("SELECT telegram_user_id,nickname,level,coins,spin_tickets,updated_at FROM game_players ORDER BY updated_at DESC LIMIT 20")]);
 res.setHeader("Cache-Control","no-store");res.json({stats:{players:p.rows[0].total,active_24h:p.rows[0].active_24h,orders:o.rows[0].total,paid_stars:String(stars.rows[0].total),promos:pc.rows[0],events:ev.rows[0]},players:recent.rows});
 }catch{res.status(503).json({error:"Не удалось загрузить панель администратора"});}
});
app.get("/api/owner/promos",requireUser,requireOwner,async(_req,res)=>{try{res.json((await pool.query("SELECT id,code,reward_type,reward_amount,max_uses,uses,expires_at,active,created_at FROM promo_codes ORDER BY id DESC LIMIT 100")).rows)}catch{res.status(503).json({error:"Не удалось загрузить промокоды"});}});
app.post("/api/owner/promos",requireUser,requireOwner,rateLimit({max:20}),async(req,res)=>{
 const code=text(req.body?.code,32).toUpperCase(),type=String(req.body?.reward_type||""),amount=Number(req.body?.reward_amount),max=Number(req.body?.max_uses||0),expires=text(req.body?.expires_at,40);
 if(!/^[A-Z0-9_-]{3,32}$/.test(code)||!["coins","tickets","xp"].includes(type)||!Number.isSafeInteger(amount)||amount<1||amount>1000000||!Number.isSafeInteger(max)||max<0||max>1000000)return res.status(400).json({error:"Проверь код, награду и лимит активаций"});
 try{const q=await pool.query("INSERT INTO promo_codes(code,reward_type,reward_amount,max_uses,expires_at,created_by) VALUES($1,$2,$3,$4,$5,$6) RETURNING id,code,reward_type,reward_amount,max_uses,uses,expires_at,active,created_at",[code,type,amount,max,expires||null,req.telegramUser.id]);await pool.query("INSERT INTO admin_audit_log(admin_telegram_id,action,details) VALUES($1,'promo_created',$2::jsonb)",[req.telegramUser.id,JSON.stringify({code,type,amount,max})]);res.status(201).json(q.rows[0])}
 catch(e){res.status(e.code==="23505"?409:400).json({error:e.code==="23505"?"Такой промокод уже существует":"Не удалось создать промокод"});}
});
app.patch("/api/owner/promos/:id",requireUser,requireOwner,async(req,res)=>{const id=validId(req.params.id);if(!id)return res.status(400).json({error:"Некорректный ID"});if(typeof req.body?.active!=="boolean")return res.status(400).json({error:"Укажи active"});try{const q=await pool.query("UPDATE promo_codes SET active=$2 WHERE id=$1 RETURNING id,code,active",[id,req.body.active]);if(!q.rowCount)return res.sendStatus(404);res.json(q.rows[0])}catch{res.status(500).json({error:"Не удалось изменить промокод"});}});
app.get("/api/owner/events",requireUser,requireOwner,async(_req,res)=>{try{res.json((await pool.query("SELECT id,title,description,starts_at,ends_at,reward_type,reward_amount,active,created_at FROM game_events ORDER BY id DESC LIMIT 100")).rows)}catch{res.status(503).json({error:"Не удалось загрузить события"});}});
app.post("/api/owner/events",requireUser,requireOwner,rateLimit({max:15}),async(req,res)=>{
 const title=text(req.body?.title,100),description=text(req.body?.description,1000),start=new Date(req.body?.starts_at),end=new Date(req.body?.ends_at),type=String(req.body?.reward_type||"coins"),amount=Number(req.body?.reward_amount||0);
 if(!title||!Number.isFinite(start.getTime())||!Number.isFinite(end.getTime())||end<=start||!["coins","tickets","xp"].includes(type)||!Number.isSafeInteger(amount)||amount<0||amount>1000000)return res.status(400).json({error:"Проверь название, даты и награду события"});
 try{const q=await pool.query("INSERT INTO game_events(title,description,starts_at,ends_at,reward_type,reward_amount,created_by) VALUES($1,$2,$3,$4,$5,$6,$7) RETURNING *",[title,description,start.toISOString(),end.toISOString(),type,amount,req.telegramUser.id]);await pool.query("INSERT INTO admin_audit_log(admin_telegram_id,action,details) VALUES($1,'event_created',$2::jsonb)",[req.telegramUser.id,JSON.stringify({id:q.rows[0].id,title})]);res.status(201).json(q.rows[0])}
 catch{res.status(500).json({error:"Не удалось создать событие"});}
});
app.patch("/api/owner/events/:id",requireUser,requireOwner,async(req,res)=>{const id=validId(req.params.id);if(!id)return res.status(400).json({error:"Некорректный ID"});if(typeof req.body?.active!=="boolean")return res.status(400).json({error:"Укажи active"});try{const q=await pool.query("UPDATE game_events SET active=$2 WHERE id=$1 RETURNING id,title,active",[id,req.body.active]);if(!q.rowCount)return res.sendStatus(404);res.json(q.rows[0])}catch{res.status(500).json({error:"Не удалось изменить событие"});}});
app.post("/api/owner/grant",requireUser,requireOwner,rateLimit({max:30}),async(req,res)=>{
 const userId=validId(req.body?.telegram_user_id),type=String(req.body?.reward_type||""),amount=Number(req.body?.amount),columns={coins:"coins",tickets:"spin_tickets",xp:"xp"};
 if(!userId||!columns[type]||!Number.isSafeInteger(amount)||amount<1||amount>1000000)return res.status(400).json({error:"Проверь Telegram ID, тип и количество"});
 try{await pool.query("INSERT INTO game_players(telegram_user_id,nickname) VALUES($1,'Игрок') ON CONFLICT DO NOTHING",[userId]);const q=await pool.query(`UPDATE game_players SET ${columns[type]}=${columns[type]}+$2,updated_at=NOW() WHERE telegram_user_id=$1 RETURNING telegram_user_id,coins,spin_tickets,xp`,[userId,amount]);await pool.query("INSERT INTO admin_audit_log(admin_telegram_id,action,details) VALUES($1,'reward_granted',$2::jsonb)",[req.telegramUser.id,JSON.stringify({userId,type,amount})]);res.json({ok:true,player:q.rows[0]})}
 catch{res.status(500).json({error:"Не удалось выдать награду"});}
});
app.get("/api/owner/audit",requireUser,requireOwner,async(_req,res)=>{try{res.json((await pool.query("SELECT id,action,details,created_at FROM admin_audit_log ORDER BY id DESC LIMIT 100")).rows)}catch{res.status(503).json({error:"Не удалось загрузить журнал"});}});
app.post("/api/game/redeem",requireUser,rateLimit({max:8}),async(req,res)=>{
 const code=text(req.body?.code,32).toUpperCase();if(!/^[A-Z0-9_-]{3,32}$/.test(code))return res.status(400).json({error:"Проверь промокод"});const client=await pool.connect();
 try{await client.query("BEGIN");await client.query("INSERT INTO game_players(telegram_user_id,nickname) VALUES($1,$2) ON CONFLICT DO NOTHING",[req.telegramUser.id,text(req.telegramUser.first_name,32)||"Новичок"]);const q=await client.query("SELECT * FROM promo_codes WHERE code=$1 FOR UPDATE",[code]);
 if(!q.rowCount||!q.rows[0].active||(q.rows[0].expires_at&&new Date(q.rows[0].expires_at)<=new Date())||(q.rows[0].max_uses>0&&q.rows[0].uses>=q.rows[0].max_uses))throw Error("Промокод недействителен или закончились активации");
 const p=q.rows[0],used=await client.query("INSERT INTO promo_redemptions(promo_id,telegram_user_id) VALUES($1,$2) ON CONFLICT DO NOTHING RETURNING promo_id",[p.id,req.telegramUser.id]);if(!used.rowCount)throw Error("Ты уже активировал этот промокод");
 const col={coins:"coins",tickets:"spin_tickets",xp:"xp"}[p.reward_type];await client.query(`UPDATE game_players SET ${col}=${col}+$2,updated_at=NOW() WHERE telegram_user_id=$1`,[req.telegramUser.id,p.reward_amount]);await client.query("UPDATE promo_codes SET uses=uses+1 WHERE id=$1",[p.id]);await client.query("COMMIT");res.json({ok:true,reward_type:p.reward_type,reward_amount:p.reward_amount});
 }catch(e){await client.query("ROLLBACK").catch(()=>{});res.status(400).json({error:e.message||"Не удалось активировать промокод"});}finally{client.release();}
});

app.get("/api/health", async (_req, res) => {
  try {
    if (!pool) return res.status(503).json({ ok: false, database: "not_configured" });
    await pool.query("SELECT 1");
    res.json({ ok: true, database: "ok" });
  } catch {
    res.status(503).json({ ok: false, database: "error" });
  }
});

app.get("/api/me", requireUser, async (req, res) => {
  res.setHeader("Cache-Control", "no-store");
  res.json({ id: String(req.telegramUser.id), first_name: text(req.telegramUser.first_name, 64), username: text(req.telegramUser.username, 64), is_owner: Boolean(OWNER_ID && String(req.telegramUser.id) === OWNER_ID) });
});

app.get("/api/products", requireUser, rateLimit({ max: 120 }), async (_req, res) => {
  try {
    const { rows } = await pool.query(
      "SELECT id,title,description,price_stars,image_url,category,reward_type,reward_amount,reward_skin_id FROM products WHERE is_published=TRUE ORDER BY created_at DESC"
    );
    res.setHeader("Cache-Control", "no-store");
    res.json(rows);
  } catch { res.status(503).json({ error: "Каталог временно недоступен" }); }
});

app.get("/api/me/orders", requireUser, rateLimit({ max: 30 }), async (req, res) => {
  try {
    const { rows } = await pool.query(
      `SELECT o.id,o.quantity,o.total_stars,o.status,o.created_at,o.paid_at,
              p.title,p.image_url
       FROM orders o LEFT JOIN products p ON p.id=o.product_id
       WHERE o.telegram_user_id=$1 ORDER BY o.created_at DESC LIMIT 100`,
      [req.telegramUser.id]
    );
    res.json(rows);
  } catch { res.status(503).json({ error: "История заказов временно недоступна" }); }
});

app.get("/api/owner/orders", requireUser, requireOwner, rateLimit({ max: 30 }), async (_req, res) => {
  try {
    const { rows } = await pool.query(
      `SELECT o.id,o.telegram_user_id,o.product_id,o.quantity,o.total_stars,o.status,
              o.telegram_payment_charge_id,o.created_at,o.paid_at,p.title,c.username,c.first_name
       FROM orders o LEFT JOIN products p ON p.id=o.product_id
       LEFT JOIN customers c ON c.telegram_user_id=o.telegram_user_id
       ORDER BY o.created_at DESC LIMIT 200`
    );
    res.json(rows);
  } catch { res.status(503).json({ error: "Не удалось загрузить заказы" }); }
});

app.post("/api/owner/orders/:id/refund", requireUser, requireOwner, rateLimit({ max: 5 }), async (req, res) => {
  const id = validId(req.params.id);
  if (!id) return res.status(400).json({ error: "Некорректный ID заказа" });
  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    const q = await client.query(
      "SELECT id,telegram_user_id,telegram_payment_charge_id,status FROM orders WHERE id=$1 FOR UPDATE",
      [id]
    );
    if (!q.rowCount) { await client.query("ROLLBACK"); return res.sendStatus(404); }
    const order = q.rows[0];
    if (order.status === "refunded") { await client.query("COMMIT"); return res.json({ ok: true, status: "refunded" }); }
    if (order.status !== "paid" || !order.telegram_payment_charge_id) {
      await client.query("ROLLBACK");
      return res.status(409).json({ error: "Возврат доступен только для оплаченного заказа" });
    }
    const tg = await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/refundStarPayment`, {
      method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ user_id: String(order.telegram_user_id), telegram_payment_charge_id: order.telegram_payment_charge_id }),
      signal: AbortSignal.timeout(12000)
    });
    const data = await tg.json();
    if (!tg.ok || !data.ok) {
      await client.query("ROLLBACK");
      return res.status(502).json({ error: "Telegram не подтвердил возврат. Статус заказа не изменён." });
    }
    await client.query("UPDATE orders SET status='refunded' WHERE id=$1 AND status='paid'", [id]);
    await client.query("COMMIT");
    res.json({ ok: true, status: "refunded" });
  } catch {
    await client.query("ROLLBACK").catch(() => {});
    res.status(500).json({ error: "Не удалось выполнить возврат" });
  } finally { client.release(); }
});

app.get("/api/owner/products", requireUser, requireOwner, async (_req, res) => {
  try {
    const { rows } = await pool.query("SELECT * FROM products ORDER BY created_at DESC LIMIT 200");
    res.json(rows);
  } catch { res.status(503).json({ error: "Не удалось загрузить товары" }); }
});

app.post("/api/owner/products", requireUser, requireOwner, rateLimit({ max: 20 }), async (req, res) => {
  const title = text(req.body?.title, 120);
  const description = text(req.body?.description, 2000);
  const price = Number(req.body?.price_stars);
  const image = text(req.body?.image_url, 1000);
  const category = text(req.body?.category, 80);
  const published = req.body?.is_published !== false;
  const rewardType = String(req.body?.reward_type || "none");
  const rewardAmount = Number(req.body?.reward_amount || 0);
  const rewardSkin = text(req.body?.reward_skin_id,48) || null;
  if (!["none","coins","tickets","xp","skin","vip_days","location","skill_points"].includes(rewardType) || !Number.isSafeInteger(rewardAmount) || rewardAmount < 0 || rewardAmount > 1000000 || (["coins","tickets","xp","vip_days"].includes(rewardType) && rewardAmount < 1) || (rewardType==="skin" && !rewardSkin)) return res.status(400).json({error:"Настрой корректную игровую награду"});
  if (!title || !Number.isSafeInteger(price) || price < 1 || price > 100000000)
    return res.status(400).json({ error: "Укажите название и корректную цену в Stars" });
  if (image && !/^https:\/\//i.test(image)) return res.status(400).json({ error: "Ссылка на изображение должна начинаться с https://" });
  try {
    const { rows } = await pool.query(
      "INSERT INTO products(title,description,price_stars,image_url,category,is_published,reward_type,reward_amount,reward_skin_id) VALUES($1,$2,$3,$4,$5,$6,$7,$8,$9) RETURNING *",
      [title, description, price, image, category, published, rewardType, rewardAmount, rewardSkin]
    );
    res.status(201).json(rows[0]);
  } catch { res.status(500).json({ error: "Не удалось сохранить товар" }); }
});

app.patch("/api/owner/products/:id", requireUser, requireOwner, rateLimit({ max: 30 }), async (req, res) => {
  const id = validId(req.params.id);
  if (!id) return res.status(400).json({ error: "Некорректный ID товара" });
  const body = req.body || {};
  const fields = [];
  const values = [];
  const add = (column, value) => { values.push(value); fields.push(`${column}=$${values.length}`); };
  if ("title" in body) {
    const v = text(body.title, 120); if (!v) return res.status(400).json({ error: "Название не может быть пустым" }); add("title", v);
  }
  if ("description" in body) add("description", text(body.description, 2000));
  if ("price_stars" in body) {
    const v = Number(body.price_stars); if (!Number.isSafeInteger(v) || v < 1 || v > 100000000) return res.status(400).json({ error: "Некорректная цена" }); add("price_stars", v);
  }
  if ("image_url" in body) {
    const v = text(body.image_url, 1000); if (v && !/^https:\/\//i.test(v)) return res.status(400).json({ error: "Изображение должно иметь HTTPS-ссылку" }); add("image_url", v);
  }
  if ("category" in body) add("category", text(body.category, 80));
  if ("reward_type" in body) { const v=String(body.reward_type); if(!["none","coins","tickets","xp","skin","vip_days","location","skill_points"].includes(v))return res.status(400).json({error:"Тип награды недопустим"}); add("reward_type",v); }
  if ("reward_amount" in body) { const v=Number(body.reward_amount); if(!Number.isSafeInteger(v)||v<0||v>1000000)return res.status(400).json({error:"Некорректное количество награды"}); add("reward_amount",v); }
  if ("reward_skin_id" in body) add("reward_skin_id",text(body.reward_skin_id,48)||null);
  if ("is_published" in body) {
    if (typeof body.is_published !== "boolean") return res.status(400).json({ error: "Некорректный статус публикации" });
    add("is_published", body.is_published);
  }
  if (!fields.length) return res.status(400).json({ error: "Нет полей для изменения" });
  values.push(id);
  try {
    const { rows } = await pool.query(
      `UPDATE products SET ${fields.join(",")},updated_at=NOW() WHERE id=$${values.length} RETURNING *`, values
    );
    if (!rows.length) return res.sendStatus(404);
    res.json(rows[0]);
  } catch { res.status(500).json({ error: "Не удалось обновить товар" }); }
});

// Soft-delete keeps historical order references intact.
app.delete("/api/owner/products/:id", requireUser, requireOwner, async (req, res) => {
  const id = validId(req.params.id);
  if (!id) return res.status(400).json({ error: "Некорректный ID товара" });
  try {
    const result = await pool.query("UPDATE products SET is_published=FALSE,updated_at=NOW() WHERE id=$1", [id]);
    if (!result.rowCount) return res.sendStatus(404);
    res.json({ ok: true });
  } catch { res.status(500).json({ error: "Не удалось скрыть товар" }); }
});

app.post("/api/checkout", requireUser, rateLimit({ max: 8 }), async (req, res) => {
  if (!pool || !BOT_TOKEN) return res.status(503).json({ error: "Оплата пока не настроена" });
  const productId = validId(req.body?.product_id);
  const quantity = Number(req.body?.quantity ?? 1);
  if (req.body?.accepted_terms !== true || req.body?.terms_version !== TERMS_VERSION)
    return res.status(400).json({ error: "Подтвердите согласие с актуальными документами CRAFTORYX" });
  if (!productId || !Number.isInteger(quantity) || quantity < 1 || quantity > 10)
    return res.status(400).json({ error: "Некорректный товар или количество" });
  const client = await pool.connect();
  let payload;
  try {
    const p = await client.query("SELECT id,title,price_stars FROM products WHERE id=$1 AND is_published=TRUE", [productId]);
    if (!p.rowCount) return res.status(404).json({ error: "Товар не найден" });
    const product = p.rows[0], total = Number(product.price_stars) * quantity;
    if (!Number.isSafeInteger(total) || total < 1) return res.status(400).json({ error: "Некорректная сумма заказа" });
    payload = crypto.randomUUID();
    await client.query(
      "INSERT INTO customers(telegram_user_id,username,first_name) VALUES($1,$2,$3) ON CONFLICT(telegram_user_id) DO UPDATE SET username=EXCLUDED.username,first_name=EXCLUDED.first_name,updated_at=NOW()",
      [req.telegramUser.id, req.telegramUser.username || null, req.telegramUser.first_name || null]
    );
    await client.query(
      "INSERT INTO orders(telegram_user_id,product_id,quantity,total_stars,invoice_payload,terms_version,terms_accepted_at) VALUES($1,$2,$3,$4,$5,$6,NOW())",
      [req.telegramUser.id, productId, quantity, total, payload, TERMS_VERSION]
    );
    const tg = await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/createInvoiceLink`, {
      method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ title: product.title.slice(0, 32), description: product.title.slice(0, 255), payload, currency: "XTR", prices: [{ label: product.title.slice(0, 32), amount: total }] }),
      signal: AbortSignal.timeout(12000)
    });
    const data = await tg.json();
    if (!tg.ok || !data.ok || typeof data.result !== "string") {
      await pool.query("UPDATE orders SET status='cancelled' WHERE invoice_payload=$1 AND status='pending'", [payload]);
      return res.status(502).json({ error: "Telegram не создал счёт. Попробуйте позже." });
    }
    res.json({ invoice_url: data.result });
  } catch {
    if (payload) await pool.query("UPDATE orders SET status='cancelled' WHERE invoice_payload=$1 AND status='pending'", [payload]).catch(() => {});
    res.status(502).json({ error: "Не удалось создать заказ. Попробуйте позже." });
  } finally { client.release(); }
});

app.post("/api/telegram-webhook", async (req, res) => {
  const supplied = req.get("x-telegram-bot-api-secret-token") || "";
  if (!WEBHOOK_SECRET || supplied.length !== WEBHOOK_SECRET.length ||
      !crypto.timingSafeEqual(Buffer.from(supplied), Buffer.from(WEBHOOK_SECRET))) return res.sendStatus(401);
  if (!pool || !BOT_TOKEN) return res.sendStatus(503);
  try {
    const update = req.body || {};
    const message = update.message;
    const chatId = message?.chat?.id;
    const rawText = typeof message?.text === "string" ? message.text.trim() : "";
    const command = rawText.split(/\s+/)[0].split("@")[0].toLowerCase();
    const args = rawText.split(/\s+/).slice(1);
    const deleteBotMessage = async (targetChat, messageId) => {
      if (!targetChat || !messageId) return;
      await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/deleteMessage`, {
        method:"POST", headers:{"content-type":"application/json"},
        body:JSON.stringify({chat_id:targetChat,message_id:messageId}),
        signal:AbortSignal.timeout(8000)
      }).catch(()=>{});
    };
    const sendBot = async (textValue, reply_markup, targetChat=chatId) => {
      // Keep every answer visible. Deleting the previous bot message caused race conditions
      // when Telegram delivered several user updates close together.
      const replyTo = message?.chat?.id === targetChat ? message.message_id : undefined;
      // Inline navigation belongs only to explicit entry/menu commands.
      // Attaching the full keyboard to every answer creates a wall of duplicate buttons.
      const showMainMenu = Boolean(reply_markup) && message && ["/start","/menu","/help"].includes(command);
      return fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendMessage`, {
        method: "POST", headers: { "content-type": "application/json" },
        body: JSON.stringify({ chat_id: targetChat, text: textValue, ...(showMainMenu ? { reply_markup } : {}), ...(replyTo ? { reply_parameters: { message_id: replyTo, allow_sending_without_reply: true } } : {}), disable_web_page_preview: true }),
        signal: AbortSignal.timeout(10000)
      });
    };
    const sendDirect = async (targetChat, textValue, reply_markup) => fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendMessage`, {
      method:"POST", headers:{"content-type":"application/json"},
      body:JSON.stringify({chat_id:targetChat,text:textValue,reply_markup,disable_web_page_preview:true}),
      signal:AbortSignal.timeout(10000)
    });

    const rinModeCards = [
      {key:"normal",title:"ОБЫЧНЫЙ РЕЖИМ",subtitle:"Спокойный баланс и живой диалог",accent:"#8b5cf6",symbol:"✦",description:"Универсальный режим на каждый день."},
      {key:"concise",title:"КРАТКИЕ ОТВЕТЫ",subtitle:"Только суть. Никакой воды.",accent:"#22d3ee",symbol:"⚡",description:"Коротко, чётко и по делу."},
      {key:"detailed",title:"ПОДРОБНЫЙ РЕЖИМ",subtitle:"Глубина, примеры и нюансы",accent:"#c084fc",symbol:"◈",description:"Разбирает тему подробно и понятно."},
      {key:"steps",title:"ПОШАГОВАЯ ПОМОЩЬ",subtitle:"План → действия → результат",accent:"#34d399",symbol:"➜",description:"Ведёт по этапам и помогает проверить результат."},
      {key:"developer",title:"РЕЖИМ РАЗРАБОТЧИКА",subtitle:"Код, архитектура и отладка",accent:"#60a5fa",symbol:"⌘",description:"Фокус на качестве кода и технических решениях."},
      {key:"project",title:"ПРОЕКТНЫЙ РЕЖИМ",subtitle:"От идеи до готового проекта",accent:"#f472b6",symbol:"◇",description:"Собирает цельный план реализации и критерии готовности."}
    ];
    const rinModeImageCache = new Map();
    const renderRinModeCard = async card => {
      if (rinModeImageCache.has(card.key)) return rinModeImageCache.get(card.key);
      const esc = value => String(value).replace(/[&<>"]/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[ch]));
      const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="960" height="600" viewBox="0 0 960 600">
        <defs>
          <linearGradient id="bg" x2="1" y2="1"><stop stop-color="#080a12"/><stop offset=".55" stop-color="#171326"/><stop offset="1" stop-color="#080b13"/></linearGradient>
          <radialGradient id="glow"><stop stop-color="${card.accent}" stop-opacity=".42"/><stop offset="1" stop-color="${card.accent}" stop-opacity="0"/></radialGradient>
          <linearGradient id="coat" x2="1" y2="1"><stop stop-color="#303044"/><stop offset="1" stop-color="#090a12"/></linearGradient>
          <linearGradient id="hair" x2="1" y2="1"><stop stop-color="#252333"/><stop offset="1" stop-color="#05060b"/></linearGradient>
        </defs>
        <rect width="960" height="600" rx="34" fill="url(#bg)"/>
        <circle cx="330" cy="285" r="290" fill="url(#glow)"/>
        <path d="M35 90H925M35 510H925" stroke="${card.accent}" stroke-opacity=".22"/>
        <path d="M65 120L180 120M780 470L895 470" stroke="${card.accent}" stroke-width="3" stroke-linecap="round"/>
        <circle cx="720" cy="180" r="100" fill="none" stroke="${card.accent}" stroke-opacity=".17" stroke-width="2"/>
        <circle cx="720" cy="180" r="72" fill="none" stroke="${card.accent}" stroke-opacity=".13" stroke-width="2" stroke-dasharray="5 12"/>
        <g transform="translate(125 72)">
          <path d="M95 425Q110 315 170 292L265 292Q335 320 350 425Z" fill="url(#coat)" stroke="#55516c" stroke-width="3"/>
          <path d="M178 300L218 370L260 300L278 425H160Z" fill="#080910"/>
          <path d="M182 283L220 333L258 283L245 270H195Z" fill="#d5b9b2"/>
          <path d="M165 160Q164 70 220 65Q294 69 286 172L275 245Q255 286 218 286Q178 278 160 235Z" fill="#d6b7b0"/>
          <path d="M153 190Q118 90 181 43Q226 4 282 52Q322 86 289 190L275 144L253 117L226 145L205 112L178 152L170 213Z" fill="url(#hair)" stroke="#454052" stroke-width="4"/>
          <path d="M163 170Q185 135 205 151M236 151Q258 135 278 163" fill="none" stroke="#181522" stroke-width="9" stroke-linecap="round"/>
          <path d="M183 190L204 190M239 190L260 190" stroke="${card.accent}" stroke-width="7" stroke-linecap="round"/>
          <path d="M213 225L229 225" stroke="#8f626b" stroke-width="4" stroke-linecap="round"/>
          <path d="M171 249Q218 270 266 245" fill="none" stroke="#9d7778" stroke-width="3"/>
          <path d="M144 319L108 405M295 318L335 405" stroke="#55516c" stroke-width="9" stroke-linecap="round"/>
          <path d="M178 296L218 352L258 296" fill="none" stroke="${card.accent}" stroke-opacity=".8" stroke-width="3"/>
          <path d="M170 100L198 78L214 111L238 74L272 104" fill="none" stroke="#55516c" stroke-width="4"/>
        </g>
        <g fill="${card.accent}" font-family="Arial,sans-serif">
          <text x="535" y="270" font-size="54" font-weight="800" letter-spacing="2">${esc(card.symbol)}</text>
          <text x="535" y="330" font-size="34" font-weight="800" letter-spacing="1.5" fill="#f5f2ff">${esc(card.title)}</text>
          <text x="535" y="375" font-size="21" fill="#c9c4d7">${esc(card.subtitle)}</text>
          <text x="535" y="445" font-size="17" letter-spacing="4" fill="#8f8aa2">R I N  /  N E X O R A</text>
        </g>
        <path d="M535 400H865" stroke="${card.accent}" stroke-opacity=".55" stroke-width="2"/>
      </svg>`;
      const rendered = await sharp(Buffer.from(svg)).png().toBuffer();
      rinModeImageCache.set(card.key, rendered);
      return rendered;
    };
    const sendRinModeCard = async (targetChat, card) => {
      const photo = await renderRinModeCard(card);
      const form = new FormData();
      form.append("chat_id", String(targetChat));
      form.append("photo", new Blob([photo], {type:"image/png"}), "rin-" + card.key + ".png");
      form.append("caption", card.title + "\n" + card.subtitle + "\n\n" + card.description);
      form.append("reply_markup", JSON.stringify({inline_keyboard:[[{text:"Выбрать режим",callback_data:"rin_mode_"+card.key}]]}));
      const response = await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendPhoto",{method:"POST",body:form,signal:AbortSignal.timeout(20000)});
      const result = await response.json();
      if(!response.ok || !result.ok) throw new Error(result.description || "Не удалось отправить карточку режима");
      return result;
    };
    const PLAN_CATALOG = {
      CREATOR: { title:"CREATOR", price:299, chat:40, code:12, addon:8 },
      "PRO FORGE": { title:"PRO FORGE", price:699, chat:120, code:40, addon:25 },
      STUDIO: { title:"STUDIO", price:1499, chat:250, code:80, addon:50 }
    };
    const createPlanInvoice = async (userId, planKey) => {
      const plan=PLAN_CATALOG[planKey];
      if(!plan) throw new Error("Неизвестный тариф");
      const payload="nxplan_"+planKey.toLowerCase().replace(/[^a-z]+/g,"_")+"_"+crypto.randomUUID();
      // Each invoice has a durable payload record; active access is granted only after Telegram confirms payment.
      await pool.query("INSERT INTO plan_invoice_payloads(invoice_payload,telegram_user_id,plan_key,amount_stars) VALUES($1,$2,$3,$4)",[payload,String(userId),planKey,plan.price]);
      const response=await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/createInvoiceLink`,{
        method:"POST",headers:{"content-type":"application/json"},
        body:JSON.stringify({title:"NEXORA "+plan.title,description:"Подписка на 30 дней. Автоматическое продление каждые 30 дней.",payload,provider_token:"",currency:"XTR",prices:[{label:plan.title,amount:plan.price}],subscription_period:2592000}),
        signal:AbortSignal.timeout(12000)
      });
      const data=await response.json();
      if(!response.ok||!data.ok||!data.result) throw new Error(data.description||"Telegram не создал счёт");
      return data.result;
    };
    const clearLastBotMessage = async (targetChat=chatId) => {
      const previous = botLastMessages.get(String(targetChat));
      if (previous) { await deleteBotMessage(targetChat, previous); botLastMessages.delete(String(targetChat)); }
    };
    const modeKey = String(chatId || "");
    const currentMode = () => botModes.get(modeKey) || "nexus";
    const mainKeyboard = { inline_keyboard: [
      [{ text: "🤖 ИИ РИН", callback_data: "mode_nexus", style: "primary" }],
      [{ text: "⚙️ Режимы работы РИНА", callback_data: "rin_settings" }],
      [{ text: "⭐ Купить подписку", callback_data: "mc_premium", style: "success" }],
      [{ text: "🆘 Поддержка", callback_data: "bot_support" }, { text: "❔ Help", callback_data: "nexus_chat_help" }]
    ] };
    const getRinSettings = async id => {
      await pool.query("INSERT INTO rin_user_settings(telegram_user_id) VALUES($1) ON CONFLICT DO NOTHING",[String(id)]);
      const q=await pool.query("SELECT work_mode FROM rin_user_settings WHERE telegram_user_id=$1",[String(id)]); return q.rows[0];
    };
    const showRinSettings = async (chat,id) => {
      const x=await getRinSettings(id);
      const names={normal:"Обычный",concise:"Краткие ответы",detailed:"Подробные объяснения",steps:"Пошаговая помощь",developer:"Разработчик",project:"Проектный режим"};
      const access=await pool.query("SELECT plan_key FROM rin_personality_access WHERE telegram_user_id=$1 AND expires_at>NOW()",[String(id)]);
      const tier=access.rows[0]?.plan_key||"";
      await sendDirect(chat,"⚙️ РЕЖИМЫ РАБОТЫ РИНА\nЛичность РИНА постоянна и не меняется. Здесь выбирается только формат помощи.\nСейчас: "+(names[x.work_mode]||names.normal)+"\n\nВыбери карточку режима ниже. У каждого режима — свой образ РИНА.\nБесплатно: обычный, краткий, подробный.\nRIN PLUS — 99 ⭐ / 30 дней: пошаговая помощь и режим разработчика.\nRIN ULTRA — 249 ⭐ / 30 дней: все режимы и проектный режим.\nТекущий доступ: "+(tier||"бесплатный"));
      try {
        for (const card of rinModeCards) await sendRinModeCard(chat,card);
      } catch (error) {
        console.error("RIN mode cards error:", error?.message || error);
        await sendDirect(chat,"Не удалось загрузить одну из картинок. Режимы всё равно доступны кнопками ниже.");
        await sendDirect(chat,"Выбери режим:",{inline_keyboard:rinModeCards.map(card=>[{text:card.title,callback_data:"rin_mode_"+card.key}])});
      }
      await sendDirect(chat,"⭐ ДОПОЛНИТЕЛЬНЫЙ ДОСТУП\nRIN PLUS — 99 ⭐ / 30 дней\nRIN ULTRA — 249 ⭐ / 30 дней",{inline_keyboard:[[{text:"RIN PLUS · 99 ⭐",callback_data:"rin_buy_PLUS"}],[{text:"RIN ULTRA · 249 ⭐",callback_data:"rin_buy_ULTRA"}]]});
    };
    const isBotAdmin = async (userId) => {
      if (OWNER_ID && String(userId) === OWNER_ID) return true;
      const result = await pool.query("SELECT 1 FROM bot_admins WHERE telegram_user_id=$1",[String(userId)]);
      return result.rowCount > 0;
    };
    const isOwner = (userId) => Boolean(OWNER_ID && String(userId) === OWNER_ID);
    const safeSecretMatch = (provided, expected) => {
      if (!expected || typeof provided !== "string") return false;
      const a=Buffer.from(provided), b=Buffer.from(expected);
      return a.length===b.length && a.length>=24 && crypto.timingSafeEqual(a,b);
    };
    const ensurePlayer = async (u) => {
      await pool.query("INSERT INTO game_players(telegram_user_id,nickname) VALUES($1,$2) ON CONFLICT DO NOTHING", [String(u.id), text(u.first_name,32)||"Игрок"]);
    };
    const showProfile = async (u, targetChat=chatId) => {
      await ensurePlayer(u);
      const q=await pool.query("SELECT nickname,level,xp,coins,spin_tickets FROM game_players WHERE telegram_user_id=$1",[String(u.id)]);
      const p=q.rows[0];
      await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendMessage`,{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({chat_id:targetChat,text:`👤 ПРОФИЛЬ CRAFTORYX\n\n${p.nickname}\nУровень: ${p.level} · XP: ${p.xp}\n🪙 Монеты: ${p.coins}\n🎟 Билеты: ${p.spin_tickets}\n\nТвой прогресс сохраняется в аккаунте Telegram.`,reply_markup:mainKeyboard}),signal:AbortSignal.timeout(10000)});
    };
    const showCollection = async (u,targetChat=chatId) => {
      await ensurePlayer(u);
      await pool.query("INSERT INTO game_inventory(telegram_user_id,skin_id) VALUES($1,'block_default') ON CONFLICT DO NOTHING",[String(u.id)]);
      const q=await pool.query("SELECT s.name,s.rarity,i.quantity FROM game_inventory i JOIN game_skins s ON s.id=i.skin_id WHERE i.telegram_user_id=$1 ORDER BY s.weight ASC,s.name",[String(u.id)]);
      const body=q.rows.length?q.rows.map(x=>"• "+x.name+" — "+x.rarity+(x.quantity>1?" × "+x.quantity:"")).join("\n"):"Коллекция пока пуста.";
      await sendBot("🎨 ТВОЯ КОЛЛЕКЦИЯ\n\n"+body,mainKeyboard,targetChat);
    };
    if (message?.document) {
      if (currentMode() !== "convert") {
        await sendBot("📦 Чтобы файл попал именно в конвертер, сначала выбери «КОНВЕРТЕР ZIP → MCADDON» в меню. Режимы не смешиваются.", mainKeyboard);
        return res.sendStatus(200);
      }
      const doc = message.document, name = String(doc.file_name || "minecraft-mod.zip");
      const ext = name.toLowerCase().split(".").pop();
      if (!["zip","jar","mcaddon","mcpack"].includes(ext)) {
        await sendBot("Принимаю ZIP/MCADDON для упаковки Bedrock Add-On и ZIP/JAR с Java-текстурами. Отправь файл как документ.", mainKeyboard);
        return res.sendStatus(200);
      }
      if (Number(doc.file_size || 0) > 18 * 1024 * 1024) {
        await sendBot("Файл слишком большой. Лимит загрузки — 18 МБ.", mainKeyboard);
        return res.sendStatus(200);
      }
      await sendBot("🔎 Проверяю архив: ищу готовые Behavior/Resource Packs или Java-текстуры…");
      try {
        const fileInfoResponse = await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/getFile?file_id="+encodeURIComponent(doc.file_id), {signal:AbortSignal.timeout(10000)});
        const fileInfo = await fileInfoResponse.json();
        if (!fileInfoResponse.ok || !fileInfo.ok || !fileInfo.result?.file_path) throw new Error("Telegram не смог получить файл.");
        const download = await fetch("https://api.telegram.org/file/bot"+BOT_TOKEN+"/"+fileInfo.result.file_path, {signal:AbortSignal.timeout(20000)});
        if (!download.ok) throw new Error("Не удалось скачать архив из Telegram.");
        const bytes = Buffer.from(await download.arrayBuffer());
        let converted;
        if (["zip","mcaddon","mcpack"].includes(ext)) {
          try { converted = buildMcAddonFromZip(bytes, name); }
          catch (addonError) { if (ext !== "zip") throw addonError; converted = buildBedrockTexturePack(bytes, name); }
        } else { converted = buildBedrockTexturePack(bytes, name); }
        const form = new FormData();
        form.append("chat_id", String(chatId));
        form.append("document", new Blob([converted.buffer], {type:"application/zip"}), converted.fileName);
        form.append("caption", "✅ Файл Minecraft готов.\n"+converted.report);
        await clearLastBotMessage(chatId);
        const sent = await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendDocument", {method:"POST",body:form,signal:AbortSignal.timeout(30000)});
        const sentData = await sent.json();
        if (!sent.ok || !sentData.ok) throw new Error("Telegram не смог отправить готовый файл.");
      } catch (error) {
        await sendBot("⚠️ Не получилось обработать архив.\n\n"+String(error?.message || "Ошибка обработки архива").slice(0,700)+"\n\nZIP должен содержать корректные Bedrock manifest.json, либо Java-архив должен содержать PNG в assets/<namespace>/textures/.", mainKeyboard);
      }
      return res.sendStatus(200);
    }
    if (message && command === "/start") {
      botModes.set(modeKey, "home");
      const firstName = String(message.from?.first_name || "игрок").replace(/[&<>"]/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[ch]));
      const welcome = `🤖 NEXORA — ИИ-ПОМОЩНИК\n\nПривет, ${firstName}! Я РИН. Просто напиши, что нужно сделать: ответить на вопрос, создать файл или код, собрать Add-On, конвертировать архив или помочь с другими функциями проекта.\n\nВсе задачи выполняются через обычный диалог. Файлы можешь просто прикрепить к сообщению.\n\n⭐ Подписка — кнопка ниже. Поддержка и помощь тоже в меню.`;
      await sendBot(welcome, mainKeyboard);
      return res.sendStatus(200);
    }
    if (message && ["/help","/menu"].includes(command)) {
      botModes.set(modeKey, "nexus");
      await sendBot("🤖 NEXORA — ПОМОЩЬ\n\nПросто напиши задачу обычным сообщением. РИН поможет с вопросами, кодом, файлами, Minecraft Add-On и конвертацией поддерживаемых архивов. Документы и изображения прикрепляй прямо в чат.\n\n⭐ Покупка подписки — кнопка «Купить подписку».\n🆘 Если что-то не работает — «Поддержка».\n\nКоманды меню: /ai, /premium, /support, /help.", mainKeyboard);
      return res.sendStatus(200);
    }
    if (message && command === "/collection") { await showCollection(message.from); return res.sendStatus(200); }
    if (message && command === "/profile") { await showProfile(message.from); return res.sendStatus(200); }
    if (message && ["/convert","/formats"].includes(command)) {
      botModes.set(modeKey, "convert");
      await sendBot("📦 КОНВЕРТАЦИЯ В BEDROCK\n\n• ZIP с Bedrock manifest.json → .mcaddon (Behavior/Resource Pack).\n• ZIP/JAR с Java PNG в assets/<namespace>/textures/ → .mcpack.\n• /generate описание → AI-генерация .mcaddon с Behavior Pack + Resource Pack.\n\nПоддержка: Java resource packs и мод-архивы, в которых есть стандартные PNG-текстуры. Java-код, Forge/Fabric API, рецепты, сущности и поведение блоков не конвертируются автоматически.", mainKeyboard);
      return res.sendStatus(200);
    }
    if (message && command === "/ai") {
      botModes.set(modeKey, "nexus");
      const prompt=args.join(" ").trim();
      if(prompt) {
        const activePlanRows=await pool.query("SELECT plan_key FROM plan_subscriptions WHERE telegram_user_id=$1 AND expires_at>NOW()",[String(message.from.id)]);
        const quota=consumePlanUsage(message.from?.id,"chat",activePlanRows.rows[0]?.plan_key||getPlan(message.from?.id));
        if(!quota.ok){await sendBot(quota.message);return res.sendStatus(200);}
        try {
          const result=await generateNexusReply(String(chatId)+":"+String(message.from?.id),prompt,"chat");
          await sendBot("🤖 РИН\n\n"+result.text);
          if(result.buffer){const form=new FormData();form.append("chat_id",String(chatId));form.append("document",new Blob([result.buffer],{type:"application/octet-stream"}),result.filename||"nexora-file.txt");await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendDocument",{method:"POST",body:form,signal:AbortSignal.timeout(30000)});}
        } catch(error){await sendBot("⚠️ РИН не смог выполнить запрос: "+String(error?.message||"ошибка").slice(0,350));}
      } else await sendBot("🤖 РИН активен. Напиши, что нужно сделать, обычным сообщением.",mainKeyboard);
      return res.sendStatus(200);
    }
    if (message && command === "/cancelpremium") {
      const current=await pool.query("SELECT telegram_payment_charge_id,expires_at,is_cancelled FROM plan_subscriptions WHERE telegram_user_id=$1 AND expires_at>NOW()",[String(message.from.id)]);
      if(!current.rowCount) await sendBot("Активной подписки нет.",null);
      else if(current.rows[0].is_cancelled) await sendBot("Автопродление уже отключено. Доступ останется до "+new Date(current.rows[0].expires_at).toLocaleString("ru-RU")+".",null);
      else {
        const response=await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/editUserStarSubscription`,{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({user_id:message.from.id,telegram_payment_charge_id:current.rows[0].telegram_payment_charge_id,is_canceled:true}),signal:AbortSignal.timeout(12000)});
        const result=await response.json();
        if(response.ok&&result.ok) {
          await pool.query("UPDATE plan_subscriptions SET is_cancelled=TRUE,updated_at=NOW() WHERE telegram_user_id=$1",[String(message.from.id)]);
          await sendBot("Автопродление отключено. Тариф останется активен до "+new Date(current.rows[0].expires_at).toLocaleString("ru-RU")+".",null);
        } else await sendBot("Telegram не смог отменить продление: "+String(result.description||"ошибка").slice(0,200),null);
      }
      return res.sendStatus(200);
    }
    if (message && command === "/premium") {
      const rows=await pool.query("SELECT plan_key,expires_at FROM plan_subscriptions WHERE telegram_user_id=$1 AND expires_at>NOW()",[String(message.from.id)]);
      const active=rows.rows[0];
      const lines=["⭐ NEXORA — ПЛАТНЫЕ ПОДПИСКИ","Все тарифы оплачиваются Telegram Stars и автоматически продлеваются каждые 30 дней.","",
        "✨ CREATOR — 299 ⭐ / 30 дней","40 диалогов · 12 файлов · 8 Add-On в сутки",
        "⚡ PRO FORGE — 699 ⭐ / 30 дней","120 диалогов · 40 файлов · 25 Add-On в сутки",
        "🏢 STUDIO — 1499 ⭐ / 30 дней","250 диалогов · 80 файлов · 50 Add-On в сутки","",
        active ? ("Текущий тариф: "+active.plan_key+" до "+new Date(active.expires_at).toLocaleDateString("ru-RU")) : "Сейчас активного платного тарифа нет.",
        "Нажми кнопку нужного тарифа — Telegram откроет защищённый счёт."];
      const keyboard={inline_keyboard:[
        [{text:"Купить CREATOR · 299 ⭐",callback_data:"buy_plan_CREATOR"}],
        [{text:"Купить PRO FORGE · 699 ⭐",callback_data:"buy_plan_PRO_FORGE"}],
        [{text:"Купить STUDIO · 1499 ⭐",callback_data:"buy_plan_STUDIO"}]
      ]};
      await sendDirect(chatId,lines.join("\n"),keyboard);
      return res.sendStatus(200);
    }
    if (message && command === "/plan") {
      const rows=await pool.query("SELECT plan_key,expires_at,is_cancelled FROM plan_subscriptions WHERE telegram_user_id=$1 AND expires_at>NOW()",[String(message.from.id)]);
      const active=rows.rows[0];
      const plan=active?.plan_key || getPlan(message.from?.id);
      const summary=planSummary(plan);
      const status=active ? "\n\nПодписка оплачена до "+new Date(active.expires_at).toLocaleString("ru-RU")+". "+(active.is_cancelled?"Автопродление отключено.":"Автопродление включено.") : "";
      await sendBot(summary+status,mainKeyboard);
      return res.sendStatus(200);
    }
    if (message && command === "/aboutai") {
      botModes.set(modeKey, "nexus");
      await sendBot("🖤 РИН — ИИ-компаньон NEXORA\n\nВозраст персонажа: 16 лет. Стиль: чёрная одежда, худи, цепочки, кольца и тёмные аксессуары.\n\nХарактер: токсичный, язвительный, холодный и саркастичный; не любит людей и шум, предпочитает одиночество. Но кошек обожает и сразу становится мягче, когда речь о них. Его колкости — часть вымышленного образа, а не повод для настоящей травли.\n\nРИН — художественная личность ИИ, а не реальный человек. Он помогает с вопросами, кодом и Minecraft-проектами.\n\n/ask — общение · /code — генерация кода · /resetai — очистить контекст диалога.", mainKeyboard);
      return res.sendStatus(200);
    }
    if (message && command === "/resetai") {
      botModes.set(modeKey, "nexus");
      resetNexusSession(String(chatId)+":"+String(message.from?.id));
      await sendBot("🧹 Контекст диалога РИН очищен.");
      return res.sendStatus(200);
    }
    if (message && ["/ask","/code","/file"].includes(command)) {
      botModes.set(modeKey, "nexus");
      const activePlanRows=await pool.query("SELECT plan_key FROM plan_subscriptions WHERE telegram_user_id=$1 AND expires_at>NOW()",[String(message.from.id)]);
      const effectivePlan=activePlanRows.rows[0]?.plan_key || getPlan(message.from?.id);
      const quota = consumePlanUsage(message.from?.id, ["/code","/file"].includes(command) ? "code" : "chat", effectivePlan);
      if (!quota.ok) { await sendBot(quota.message, mainKeyboard); return res.sendStatus(200); }
      const task = args.join(" ").trim();
      try {
        const result = await generateNexusReply(String(chatId)+":"+String(message.from?.id), task, command === "/file" ? "file" : command === "/code" ? "code" : "chat");
        if (result.mode === "code") {
          await sendBot("🤖 РИН\n" + result.text + "\n\nФайл: " + result.filename + "\nЯзык: " + result.language + "\nПроверь код перед запуском.");
          const form = new FormData();
          form.append("chat_id", String(chatId));
          form.append("document", new Blob([result.buffer], {type:"application/octet-stream"}), result.filename);
          const sent = await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendDocument", {method:"POST",body:form,signal:AbortSignal.timeout(30000)});
          const data = await sent.json();
          if (!sent.ok || !data.ok) throw new Error("Telegram не смог отправить файл.");
        } else {
          await sendBot("🤖 РИН\n\n" + result.text);
        }
      } catch (error) {
        await sendBot("⚠️ РИН: " + String(error?.message || "Не удалось ответить").slice(0,500));
      }
      return res.sendStatus(200);
    }
    if (message && command === "/generate") {
      botModes.set(modeKey, "addon");
      const activePlanRows=await pool.query("SELECT plan_key FROM plan_subscriptions WHERE telegram_user_id=$1 AND expires_at>NOW()",[String(message.from.id)]);
      const quota = consumePlanUsage(message.from?.id, "addon", activePlanRows.rows[0]?.plan_key || getPlan(message.from?.id));
      if (!quota.ok) { await sendBot(quota.message, mainKeyboard); return res.sendStatus(200); }
      const prompt = args.join(" ").trim();
      try {
        const generated = await generateAiAddon(prompt);
        const form = new FormData();
        form.append("chat_id", String(chatId));
        form.append("document", new Blob([generated.buffer], {type:"application/zip"}), generated.fileName);
        form.append("caption", "🧠 CRAFTORYX AI создал Bedrock Add-On.\n"+generated.report.slice(0,850));
        const sent = await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendDocument", {method:"POST",body:form,signal:AbortSignal.timeout(30000)});
        const data = await sent.json();
        if (!sent.ok || !data.ok) throw new Error("Telegram не смог отправить файл.");
      } catch (error) { await sendBot("⚠️ Не удалось создать AI Add-On.\n"+String(error?.message || "Проверь описание").slice(0,500)+"\n\nПример: /generate добавь ледяного голема с атакой снежными снарядами, собственным видом и рецептом призыва"); }
      return res.sendStatus(200);
    }
    if(message?.sticker) {
      const st=message.sticker;
      await pool.query("INSERT INTO rin_saved_stickers(telegram_user_id,file_id,file_unique_id,emoji,set_name,is_animated,is_video) VALUES($1,$2,$3,$4,$5,$6,$7) ON CONFLICT(telegram_user_id,file_unique_id) DO UPDATE SET file_id=EXCLUDED.file_id,updated_at=NOW()",[String(message.from.id),st.file_id,st.file_unique_id,st.emoji||"",st.set_name||"",Boolean(st.is_animated),Boolean(st.is_video)]);
      await sendBot("🎴 Стикер получил и сохранил. Пока я умею сохранять и повторно отправлять его, но не распознаю само изображение.",mainKeyboard); return res.sendStatus(200);
    }
    if (message && rawText && !rawText.startsWith("/")) {
      if(currentMode()==="nexus" && /(?:отправь|пришли|покажи).{0,30}(?:последний|мой).{0,20}стикер/i.test(rawText)) {
        const st=await pool.query("SELECT file_id FROM rin_saved_stickers WHERE telegram_user_id=$1 ORDER BY updated_at DESC LIMIT 1",[String(message.from.id)]);
        if(st.rowCount) await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendSticker",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({chat_id:chatId,sticker:st.rows[0].file_id}),signal:AbortSignal.timeout(10000)}); else await sendBot("Сначала отправь мне стикер.",mainKeyboard);
        return res.sendStatus(200);
      }
      if (currentMode() === "addon") {
        const quota = consumePlanUsage(message.from?.id, "addon");
        if (!quota.ok) { await sendBot(quota.message, mainKeyboard); return res.sendStatus(200); }
        try {
          const generated = await generateAiAddon(rawText);
          const form = new FormData();
          form.append("chat_id", String(chatId));
          form.append("document", new Blob([generated.buffer], {type:"application/zip"}), generated.fileName);
          form.append("caption", "🧠 CRAFTORYX AI создал Bedrock Add-On.\n"+generated.report.slice(0,850));
          const sent = await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendDocument", {method:"POST",body:form,signal:AbortSignal.timeout(30000)});
          const data = await sent.json();
          if (!sent.ok || !data.ok) throw new Error("Telegram не смог отправить файл.");
        } catch (error) {
          await sendBot("⚠️ Не удалось создать AI Add-On.\n"+String(error?.message || "Проверь описание").slice(0,500));
        }
        return res.sendStatus(200);
      }
      if (currentMode() === "nexus") {
        const rin=await getRinSettings(message.from.id);
        const addonIntent = /(?:создай|сделай|сгенерируй|собери|напиши)\\s+(?:мне\\s+)?(?:minecraft\\s+)?(?:bedrock\\s+)?(?:аддон|addon|мод для minecraft|mcaddon)|\\.mcaddon/i.test(rawText);
        const fileIntent = /(?:создай|сделай|сгенерируй|подготовь|сохрани)\\s+(?:мне\\s+)?(?:файл|документ|таблицу|конфиг|презентац|pdf|xlsx|csv|json)/i.test(rawText);
        const codeIntent = /(?:напиши|создай|сделай|сгенерируй)\\s+(?:мне\\s+)?(?:код|скрипт|программу|бота|сайт|приложение)/i.test(rawText);
        const taskMode = fileIntent ? "file" : codeIntent ? "code" : "chat";
        const activePlanRows=await pool.query("SELECT plan_key FROM plan_subscriptions WHERE telegram_user_id=$1 AND expires_at>NOW()",[String(message.from.id)]);
        const effectivePlan=activePlanRows.rows[0]?.plan_key || getPlan(message.from?.id);
        const quota = consumePlanUsage(message.from?.id, addonIntent ? "addon" : (taskMode==="chat" ? "chat" : "code"), effectivePlan);
        if (!quota.ok) { await sendBot(quota.message); return res.sendStatus(200); }
        try {
          if(addonIntent) {
            const generated=await generateAiAddon(rawText);
            const form=new FormData();
            form.append("chat_id",String(chatId));
            form.append("document",new Blob([generated.buffer],{type:"application/zip"}),generated.fileName);
            form.append("caption","🧠 РИН создал Bedrock Add-On.\n"+generated.report.slice(0,850));
            const sent=await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendDocument",{method:"POST",body:form,signal:AbortSignal.timeout(30000)});
            const data=await sent.json();
            if(!sent.ok||!data.ok) throw new Error("Telegram не смог отправить Add-On.");
          } else {
            const result = await generateNexusReply(String(chatId)+":"+String(message.from?.id), rawText, taskMode, rin);
            if (result.buffer) {
              await sendBot("🤖 РИН\n" + result.text + "\n\nФайл: " + result.filename + "\nПроверь результат перед использованием.");
              const form = new FormData();
              form.append("chat_id", String(chatId));
              form.append("document", new Blob([result.buffer], {type:"application/octet-stream"}), result.filename);
              const sent = await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendDocument", {method:"POST",body:form,signal:AbortSignal.timeout(30000)});
              const data = await sent.json();
              if (!sent.ok || !data.ok) throw new Error("Не удалось отправить созданный файл.");
            } else {
              await sendBot("🤖 РИН\n\n" + result.text);
            }
          }
        } catch (error) {
          await sendBot("⚠️ РИН пока не смог выполнить задачу: " + String(error?.message || "ошибка").slice(0,400));
        }
        return res.sendStatus(200);
      }
      if (currentMode() === "convert") {
        await sendBot("📦 Режим конвертера активен. Пришли ZIP, JAR, MCADDON или MCPACK как документ.", mainKeyboard);
        return res.sendStatus(200);
      }
      await sendBot("Выбери отдельный режим в меню ниже: РИН, AI-генератор или конвертер. Сообщение не будет отправлено не в ту вкладку.", mainKeyboard);
      return res.sendStatus(200);
    }
    const showShop = async (targetChat=chatId) => {
      const q=await pool.query("SELECT id,title,description,price_stars FROM products WHERE is_published=TRUE ORDER BY created_at DESC LIMIT 10");
      const rows=q.rows;
      const keyboard=rows.map(p=>[{text:p.title.slice(0,35)+" · "+p.price_stars+" ⭐",callback_data:"buy_product_"+p.id}]);
      keyboard.push([{text:"📜 Условия и возвраты",url:"https://nexora-v06c.onrender.com/legal.html"}]);
      await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendMessage",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({chat_id:targetChat,text:rows.length?"🛍 МАГАЗИН CRAFTORYX\n\nВыбери товар — Telegram откроет защищённый счёт в Stars. После подтверждения покупки награда автоматически поступит в профиль.":"🛍 Магазин CRAFTORYX пока пополняется. Загляни позже.",reply_markup:{inline_keyboard:keyboard},disable_web_page_preview:true}),signal:AbortSignal.timeout(10000)});
    };
    if (message && command === "/shop") { await showShop(); return res.sendStatus(200); }
    if (message && command === "/orders") {
      const q=await pool.query("SELECT o.id,o.total_stars,o.status,p.title FROM orders o LEFT JOIN products p ON p.id=o.product_id WHERE o.telegram_user_id=$1 ORDER BY o.created_at DESC LIMIT 10",[String(message.from.id)]);
      const labels={pending:"ожидает оплаты",paid:"оплачен",refunded:"возвращён",cancelled:"отменён"};
      const body=q.rows.length?q.rows.map(o=>"#"+o.id+" · "+(o.title||"Товар")+" · "+o.total_stars+" ⭐ · "+(labels[o.status]||o.status)).join("\n"):"У тебя пока нет заказов.";
      await sendBot("📦 ИСТОРИЯ ПОКУПОК\n\n"+body,mainKeyboard); return res.sendStatus(200);
    }
    if (message && command === "/daily") {
      await ensurePlayer(message.from);
      const client=await pool.connect();
      try {
        await client.query("BEGIN");
        const claim=await client.query("INSERT INTO game_daily_claims(telegram_user_id,claim_date) VALUES($1,CURRENT_DATE) ON CONFLICT DO NOTHING RETURNING telegram_user_id",[String(message.from.id)]);
        if(!claim.rowCount){await client.query("ROLLBACK");await sendBot("⏳ Награда дня уже получена. Возвращайся завтра!",mainKeyboard);return res.sendStatus(200);}
        const p=await client.query("UPDATE game_players SET spin_tickets=spin_tickets+1,coins=coins+75,updated_at=NOW() WHERE telegram_user_id=$1 RETURNING coins,spin_tickets",[String(message.from.id)]);
        await client.query("COMMIT");
        await sendBot(`🎁 НАГРАДА ПОЛУЧЕНА\n\n+75 монет\n+1 билет колеса\n\nБаланс: ${p.rows[0].coins} монет · ${p.rows[0].spin_tickets} билетов`,mainKeyboard);
      } catch(e) { await client.query("ROLLBACK").catch(()=>{}); throw e; } finally { client.release(); }
      return res.sendStatus(200);
    }
    if (message && command === "/promo") {
      const code=(args[0]||"").toUpperCase();
      if(!/^[A-Z0-9_-]{3,32}$/.test(code)){await sendBot("Введи промокод так: /promo CRAFTORYX2026");return res.sendStatus(200);}
      await ensurePlayer(message.from);
      const client=await pool.connect();
      try {
        await client.query("BEGIN");
        const q=await client.query("SELECT * FROM promo_codes WHERE code=$1 FOR UPDATE",[code]);
        if(!q.rowCount) throw Error("Промокод не найден");
        const p=q.rows[0];
        if(!p.active||(p.expires_at&&new Date(p.expires_at)<=new Date())||(p.max_uses>0&&p.uses>=p.max_uses))throw Error("Промокод недействителен или закончились активации");
        const used=await client.query("INSERT INTO promo_redemptions(promo_id,telegram_user_id) VALUES($1,$2) ON CONFLICT DO NOTHING RETURNING promo_id",[p.id,String(message.from.id)]);
        if(!used.rowCount)throw Error("Ты уже активировал этот промокод");
        const col={coins:"coins",tickets:"spin_tickets",xp:"xp"}[p.reward_type];
        await client.query(`UPDATE game_players SET ${col}=${col}+$2,updated_at=NOW() WHERE telegram_user_id=$1`,[String(message.from.id),p.reward_amount]);
        await client.query("UPDATE promo_codes SET uses=uses+1 WHERE id=$1",[p.id]);
        await client.query("COMMIT");
        await sendBot(`✨ ПРОМОКОД АКТИВИРОВАН\nНаграда: +${p.reward_amount} ${({coins:"монет",tickets:"билетов",xp:"XP"})[p.reward_type]}.`,mainKeyboard);
      } catch(e){await client.query("ROLLBACK").catch(()=>{});await sendBot("Не удалось активировать: "+e.message);} finally{client.release();}
      return res.sendStatus(200);
    }
    if (message && command === "/events") {
      const q=await pool.query("SELECT title,description,ends_at FROM game_events WHERE active AND starts_at<=NOW() AND ends_at>NOW() ORDER BY ends_at LIMIT 8");
      const body=q.rows.length?q.rows.map((e,i)=>`${i+1}. ${e.title}\n${e.description}\nДо: ${new Date(e.ends_at).toLocaleString("ru-RU")}`).join("\n\n"):"Сейчас активных событий нет. Загляни позже!";
      await sendBot("🎯 СОБЫТИЯ CRAFTORYX\n\n"+body,mainKeyboard);
      return res.sendStatus(200);
    }
    if (message && command === "/top") {
      const q=await pool.query("SELECT nickname,level,xp FROM game_players ORDER BY level DESC,xp DESC LIMIT 10");
      const body=q.rows.length?q.rows.map((p,i)=>`${i+1}. ${p.nickname} — ур. ${p.level} (${p.xp} XP)`).join("\n"):"Рейтинг пока пуст.";
      await sendBot("🏆 ТОП ИГРОКОВ\n\n"+body,mainKeyboard);
      return res.sendStatus(200);
    }
    if (message && command === "/terms") {
      await sendBot("Документы CRAFTORYX: https://nexora-v06c.onrender.com/legal.html\n\nПеред покупкой ознакомься с Пользовательским соглашением, Политикой конфиденциальности и правилами возврата Stars.");
      return res.sendStatus(200);
    }
    if (message && command === "/support") {
      await sendBot("🆘 ПОДДЕРЖКА CRAFTORYX\n\nПо вопросам игры и заказов напиши сюда номер заказа и опиши проблему. Не отправляй пароли, коды входа или платёжные данные. Для оплаты используй /paysupport.");
      return res.sendStatus(200);
    }
    if (message && command === "/paysupport") {
      const body = args.join(" ").trim();
      if (body.length < 8) {
        await sendBot("💳 ПОДДЕРЖКА ОПЛАТЫ\n\nОтправь обращение одной командой:\n/paysupport номер_заказа описание_проблемы\n\nНапример: /paysupport 152 Не активировался купленный доступ.\nНе отправляй пароли, коды входа или платёжные данные.");
        return res.sendStatus(200);
      }
      const match = body.match(/^([^\\s]{1,80})\\s+([\\s\\S]{5,1500})$/);
      const orderReference = match ? match[1] : "";
      const issue = match ? match[2].trim() : body.slice(0,1500);
      const saved = await pool.query(
        "INSERT INTO payment_support_cases(telegram_user_id,username,order_reference,message) VALUES($1,$2,$3,$4) RETURNING id",
        [String(message.from.id),message.from.username||null,orderReference,issue]
      );
      await sendBot("✅ Обращение по оплате №"+saved.rows[0].id+" зарегистрировано. Администратор проверит его. Статус можно уточнить командой /paystatus "+saved.rows[0].id);
      return res.sendStatus(200);
    }
    if (message && command === "/paystatus") {
      const caseId = validId(args[0]);
      const item = caseId ? await pool.query("SELECT id,status,admin_reply,created_at FROM payment_support_cases WHERE id=$1 AND telegram_user_id=$2",[caseId,String(message.from.id)]) : {rowCount:0};
      if (!item.rowCount) await sendBot("Обращение не найдено. Создай его через /paysupport.");
      else {
        const c=item.rows[0];
        await sendBot("💳 ОБРАЩЕНИЕ №"+c.id+"\nСтатус: "+({open:"Открыто",reviewing:"На проверке",resolved:"Решено"}[c.status])+"\n"+(c.admin_reply?"Ответ администратора: "+c.admin_reply:"Ответа пока нет."));
      }
      return res.sendStatus(200);
    }
    if (message && command === "/adminclaim") {
      const provided=args[0]||"";
      if (!safeSecretMatch(provided,process.env.ADMIN_SETUP_CODE||"")) {
        await sendBot("⛔ Код администратора неверный или не настроен.");
        return res.sendStatus(200);
      }
      await pool.query("INSERT INTO bot_admins(telegram_user_id,added_by) VALUES($1,$2) ON CONFLICT(telegram_user_id) DO NOTHING",[String(message.from.id),OWNER_ID||String(message.from.id)]);
      await pool.query("INSERT INTO admin_audit_log(admin_telegram_id,action,details) VALUES($1,'admin_claimed',$2::jsonb)",[String(message.from.id),JSON.stringify({via:"setup_code"})]);
      await sendBot("✅ Права администратора выданы. Используй /adminhelp для списка команд.");
      return res.sendStatus(200);
    }
    if (message && command === "/adminadd") {
      if (!isOwner(message.from.id)) { await sendBot("⛔ Назначать администраторов может только владелец."); return res.sendStatus(200); }
      const target=validId(args[0]);
      if (!target) { await sendBot("Формат: /adminadd TELEGRAM_ID"); return res.sendStatus(200); }
      await pool.query("INSERT INTO bot_admins(telegram_user_id,added_by) VALUES($1,$2) ON CONFLICT(telegram_user_id) DO NOTHING",[String(target),String(message.from.id)]);
      await pool.query("INSERT INTO admin_audit_log(admin_telegram_id,action,details) VALUES($1,'admin_added',$2::jsonb)",[String(message.from.id),JSON.stringify({telegram_user_id:String(target)})]);
      await sendBot("✅ Администратор "+target+" добавлен.");
      return res.sendStatus(200);
    }
    if (message && command === "/adminremove") {
      if (!isOwner(message.from.id)) { await sendBot("⛔ Снимать администраторов может только владелец."); return res.sendStatus(200); }
      const target=validId(args[0]);
      if (!target) { await sendBot("Формат: /adminremove TELEGRAM_ID"); return res.sendStatus(200); }
      if (OWNER_ID && String(target)===OWNER_ID) { await sendBot("Владельца нельзя удалить из списка администраторов."); return res.sendStatus(200); }
      await pool.query("DELETE FROM bot_admins WHERE telegram_user_id=$1",[String(target)]);
      await pool.query("INSERT INTO admin_audit_log(admin_telegram_id,action,details) VALUES($1,'admin_removed',$2::jsonb)",[String(message.from.id),JSON.stringify({telegram_user_id:String(target)})]);
      await sendBot("✅ Права администратора сняты с "+target+".");
      return res.sendStatus(200);
    }
    if (message && command === "/admins") {
      if (!(await isBotAdmin(message.from.id))) { await sendBot("⛔ Команда доступна только администраторам."); return res.sendStatus(200); }
      const result=await pool.query("SELECT telegram_user_id,added_by,created_at FROM bot_admins ORDER BY created_at ASC");
      const lines=result.rows.map(a=>"• "+a.telegram_user_id+" (добавил "+a.added_by+")");
      await sendBot("🛡 АДМИНИСТРАТОРЫ\n\n"+(OWNER_ID?"• Владелец: "+OWNER_ID+"\n":"")+(lines.join("\n")||"Дополнительных администраторов пока нет.")+(isOwner(message.from.id)?"\n\nДобавить: /adminadd ID\nСнять: /adminremove ID":""));
      return res.sendStatus(200);
    }
    if (message && command === "/adminhelp") {
      if (!(await isBotAdmin(message.from.id))) { await sendBot("⛔ Команда доступна только администраторам."); return res.sendStatus(200); }
      await sendBot("🛡 КОМАНДЫ АДМИНИСТРАТОРА\n/adminpay — обращения по оплате\n/payreply ID текст — ответить\n/payresolve ID — закрыть\n/admins — список администраторов\nТолько владелец: /adminadd ID, /adminremove ID");
      return res.sendStatus(200);
    }
    if (message && command === "/adminpay") {
      if (!(await isBotAdmin(message.from.id))) { await sendBot("⛔ Команда доступна только администратору."); return res.sendStatus(200); }
      const cases = await pool.query("SELECT id,telegram_user_id,username,order_reference,message,status,created_at FROM payment_support_cases WHERE status<>'resolved' ORDER BY created_at ASC LIMIT 20");
      const lines = cases.rows.map(c=>"#"+c.id+" · "+c.status+" · user "+c.telegram_user_id+" · заказ "+(c.order_reference||"не указан")+"\n"+c.message.slice(0,350)).join("\n\n");
      await sendBot("🛠 ОБРАЩЕНИЯ ПО ОПЛАТЕ\n\n"+(lines||"Открытых обращений нет.")+"\n\nОтвет: /payreply ID текст ответа\nЗакрыть: /payresolve ID");
      return res.sendStatus(200);
    }
    if (message && command === "/payreply") {
      if (!(await isBotAdmin(message.from.id))) { await sendBot("⛔ Команда доступна только администратору."); return res.sendStatus(200); }
      const caseId=validId(args[0]), replyText=args.slice(1).join(" ").trim().slice(0,1200);
      if (!caseId || replyText.length<2) { await sendBot("Формат: /payreply ID текст ответа"); return res.sendStatus(200); }
      const updated=await pool.query("UPDATE payment_support_cases SET admin_reply=$2,status='reviewing',updated_at=NOW() WHERE id=$1 RETURNING telegram_user_id",[caseId,replyText]);
      if (!updated.rowCount) await sendBot("Обращение не найдено.");
      else {
        await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendMessage",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({chat_id:updated.rows[0].telegram_user_id,text:"💳 Ответ по обращению №"+caseId+":\n"+replyText}),signal:AbortSignal.timeout(10000)});
        await sendBot("Ответ отправлен пользователю.");
      }
      return res.sendStatus(200);
    }
    if (message && command === "/payresolve") {
      if (!(await isBotAdmin(message.from.id))) { await sendBot("⛔ Команда доступна только администратору."); return res.sendStatus(200); }
      const caseId=validId(args[0]);
      const updated=caseId?await pool.query("UPDATE payment_support_cases SET status='resolved',updated_at=NOW() WHERE id=$1 RETURNING telegram_user_id",[caseId]):{rowCount:0};
      if (!updated.rowCount) await sendBot("Обращение не найдено.");
      else {
        await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendMessage",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({chat_id:updated.rows[0].telegram_user_id,text:"✅ Обращение по оплате №"+caseId+" закрыто администратором."}),signal:AbortSignal.timeout(10000)});
        await sendBot("Обращение №"+caseId+" закрыто.");
      }
      return res.sendStatus(200);
    }
    if (update.callback_query) {
      const q=update.callback_query;
      // Acknowledge callback immediately so Telegram does not keep the button spinner running.
      await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/answerCallbackQuery",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({callback_query_id:q.id}),signal:AbortSignal.timeout(8000)}).catch(()=>{});
      if(q.data==="rin_settings") await showRinSettings(q.message.chat.id,q.from.id);
      if(q.data.startsWith("rin_mode_")) {
        const key=q.data.slice(9),free=["normal","concise","detailed"],plus=["steps","developer"],ultra=["project"];
        const tier=ultra.includes(key)?"RIN_ULTRA":(plus.includes(key)?"RIN_PLUS":"");
        let allowed=true;
        if(tier) { const access=await pool.query("SELECT plan_key FROM rin_personality_access WHERE telegram_user_id=$1 AND expires_at>NOW()",[String(q.from.id)]); allowed=Boolean(access.rowCount && (tier==="RIN_PLUS" || access.rows[0].plan_key==="RIN_ULTRA")); }
        if(!free.includes(key)&&!plus.includes(key)&&!ultra.includes(key)) allowed=false;
        if(!allowed) await sendBot("Этот режим доступен в "+tier+".",mainKeyboard,q.message.chat.id);
        else { await pool.query("INSERT INTO rin_user_settings(telegram_user_id,work_mode) VALUES($1,$2) ON CONFLICT(telegram_user_id) DO UPDATE SET work_mode=EXCLUDED.work_mode,updated_at=NOW()",[String(q.from.id),key]); await sendBot("Режим работы изменён. Характер РИНА остался прежним.",mainKeyboard,q.message.chat.id); }
      }
      if(q.data==="rin_buy_PLUS" || q.data==="rin_buy_ULTRA") {
        const tier=q.data.endsWith("PLUS")?"RIN_PLUS":"RIN_ULTRA",amount=tier==="RIN_PLUS"?99:249,payload="rin_"+tier.toLowerCase()+"_"+crypto.randomUUID();
        try {
          await pool.query("INSERT INTO rin_personality_invoices(invoice_payload,telegram_user_id,plan_key,amount_stars) VALUES($1,$2,$3,$4)",[payload,String(q.from.id),tier,amount]);
          const inv=await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendInvoice",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({chat_id:q.message.chat.id,title:tier,description:"Дополнительные режимы работы РИНА на 30 дней.",payload,provider_token:"",currency:"XTR",prices:[{label:tier,amount}]}),signal:AbortSignal.timeout(12000)});
          const data=await inv.json(); if(!inv.ok||!data.ok) throw new Error(data.description||"Не удалось создать счёт");
        } catch(e) { await sendBot("Не удалось создать счёт: "+String(e.message||"ошибка").slice(0,160),mainKeyboard,q.message.chat.id); }
      }
      if (q.data === "mode_nexus") {
        botModes.set(String(q.message.chat.id), "nexus");
        await sendBot("🤖 РИН готов. Напиши задачу обычным сообщением — отдельные режимы выбирать не нужно.", mainKeyboard, q.message.chat.id);
      }
      if (q.data === "mode_addon") {
        botModes.set(String(q.message.chat.id), "addon");
        await sendBot("✨ РЕЖИМ AI-ГЕНЕРАТОРА ВКЛЮЧЁН\n\nОпиши аддон обычным сообщением: предмет, блок или механику. Я создам стартовый .mcaddon.", mainKeyboard, q.message.chat.id);
      }
      if (q.data === "mode_convert") {
        botModes.set(String(q.message.chat.id), "convert");
        await sendBot("📦 РЕЖИМ КОНВЕРТЕРА ВКЛЮЧЁН\n\nПришли ZIP/MCADDON/MCpack или ZIP/JAR с текстурами как документ.", mainKeyboard, q.message.chat.id);
      }
      if(q.data==="nexus_chat_help") { botModes.set(String(q.message.chat.id), "nexus"); await sendBot("🤖 Я РИН. Просто напиши, что нужно сделать: ответить, создать код или файл, собрать Add-On либо конвертировать поддерживаемый архив.",mainKeyboard,q.message.chat.id); }
      if(q.data==="mc_convert_help") { botModes.set(String(q.message.chat.id), "convert"); await sendBot("📦 Отправь ZIP с готовым Bedrock Add-On: я проверю manifest.json и соберу .mcaddon. Если ZIP содержит Java-текстуры, попробую собрать .mcpack. JAR поддерживает только перенос PNG-текстур — Java-код не конвертируется.",mainKeyboard,q.message.chat.id); }
      if(q.data==="mc_generate_help") { botModes.set(String(q.message.chat.id), "addon"); await sendBot("✨ Генератор аддонов по промту\n\nНапиши команду и описание идеи одной строкой:\n/generate магический кристалл, который светится в руке\n\nСейчас генератор создаёт стартовый аддон с пользовательским предметом, Behavior Pack, Resource Pack и текстурой-заглушкой. Сложные мобы и скриптовые механики пока требуют ручной доработки.",mainKeyboard,q.message.chat.id); }
      if(q.data==="mc_features") await sendBot("🧩 CRAFTORYX умеет: упаковывать готовые Bedrock Behavior/Resource Packs из ZIP в .mcaddon; создавать стартовый аддон-предмет по промту; извлекать PNG-текстуры из Java ZIP/JAR в .mcpack. Полная автоматическая конвертация Java-кода, AI-мобов и сложных скриптов не поддерживается.",mainKeyboard,q.message.chat.id);
      if(q.data==="mc_premium") {
        const lines=["⭐ NEXORA — ПЛАТНЫЕ ПОДПИСКИ","","✨ CREATOR — 299 ⭐ / 30 дней · 40 диалогов / 12 файлов / 8 Add-On в сутки","⚡ PRO FORGE — 699 ⭐ / 30 дней · 120 / 40 / 25","🏢 STUDIO — 1499 ⭐ / 30 дней · 250 / 80 / 50","","Подписка автоматически продлевается раз в 30 дней. Для покупки выбери тариф:"];
        await sendDirect(q.message.chat.id,lines.join("\n"),{inline_keyboard:[[{text:"CREATOR · 299 ⭐",callback_data:"buy_plan_CREATOR"}],[{text:"PRO FORGE · 699 ⭐",callback_data:"buy_plan_PRO_FORGE"}],[{text:"STUDIO · 1499 ⭐",callback_data:"buy_plan_STUDIO"}]]});
      }
      if(q.data.startsWith("buy_plan_")) {
        const planKey=q.data.slice("buy_plan_".length).replace(/_/g," ");
        try {
          const active=await pool.query("SELECT plan_key,expires_at FROM plan_subscriptions WHERE telegram_user_id=$1 AND expires_at>NOW()",[String(q.from.id)]);
          if(active.rowCount) {
            await sendBot("У тебя уже активен тариф "+active.rows[0].plan_key+" до "+new Date(active.rows[0].expires_at).toLocaleString("ru-RU")+". Сначала отключи автопродление командой /cancelpremium; новый тариф можно купить после окончания текущего.",null,q.message.chat.id);
          } else {
          const invoiceUrl=await createPlanInvoice(q.from.id,planKey);
          await sendDirect(q.message.chat.id,"💳 Счёт на подписку "+planKey+" создан. После оплаты тариф включится автоматически.",{inline_keyboard:[[{text:"Оплатить в Telegram ⭐",url:invoiceUrl}]]});
          }
        } catch(error) {
          await sendBot("Не удалось создать счёт: "+String(error.message||"ошибка").slice(0,250),null,q.message.chat.id);
        }
      }
      if(q.data==="bot_profile") await showProfile(q.from,q.message.chat.id);
      if(q.data==="bot_daily") {
        await ensurePlayer(q.from);
        const client=await pool.connect();
        try {
          await client.query("BEGIN");
          const claim=await client.query("INSERT INTO game_daily_claims(telegram_user_id,claim_date) VALUES($1,CURRENT_DATE) ON CONFLICT DO NOTHING RETURNING telegram_user_id",[String(q.from.id)]);
          if(!claim.rowCount){await client.query("ROLLBACK");await sendBot("⏳ Награда дня уже получена. Возвращайся завтра!",mainKeyboard,q.message.chat.id)}
          else {const p=await client.query("UPDATE game_players SET spin_tickets=spin_tickets+1,coins=coins+75,updated_at=NOW() WHERE telegram_user_id=$1 RETURNING coins,spin_tickets",[String(q.from.id)]);await client.query("COMMIT");await sendBot("🎁 НАГРАДА ПОЛУЧЕНА\n\n+75 монет\n+1 билет колеса\nБаланс: "+p.rows[0].coins+" монет · "+p.rows[0].spin_tickets+" билетов",mainKeyboard,q.message.chat.id)}
        } catch(e){await client.query("ROLLBACK").catch(()=>{});throw e} finally{client.release()}
      }
      if(q.data==="bot_top") {
        const top=await pool.query("SELECT nickname,level,xp FROM game_players ORDER BY level DESC,xp DESC LIMIT 10");
        const body=top.rows.length?top.rows.map((p,i)=>(i+1)+". "+p.nickname+" — ур. "+p.level+" ("+p.xp+" XP)").join("\n"):"Рейтинг пока пуст.";
        await sendBot("🏆 ТОП ИГРОКОВ\n\n"+body,mainKeyboard,q.message.chat.id);
      }
      if(q.data==="bot_shop") await showShop(q.message.chat.id);
      if(q.data==="bot_collection") await showCollection(q.from,q.message.chat.id);
      if(q.data==="bot_events") { const ev=await pool.query("SELECT title,description,ends_at FROM game_events WHERE active AND starts_at<=NOW() AND ends_at>NOW() ORDER BY ends_at LIMIT 8"); const body=ev.rows.length?ev.rows.map((e,i)=>(i+1)+". "+e.title+"\n"+e.description+"\nДо: "+new Date(e.ends_at).toLocaleString("ru-RU")).join("\n\n"):"Сейчас активных событий нет. Загляни позже!"; await sendBot("🎯 СОБЫТИЯ CRAFTORYX\n\n"+body,mainKeyboard,q.message.chat.id); }
      if(q.data==="bot_support") await sendBot("🆘 Опиши проблему одним сообщением. По платежам используй /paysupport.",mainKeyboard,q.message.chat.id);
      if(q.data.startsWith("buy_product_")) {
        const productId=validId(q.data.slice("buy_product_".length));
        const preview=productId?await pool.query("SELECT id,title,price_stars FROM products WHERE id=$1 AND is_published=TRUE",[productId]):{rowCount:0};
        if(!preview.rowCount) await sendBot("Этот товар больше недоступен. Обнови каталог командой /shop.",mainKeyboard,q.message.chat.id);
        else await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendMessage",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({chat_id:q.message.chat.id,text:"Подтверди покупку «"+preview.rows[0].title+"» за "+preview.rows[0].price_stars+" ⭐. Нажимая «Согласен и оплатить», ты подтверждаешь ознакомление с условиями и правилами возврата.",reply_markup:{inline_keyboard:[[{text:"Согласен и оплатить",callback_data:"confirm_product_"+preview.rows[0].id}],[{text:"Условия и возвраты",url:"https://nexora-v06c.onrender.com/legal.html"}]]}}),signal:AbortSignal.timeout(10000)});
      }
      if(q.data.startsWith("confirm_product_")) {
        const productId=validId(q.data.slice("confirm_product_".length));
        const p=productId?await pool.query("SELECT id,title,description,price_stars FROM products WHERE id=$1 AND is_published=TRUE",[productId]):{rowCount:0};
        if(!p.rowCount) await sendBot("Этот товар больше недоступен. Обнови каталог командой /shop.",mainKeyboard,q.message.chat.id);
        else {
          const item=p.rows[0],payload=crypto.randomUUID();
          await pool.query("INSERT INTO customers(telegram_user_id,username,first_name) VALUES($1,$2,$3) ON CONFLICT(telegram_user_id) DO UPDATE SET username=EXCLUDED.username,first_name=EXCLUDED.first_name,updated_at=NOW()",[String(q.from.id),q.from.username||null,q.from.first_name||null]);
          await pool.query("INSERT INTO orders(telegram_user_id,product_id,quantity,total_stars,invoice_payload,terms_version,terms_accepted_at) VALUES($1,$2,1,$3,$4,$5,NOW())",[String(q.from.id),item.id,item.price_stars,payload,TERMS_VERSION]);
          const invoice=await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendInvoice",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({chat_id:q.message.chat.id,title:item.title.slice(0,32),description:(item.description||item.title).slice(0,255),payload:payload,provider_token:"",currency:"XTR",prices:[{label:item.title.slice(0,32),amount:item.price_stars}]}),signal:AbortSignal.timeout(12000)});
          const result=await invoice.json();
          if(!invoice.ok||!result.ok){await pool.query("UPDATE orders SET status='cancelled' WHERE invoice_payload=$1 AND status='pending'",[payload]);await sendBot("Не удалось создать счёт Telegram. Попробуй ещё раз позже.",mainKeyboard,q.message.chat.id)}
        }
      }
      await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/answerCallbackQuery`,{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({callback_query_id:q.id}),signal:AbortSignal.timeout(10000)}).catch(()=>{});
      return res.sendStatus(200);
    }
    if (update.pre_checkout_query) {
      const q = update.pre_checkout_query;
      const check = await pool.query(
        "SELECT telegram_user_id,total_stars AS amount FROM orders WHERE invoice_payload=$1 AND status='pending' UNION ALL SELECT telegram_user_id,amount_stars AS amount FROM plan_invoice_payloads WHERE invoice_payload=$1 UNION ALL SELECT telegram_user_id,amount_stars AS amount FROM rin_personality_invoices WHERE invoice_payload=$1",
        [q.invoice_payload]
      );
      const valid = Boolean(check.rowCount &&
        String(check.rows[0].telegram_user_id) === String(q.from?.id) &&
        Number(check.rows[0].amount) === Number(q.total_amount) && q.currency === "XTR");
      await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/answerPreCheckoutQuery`, {
        method: "POST", headers: { "content-type": "application/json" },
        body: JSON.stringify({ pre_checkout_query_id: q.id, ok: valid, ...(!valid ? { error_message: "Счёт недействителен или принадлежит другому пользователю" } : {}) }),
        signal: AbortSignal.timeout(10000)
      });
    }
    const payment = update.message?.successful_payment;
    if (payment) {
      const sub=await pool.query("SELECT telegram_user_id,plan_key,amount_stars FROM plan_invoice_payloads WHERE invoice_payload=$1",[payment.invoice_payload]);
      if(sub.rowCount) {
        const record=sub.rows[0], charge=payment.telegram_payment_charge_id;
        if(String(record.telegram_user_id)!==String(update.message.from?.id)||Number(record.amount_stars)!==Number(payment.total_amount)||payment.currency!=="XTR") throw new Error("Subscription payment validation failed");
        const expiration=Number(payment.subscription_expiration_date||0);
        const expiresAt=expiration>0?new Date(expiration*1000):new Date(Date.now()+2592000*1000);
        const client=await pool.connect();
        try {
          await client.query("BEGIN");
          const inserted=await client.query("INSERT INTO plan_payment_events(telegram_payment_charge_id,telegram_user_id,plan_key,amount_stars,expires_at) VALUES($1,$2,$3,$4,$5) ON CONFLICT DO NOTHING RETURNING telegram_payment_charge_id",[charge,String(record.telegram_user_id),record.plan_key,record.amount_stars,expiresAt]);
          if(inserted.rowCount) {
            await client.query("INSERT INTO plan_subscriptions(telegram_user_id,plan_key,invoice_payload,telegram_payment_charge_id,expires_at,is_cancelled,updated_at) VALUES($1,$2,$3,$4,$5,FALSE,NOW()) ON CONFLICT(telegram_user_id) DO UPDATE SET plan_key=EXCLUDED.plan_key,invoice_payload=EXCLUDED.invoice_payload,telegram_payment_charge_id=EXCLUDED.telegram_payment_charge_id,expires_at=GREATEST(plan_subscriptions.expires_at,EXCLUDED.expires_at),is_cancelled=FALSE,updated_at=NOW()",[String(record.telegram_user_id),record.plan_key,payment.invoice_payload,charge,expiresAt]);
          }
          await client.query("COMMIT");
        } catch(error) { await client.query("ROLLBACK").catch(()=>{}); throw error; }
        finally { client.release(); }
        await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendMessage`,{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({chat_id:record.telegram_user_id,text:"🎉 Подписка "+record.plan_key+" активирована до "+expiresAt.toLocaleString("ru-RU")+". Спасибо за оплату в Telegram Stars!"}),signal:AbortSignal.timeout(10000)}).catch(()=>{});
        return res.sendStatus(200);
      }
      const rin=await pool.query("SELECT telegram_user_id,plan_key,amount_stars FROM rin_personality_invoices WHERE invoice_payload=$1",[payment.invoice_payload]);
      if(rin.rowCount) {
        const x=rin.rows[0],charge=payment.telegram_payment_charge_id;
        if(String(x.telegram_user_id)!==String(update.message.from?.id)||Number(x.amount_stars)!==Number(payment.total_amount)||payment.currency!=="XTR") throw new Error("RIN payment validation failed");
        await pool.query("INSERT INTO rin_personality_access(telegram_user_id,plan_key,expires_at,telegram_payment_charge_id) VALUES($1,$2,NOW()+INTERVAL '30 days',$3) ON CONFLICT(telegram_user_id) DO UPDATE SET plan_key=EXCLUDED.plan_key,expires_at=GREATEST(rin_personality_access.expires_at,NOW())+INTERVAL '30 days',telegram_payment_charge_id=EXCLUDED.telegram_payment_charge_id,updated_at=NOW()",[String(x.telegram_user_id),x.plan_key,charge]);
        await fetch("https://api.telegram.org/bot"+BOT_TOKEN+"/sendMessage",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({chat_id:x.telegram_user_id,text:"🎉 "+x.plan_key+" активирован на 30 дней. Открой режимы работы РИНА, чтобы выбрать инструменты."}),signal:AbortSignal.timeout(10000)}).catch(()=>{});
        return res.sendStatus(200);
      }
      const client=await pool.connect();
      try {
        await client.query("BEGIN");
        const q=await client.query("SELECT id,telegram_user_id,product_id,quantity,total_stars,status,telegram_payment_charge_id,fulfilled_at FROM orders WHERE invoice_payload=$1 FOR UPDATE",[payment.invoice_payload]);
        if(!q.rowCount) throw new Error("Unknown payment payload");
        const order=q.rows[0];
        if(String(order.telegram_user_id)!==String(update.message.from?.id)||Number(order.total_stars)!==Number(payment.total_amount)||payment.currency!=="XTR") throw new Error("Payment validation failed");
        if(order.status==="pending") {
          await client.query("UPDATE orders SET status='paid',telegram_payment_charge_id=$2,paid_at=NOW() WHERE id=$1",[order.id,payment.telegram_payment_charge_id]);
        } else if(order.status!=="paid"||order.telegram_payment_charge_id!==payment.telegram_payment_charge_id) {
          throw new Error("Payment order state mismatch");
        }
        if(!order.fulfilled_at) {
          const product=await client.query("SELECT reward_type,reward_amount,reward_skin_id,title FROM products WHERE id=$1",[order.product_id]);
          if(product.rowCount) {
            const item=product.rows[0],qty=Number(order.quantity),amount=Number(item.reward_amount)*qty;
            await client.query("INSERT INTO game_players(telegram_user_id,nickname) VALUES($1,'Игрок') ON CONFLICT DO NOTHING",[String(order.telegram_user_id)]);
            if(["coins","tickets","xp"].includes(item.reward_type)) {
              const col={coins:"coins",tickets:"spin_tickets",xp:"xp"}[item.reward_type];
              await client.query(`UPDATE game_players SET ${col}=${col}+$2,updated_at=NOW() WHERE telegram_user_id=$1`,[String(order.telegram_user_id),amount]);
            } else if(item.reward_type==="vip_days") {
              await client.query("UPDATE game_players SET vip_until=GREATEST(COALESCE(vip_until,NOW()),NOW()) + ($2 * INTERVAL '1 day'),updated_at=NOW() WHERE telegram_user_id=$1",[String(order.telegram_user_id),amount]);
            } else if(item.reward_type==="skin") {
              const skin=await client.query("SELECT id FROM game_skins WHERE id=$1",[item.reward_skin_id]);
              if(!skin.rowCount) throw new Error("Purchased skin reward is not configured");
              await client.query("INSERT INTO game_inventory(telegram_user_id,skin_id,quantity) VALUES($1,$2,$3) ON CONFLICT(telegram_user_id,skin_id) DO UPDATE SET quantity=game_inventory.quantity+EXCLUDED.quantity",[String(order.telegram_user_id),item.reward_skin_id,qty]);
            } else if(item.reward_type==="skill_points") {
              await client.query("UPDATE game_players SET skill_points=skill_points+$2,updated_at=NOW() WHERE telegram_user_id=$1",[String(order.telegram_user_id),amount]);
            } else if(item.reward_type==="case") {
              if(!DONATE_CASES_BY_ID[item.reward_skin_id] && !["supporter","royal","mythic"].includes(item.reward_skin_id)) throw new Error("Purchased case reward is not configured");
              await client.query("INSERT INTO game_case_inventory(telegram_user_id,case_id,quantity) VALUES($1,$2,$3) ON CONFLICT(telegram_user_id,case_id) DO UPDATE SET quantity=game_case_inventory.quantity+EXCLUDED.quantity,updated_at=NOW()",[String(order.telegram_user_id),item.reward_skin_id,amount]);
            } else if(item.reward_type==="location") {
              const allowed=["glacier","ember","void"];
              if(!allowed.includes(item.reward_skin_id)) throw new Error("Purchased location reward is not configured");
              await client.query("UPDATE game_players SET game_state=jsonb_set(game_state,'{unlocked_locations}',(SELECT to_jsonb(ARRAY(SELECT DISTINCT jsonb_array_elements_text(COALESCE(game_state->'unlocked_locations','[]'::jsonb)) UNION SELECT $2::text))),true),updated_at=NOW() WHERE telegram_user_id=$1",[String(order.telegram_user_id),item.reward_skin_id]);
            }
          }
          await client.query("UPDATE orders SET fulfilled_at=NOW(),fulfillment_error=NULL WHERE id=$1",[order.id]);
        }
        await client.query("COMMIT");
        await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendMessage`, {
          method: "POST", headers: { "content-type": "application/json" },
          body: JSON.stringify({ chat_id: order.telegram_user_id, text: "✨ Платёж подтверждён. Спасибо за поддержку проекта."}),
          signal: AbortSignal.timeout(10000)
        }).catch(()=>{});
      } catch(e) {
        await client.query("ROLLBACK").catch(()=>{});
        console.error("CRAFTORYX payment fulfillment failed:",e.message);
        return res.sendStatus(500);
      } finally { client.release(); }
    }
    res.sendStatus(200);
  } catch (error) {
    console.error("[CRAFTORYX] Telegram webhook processing failed:", error?.stack || error);
    res.sendStatus(500);
  }
});

ensureDb().then(async () => {
  if (BOT_TOKEN && WEBHOOK_SECRET) {
    const response = await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/setWebhook`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        url: "https://nexora-v06c.onrender.com/api/telegram-webhook",
        secret_token: WEBHOOK_SECRET,
        allowed_updates: ["message", "callback_query", "pre_checkout_query"]
      }),
      signal: AbortSignal.timeout(15000)
    });
    const result = await response.json();
    if (!response.ok || !result.ok) throw new Error("Telegram webhook setup failed: " + (result.description || response.status));
    console.log("Telegram webhook configured");
    const commands = [
      {command:"ai",description:"Общаться с ИИ и давать задачи"},
      {command:"premium",description:"Купить подписку"},
      {command:"support",description:"Поддержка"},
      {command:"help",description:"Помощь"}
    ];
    const commandResult = await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/setMyCommands`, {
      method:"POST", headers:{"content-type":"application/json"}, body:JSON.stringify({commands}),
      signal:AbortSignal.timeout(10000)
    });
    const commandJson = await commandResult.json();
    if (!commandResult.ok || !commandJson.ok) console.error("[CRAFTORYX] setMyCommands failed:", commandJson.description || commandResult.status);
    const menuResult = await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/setChatMenuButton`, {
      method:"POST", headers:{"content-type":"application/json"},
      body:JSON.stringify({menu_button:{type:"commands"}}),
      signal:AbortSignal.timeout(10000)
    });
    const menuJson = await menuResult.json();
    if (!menuResult.ok || !menuJson.ok) console.error("[CRAFTORYX] setChatMenuButton failed:", menuJson.description || menuResult.status);
    else console.log("Telegram menu button configured");
  } else {
    console.error("Telegram webhook not configured: BOT_TOKEN or TELEGRAM_WEBHOOK_SECRET is missing");
  }
  app.listen(PORT, () => console.log(`CRAFTORYX listening on ${PORT}`));
}).catch(err => { console.error("Startup failed:", err.message); process.exit(1); });

process.on("SIGTERM", async () => {
  await pool?.end().catch(() => {});
  process.exit(0);
});
