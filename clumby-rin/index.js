import { TelegramBot } from "./src/telegram.js";
import { RinEngine } from "./src/rin.js";
import { FileMemory } from "./src/memory.js";

const required = ["BOT_TOKEN", "OWNER_TELEGRAM_ID", "RIN_MODEL_URL", "RIN_MODEL_API_KEY"];
for (const key of required) {
  if (!process.env[key]) {
    console.error(`Missing required environment variable: ${key}`);
    process.exit(1);
  }
}

const memory = new FileMemory(process.env.DATA_DIR || "./data");
const rin = new RinEngine({
  baseUrl: process.env.RIN_MODEL_URL,
  apiKey: process.env.RIN_MODEL_API_KEY,
  timeoutMs: Number(process.env.MODEL_TIMEOUT_MS || 120000)
});

const bot = new TelegramBot({
  token: process.env.BOT_TOKEN,
  ownerId: process.env.OWNER_TELEGRAM_ID,
  onStatus: () => rin.health(),
  onMessage: async ({ userId, text, firstName }) => {
    if (text === "/reset") {
      await memory.append(userId, "/reset", "");
      return "Контекст очищен.";
    }
    const history = await memory.get(userId);
    const answer = await rin.reply({ text, history, firstName });
    await memory.append(userId, text, answer);
    return answer;
  }
});

console.log("[RIN] Clumby gateway starting; inference is remote on Render.");
await bot.start();
