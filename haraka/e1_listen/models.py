"""E1 acoustic model: SSL encoder (XLS-R etc.) + head -> CTC log-posteriors over VOCAB."""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

from haraka.e1_listen.vocab import VOCAB


class TCNHead(nn.Module):
    def __init__(self, d_in: int, d: int, n_out: int, layers: int = 4, k: int = 5, dropout: float = 0.1):
        super().__init__()
        self.inp = nn.Linear(d_in, d)
        self.blocks = nn.ModuleList()
        for i in range(layers):
            dil = 2 ** i
            self.blocks.append(nn.Sequential(
                nn.Conv1d(d, d, k, padding=dil * (k - 1) // 2, dilation=dil), nn.GELU(), nn.Dropout(dropout),
                nn.Conv1d(d, d, 1)))
        self.norm = nn.LayerNorm(d)
        self.out = nn.Linear(d, n_out)

    def forward(self, x):
        h = self.inp(x).transpose(1, 2)
        for b in self.blocks:
            h = h + b(h)
        return self.out(self.norm(h.transpose(1, 2)))


class BiLSTMHead(nn.Module):
    def __init__(self, d_in, d, n_out, layers=2, dropout=0.1):
        super().__init__()
        self.rnn = nn.LSTM(d_in, d, layers, batch_first=True, bidirectional=True, dropout=dropout)
        self.out = nn.Linear(2 * d, n_out)

    def forward(self, x):
        return self.out(self.rnn(x)[0])


class TransformerHead(nn.Module):
    def __init__(self, d_in, d, n_out, layers=2, heads=4, dropout=0.1):
        super().__init__()
        self.inp = nn.Linear(d_in, d)
        self.enc = nn.TransformerEncoder(nn.TransformerEncoderLayer(d, heads, 4 * d, dropout, batch_first=True,
                                                                    norm_first=True), layers)
        self.out = nn.Linear(d, n_out)

    def forward(self, x, pad_mask=None):
        return self.out(self.enc(self.inp(x), src_key_padding_mask=pad_mask))


def make_encoder(name: str):
    from transformers import Wav2Vec2Config, Wav2Vec2Model
    if name == "tiny-random":   # CPU smoke tests only
        cfg = Wav2Vec2Config(hidden_size=64, num_hidden_layers=2, num_attention_heads=2, intermediate_size=128,
                             conv_dim=(32, 32, 32, 32, 32, 32, 32), num_feat_extract_layers=7,
                             num_conv_pos_embeddings=16, num_conv_pos_embedding_groups=4)
        return Wav2Vec2Model(cfg)
    return Wav2Vec2Model.from_pretrained(name)


class CTCPhoneModel(nn.Module):
    def __init__(self, encoder: str, head: str = "linear", head_dim: int = 256, layer_sum: bool = True,
                 freeze: str = "all", dropout: float = 0.1, time_mask_p: float = 0.05):
        super().__init__()
        self.encoder = make_encoder(encoder)
        self.encoder.config.layerdrop = 0.0
        self.encoder.config.mask_time_prob = 0.0      # we mask features ourselves (works when frozen)
        d = self.encoder.config.hidden_size
        n_layers = self.encoder.config.num_hidden_layers + 1
        self.layer_sum = layer_sum
        self.layer_w = nn.Parameter(torch.zeros(n_layers)) if layer_sum else None
        self.time_mask_p = time_mask_p
        V = len(VOCAB)
        self.head_type = head
        self.head = {
            "linear": lambda: nn.Sequential(nn.Dropout(dropout), nn.Linear(d, V)),
            "bilstm": lambda: BiLSTMHead(d, head_dim, V, dropout=dropout),
            "tcn": lambda: TCNHead(d, head_dim, V, dropout=dropout),
            "transformer": lambda: TransformerHead(d, head_dim, V, dropout=dropout),
        }[head]()
        self.set_freeze(freeze)

    def set_freeze(self, freeze: str) -> None:
        """'all' | 'none' | 'topN' (unfreeze the top N transformer layers). CNN front-end always frozen."""
        self.freeze = freeze
        enc = self.encoder
        for p in enc.parameters():
            p.requires_grad = False
        if freeze == "none":
            for p in enc.parameters():
                p.requires_grad = True
            enc.feature_extractor._freeze_parameters()
        elif freeze.startswith("top"):
            n = int(freeze[3:])
            for layer in enc.encoder.layers[-n:]:
                for p in layer.parameters():
                    p.requires_grad = True

    @property
    def encoder_trainable(self) -> bool:
        return any(p.requires_grad for p in self.encoder.parameters())

    def out_lengths(self, wav_lens: torch.Tensor) -> torch.Tensor:
        return self.encoder._get_feat_extract_output_lengths(wav_lens).long()

    def forward(self, wav: torch.Tensor, wav_lens: torch.Tensor):
        att = (torch.arange(wav.shape[1], device=wav.device)[None] < wav_lens[:, None]).long()
        ctx = torch.enable_grad() if (self.encoder_trainable and self.training) else torch.no_grad()
        with ctx:
            if not self.encoder_trainable:
                self.encoder.eval()
            o = self.encoder(wav, attention_mask=att, output_hidden_states=self.layer_sum)
        if self.layer_sum:
            hs = torch.stack(o.hidden_states, 0)                       # [L, B, T, D]
            w = torch.softmax(self.layer_w, 0)[:, None, None, None]
            h = (w * hs).sum(0)
        else:
            h = o.last_hidden_state
        h = F.layer_norm(h, h.shape[-1:])
        out_lens = self.out_lengths(wav_lens)
        if self.training and self.time_mask_p > 0:
            m = torch.rand(h.shape[:2], device=h.device) < self.time_mask_p
            h = h.masked_fill(m[..., None], 0.0)
        if self.head_type == "transformer":
            pad = torch.arange(h.shape[1], device=h.device)[None] >= out_lens[:, None]
            logits = self.head(h, pad)
        else:
            logits = self.head(h)
        return logits.log_softmax(-1), out_lens
