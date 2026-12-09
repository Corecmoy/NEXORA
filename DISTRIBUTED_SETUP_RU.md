# RIN Distributed — порядок подключения двух хостов

## Архитектура

Telegram → Clumby (лёгкий Node.js бот) → HTTPS + Bearer secret → Render (llama.cpp + Qwen3-0.6B).

Clumby не хранит веса и не запускает модель. GitHub хранит исходный код и историю изменений.

## 1. Render — модель

1. Открой существующий Render model-сервис `nexora-qwen-test`.
2. В Settings проверь Docker runtime и укажи Dockerfile Path `./Dockerfile.model`.
3. После проверки выбери branch `rin-distributed`.
4. В Environment добавь `RIN_MODEL_API_KEY` — случайную строку минимум из 24 символов. Скопируй её безопасно, не отправляй в чат.
5. Health Check Path: `/health`.
6. Сохрани изменения и запусти deploy.
7. Дождись статуса Live и проверь `https://ТВОЙ-MODEL.onrender.com/health`. Должен вернуться статус `ok`.

Не меняй существующий основной Telegram-бот-сервис `nexora` на этот Dockerfile.

## 2. Clumby — Telegram gateway

1. Загрузи **содержимое папки `clumby-rin`** в приложение Clumby.
2. Runtime Node.js 20+; Start command: `npm start`.
3. В Environment добавь `BOT_TOKEN`, `OWNER_TELEGRAM_ID`, `RIN_MODEL_URL` (базовый URL model-сервиса без пути) и тот же `RIN_MODEL_API_KEY`.
4. Укажи `DATA_DIR` как каталог постоянного диска, если он доступен.
5. Запусти процесс и проверь `/start`, `/status`, затем обычный вопрос.

## 3. Переключение рабочего Telegram-токена

Не запускай два процесса на одном токене одновременно. Если токен сейчас обслуживает webhook на Render, новый long polling на Clumby конфликтует с ним. Сначала проверь всё на отдельном тестовом токене. После успешного теста можно согласованно переключить рабочий токен, остановив старый процесс/webhook.

## Безопасность

- Один и тот же секрет `RIN_MODEL_API_KEY` задаётся отдельно в Environment Render и Clumby.
- Секреты не коммитятся в GitHub и не передаются модели.
- Встроенная авторизация llama.cpp закрывает inference API; health-check остаётся публичным.
- Этот комплект пока даёт защищённый inference API. Он **не** предоставляет RIN самостоятельный доступ к GitHub/Render для изменения кода или деплоя. Такие действия требуют отдельного ограниченного tool-gateway и подтверждения владельца.

## Реальные ограничения

Qwen3-0.6B Q2_K — небольшая тестовая модель. На бесплатном Render возможны холодный старт, задержки и OOM. Комплект не гарантирует 3-секундные ответы и не превращает небольшую модель в качество больших моделей.
