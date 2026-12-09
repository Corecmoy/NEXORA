export function stripRinPresentationHeader(value) {
  return String(value || "")
    .replace(/^\s*(?:(?:🤖\s*)?(?:\*\*)?(?:РИН|RIN)\s+(?:МОДЕЛЬ|MODEL)\s*-\s*(?:\*\*)?\s*)+/i, "")
    .trim();
}

export function parseRinMemoryHistory(memory) {
  return String(memory || "").split(/\r?\n/).map(line => {
    const match = line.match(/^(Участник|РИН):\s*(.*)$/);
    if (!match) return null;
    const role = match[1] === "Участник" ? "user" : "assistant";
    return { role, content: role === "assistant" ? stripRinPresentationHeader(match[2]) : match[2] };
  }).filter(item => item && item.content.trim()).slice(-300);
}

export function getRinRecentHistory(history, memory, maxMessages = 6) {
  const source = Array.isArray(history) && history.length
    ? history
    : parseRinMemoryHistory(memory);
  return source
    .filter(item => item && (item.role === "user" || item.role === "assistant"))
    .slice(-Math.max(0, maxMessages))
    .map(item => ({ role: item.role, content: item.role === "assistant" ? stripRinPresentationHeader(item.content) : String(item.content || "").trim() }))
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

export function summarizeRinMemory(memory, maxChars = 80) {
  const turns = parseRinMemoryHistory(memory);
  const olderUserTurns = turns.slice(0, -4).filter(item => item.role === "user");
  const unique = [];
  const seen = new Set();
  for (const item of olderUserTurns) {
    const compact = String(item.content || "").replace(/\s+/g, " ").trim();
    const key = compact.toLowerCase().replace(/[ё]/g, "е");
    if (!compact || seen.has(key)) continue;
    seen.add(key);
    unique.push(compact);
  }
  return Array.from(unique.slice(-12).join(" | ")).slice(-Math.max(0, maxChars)).join("");
}
