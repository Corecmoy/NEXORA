# Own-model tests

Run without installing third-party model weights:

```bash
pip install -r NEXORA-AI/own-model/requirements.txt
python -m unittest discover -s NEXORA-AI/own-model/tests -v
```

Tests validate the byte tokenizer, tensor shapes/loss, generation path, and invalid configuration handling. They do not measure language quality.
