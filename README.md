# NEXORA first-party model checkpoints

Text and geometric vision weights are trained from random initialization by the public GitHub Actions CPU workflow.
No third-party pretrained model weights or inference APIs are used.
Text candidates are evaluated on separate validation and held-out test splits; only a candidate
that does not regress validation loss is promoted. Vision Lite is limited to synthetic geometric
shapes and is not a general-purpose photo or photorealistic image model.
