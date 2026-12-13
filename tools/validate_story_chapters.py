#!/usr/bin/env python3
"""Validate the complete in-game story chapter pack and its runtime contract."""
import json
from pathlib import Path
import sys

story_path = Path(sys.argv[1] if len(sys.argv) > 1 else "data/story.json")
game_path = Path(sys.argv[2] if len(sys.argv) > 2 else "scripts/pixel_game.gd")
data = json.loads(story_path.read_text(encoding="utf-8"))
source = game_path.read_text(encoding="utf-8")
chapters = data.get("chapters")
assert isinstance(chapters, list), "story.json must contain a chapters array"
by_id = {}
for chapter in chapters:
    chapter_id = chapter.get("id")
    assert chapter_id and chapter_id not in by_id, f"missing or duplicate chapter id: {chapter_id}"
    lines = chapter.get("lines")
    assert isinstance(lines, list) and len(lines) >= 3, f"{chapter_id}: at least three dialogue lines required"
    for index, line in enumerate(lines):
        assert str(line.get("speaker", "")).strip(), f"{chapter_id}[{index}]: missing speaker"
        assert len(str(line.get("text", "")).strip()) >= 12, f"{chapter_id}[{index}]: dialogue too short"
    by_id[chapter_id] = chapter

required = {"prologue", *(f"night_{n}" for n in range(1, 7)), *(f"day_{n}" for n in range(1, 6))}
missing = sorted(required - set(by_id))
assert not missing, f"missing runtime chapters: {missing}"
assert 'FileAccess.open("res://data/story.json", FileAccess.READ)' in source, "runtime loader path changed without updating this contract"
intro_start = source.find("func _advance_intro(")
intro_end = source.find("\nfunc ", intro_start + 6)
intro_body = source[intro_start:] if intro_end < 0 else source[intro_start:intro_end]
assert '_begin_story("prologue")' in intro_body, "opening cinematic does not enter the authored prologue chapter"
assert 'story_chapter.begins_with("day_")' in source, "day chapter transition is no longer wired"
assert 'elif story_chapter.begins_with("night_")' in source, "night chapter transition is no longer wired"
assert "H-01" in json.dumps(by_id["night_5"], ensure_ascii=False), "H-01 reveal is not foreshadowed before the finale"
assert "личное дело заведено задолго до моего трудоустройства" in json.dumps(by_id["night_6"], ensure_ascii=False), "Ivan's suspicious pre-employment record is not seeded before the finale"
assert "андроид" not in json.dumps([c for c in chapters if c.get("id") != "night_6"], ensure_ascii=False).lower(), "Ivan's android identity must not be revealed in the normal story chapters"
assert "городскому кооперативу" in json.dumps(by_id["day_2"], ensure_ascii=False), "park ownership must remain separate from the company"
assert "гибели дочери" in json.dumps(by_id["day_5"], ensure_ascii=False), "Hopper's motivation is not explained"
print(f"Validated {len(by_id)} story chapters, {sum(len(c['lines']) for c in chapters)} dialogue lines, and all runtime chapter transitions.")
