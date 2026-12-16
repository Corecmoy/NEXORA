#!/usr/bin/env python3
"""Regression checks for Boris in the opening tour and the night-three restroom body."""
from pathlib import Path
import sys

source = Path(sys.argv[1]).read_text(encoding="utf-8")
checks = {
    "Boris sprite helper": "func _draw_intro_boris_sprite(",
    "Boris lobby sprite": "_draw_intro_boris_sprite(120.0, 132.0, 0, 1.35)",
    "Boris animated corridor walk": "_draw_intro_boris_sprite(bx, 132.0, walk_pose, 1.35)",
    "Boris office tour sprite": "_draw_intro_boris_sprite(bx, 132.0, 0, 1.35)",
    "night-three-only reveal": "if night >= 3:\n            draw_rect(Rect2(119, 151, 28, 2), Color(\"#4b201f\", 0.88))\n            draw_rect(Rect2(132, 154, 12, 2), Color(\"#6a2c28\", 0.68))\n            draw_circle(Vector2(151, 150), 2, Color(\"#542421\", 0.82))\n            _draw_bathroom_body()",
    "body examination interaction": "night >= 3 and player_x >= 112.0 and player_x <= 194.0 and not bathroom_body_found",
    "persistent body discovery": '"bathroom_body_found": bathroom_body_found',
    "dedicated body sprite asset": "unknown_employee_body",
    "body sprite rendered": "human_sprite_textures[6]",
    "body discovery restored": 'bathroom_body_found = bool(data.get("bathroom_body_found", false))',
    "additional investigation task": "var task_total := 15",
    "fresh-game reset": "    bathroom_body_found = false\n    park_clue_collected = false",
}
missing = [label for label, token in checks.items() if token not in source]
if missing:
    raise SystemExit("Missing story/character integration: " + ", ".join(missing))
print("Verified Boris's animated intro tour and the persistent third-night restroom discovery.")
