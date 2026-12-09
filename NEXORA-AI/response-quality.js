const STOP_WORDS = {
  ru: new Set("и в во на за с со по для от до к ко у о об при про из без над под между что чтобы как когда вы он она оно они ваш ваши свой свои себя мне меня это этот эта эти того тем теми бы не же ли".split(" ")),
  en: new Set("a an the and or but if when while as at by for from in into of on onto to with without about after before between is are was were be been being have has had do does did can could would should may might must you your we they he she it this that these those".split(" "))
};

/**
 * Rejects long generations with obvious repetition or function-word collapse.
 * This is a conservative quality guard, not a grammar or truth evaluator.
 */

/**
 * Detects empty, policy-shaped refusals that do not explain what part of a
 * request is unsafe. This is a retry signal only; it must never override a
 * refusal that the model repeats after seeing the safety rules.
 */
export function looksLikeGenericRefusal(value) {
  const text = String(value || "").replace(/<[^>]*>/g, " ").trim();
  if (!text || text.length > 700) return false;
  return /^(?:(?:извините|простите|к сожалению|я сожалею)[,!.… ]{0,35})?(?:но\s+)?(?:я\s+)?(?:не могу|не вправе|не способен)\s+(?:помочь|выполнить|ответить|обсуждать|предоставить|содействовать)(?:\s+вам)?(?:\s+с\s+(?:этим\s+)?(?:запросом|вопросом|тем))?(?:[.!…]|$)/i.test(text) ||
    /^(?:I(?:'m| am) sorry[,!. ]{0,30})?(?:but\s+)?I\s+(?:can't|cannot|am unable to)\s+(?:help|assist|comply|answer)(?:\s+with\s+(?:that|this)\s+(?:request|question))?(?:[.!…]|$)/i.test(text) ||
    /^(?:я не могу помочь с этим запросом|I cannot help with this request)(?:[.!…]|$)/i.test(text);
}

export function looksLikeBrokenChatOutput(value, language = "ru") {
  const text = String(value || "").replace(/<[^>]*>/g, " ").trim();
  const normalized = text.toLocaleLowerCase().replace(/[^\p{L}\p{N}\s.!?]/gu, " ").replace(/\s+/g, " ").trim();
  const sentences = normalized.split(/[.!?]+/).map(part => part.trim()).filter(part => part.length >= 12);
  const sentenceCounts = new Map();
  for (const sentence of sentences) {
    const count = (sentenceCounts.get(sentence) || 0) + 1;
    if (count >= 2) return true;
    sentenceCounts.set(sentence, count);
  }
  const words = normalized.match(/[\p{L}]+/gu) || [];
  if (words.length < 12) return false;
  // Catch short repeated-word loops that otherwise slip past the long-output guard.
  for (let i = 0; i <= words.length - 2; i++) {
    if (words[i] === words[i + 1] && !["ха", "хаха"].includes(words[i])) return true;
  }

  const stop = STOP_WORDS[language === "en" ? "en" : "ru"];
  const stopCount = words.reduce((sum, word) => sum + (stop.has(word) ? 1 : 0), 0);
  if (stopCount / words.length >= 0.43) return true;

  // A collapsed model often loops the same 4–7-word phrase several times.
  // Two occurrences of a long phrase, or three of a shorter phrase, are a
  // strong signal while leaving ordinary repeated vocabulary untouched.
  for (let size = 4; size <= 7; size++) {
    const counts = new Map();
    for (let i = 0; i <= words.length - size; i++) {
      const phrase = words.slice(i, i + size).join(" ");
      const count = (counts.get(phrase) || 0) + 1;
      if (count >= 2) return true;
      counts.set(phrase, count);
    }
  }
  const shortPhraseCounts = new Map();
  for (let i = 0; i <= words.length - 3; i++) {
    const phrase = words.slice(i, i + 3).join(" ");
    // Require three repetitions for short phrases to avoid false positives.
    const count = (shortPhraseCounts.get(phrase) || 0) + 1;
    if (count >= 3) return true;
    shortPhraseCounts.set(phrase, count);
  }
  return false;
}
