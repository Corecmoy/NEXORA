// Reports only first-party/self-hosted NEXORA capabilities. No external AI providers are supported.
export function getNexoraRuntimeInfo(env = process.env) {
  const localUrl = String(env.NEXORA_LOCAL_AI_URL || "").trim();
  const localModel = String(env.NEXORA_LOCAL_AI_MODEL || "").trim();
  const localVisionModel = String(env.NEXORA_LOCAL_VISION_MODEL || "").trim();
  const localVision = Boolean(localUrl && localVisionModel);
  const localImage = Boolean(String(env.NEXORA_LOCAL_IMAGE_URL || "").trim());
  return {
    text: localUrl && localModel
      ? { engine: "self-hosted", model: localModel, endpointConfigured: true }
      : { engine: "not-configured", model: null, endpointConfigured: false },
    vision: localVision
      ? { engine: "self-hosted", model: localVisionModel, available: true }
      : { engine: "none", model: null, available: false },
    imageGeneration: localImage
      ? { engine: "self-hosted", available: true }
      : { engine: "none", available: false }
  };
}

export function formatNexoraRuntimeInfo(env = process.env) {
  const info = getNexoraRuntimeInfo(env);
  const externalTextConfigured = Boolean(
    String(env.AI_API_KEY || "").trim() &&
    String(env.AI_BASE_URL || "").trim() &&
    String(env.AI_MODEL || "").trim()
  );
  const text = info.text.endpointConfigured
    ? "Языковая модель NEXORA: " + info.text.model + " (собственный/self-hosted endpoint)."
    : externalTextConfigured
      ? "Собственная языковая модель NEXORA пока не подключена; временный внешний текстовый endpoint настроен."
      : "Собственная языковая модель NEXORA пока не подключена."; 
  const vision = info.vision.available
    ? "Анализ изображений: локальная модель " + info.vision.model + "."
    : "Собственная локальная модель анализа изображений не подключена."; 
  const images = info.imageGeneration.available
    ? "Генерация изображений: локальный генератор подключён."
    : "Собственный локальный генератор изображений не подключён."; 
  const providerStatus = externalTextConfigured && !info.text.endpointConfigured
    ? "Для текстовых ответов временно используется внешний inference endpoint; это не собственная модель NEXORA."
    : "Внешние inference-провайдеры для текущего текстового маршрута не используются."; 
  return [text, vision, images, providerStatus].join("\n");
}
export const NEXORA_LANGUAGE_PROTOCOL = `
МНОГОЯЗЫЧНОЕ ОБЩЕНИЕ:
- Отвечай на языке последнего сообщения пользователя, если он не попросил другой язык.
- Переключай язык в соответствии с запросом, сохраняя смысл и форматирование.
- Не заявляй о свободном владении языком, если не можешь уверенно сформулировать ответ.
`;
