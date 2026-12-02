"""S2 (forced-alignment GOP) and S3 (alignment-free CTC-GOP). See design.md.

Both return a DecodeResult (prediction + per-slot verdicts with a score), like S4,
so the harness compares all scorers the same way. Scores are "evidence of error"
in nats (higher = more likely an error); thresholds are tuned on dev sets.
"""
from __future__ import annotations

import numpy as np
import torch
import torch.nn.functional as F

from haraka.e1_listen.confusions import alternatives, is_sukun_slot
from haraka.e1_listen.decode_constrained import DecodeResult, SlotVerdict
from haraka.e1_listen.vocab import IDX
from haraka.taxonomy import ErrorType


# ---------------------------------------------------------------------------
# S2: forced alignment + GOP
# ---------------------------------------------------------------------------
def forced_segments(logp: np.ndarray, canon: list[str]) -> list[tuple[int, int]] | None:
    """Frame span [start, end) of each canonical token via CTC forced alignment."""
    import torchaudio.functional as taf
    lp = torch.from_numpy(logp)[None]
    tg = torch.tensor([[IDX[p] for p in canon]], dtype=torch.int32)
    try:
        path, _ = taf.forced_align(lp, tg, blank=0)
    except Exception:  # noqa: BLE001  (too few frames, etc.)
        return None
    path = path[0].tolist()
    spans: list[list[int]] = []
    k, prev = -1, 0
    for t, lab in enumerate(path):
        if lab != 0 and (lab != prev or prev == 0):
            k += 1
            spans.append([t, t + 1])
        elif lab != 0:
            spans[k][1] = t + 1
        prev = lab
    if len(spans) != len(canon):
        return None
    return [(s, e) for s, e in spans]


def gop_forced(logp: np.ndarray, canon: list[str], tau: float | dict = 2.0,
               mode: str = "fluency", dialect: str | None = None) -> DecodeResult:
    spans = forced_segments(logp, canon)
    slots: list[SlotVerdict] = []
    pred: list[str] = []
    if spans is None:
        return DecodeResult(list(canon), [SlotVerdict(k, p, p, None) for k, p in enumerate(canon)])
    nonblank = logp[:, 1:]
    for k, ((s, e), ph) in enumerate(zip(spans, canon)):
        seg = logp[s:e]
        gop = float(np.mean(seg[:, IDX[ph]] - nonblank[s:e].max(1)))   # <= 0
        best_alt, best_alt_score, best_type = None, -np.inf, None
        for a in alternatives(ph, mode, dialect, allow_delete=False):
            sc = float(np.mean(seg[:, IDX[a.phone]]))
            if sc > best_alt_score:
                best_alt, best_alt_score, best_type = a.phone, sc, a.type
        evidence = best_alt_score - float(np.mean(seg[:, IDX[ph]]))  # >0: an alternative fits better
        th = tau[_cls(ph)] if isinstance(tau, dict) else tau
        if evidence > th and best_type != ErrorType.DIALECT_OK:
            slots.append(SlotVerdict(k, ph, best_alt, best_type, margin=evidence))
            pred.append(best_alt)
        else:
            t = ErrorType.DIALECT_OK if (evidence > th and best_type == ErrorType.DIALECT_OK) else None
            slots.append(SlotVerdict(k, ph, ph, t, margin=evidence))
            pred.append(ph)
        slots[-1].gop = gop  # type: ignore[attr-defined]
    return DecodeResult(pred, slots)


# ---------------------------------------------------------------------------
# S3: alignment-free CTC-GOP
# ---------------------------------------------------------------------------
def _ctc_scores(logp: np.ndarray, seqs: list[list[str]]) -> np.ndarray:
    """log P(seq | audio) for each candidate sequence (CTC forward), batched."""
    T = logp.shape[0]
    lp = torch.from_numpy(logp)[:, None, :].expand(T, len(seqs), logp.shape[1])
    targets = torch.tensor([IDX[p] for s in seqs for p in s], dtype=torch.long)
    tl = torch.tensor([len(s) for s in seqs], dtype=torch.long)
    il = torch.full((len(seqs),), T, dtype=torch.long)
    loss = F.ctc_loss(lp, targets, il, tl, blank=0, reduction="none", zero_infinity=False)
    return (-loss).numpy()


def gop_ctc_free(logp: np.ndarray, canon: list[str], tau: float | dict = 2.0,
                 mode: str = "fluency", dialect: str | None = None,
                 insertions: bool = True) -> DecodeResult:
    cands: list[tuple[int, str | None, ErrorType, bool]] = []   # (k, phone|None, type, is_insertion)
    seqs: list[list[str]] = [list(canon)]
    for k, ph in enumerate(canon):
        for a in alternatives(ph, mode, dialect):
            s = canon[:k] + ([a.phone] if a.phone else []) + canon[k + 1:]
            if s:
                seqs.append(s)
                cands.append((k, a.phone, a.type, False))
        if insertions and is_sukun_slot(canon, k):
            for v in ("a", "u", "i"):
                seqs.append(canon[:k + 1] + [v] + canon[k + 1:])
                cands.append((k, v, ErrorType.SUKUN_ADD, True))
    scores = _ctc_scores(logp, seqs)
    base = scores[0]
    best: dict[int, tuple[float, str | None, ErrorType, bool]] = {}
    for (k, p, t, ins), sc in zip(cands, scores[1:]):
        lpr = float(sc - base)          # >0: the alternative explains the audio better
        if k not in best or lpr > best[k][0]:
            best[k] = (lpr, p, t, ins)
    slots, pred = [], []
    for k, ph in enumerate(canon):
        lpr, p, t, ins = best.get(k, (-np.inf, ph, None, False))
        th = tau[_cls(ph)] if isinstance(tau, dict) else tau
        flagged = lpr > th and t != ErrorType.DIALECT_OK
        if flagged and ins:
            slots.append(SlotVerdict(k, ph, ph, ErrorType.SUKUN_ADD, margin=lpr))
            pred += [ph, p]
        elif flagged:
            slots.append(SlotVerdict(k, ph, p, t, margin=lpr))
            if p is not None:
                pred.append(p)
        else:
            dial = lpr > th and t == ErrorType.DIALECT_OK
            slots.append(SlotVerdict(k, ph, ph, ErrorType.DIALECT_OK if dial else None, margin=lpr))
            pred.append(ph)
    return DecodeResult(pred, slots, score=float(base))


def _cls(ph: str) -> str:
    from haraka.text.alignment import category
    return category(ph)
