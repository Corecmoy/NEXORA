import { TelegramBot } from "./src/telegram.js";
import { RinEngine } from "./src/rin.js";
import { FileMemory } from "./src/memory.js";

const required = ["BOT_TOKEN", "OWNER_TELEGRAM_ID"];
for (const key of required) {
  if (!process.env[key]) {
    console.error(`Missing required environment variable: ${key}`);
    process.exit(1);
  }
}

const memory = new FileMemory(process.env.DATA_DIR || "./data");
const rin = new RinEngine({
  baseUrl: `http://${process.env.LLAMA_HOST || "127.0.0.1"}:${Number(process.env.LLAMA_PORT || 8080)}/v1`,
  modelPath: process.env.LLAMA_MODEL_PATH || "./models/MNN-Pocket-0.3B-RU-Chat-Q4_K_M.gguf",
  maxTokens: Number(process.env.LLAMA_MAX_TOKENS || 160)
});
const bot = new TelegramBot({
  token: process.env.BOT_TOKEN,
  ownerId: process.env.OWNER_TELEGRAM_ID,
  onMessage: async ({ userId, text, firstName }) => {
    const history = await memory.get(userId);
    const answer = await rin.reply({ text, history, firstName });
    await memory.append(userId, text, answer);
    return answer;
  }
});

console.log("[RIN] Starting owner-only lightweight Telegram polling bot.");
console.log("[RIN] Model:", process.env.LLAMA_MODEL_PATH || "./models/MNN-Pocket-0.3B-RU-Chat-Q4_K_M.gguf");
console.log("[RIN] RAM limit is not inferred; check host metrics during the first model load.");
await bot.start();
