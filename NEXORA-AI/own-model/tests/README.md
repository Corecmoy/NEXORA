# Own-model tests

Run without installing third-party model weights:

```bash
pip install -r NEXORA-AI/own-model/requirements.txt
python -m unittest discover -s NEXORA-AI/own-model/tests -v
```

Tests validate legacy byte-tokenizer compatibility, corpus-trained BPE round trips and checkpoint metadata, tensor shapes/loss, generation, and invalid configuration handling. They do not measure language quality. They do not measure language quality.
