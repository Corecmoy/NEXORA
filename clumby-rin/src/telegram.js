const API = "https://api.telegram.org";
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const splitMessage = (value, limit = 3900) => {
  const text = String(value || "").trim();
  if (text.length <= limit) return [text || "Пустой ответ модели."];
  const parts = [];
  for (let i = 0; i < text.length; i += limit) parts.push(text.slice(i, i + limit));
  return parts;
};

export class TelegramBot {
  constructor({ token, ownerId, onMessage }) {
    this.token = token;
    this.ownerId = String(ownerId || "");
    this.onMessage = onMessage;
    this.offset = 0;
    this.running = false;
  }

  async call(method, body = {}, timeoutMs = 35000) {
    const response = await fetch(`${API}/bot${this.token}/${method}`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(timeoutMs)
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok || !data.ok) throw new Error(data.description || `Telegram API HTTP ${response.status}`);
    return data.result;
  }

  async send(chatId, text) {
    for (const part of splitMessage(text)) {
      await this.call("sendMessage", { chat_id: chatId, text: part });
    }
  }

  async handle(update) {
    const message = update.message;
    if (!message?.text || !message.chat?.id || !message.from?.id) return;
    if (message.chat.type !== "private") return;
    const chatId = message.chat.id;
    const userId = String(message.from.id);
    if (!this.ownerId || userId !== this.ownerId) return;

    const text = message.text.trim();
    if (text === "/start") {
      await this.send(chatId, "Я РИН. Локальная русскоязычная модель подключена через этот хост. Напиши мне сообщение.");
      return;
    }
    if (text === "/reset") {
      await this.onMessage({ chatId, userId, text: "/reset", firstName: message.from.first_name || "" });
      await this.send(chatId, "Контекст очищен.");
      return;
    }
    if (text === "/status") {
      await this.send(chatId, "Бот работает. Модель отвечает локально на хосте; если она не загрузилась, проверь RAM и журнал запуска.");
      return;
    }

    try {
      await this.call("sendChatAction", { chat_id: chatId, action: "typing" });
      const answer = await this.onMessage({ chatId, userId, text, firstName: message.from.first_name || "" });
      await this.send(chatId, answer);
    } catch (error) {
      console.error("[RIN] message failed:", error?.stack || error);
      await this.send(chatId, "Не смог получить ответ от локальной модели. Проверь, запущен ли llama-server и хватает ли хосту RAM.");
    }
  }

  async start() {
    this.running = true;
    const me = await this.call("getMe");
    console.log(`[Telegram] Connected as @${me.username || me.id}`);
    console.log("[Telegram] Owner-only private-chat polling enabled.");
    console.log("[Telegram] Stop the previous webhook/polling host before switching this token.");
    while (this.running) {
      try {
        const updates = await this.call("getUpdates", { offset: this.offset, timeout: 25, allowed_updates: ["message"] }, 35000);
        for (const update of updates) {
          this.offset = update.update_id + 1;
          await this.handle(update);
        }
      } catch (error) {
        console.error("[Telegram] polling error:", error?.message || error);
        await sleep(4000);
      }
    }
  }

  stop() { this.running = false; }
}
