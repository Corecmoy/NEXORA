# RIN Distributed — Render model service

Этот каталог предназначен для Render model-сервиса. Dockerfile находится в корне репозитория: `Dockerfile.model`.

## Render settings

Для существующего model-сервиса:
- Runtime: Docker.
- Dockerfile Path: `./Dockerfile.model`.
- Branch: `rin-distributed` (переключать только после проверки настроек).
- Health Check Path: `/health`.
- Environment: `RIN_MODEL_API_KEY` — тот же секрет, что будет задан на Clumby; не менее 24 символов.
- Optional: `RIN_CONTEXT_SIZE=4096`, `RIN_THREADS=1`.

Сервис запускает llama.cpp напрямую. Встроенная авторизация `--api-key` защищает API-запросы; отдельный Node-прокси не нужен. Порт берётся из переменной Render `PORT`.

## API

- `GET /health` — публичная проверка готовности (эндпоинт llama.cpp).
- `POST /v1/chat/completions` — OpenAI-compatible запрос с Bearer auth.

Не публикуй значение `RIN_MODEL_API_KEY` в GitHub или Telegram.

## Ограничения

Используется Qwen3-0.6B Q2_K (~268 MiB) как тестовая компактная модель. Это компромисс для ограниченных ресурсов, а не модель уровня топовых больших ИИ. На бесплатном Render CPU/RAM и холодный старт могут давать задержки; обещать стабильные 3 секунды нельзя. При нехватке RAM процесс может завершиться с OOM. Не включай обучение в этом сервисе.
