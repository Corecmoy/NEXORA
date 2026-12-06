"""NEXORA Core: a small decoder-only Transformer implemented from scratch."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import math

import torch
from torch import nn
from torch.nn import functional as F


@dataclass
class ModelConfig:
    vocab_size: int = 259
    context_length: int = 256
    width: int = 128
    layers: int = 4
    heads: int = 4
    dropout: float = 0.1

    def validate(self) -> None:
        if self.vocab_size < 259:
            raise ValueError("vocab_size must include 256 bytes and 3 special tokens")
        if self.width <= 0 or self.layers <= 0 or self.heads <= 0:
            raise ValueError("width, layers and heads must be positive")
        if self.width % self.heads:
            raise ValueError("width must be divisible by heads")
        if self.context_length < 2:
            raise ValueError("context_length must be at least 2")
        if not 0 <= self.dropout < 1:
            raise ValueError("dropout must be in [0, 1)")


class ByteTokenizer:
    """Stable UTF-8 byte tokenizer: byte IDs 0..255, BOS=256, EOS=257, UNK=258."""

    bos_id = 256
    eos_id = 257
    unk_id = 258
    vocab_size = 259

    def encode(self, text: str, add_bos: bool = True, add_eos: bool = True) -> list[int]:
        ids = list(text.encode("utf-8", errors="replace"))
        if add_bos:
            ids.insert(0, self.bos_id)
        if add_eos:
            ids.append(self.eos_id)
        return ids

    def decode(self, ids: list[int]) -> str:
        data = bytes(int(token) for token in ids if 0 <= int(token) <= 255)
        return data.decode("utf-8", errors="replace")

    def metadata(self) -> dict:
        return {"type": "utf8-byte-v1", "vocab_size": self.vocab_size,
                "bos_id": self.bos_id, "eos_id": self.eos_id, "unk_id": self.unk_id}


class BpeTokenizer:
    """Corpus-trained byte-pair tokenizer. Base byte IDs remain stable; learned merges are checkpointed."""

    bos_id = 256
    eos_id = 257
    unk_id = 258
    base_vocab_size = 259

    def __init__(self, merges: list[tuple[int, int]] | None = None):
        self.merges = [tuple(map(int, pair)) for pair in (merges or [])]
        self.vocab_size = self.base_vocab_size + len(self.merges)
        self._merge_rank = {pair: rank for rank, pair in enumerate(self.merges)}
        self._token_bytes = {i: bytes([i]) for i in range(256)}
        for rank, (left, right) in enumerate(self.merges):
            self._token_bytes[self.base_vocab_size + rank] = (
                self._token_bytes[left] + self._token_bytes[right]
            )

    @classmethod
    def train(cls, text: str, vocab_size: int = 1024, min_frequency: int = 2):
        import re
        from collections import Counter

        if vocab_size < cls.base_vocab_size:
            raise ValueError(f"vocab_size must be at least {cls.base_vocab_size}")
        if min_frequency < 2:
            raise ValueError("min_frequency must be at least 2")
        pieces = re.findall(r"\s+|[^\s]+", text)
        words = Counter(tuple(piece.encode("utf-8", errors="replace")) for piece in pieces)
        # Rare one-off words fall back to raw bytes; limiting the merge-training vocabulary
        # keeps CPU-only BPE training bounded without losing lossless text coverage.
        sequences = words.most_common(30000)
        merges: list[tuple[int, int]] = []
        next_id = cls.base_vocab_size
        while next_id < vocab_size:
            pair_counts = Counter()
            for sequence, frequency in sequences:
                for pair in zip(sequence, sequence[1:]):
                    pair_counts[pair] += frequency
            if not pair_counts:
                break
            pair, frequency = pair_counts.most_common(1)[0]
            if frequency < min_frequency:
                break
            merges.append(pair)
            updated = []
            for sequence, count in sequences:
                merged = []
                index = 0
                while index < len(sequence):
                    if index + 1 < len(sequence) and (sequence[index], sequence[index + 1]) == pair:
                        merged.append(next_id)
                        index += 2
                    else:
                        merged.append(sequence[index])
                        index += 1
                updated.append((tuple(merged), count))
            sequences = updated
            next_id += 1
        return cls(merges)

    def encode(self, text: str, add_bos: bool = True, add_eos: bool = True) -> list[int]:
        import re
        output = []
        for piece in re.findall(r"\s+|[^\s]+", text):
            tokens = list(piece.encode("utf-8", errors="replace"))
            while len(tokens) > 1:
                best_rank = None
                best_index = -1
                for index in range(len(tokens) - 1):
                    rank = self._merge_rank.get((tokens[index], tokens[index + 1]))
                    if rank is not None and (best_rank is None or rank < best_rank):
                        best_rank, best_index = rank, index
                if best_index < 0:
                    break
                tokens[best_index:best_index + 2] = [self.base_vocab_size + best_rank]
            output.extend(tokens)
        if add_bos:
            output.insert(0, self.bos_id)
        if add_eos:
            output.append(self.eos_id)
        return output

    def decode(self, ids: list[int]) -> str:
        data = bytearray()
        for raw_id in ids:
            token = int(raw_id)
            if token in self._token_bytes:
                data.extend(self._token_bytes[token])
        return bytes(data).decode("utf-8", errors="replace")

    def metadata(self) -> dict:
        return {
            "type": "nexora-bpe-v1",
            "vocab_size": self.vocab_size,
            "bos_id": self.bos_id,
            "eos_id": self.eos_id,
            "unk_id": self.unk_id,
            "merges": [list(pair) for pair in self.merges],
        }


def tokenizer_from_metadata(metadata: dict):
    tokenizer_type = metadata.get("type")
    if tokenizer_type == "utf8-byte-v1":
        return ByteTokenizer()
    if tokenizer_type == "nexora-bpe-v1":
        tokenizer = BpeTokenizer(metadata.get("merges", []))
        if int(metadata.get("vocab_size", tokenizer.vocab_size)) != tokenizer.vocab_size:
            raise ValueError("BPE tokenizer metadata has an inconsistent vocabulary size")
        return tokenizer
    raise ValueError(f"Unsupported tokenizer type: {tokenizer_type!r}")


class CausalSelfAttention(nn.Module):
    def __init__(self, config: ModelConfig):
        super().__init__()
        self.heads = config.heads
        self.head_width = config.width // config.heads
        self.qkv = nn.Linear(config.width, 3 * config.width, bias=False)
        self.proj = nn.Linear(config.width, config.width, bias=False)
        self.dropout = config.dropout
        self.register_buffer(
            "causal_mask",
            torch.tril(torch.ones(config.context_length, config.context_length, dtype=torch.bool)),
            persistent=False,
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        batch, length, width = x.shape
        q, k, v = self.qkv(x).chunk(3, dim=-1)
        shape = (batch, length, self.heads, self.head_width)
        q = q.view(shape).transpose(1, 2)
        k = k.view(shape).transpose(1, 2)
        v = v.view(shape).transpose(1, 2)
        mask = self.causal_mask[:length, :length]
        attended = F.scaled_dot_product_attention(
            q, k, v, attn_mask=mask,
            dropout_p=self.dropout if self.training else 0.0,
        )
        attended = attended.transpose(1, 2).contiguous().view(batch, length, width)
        return self.proj(attended)


class TransformerBlock(nn.Module):
    def __init__(self, config: ModelConfig):
        super().__init__()
        self.norm1 = nn.LayerNorm(config.width)
        self.attention = CausalSelfAttention(config)
        self.norm2 = nn.LayerNorm(config.width)
        self.mlp = nn.Sequential(
            nn.Linear(config.width, 4 * config.width),
            nn.GELU(),
            nn.Linear(4 * config.width, config.width),
            nn.Dropout(config.dropout),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = x + self.attention(self.norm1(x))
        return x + self.mlp(self.norm2(x))


class NexoraCore(nn.Module):
    def __init__(self, config: ModelConfig):
        super().__init__()
        config.validate()
        self.config = config
        self.token_embedding = nn.Embedding(config.vocab_size, config.width)
        self.position_embedding = nn.Embedding(config.context_length, config.width)
        self.dropout = nn.Dropout(config.dropout)
        self.blocks = nn.Sequential(*(TransformerBlock(config) for _ in range(config.layers)))
        self.final_norm = nn.LayerNorm(config.width)
        self.lm_head = nn.Linear(config.width, config.vocab_size, bias=False)
        self.lm_head.weight = self.token_embedding.weight
        self.apply(self._init_weights)

    @staticmethod
    def _init_weights(module: nn.Module) -> None:
        if isinstance(module, nn.Linear):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if module.bias is not None:
                nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)

    def forward(self, input_ids: torch.Tensor, targets: torch.Tensor | None = None):
        _, length = input_ids.shape
        if length > self.config.context_length:
            raise ValueError("input exceeds configured context_length")
        positions = torch.arange(length, device=input_ids.device)
        x = self.dropout(self.token_embedding(input_ids) + self.position_embedding(positions))
        logits = self.lm_head(self.final_norm(self.blocks(x)))
        loss = None
        if targets is not None:
            loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), targets.reshape(-1))
        return logits, loss

    @torch.no_grad()
    def generate(self, input_ids: torch.Tensor, max_new_tokens: int = 80,
                 temperature: float = 0.8, top_k: int = 40) -> torch.Tensor:
        if temperature < 0:
            raise ValueError("temperature must be non-negative")
        self.eval()
        for _ in range(max_new_tokens):
            context = input_ids[:, -self.config.context_length:]
            logits, _ = self(context)
            next_logits = logits[:, -1, :]
            if temperature == 0:
                next_token = next_logits.argmax(dim=-1, keepdim=True)
            else:
                next_logits = next_logits / max(temperature, 1e-5)
                if top_k > 0:
                    k = min(top_k, next_logits.size(-1))
                    threshold = torch.topk(next_logits, k).values[:, -1, None]
                    next_logits = next_logits.masked_fill(next_logits < threshold, -math.inf)
                probs = F.softmax(next_logits, dim=-1)
                next_token = torch.multinomial(probs, num_samples=1)
            input_ids = torch.cat((input_ids, next_token), dim=1)
            if int(next_token[0, 0]) == 257:
                break
        return input_ids

    def config_dict(self) -> dict:
        return asdict(self.config)
