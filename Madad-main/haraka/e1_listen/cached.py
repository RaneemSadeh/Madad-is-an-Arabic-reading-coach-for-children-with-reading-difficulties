"""E1 on cached frozen-encoder features (CPU-trainable path).

Features come from scripts/cache_feats.py (mean of XLS-R layers 15-18, fp16, 50 frames/s).
HeadModel = layer norm -> time masking -> head (linear/bilstm/tcn/transformer) -> CTC log-posteriors.
`features()` recomputes a clip's features when it is not cached (demo / new audio).
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from haraka.e1_listen.models import BiLSTMHead, TCNHead, TransformerHead, make_encoder
from haraka.e1_listen.train import load_audio
from haraka.e1_listen.vocab import VOCAB

ROOT = Path(__file__).resolve().parents[2]


class HeadModel(nn.Module):
    def __init__(self, d_in: int = 1024, head: str = "tcn", head_dim: int = 384, dropout: float = 0.1,
                 time_mask_p: float = 0.05):
        super().__init__()
        V = len(VOCAB)
        self.head_type, self.time_mask_p = head, time_mask_p
        self.head = {
            "linear": lambda: nn.Sequential(nn.Dropout(dropout), nn.Linear(d_in, V)),
            "bilstm": lambda: BiLSTMHead(d_in, head_dim, V, dropout=dropout),
            "tcn": lambda: TCNHead(d_in, head_dim, V, dropout=dropout),
            "transformer": lambda: TransformerHead(d_in, head_dim, V, dropout=dropout),
        }[head]()

    def forward(self, h: torch.Tensor, lens: torch.Tensor):
        h = F.layer_norm(h.float(), h.shape[-1:])
        if self.training and self.time_mask_p > 0:
            m = torch.rand(h.shape[:2], device=h.device) < self.time_mask_p
            h = h.masked_fill(m[..., None], 0.0)
        if self.head_type == "transformer":
            pad = torch.arange(h.shape[1], device=h.device)[None] >= lens[:, None]
            logits = self.head(h, pad)
        else:
            logits = self.head(h)
        return logits.log_softmax(-1), lens


def feat_dir(name: str) -> Path:
    return ROOT / "data" / "feats" / name


def load_feat(name: str, clip_id: str) -> np.ndarray | None:
    p = feat_dir(name) / f"{clip_id}.npy"
    return np.load(p) if p.exists() else None


@lru_cache(maxsize=2)
def _encoder(name: str):
    meta = json.loads((feat_dir(name) / "meta.json").read_text())
    enc = make_encoder(meta["encoder"]).eval()
    enc.encoder.layers = enc.encoder.layers[:max(meta["layers"])]
    return enc, tuple(meta["layers"])


@torch.inference_mode()
def features(name: str, item: dict) -> np.ndarray:
    f = load_feat(name, item["id"]) if "id" in item else None
    if f is not None:
        return f
    enc, layers = _encoder(name)
    w = torch.from_numpy(load_audio(item["audio"]))
    w = ((w - w.mean()) / (w.std() + 1e-7))[None]
    hs = enc(w, output_hidden_states=True).hidden_states
    return torch.stack([hs[k][0] for k in layers]).mean(0).to(torch.float16).numpy()
