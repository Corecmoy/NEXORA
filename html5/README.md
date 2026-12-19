# Переработка — полный HTML5-экспорт

Основная HTML5-версия проекта собирается **не переписанным JavaScript-прототипом**, а прямым WebAssembly-экспортом исходной 2D-игры Godot 4.4.1.

## Полная сборка
Workflow: `.github/workflows/build-godot-web.yml`

Он:
1. Загружает оригинальный полный проект из GitHub Actions artifact `pererabotka-extracted-source`.
2. Восстанавливает все исходные комнаты, SVG-анимации, спрайты, звуки, GDScript и сюжет.
3. Подключает PNG-ресурсы из релизного набора, не удаляя оригинальную SVG-библиотеку.
4. Импортирует и проверяет проект Godot.
5. Экспортирует WebAssembly-пакет для HTML5.

Результат появляется в Actions Artifacts под именем `PERERABOTKA-GODOT-WEB-HTML5`.

## Упаковка в Android APK
В ZIP лежат все файлы веб-экспорта. Нельзя оставлять только `index.html`: нужны также WebAssembly, PCK и JavaScript loader. Для Android WebView-обёртки папка должна целиком входить в APK и обслуживаться локальным HTTP(S)-сервером приложения. Не очищайте данные WebView/IndexedDB при обычном обновлении приложения.

HTML5/WebAssembly использует оригинальную игровую логику Godot; это не урезанная JavaScript-демоверсия.
