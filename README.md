# NEXORA first-party text model checkpoint

The RIN language model is trained from random initialization by the public GitHub Actions CPU workflow.
No third-party pretrained model weights or inference APIs are used.
Text candidates are evaluated on separate validation and held-out test splits; only a candidate
that passes the deterministic bilingual reward gate and does not regress validation loss is promoted.
Photo recognition and image generation are outside this text-only training pipeline.
