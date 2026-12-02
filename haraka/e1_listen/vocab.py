"""CTC vocabulary: index 0 = blank, then the 68 IqraEval phones."""
from __future__ import annotations

from haraka.text.phonetiser import PHONES

BLANK = "<blank>"
VOCAB: list[str] = [BLANK] + list(PHONES)
IDX: dict[str, int] = {p: i for i, p in enumerate(VOCAB)}


def encode(phones: list[str]) -> list[int]:
    return [IDX[p] for p in phones]


def decode(ids: list[int]) -> list[str]:
    return [VOCAB[i] for i in ids]
