from pathlib import Path
import sys

root = Path(sys.argv[1])
project = root / 'project.godot'
if not project.is_file():
    raise SystemExit('project.godot missing; refusing to alter a non-Godot project')
config = project.read_text(encoding='utf-8')
section = '[rendering]'
if section not in config:
    config = config.rstrip() + '\n\n[rendering]\n'
lines = config.splitlines()
key = 'renderer/rendering_method="gl_compatibility"'
inside = False
found = False
for i, line in enumerate(lines):
    if line.startswith('[') and line.endswith(']'):
        inside = line == section
    if inside and line.startswith('renderer/rendering_method='):
        lines[i] = key
        found = True
        break
if not found:
    lines.insert(lines.index(section) + 1, key)
project.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('Godot renderer set to Compatibility (OpenGL) for broad low-end Android support.')
