// Honest runtime capability reporting. Never expose credentials or secret environment values.
export function getNexoraRuntimeInfo(env = process.env) {
  const localUrl = String(env.NEXORA_LOCAL_AI_URL || "").trim();
  const localModel = String(env.NEXORA_LOCAL_AI_MODEL || "").trim();
  const externalEnabled = env.NEXORA_ENABLE_EXTERNAL_AI === "true";
  const externalModel = String(env.AI_MODEL || "").trim();
  const localVisionModel = String(env.NEXORA_LOCAL_VISION_MODEL || "").trim();
  const localVision = Boolean(localUrl && localVisionModel);
  const externalVision = externalEnabled && Boolean(env.VISION_API_KEY || env.VISION_API_KEY2);
  const localImage = Boolean(String(env.NEXORA_LOCAL_IMAGE_URL || "").trim());
  const externalImage = env.NEXORA_ENABLE_EXTERNAL_IMAGE === "true" && Boolean(env.IMAGE_API_KEY);
  let text;
  if (localUrl && localModel) {
    text = { engine: "local", model: localModel, endpointConfigured: true };
  } else if (externalEnabled && externalModel && env.AI_API_KEY) {
    let host = "external OpenAI-compatible endpoint";
    try { host = new URL(String(env.AI_BASE_URL || "https://api.groq.com/openai/v1")).hostname; } catch {}
    text = { engine: "external", model: externalModel, provider: host, endpointConfigured: true };
  } else {
    text = { engine: "basic-autonomous", model: null, endpointConfigured: false };
  }
  return {
    text,
    vision: localVision ? { engine: "local", model: localVisionModel, available: true } :
      externalVision ? { engine: "external", model: String(env.VISION_MODEL || env.VISION_MODEL2 || "configured vision model"), available: true } :
      { engine: "none", model: null, available: false },
    imageGeneration: localImage ? { engine: "local Stable Diffusion WebUI", available: true } :
      externalImage ? { engine: "external image API", model: String(env.IMAGE_MODEL || "configured image model"), available: true } :
      { engine: "none", model: null, available: false }
  };
}

export function formatNexoraRuntimeInfo(env = process.env) {
  const info = getNexoraRuntimeInfo(env);
  const text = info.text.engine === "basic-autonomous"
    ? "Текстовый ИИ: базовое автономное ядро NEXORA; отдельная языковая модель не настроена."
    : "Текстовая модель: " + info.text.model + (info.text.engine === "local" ? " (локальный/self-hosted запуск)." : " (внешний endpoint: " + info.text.provider + ").");
  const vision = info.vision.available ? "Зрение: подключено (" + info.vision.model + ")." : "Зрение: отдельная модель не настроена.";
  const images = info.imageGeneration.available ? "Создание изображений: подключено (" + info.imageGeneration.engine + ")." : "Создание изображений: генератор не настроен.";
  return [text, vision, images, "Языки: могу отвечать на языке сообщения, если текущая языковая модель поддерживает этот язык; качество зависит от модели."].join("\n");
}

export const NEXORA_LANGUAGE_PROTOCOL = `
МНОГОЯЗЫЧНОЕ ОБЩЕНИЕ:
- Определи основной язык последнего сообщения пользователя и отвечай на нём, если пользователь не попросил другой язык.
- Поддерживай переключение между русским, английским, немецким, испанским, французским, итальянским, португальским, украинским, польским, турецким, арабским, китайским, японским и другими языками, которые реально поддерживает базовая модель.
- Если сообщение смешивает языки, отвечай на языке основного запроса; технические термины можно оставить на языке оригинала.
- Не заявляй о свободном владении языком, если не можешь уверенно сформулировать ответ. При сомнении скажи об ограничении и предложи более простой вариант.
- Сохраняй смысл, имена, единицы измерения и форматирование при переводе. Не выдавай машинный перевод за проверенный профессиональный перевод.
`;
