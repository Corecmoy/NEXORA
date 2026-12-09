# RIN model — Render

Модель: Qwen3.5-0.8B GGUF, UD-IQ2_XXS, файл 338 MB. Источник: ikangzi/Qwen3.5-0.8B-GGUF, SHA256 закреплён в Dockerfile. Лицензия модели Apache-2.0.

## Render

- Branch: rin-distributed.
- Runtime: Docker.
- Dockerfile: ./Dockerfile.model.
- Region: Frankfurt.
- Plan: Free (512 MB RAM, 0.1 CPU).
- Health check: /health.
- Environment: RIN_MODEL_API_KEY (минимум 24 символа).

Веса встраиваются в образ при сборке, поэтому отдельный persistent disk не требуется.

## Ограничения

Это наилучший вариант, который можно попробовать на имеющемся бесплатном Render с 512 MB RAM. Это НЕ большая/топовая модель. Qwen3.5-0.8B — модель исследовательского/прототипного масштаба; официальная таблица показывает заметно более низкие результаты, чем Qwen3.5-2B. Qwen3.5-2B Q4 занимает около 1.3 GB только файл весов и не помещается в текущие 512 MB RAM. Render Free также засыпает после 15 минут без входящего трафика и не поддерживает persistent disk. Не обещаем круглосуточную доступность или ответы за 3 секунды.
