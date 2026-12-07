// Reports only first-party/self-hosted NEXORA capabilities. No external AI providers are supported.
export function getNexoraRuntimeInfo(env = process.env) {
  const localUrl = String(env.NEXORA_LOCAL_AI_URL || env.AI_BASE_URL || "").trim();
  const localModel = String(env.NEXORA_LOCAL_AI_MODEL || env.AI_MODEL || "").trim();
  const localVisionModel = String(env.NEXORA_LOCAL_VISION_MODEL || env.VISION_MODEL || "").trim();
  const localVisionUrl = String(env.NEXORA_LOCAL_VISION_URL || env.VISION_BASE_URL || "").trim();
  const localVision = Boolean(localVisionUrl && localVisionModel);
  const localImageUrl = String(env.NEXORA_LOCAL_IMAGE_URL || localVisionUrl || "").trim();
  return {
    text: localUrl && localModel
      ? { engine: "self-hosted", model: localModel, endpointConfigured: true }
      : { engine: "not-configured", model: null, endpointConfigured: false },
    vision: localVision
      ? { engine: "self-hosted", model: localVisionModel, available: true }
      : { engine: "none", model: null, available: false },
    imageGeneration: localImageUrl
      ? { engine: "self-hosted", available: true }
      : { engine: "none", available: false }
  };
}

export function formatNexoraRuntimeInfo(env = process.env) {
  const info = getNexoraRuntimeInfo(env);
  const text = info.text.endpointConfigured
    ? "Текстовая модель NEXORA: " + info.text.model + " (собственный/self-hosted endpoint)."
    : "Собственная языковая модель NEXORA пока не подключена.";
  const vision = info.vision.available
    ? "Анализ изображений: локальная модель " + info.vision.model + "."
    : "Локальная модель анализа изображений не подключена.";
  const images = info.imageGeneration.available
    ? "Генерация изображений: собственная локальная модель NEXORA Vision Lite."
    : "Собственная модель генерации изображений NEXORA не подключена; сторонние генераторы отключены.";
  return [text, vision, images, "Внешние ИИ-провайдеры в этой версии отключены и не используются."].join("\n");
}

export const NEXORA_LANGUAGE_PROTOCOL = `
МНОГОЯЗЫЧНОЕ ОБЩЕНИЕ:
- Отвечай на языке последнего сообщения пользователя, если он не попросил другой язык.
- Переключай язык в соответствии с запросом, сохраняя смысл и форматирование.
- Не заявляй о свободном владении языком, если не можешь уверенно сформулировать ответ.
`;
