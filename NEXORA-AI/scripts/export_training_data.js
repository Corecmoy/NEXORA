import pg from "pg";
import { mkdirSync, writeFileSync } from "node:fs";
import path from "node:path";

const { Pool } = pg;
const databaseUrl = process.env.DATABASE_URL;
if (!databaseUrl) {
  console.error("DATABASE_URL is required. No training data was exported.");
  process.exit(1);
}

const outputDirectory = path.resolve(process.argv[2] || "NEXORA-AI/data/exported-training");
const pool = new Pool({
  connectionString: databaseUrl,
  ssl: databaseUrl.includes("localhost") ? false : { rejectUnauthorized: false },
  max: 1,
  connectionTimeoutMillis: 10000
});

try {
  mkdirSync(outputDirectory, { recursive: true });
  let total = 0;
  for (const split of ["train", "validation", "test"]) {
    const result = await pool.query(
      `SELECT id, task_type, language, instruction, input_text, ideal_output, split, license_reviewed, privacy_reviewed, consent_status
       FROM nexora_approved_training_examples
       WHERE split = $1
       ORDER BY id`,
      [split]
    );
    const lines = result.rows.map(row => {
      const context = row.input_text ? `\nКонтекст: ${row.input_text}` : "";
      const text = `Задача: ${row.task_type}\nЯзык: ${row.language}\nПользователь: ${row.instruction}${context}\nРИН: ${row.ideal_output}`;
      return JSON.stringify({ id: row.id, split: row.split, review_status: "approved", license_reviewed: row.license_reviewed, privacy_reviewed: row.privacy_reviewed, consent_status: row.consent_status, text });
    });
    writeFileSync(path.join(outputDirectory, `${split}.jsonl`), lines.length ? lines.join("\n") + "\n" : "", "utf8");
    total += lines.length;
    console.log(`Exported ${lines.length} approved ${split} examples.`);
  }
  if (!total) console.warn("No eligible records yet. Add reviewed, licensed examples; private chat history is not an export source.");
  else console.log(`Export complete: ${total} approved examples in ${outputDirectory}`);
} catch (error) {
  console.error("Training-data export failed:", error.message);
  process.exitCode = 1;
} finally {
  await pool.end();
}
