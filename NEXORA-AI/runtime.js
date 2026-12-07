// Reports the actual configured text engine without exposing credentials.
export function getNexoraRuntimeInfo(env = process.env) {
  const hostedKey = String(env.NEXORA_PROVIDER_KEY || env.OPENROUTER_API_KEY || "").trim();
  const hostedUrl = String(env.NEXORA_PROVIDER_URL || (env.OPENROUTER_API_KEY ? "https://openrouter.ai/api/v1" : "")).trim();
  const hostedModel = String(env.NEXORA_PROVIDER_MODEL || (env.OPENROUTER_API_KEY ? "openrouter/free" : "")).trim();
  const localUrl = String(env.NEXORA_LOCAL_AI_URL || env.AI_BASE_URL || "").trim();
  const localModel = String(env.NEXORA_LOCAL_AI_MODEL || env.AI_MODEL || "").trim();
  const localVisionModel = String(env.NEXORA_LOCAL_VISION_MODEL || env.VISION_MODEL || "").trim();
  const localVisionUrl = String(env.NEXORA_LOCAL_VISION_URL || env.VISION_BASE_URL || "").trim();
  const localVision = Boolean(localVisionUrl && localVisionModel);
  const localImageUrl = String(env.NEXORA_LOCAL_IMAGE_URL || localVisionUrl || "").trim();
  const hosted = Boolean(hostedKey && hostedUrl && hostedModel);
  return {
    text: hosted
      ? { engine: "hosted", provider: String(env.NEXORA_PROVIDER_NAME || "OpenRouter"), model: hostedModel, endpointConfigured: true }
      : localUrl && localModel
        ? { engine: "configured-endpoint", model: localModel, endpointConfigured: true }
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
    ? info.text.engine === "hosted"
      ? "Языковое ядро РИН: " + info.text.provider + " / " + info.text.model + " (подключённая предварительно обученная модель под правилами NEXORA)."
      : "Текстовая модель NEXORA: " + info.text.model + " (настроенный endpoint)."
    : "Языковая модель не подключена; доступен только облегчённый локальный режим.";
  const vision = info.vision.available
    ? "Анализ изображений: локальная модель " + info.vision.model + "."
    : "Локальная модель анализа изображений не подключена.";
  const images = info.imageGeneration.available
    ? "Генерация изображений: собственная локальная модель NEXORA Vision Lite."
    : "Собственная модель генерации изображений NEXORA не подключена.";
  return [text, vision, images].join("\n");
}

export const NEXORA_LANGUAGE_PROTOCOL = `
МНОГОЯЗЫЧНОЕ ОБЩЕНИЕ:
- Отвечай на языке последнего сообщения пользователя, если он не попросил другой язык.
- Переключай язык в соответствии с запросом, сохраняя смысл и форматирование.
- Не заявляй о свободном владении языком, если не можешь уверенно сформулировать ответ.
`;
