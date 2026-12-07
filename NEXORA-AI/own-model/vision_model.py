"""First-party toy vision models trained only on procedurally generated geometric scenes.

This is deliberately a limited research model: it recognizes/generates simple colored
shapes, not arbitrary objects, people, text, or photorealistic scenes.
"""
from __future__ import annotations

import random
from typing import Iterable

import numpy as np
import torch
from PIL import Image, ImageDraw
from torch import nn
from torch.utils.data import Dataset


IMAGE_SIZE = 64
COLOR_NAMES = ("красный", "синий", "зелёный", "жёлтый", "фиолетовый", "оранжевый")
COLOR_STEMS = ("красн|red", "син|blue", "зелён|зелен|green", "жёлт|желт|yellow", "фиолетов|purple", "оранжев|orange")
COLOR_RGB = (
    (220, 48, 48), (45, 105, 220), (45, 165, 85),
    (240, 205, 45), (145, 75, 190), (235, 125, 35),
)
SHAPE_NAMES = ("круг", "квадрат", "треугольник")
SHAPE_WORDS = {
    0: ("круг", "круглый", "круглая", "circle", "round"),
    1: ("квадрат", "квадратный", "квадратная", "square"),
    2: ("треугольник", "треугольный", "треугольная", "triangle"),
}


def draw_scene(shape: int, color: int, background: int, x: int, y: int, size: int) -> Image.Image:
    image = Image.new("RGB", (IMAGE_SIZE, IMAGE_SIZE), COLOR_RGB[background])
    draw = ImageDraw.Draw(image)
    cx = 7 + int(x) * 7
    cy = 7 + int(y) * 7
    radius = 5 + int(size) * 3
    bounds = (cx - radius, cy - radius, cx + radius, cy + radius)
    fill = COLOR_RGB[color]
    if shape == 0:
        draw.ellipse(bounds, fill=fill)
    elif shape == 1:
        draw.rectangle(bounds, fill=fill)
    else:
        draw.polygon(
            ((cx, cy - radius), (cx - radius, cy + radius), (cx + radius, cy + radius)),
            fill=fill,
        )
    return image


def image_tensor(image: Image.Image) -> torch.Tensor:
    array = np.asarray(image.convert("RGB"), dtype=np.float32) / 127.5 - 1.0
    return torch.from_numpy(array.transpose(2, 0, 1).copy())


class ProceduralShapesDataset(Dataset):
    """Deterministic generated samples; no downloaded images or third-party weights."""

    def __init__(self, samples: int = 12000, seed: int = 20261207):
        self.samples = int(samples)
        self.seed = int(seed)

    def __len__(self):
        return self.samples

    def __getitem__(self, index):
        rng = random.Random(self.seed + int(index) * 7919)
        shape = rng.randrange(3)
        color = rng.randrange(6)
        background = (color + rng.randrange(1, 6)) % 6
        x, y = rng.randrange(8), rng.randrange(8)
        size = rng.randrange(4)
        image = draw_scene(shape, color, background, x, y, size)
        condition = torch.tensor((shape, color, background, x, y, size), dtype=torch.long)
        labels = torch.tensor((shape, color, background), dtype=torch.long)
        return condition, image_tensor(image), labels


class ConditionedShapeGenerator(nn.Module):
    """Small text-parsed conditional generator learned from synthetic geometric scenes."""

    def __init__(self):
        super().__init__()
        self.shape_embedding = nn.Embedding(3, 8)
        self.color_embedding = nn.Embedding(6, 8)
        self.background_embedding = nn.Embedding(6, 8)
        self.x_embedding = nn.Embedding(8, 4)
        self.y_embedding = nn.Embedding(8, 4)
        self.size_embedding = nn.Embedding(4, 4)
        self.project = nn.Sequential(nn.Linear(36, 256 * 4 * 4), nn.ReLU())
        self.decoder = nn.Sequential(
            nn.ConvTranspose2d(256, 128, 4, 2, 1), nn.BatchNorm2d(128), nn.ReLU(),
            nn.ConvTranspose2d(128, 64, 4, 2, 1), nn.BatchNorm2d(64), nn.ReLU(),
            nn.ConvTranspose2d(64, 32, 4, 2, 1), nn.BatchNorm2d(32), nn.ReLU(),
            nn.ConvTranspose2d(32, 3, 4, 2, 1), nn.Tanh(),
        )

    def forward(self, condition: torch.Tensor) -> torch.Tensor:
        shape, color, background, x, y, size = condition.long().unbind(dim=-1)
        features = torch.cat((
            self.shape_embedding(shape), self.color_embedding(color),
            self.background_embedding(background), self.x_embedding(x),
            self.y_embedding(y), self.size_embedding(size),
        ), dim=-1)
        latent = self.project(features).view(-1, 256, 4, 4)
        return self.decoder(latent)


