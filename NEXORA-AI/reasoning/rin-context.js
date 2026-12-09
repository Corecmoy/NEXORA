export function parseRinMemoryHistory(memory) {
  return String(memory || "").split(/\r?\n/).map(line => {
    const match = line.match(/^(Участник|РИН):\s*(.*)$/);
    if (!match) return null;
    return { role: match[1] === "Участник" ? "user" : "assistant", content: match[2] };
  }).filter(item => item && item.content.trim()).slice(-8);
}

export function getRinRecentHistory(history, memory, maxMessages = 6) {
  const source = Array.isArray(history) && history.length
    ? history
    : parseRinMemoryHistory(memory);
  return source
    .filter(item => item && (item.role === "user" || item.role === "assistant"))
    .slice(-Math.max(0, maxMessages))
    .map(item => ({ role: item.role, content: String(item.content || "").trim() }))
    .filter(item => item.content);
}

export function isRepeatedRinReply(answer, history) {
  const normalize = value => String(value || "")
    .toLowerCase()
    .replace(/[ё]/g, "е")
    .replace(/[^\p{L}\p{N}]+/gu, " ")
    .trim();
  const candidate = normalize(answer);
  if (candidate.length < 12) return false;
  return (Array.isArray(history) ? history : [])
    .filter(item => item?.role === "assistant")
    .slice(-6)
    .some(item => normalize(item.content) === candidate);
}

export function buildRinHistoryMessages(history, memory, maxMessages = 6, maxChars = 150) {
  return getRinRecentHistory(history, memory, maxMessages).map(item => ({
    role: item.role,
    content: Array.from(item.content).slice(-maxChars).join("")
  }));
}
