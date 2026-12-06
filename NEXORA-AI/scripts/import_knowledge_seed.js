import crypto from "node:crypto";
import { readFileSync } from "node:fs";
import pg from "pg";

const { Pool } = pg;
const databaseUrl = process.env.DATABASE_URL;
if (!databaseUrl) {
  console.error("DATABASE_URL is required. No records were imported.");
  process.exit(1);
}
const seedPath = process.argv[2] || "NEXORA-AI/data/knowledge_seed.jsonl";
const rows = readFileSync(seedPath, "utf8").split(/\r?\n/).filter(Boolean).map((line, index) => {
  try { return JSON.parse(line); }
  catch (error) { throw new Error(`Invalid JSONL at line ${index + 1}: ${error.message}`); }
});
const pool = new Pool({
  connectionString: databaseUrl,
  ssl: databaseUrl.includes("localhost") ? false : { rejectUnauthorized: false },
  max: 1,
  connectionTimeoutMillis: 10000
});
const sourceId = source => "src-" + crypto.createHash("sha256")
  .update(JSON.stringify(source, Object.keys(source).sort())).digest("hex").slice(0, 16);

try {
  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    let imported = 0;
    for (const item of rows) {
      if (!item.id || !item.topic || !item.title || !item.content) {
        throw new Error("Every seed row needs id, topic, title, and content.");
      }
      const source = item.source || null;
      const sid = source ? sourceId(source) : null;
      if (source) {
        await client.query(
          `INSERT INTO nexora_sources
           (id,source_type,title,url,publisher,author,published_at,accessed_at,license_name,license_url,usage_notes,trust_level)
           VALUES ($1,$2,$3,$4,$5,$6,$7,COALESCE($8::timestamptz,NOW()),$9,$10,$11,$12)
           ON CONFLICT(id) DO NOTHING`,
          [sid, source.url ? "research" : "internal_note", source.title || "Unspecified source",
            source.url || null, source.publisher || null, source.author || null,
            source.published_at || null, source.accessed_at || null, source.license_name || null,
            source.license_url || null, source.license_notes || "", source.publisher === "NEXORA AI project" ? "official" : "medium"]
        );
      }
      const result = await client.query(
        `INSERT INTO nexora_knowledge_items
         (id,topic,subtopic,title,content,language,item_type,confidence,review_status,source_id,tags)
         VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11::jsonb)
         ON CONFLICT(id) DO NOTHING`,
        [item.id, item.topic, item.subtopic || null, item.title, item.content,
          item.language || "ru", item.item_type || "explanation", Number(item.confidence ?? 0.5),
          item.review_status || "pending", sid, JSON.stringify(item.tags || [])]
      );
      imported += result.rowCount;
    }
    await client.query("COMMIT");
    const counts = await client.query(
      "SELECT (SELECT COUNT(*) FROM nexora_knowledge_items) AS total, (SELECT COUNT(*) FROM nexora_approved_knowledge) AS approved"
    );
    console.log(`Seed rows processed: ${rows.length}; new rows: ${imported}; totals: ${counts.rows[0].total}; approved: ${counts.rows[0].approved}`);
  } catch (error) {
    await client.query("ROLLBACK");
    throw error;
  } finally {
    client.release();
  }
} catch (error) {
  console.error("Knowledge seed import failed:", error.message);
  process.exitCode = 1;
} finally {
  await pool.end();
}
