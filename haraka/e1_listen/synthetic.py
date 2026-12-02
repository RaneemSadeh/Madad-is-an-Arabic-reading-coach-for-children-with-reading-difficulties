"""Synthetic CTC posteriors for unit tests of the scorers (never for reported numbers)."""
from __future__ import annotations

import numpy as np

from haraka.e1_listen.vocab import IDX, VOCAB


def make_posteriors(said: list[str], frames: int = 4, p: float = 0.9, blank_between: int = 1,
                    noise: float = 0.0, seed: int = 0, confusable: dict[int, tuple[str, float]] | None = None
                    ) -> np.ndarray:
    """Log-posteriors [T, V] for an utterance in which ``said`` was spoken.

    ``confusable``: {position: (other_phone, prob)} puts probability mass on a
    competitor at that position (an ambiguous segment).
    """
    rng = np.random.default_rng(seed)
    V = len(VOCAB)
    rows = []

    def frame(label: int, extra: tuple[int, float] | None = None):
        v = np.full(V, (1 - p) / (V - 1))
        v[label] = p
        if extra is not None:
            j, q = extra
            v[label] -= q
            v[j] += q
        if noise:
            v = v * np.exp(rng.normal(0, noise, V))
        return v / v.sum()

    for _ in range(blank_between):
        rows.append(frame(0))
    for k, ph in enumerate(said):
        ex = None
        if confusable and k in confusable:
            ex = (IDX[confusable[k][0]], confusable[k][1])
        for _ in range(frames):
            rows.append(frame(IDX[ph], ex))
        for _ in range(blank_between):
            rows.append(frame(0))
    return np.log(np.stack(rows)).astype(np.float32)
