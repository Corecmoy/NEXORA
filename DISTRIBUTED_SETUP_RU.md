# RIN Distributed — установка

## Архитектура
Telegram → Clumby Node.js gateway → Render Qwen3.5 inference API.

## Render model service
- Branch: rin-distributed
- Runtime: Docker
- Dockerfile path: ./Dockerfile.model
- Region: Frankfurt
- Plan: Free
- Health check: /health
- Environment: RIN_MODEL_API_KEY

## Clumby bot
Загрузи содержимое папки clumby-rin.
- Node.js 20+
- Start: npm start
- BOT_TOKEN
- OWNER_TELEGRAM_ID
- RIN_MODEL_URL (URL Render service)
- RIN_MODEL_API_KEY (тот же ключ, что на Render)
- DATA_DIR=./data

## Переключение токена
Сначала тестовый Telegram token. Один token нельзя одновременно использовать в webhook на Render и long polling на Clumby. После проверки отдельно отключи старый webhook/процесс и только затем переводи основной токен.

## Качество и лимиты
Ветка использует Qwen3.5-0.8B UD-IQ2_XXS (338 MB). Это компромисс под бесплатный Render 512 MB RAM. Для качественного перехода на Qwen3.5-2B Q4 потребуется примерно 1.3 GB для самих весов и более 2 GB RAM с runtime/context; текущий бесплатный сервис этого не выдержит. Render Free имеет 512 MB RAM, 0.1 CPU, засыпает после 15 минут без трафика и не имеет persistent disk. Смотри актуальные ограничения Render и model card. Не обещаем always-on/3-second latency.
