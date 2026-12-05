import express from "express";
import crypto from "node:crypto";
import pg from "pg";

const app = express();
const PORT = Number(process.env.PORT || 3000);
const BOT_TOKEN = process.env.BOT_TOKEN || "";
const WEBHOOK_SECRET = process.env.TELEGRAM_WEBHOOK_SECRET || "";
const OWNER_ID = String(process.env.OWNER_TELEGRAM_ID || "");
const pool = process.env.DATABASE_URL ? new pg.Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: process.env.DATABASE_URL.includes("localhost") ? false : { rejectUnauthorized: false }
}) : null;

app.use(express.json({ limit: "1mb" }));
app.use(express.static("public"));

function verifyInitData(initData) {
  if (!BOT_TOKEN || !initData) return null;
  const params = new URLSearchParams(initData);
  const hash = params.get("hash");
  if (!hash) return null;
  params.delete("hash");
  const check = [...params.entries()].sort(([a],[b]) => a.localeCompare(b))
    .map(([k,v]) => `${k}=${v}`).join("\n");
  const secret = crypto.createHmac("sha256", BOT_TOKEN).update("WebAppData").digest();
  const expected = crypto.createHmac("sha256", secret).update(check).digest("hex");
  const a = Buffer.from(expected, "hex"), b = Buffer.from(hash, "hex");
  if (a.length !== b.length || !crypto.timingSafeEqual(a,b)) return null;
  const authDate = Number(params.get("auth_date") || 0);
  if (!authDate || Math.abs(Date.now()/1000 - authDate) > 86400) return null;
  try { return JSON.parse(params.get("user") || "null"); } catch { return null; }
}
function requireUser(req,res,next) {
  const user = verifyInitData(req.get("x-telegram-init-data") || "");
  if (!user?.id) return res.status(401).json({error:"Откройте приложение через Telegram"});
  req.telegramUser = user;
  next();
}
function requireOwner(req,res,next) {
  if (!OWNER_ID || String(req.telegramUser?.id) !== OWNER_ID)
    return res.status(403).json({error:"Доступ только владельцу"});
  next();
}
async function ensureDb() {
  if (!pool) return;
  await pool.query(`
    CREATE TABLE IF NOT EXISTS products (
      id BIGSERIAL PRIMARY KEY, title TEXT NOT NULL, description TEXT DEFAULT '',
      price_stars INTEGER NOT NULL CHECK(price_stars > 0), image_url TEXT DEFAULT '',
      category TEXT DEFAULT '', is_published BOOLEAN NOT NULL DEFAULT FALSE,
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS customers (
      telegram_user_id BIGINT PRIMARY KEY, username TEXT, first_name TEXT,
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE TABLE IF NOT EXISTS orders (
      id BIGSERIAL PRIMARY KEY, telegram_user_id BIGINT NOT NULL,
      product_id BIGINT NOT NULL REFERENCES products(id), quantity INTEGER NOT NULL,
      total_stars INTEGER NOT NULL, invoice_payload TEXT UNIQUE NOT NULL,
      telegram_charge_id TEXT UNIQUE, status TEXT NOT NULL DEFAULT 'pending',
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), paid_at TIMESTAMPTZ
    );
  `);
}
app.get("/api/health", async (_req,res) => {
  let database = "not_configured";
  if (pool) { try { await pool.query("SELECT 1"); database = "ok"; } catch { database = "error"; } }
  res.json({ok:true,database});
});
app.get("/api/products", async (_req,res) => {
  if (!pool) return res.json([]);
  try {
    const {rows} = await pool.query(
      "SELECT id,title,description,price_stars,image_url,category FROM products WHERE is_published=TRUE ORDER BY created_at DESC"
    );
    res.json(rows);
  } catch { res.status(503).json({error:"Каталог временно недоступен"}); }
});
app.post("/api/owner/products", requireUser, requireOwner, async (req,res) => {
  if (!pool) return res.status(503).json({error:"База данных не подключена"});
  const {title,description="",price_stars,image_url="",category="",is_published=true} = req.body || {};
  if (!String(title||"").trim() || !Number.isInteger(Number(price_stars)) || Number(price_stars)<1)
    return res.status(400).json({error:"Укажите название и цену в Stars"});
  try {
    const {rows} = await pool.query(
      "INSERT INTO products(title,description,price_stars,image_url,category,is_published) VALUES($1,$2,$3,$4,$5,$6) RETURNING *",
      [String(title).trim(),String(description),Number(price_stars),String(image_url),String(category),Boolean(is_published)]
    );
    res.status(201).json(rows[0]);
  } catch { res.status(500).json({error:"Не удалось сохранить товар"}); }
});
app.post("/api/checkout", requireUser, async (req,res) => {
  if (!pool || !BOT_TOKEN) return res.status(503).json({error:"Оплата пока не настроена"});
  const productId = Number(req.body?.product_id), quantity = Number(req.body?.quantity || 1);
  if (!Number.isInteger(productId) || !Number.isInteger(quantity) || quantity<1 || quantity>10)
    return res.status(400).json({error:"Некорректный товар или количество"});
  const client = await pool.connect();
  try {
    const p = await client.query("SELECT id,title,price_stars FROM products WHERE id=$1 AND is_published=TRUE",[productId]);
    if (!p.rowCount) return res.status(404).json({error:"Товар не найден"});
    const product = p.rows[0], total = Number(product.price_stars)*quantity;
    const payload = crypto.randomUUID();
    await client.query("INSERT INTO customers(telegram_user_id,username,first_name) VALUES($1,$2,$3) ON CONFLICT(telegram_user_id) DO UPDATE SET username=EXCLUDED.username,first_name=EXCLUDED.first_name",
      [req.telegramUser.id,req.telegramUser.username||null,req.telegramUser.first_name||null]);
    await client.query("INSERT INTO orders(telegram_user_id,product_id,quantity,total_stars,invoice_payload) VALUES($1,$2,$3,$4,$5)",
      [req.telegramUser.id,productId,quantity,total,payload]);
    const tg = await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/createInvoiceLink`, {
      method:"POST", headers:{"content-type":"application/json"},
      body:JSON.stringify({title:product.title,description:product.title,payload,currency:"XTR",prices:[{label:product.title,amount:total}]})
    });
    const data = await tg.json();
    if (!data.ok) {
      await pool.query("UPDATE orders SET status='cancelled' WHERE invoice_payload=$1",[payload]);
      return res.status(502).json({error:"Telegram не создал счёт"});
    }
    res.json({invoice_url:data.result});
  } catch { res.status(500).json({error:"Не удалось создать заказ"}); }
  finally { client.release(); }
});
app.post("/api/telegram-webhook", async (req,res) => {
  if (!WEBHOOK_SECRET || req.get("x-telegram-bot-api-secret-token") !== WEBHOOK_SECRET)
    return res.sendStatus(401);
  try {
    const update = req.body;
    if (update.pre_checkout_query) {
      const q = update.pre_checkout_query;
      const check = await pool?.query(
        "SELECT id,total_stars FROM orders WHERE invoice_payload=$1 AND status='pending'",
        [q.invoice_payload]
      );
      const ok = Boolean(check?.rowCount && Number(check.rows[0].total_stars) === Number(q.total_amount) && q.currency === "XTR");
      await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/answerPreCheckoutQuery`, {
        method:"POST",headers:{"content-type":"application/json"},
        body:JSON.stringify({pre_checkout_query_id:q.id,ok,...(!ok?{error_message:"Счёт недействителен"}:{})})
      });
    }
    const payment = update.message?.successful_payment;
    if (payment && pool) {
      const result = await pool.query(
        "UPDATE orders SET status='paid',telegram_charge_id=$1,paid_at=NOW() WHERE invoice_payload=$2 AND status='pending' AND total_stars=$3 AND $4='XTR' RETURNING id",
        [payment.telegram_payment_charge_id,payment.invoice_payload,payment.total_amount,payment.currency]
      );
      if (result.rowCount) {
        await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendMessage`, {
          method:"POST",headers:{"content-type":"application/json"},
          body:JSON.stringify({chat_id:update.message.from.id,text:"Оплата NEXORA получена. Спасибо за покупку!"})
        });
      }
    }
    res.sendStatus(200);
  } catch { res.sendStatus(500); }
});
ensureDb().then(()=>app.listen(PORT,()=>console.log(`NEXORA listening on ${PORT}`)))
  .catch(err=>{ console.error("Database initialization failed",err.message); process.exit(1); });