class ShapeVisionClassifier(nn.Module):
    """Classifier for the three synthetic shape labels and their foreground/background colors."""

    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 24, 5, stride=2, padding=2), nn.BatchNorm2d(24), nn.ReLU(),
            nn.Conv2d(24, 48, 3, stride=2, padding=1), nn.BatchNorm2d(48), nn.ReLU(),
            nn.Conv2d(48, 96, 3, stride=2, padding=1), nn.BatchNorm2d(96), nn.ReLU(),
            nn.AdaptiveAvgPool2d(1), nn.Flatten(),
        )
        self.shape_head = nn.Linear(96, 3)
        self.color_head = nn.Linear(96, 6)
        self.background_head = nn.Linear(96, 6)

    def forward(self, image: torch.Tensor):
        features = self.features(image)
        return self.shape_head(features), self.color_head(features), self.background_head(features)


def parse_prompt(prompt: str) -> tuple[int, int, int, int, int, int]:
    text = str(prompt or "").lower()
    import re
    shape_match = next(
        (
            (idx, words)
            for idx, words in SHAPE_WORDS.items()
            if any(
                re.search(r"(?<![a-zа-яё])" + re.escape(word) + r"(?![a-zа-яё])", text)
                for word in words
            )
        ),
        None,
    )
    if shape_match is None:
        raise ValueError("NEXORA Vision Lite supports only circles, squares, and triangles.")
    shape = shape_match[0]

    import re
    background_match = re.search(
        r"(?:на|with|on)\s+(красн\w*|син\w*|зел[её]н\w*|ж[её]лт\w*|фиолетов\w*|оранжев\w*|red\w*|blue\w*|green\w*|yellow\w*|purple\w*|orange\w*)\s+(?:фон|background)",
        text,
    )
    foreground_text = text
    background = 4
    if background_match:
        value = background_match.group(1)
        background = next(
            (idx for idx, stem in enumerate(COLOR_STEMS)
             if any(part in value for part in stem.split("|"))),
            background,
        )
        foreground_text = text[:background_match.start()] + text[background_match.end():]
    color = next(
        (idx for idx, stem in enumerate(COLOR_STEMS)
         if any(part in foreground_text for part in stem.split("|"))),
        1,
    )
    if background == color:
        background = (color + 3) % 6

    x, y = 3, 3
    if any(word in text for word in ("слева", "левый", "left")):
        x = 1
    elif any(word in text for word in ("справа", "правый", "right")):
        x = 6
    if any(word in text for word in ("сверху", "вверху", "top")):
        y = 1
    elif any(word in text for word in ("снизу", "внизу", "bottom")):
        y = 6
    size = 1 if any(word in text for word in ("маленький", "маленькая", "small")) else 3
    if any(word in text for word in ("средний", "средняя", "medium")):
        size = 2
    return shape, color, background, x, y, size

def generate_image(generator: ConditionedShapeGenerator, prompt: str, device: str = "cpu", output_size: int = 512) -> Image.Image:
    condition = torch.tensor([parse_prompt(prompt)], dtype=torch.long, device=device)
    generator.eval()
    with torch.inference_mode():
        generated = generator(condition)[0].detach().cpu().clamp(-1, 1)
    array = ((generated.permute(1, 2, 0).numpy() + 1.0) * 127.5).round().astype(np.uint8)
    return Image.fromarray(array, mode="RGB").resize((output_size, output_size), Image.Resampling.NEAREST)


def analyze_image(classifier: ShapeVisionClassifier, image: Image.Image, device: str = "cpu") -> dict:
    resized = image.convert("RGB").resize((IMAGE_SIZE, IMAGE_SIZE), Image.Resampling.BILINEAR)
    tensor = image_tensor(resized).unsqueeze(0).to(device)
    classifier.eval()
    with torch.inference_mode():
        shape_logits, color_logits, background_logits = classifier(tensor)
        shape_probs = shape_logits.softmax(-1)[0]
        color_probs = color_logits.softmax(-1)[0]
        background_probs = background_logits.softmax(-1)[0]
    shape_id = int(shape_probs.argmax())
    color_id = int(color_probs.argmax())
    background_id = int(background_probs.argmax())
    return {
        "shape": SHAPE_NAMES[shape_id],
        "shape_confidence": float(shape_probs[shape_id]),
        "color": COLOR_NAMES[color_id],
        "color_confidence": float(color_probs[color_id]),
        "background": COLOR_NAMES[background_id],
        "background_confidence": float(background_probs[background_id]),
        "scope": "synthetic geometric shapes only",
    }
