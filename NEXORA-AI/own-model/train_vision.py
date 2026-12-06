"""Train NEXORA's small first-party geometric image models from random initialization."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader, Subset

from vision_model import ProceduralShapesDataset, ShapeVisionClassifier, ConditionedShapeGenerator


def accuracy(logits, targets):
    return float((logits.argmax(-1) == targets).float().mean().item())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="nexora-vision.pt")
    parser.add_argument("--samples", type=int, default=12000)
    parser.add_argument("--epochs", type=int, default=8, help="Default epochs for both models.")
    parser.add_argument("--classifier-epochs", type=int, default=None)
    parser.add_argument("--generator-epochs", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    parser.add_argument("--min-classifier-accuracy", type=float, default=0.90)
    parser.add_argument("--max-generator-l1", type=float, default=0.25)
    args = parser.parse_args()
    classifier_epochs = args.classifier_epochs or args.epochs
    generator_epochs = args.generator_epochs or args.epochs
    if args.samples < 1000 or min(classifier_epochs, generator_epochs) < 1 or args.batch_size < 8 or args.threads < 1:
        parser.error("Use at least 1,000 samples, one epoch per model, batch size 8, and one CPU thread.")
    torch.set_num_threads(args.threads)
    torch.manual_seed(20261207)
    device = args.device
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA requested but unavailable")

    train_count = int(args.samples * 0.9)
    train_data = ProceduralShapesDataset(train_count, seed=20261207)
    test_data = ProceduralShapesDataset(args.samples - train_count, seed=9912026)
    train_loader = DataLoader(train_data, batch_size=args.batch_size, shuffle=True, num_workers=0)
    test_loader = DataLoader(test_data, batch_size=args.batch_size, shuffle=False, num_workers=0)

    classifier = ShapeVisionClassifier().to(device)
    classifier_optimizer = torch.optim.AdamW(classifier.parameters(), lr=1e-3)
    print(f"Training first-party vision classifier on {train_count} generated scenes ({device})", flush=True)
    for epoch in range(classifier_epochs):
        classifier.train()
        total = 0.0
        count = 0
        for _, images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            outputs = classifier(images)
            loss = sum(F.cross_entropy(logit, labels[:, index]) for index, logit in enumerate(outputs))
            classifier_optimizer.zero_grad(set_to_none=True)
            loss.backward()
            classifier_optimizer.step()
            total += float(loss.item()) * len(images)
            count += len(images)
        print(f"classifier epoch {epoch + 1}/{classifier_epochs} loss={total / max(1, count):.4f}", flush=True)

    classifier.eval()
    correct = [0, 0, 0]
    seen = 0
    with torch.inference_mode():
        for _, images, labels in test_loader:
            outputs = classifier(images.to(device))
            labels = labels.to(device)
            for index, logits in enumerate(outputs):
                correct[index] += int((logits.argmax(-1) == labels[:, index]).sum())
            seen += len(images)
    accuracies = [value / max(1, seen) for value in correct]
    print("Held-out classifier accuracies:", accuracies, flush=True)

    generator = ConditionedShapeGenerator().to(device)
    generator_optimizer = torch.optim.AdamW(generator.parameters(), lr=8e-4)
    print(f"Training first-party image generator on {train_count} generated scenes", flush=True)
    for epoch in range(generator_epochs):
        generator.train()
        total = 0.0
        count = 0
        for condition, target, _ in train_loader:
            condition, target = condition.to(device), target.to(device)
            generated = generator(condition)
            loss = F.l1_loss(generated, target)
            generator_optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(generator.parameters(), 1.0)
            generator_optimizer.step()
            total += float(loss.item()) * len(target)
            count += len(target)
        print(f"generator epoch {epoch + 1}/{generator_epochs} l1={total / max(1, count):.4f}", flush=True)

    generator.eval()
    total_l1 = 0.0
    total_count = 0
    with torch.inference_mode():
        for condition, target, _ in test_loader:
            condition, target = condition.to(device), target.to(device)
            total_l1 += float(F.l1_loss(generator(condition), target, reduction="sum").item())
            total_count += target.numel()
    generator_l1 = total_l1 / max(1, total_count)
    metrics = {
        "held_out_shape_accuracy": accuracies[0],
        "held_out_color_accuracy": accuracies[1],
        "held_out_background_accuracy": accuracies[2],
        "held_out_generator_l1": generator_l1,
    }
    print("Held-out metrics:", json.dumps(metrics), flush=True)
    if min(accuracies) < args.min_classifier_accuracy:
        raise RuntimeError(f"Vision classifier did not pass the held-out accuracy gate: {metrics}")
    if generator_l1 > args.max_generator_l1:
        raise RuntimeError(f"Image generator did not pass the held-out L1 gate: {metrics}")

    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    torch.save({
        "format": "nexora-vision-v1",
        "image_size": 64,
        "generator_state_dict": generator.cpu().state_dict(),
        "classifier_state_dict": classifier.cpu().state_dict(),
        "metrics": metrics,
        "training": {
            "initialization": "random",
            "source": "procedurally generated geometric shapes; no external images or pretrained weights",
            "samples": args.samples,
            "classifier_epochs": classifier_epochs,
            "generator_epochs": generator_epochs,
            "seed": 20261207,
        },
    }, output)
    print(f"Saved first-party vision checkpoint: {output.resolve()}", flush=True)


if __name__ == "__main__":
    main()
