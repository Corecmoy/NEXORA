# Model files

The model weights are not committed to Git. Download them on the host:

```bash
bash download-model.sh
```

Selected model: Rahspide/MNN-Pocket-0.3B-RU-Chat-GGUF, Q4_K_M (about 223 MB).

This is a very small assistant, not a top-tier model. Its published model card reports weak factual knowledge and reasoning, short answers, no reliable multi-step reasoning, and a coherence judge score around 2.01/5. It is selected only as a constrained experiment for the 1 GB disk / 256 MB RAM Nano plan. Model weights alone do not fit the full runtime memory budget.
