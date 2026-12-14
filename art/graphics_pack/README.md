# Graphics Pack (split)

Этот архив `pererabotka_graphics_pack.zip` был разбит на части из-за ограничений размера.

## Как собрать обратно

В Linux / macOS / Git Bash / WSL:

```bash
cat graphics_pack.*.b64 | base64 -d > pererabotka_graphics_pack.zip
```

Или по частям:

```bash
for f in graphics_pack.{00..10}.b64; do
  base64 -d "$f" >> pererabotka_graphics_pack.zip
done
```

После сборки проверь размер файла — должно быть примерно 45 355 797 байт.

## Части

- graphics_pack.00.b64 … graphics_pack.10.b64
