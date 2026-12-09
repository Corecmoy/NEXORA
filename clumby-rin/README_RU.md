# RIN Distributed — Clumby gateway

На Clumby работает только лёгкий Telegram-бот. Веса и генерация находятся на Render.

## Загрузка

Загрузи содержимое этой папки в корень приложения Clumby.

- Runtime: Node.js 20+.
- Start command: `npm start`.
- Install command: `npm install` (внешних зависимостей нет).
- Постоянный каталог для памяти: `DATA_DIR`, если хост поддерживает диск.

## Environment

Создай переменные:
- `BOT_TOKEN` — токен тестового/рабочего бота из BotFather.
- `OWNER_TELEGRAM_ID` — твой числовой Telegram ID.
- `RIN_MODEL_URL=https://rin-qwen35-small.onrender.com` (если Render выдаст другой URL — используй фактический).
- `RIN_MODEL_API_KEY` — тот же секрет, что задан на Render.
- `DATA_DIR=./data`.
- `MODEL_TIMEOUT_MS=120000`.

## Команды

- `/start` — запуск.
- `/status` — проверка модели.
- `/reset` — очистка памяти.

## Важно

Проверяй сначала на отдельном тестовом токене. Один Telegram-токен не может одновременно получать обновления через webhook старого бота и long polling на Clumby. Не отключай старый production webhook до проверки нового бота.
