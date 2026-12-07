const STOP_WORDS = {
  ru: new Set("и в во на за с со по для от до к ко у о об при про из без над под между что чтобы как когда вы он она оно они ваш ваши свой свои себя мне меня это этот эта эти того тем теми бы не же ли".split(" ")),
  en: new Set("a an the and or but if when while as at by for from in into of on onto to with without about after before between is are was were be been being have has had do does did can could would should may might must you your we they he she it this that these those".split(" "))
};

/**
 * Conservative guard for obviously incoherent long completions.
 * It does not score truth or grammar; it only catches severe function-word
 * overload that is common in collapsed/repetitive generations.
 */
export function looksLikeBrokenChatOutput(value, language = "ru") {
  const text = String(value || "").replace(/<[^>]*>/g, " ").trim();
  const words = text.toLocaleLowerCase().match(/[\p{L}]+/gu) || [];
  if (words.length < 24) return false;
  const stop = STOP_WORDS[language === "en" ? "en" : "ru"];
  const count = words.reduce((sum, word) => sum + (stop.has(word) ? 1 : 0), 0);
  return count / words.length >= 0.43;
}
