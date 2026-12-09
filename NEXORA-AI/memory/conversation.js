export function isPrivateTelegramConversation(chatType, chatId, userId) {
  return chatType === "private" && String(chatId ?? "") === String(userId ?? "") && String(userId ?? "") !== "";
}

export function buildConversationContext(rows, maxChars = 30000) {
  return (Array.isArray(rows) ? rows : [])
    .slice()
    .reverse()
    .map(row => (row.role === "user" ? "Участник" : "РИН") + ": " + String(row.content || ""))
    .join("\n")
    .slice(-Math.max(0, Number(maxChars) || 0));
}

export function buildConversationEntry(prompt, imageDataUrl = "") {
  return String(prompt || "").slice(0, 8000) ||
    (imageDataUrl ? "[Пользователь отправил изображение]" : "[пустое сообщение]");
}
