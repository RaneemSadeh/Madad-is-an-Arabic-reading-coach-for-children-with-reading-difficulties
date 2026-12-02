"""Evaluation metrics for Haraka (brief §6.2).

All metrics are computed from *additive counts* per utterance, so that
speaker-level bootstrap CIs are exact re-aggregations.

1. IQRA-standard MDD metrics (``iqra_counts``): re-implementation of the
   IqraEval 2025/2026 scorer logic (three alignments: canonical-human,
   human-prediction, canonical-prediction). Precision, Recall, F1, FRR, FAR,
   Correct Diagnosis rate, detection accuracy. Verified against the official
   script in tests/test_metrics_conformance.py (when the reference is present).
2. Haraka metrics: per-error-type recall/precision, word-level detection F1,
   false alerts per 100 correctly-read words (per dialect), PER.
3. The selection score of brief §6.3.
"""
from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass, field

from haraka.taxonomy import ErrorType
from haraka.text.alignment import EPS, align, classify, ops

# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------


@dataclass
class Utterance:
    id: str
    speaker: str
    canonical: list[str]                 # expected phones (from the text)
    annotation: list[str]                # what was actually said (human label)
    prediction: list[str]                # what the system thinks was said
    dialect: str = "unknown"
    word_of: list[int] | None = None     # word index of each canonical phone
    tanwin: list[bool] | None = None     # canonical phone comes from tanwin
    meta: dict = field(default_factory=dict)


# ---------------------------------------------------------------------------
# 1. IQRA-standard counts
# ---------------------------------------------------------------------------


def iqra_counts(canon: list[str], human: list[str], pred: list[str]) -> Counter:
    """Counts exactly as the IqraEval scorer (ins_del_cor_sub_analysis.py)."""
    c: Counter = Counter()
    r_ref, r_hum = align(canon, human)
    r_op = ops(r_ref, r_hum)
    h_hum, h_pred = align(human, pred)
    h_op = ops(h_hum, h_pred)
    p_ref, p_pred = align(canon, pred)
    p_op = ops(p_ref, p_pred)

    # deletions in the human reading: did the prediction also delete?
    flag = 0
    for i in range(len(r_ref)):
        if r_ref[i] == EPS:
            continue
        while flag < len(p_ref) and p_ref[flag] == EPS:
            flag += 1
        if flag < len(p_ref) and r_ref[i] == p_ref[flag]:
            if r_op[i] == "D" and p_op[flag] == "D":
                c["del_del"] += 1
            elif r_op[i] == "D" and p_op[flag] != "C":
                c["del_del1"] += 1
            elif r_op[i] == "D":
                c["del_nodel"] += 1
            flag += 1

    # correct / substituted / inserted phones in the human reading
    flag = 0
    for i in range(len(r_hum)):
        if r_hum[i] == EPS:
            continue
        while h_hum[flag] == EPS:
            flag += 1
        if r_hum[i] == h_hum[flag]:
            o, o2 = r_op[i], h_op[flag]
            if o == "C":
                c["cor_cor" if o2 == "C" else "cor_nocor"] += 1
            elif o == "S":
                if o2 == "C":
                    c["sub_sub"] += 1
                elif r_ref[i] != h_pred[flag]:
                    c["sub_sub1"] += 1
                else:
                    c["sub_nosub"] += 1
            elif o == "I":
                if o2 == "C":
                    c["ins_ins"] += 1
                elif o2 != "D":
                    c["ins_ins1"] += 1
                else:
                    c["ins_noins"] += 1
            flag += 1

    # PER of prediction vs human
    c["per_edits"] += sum(1 for o in h_op if o != "C")
    c["per_len"] += len(human)
    return c


def iqra_summary(c: Counter) -> dict:
    TR = c["sub_sub"] + c["sub_sub1"] + c["del_del1"] + c["del_del"] + c["ins_ins1"] + c["ins_ins"]
    FR = c["cor_nocor"]
    FA = c["sub_nosub"] + c["ins_noins"] + c["del_nodel"]
    TA = c["cor_cor"]
    cd = c["sub_sub"] + c["ins_ins"] + c["del_del"]
    de = c["sub_sub1"] + c["ins_ins1"] + c["del_del1"]
    rec = _div(TR, TR + FA)
    prec = _div(TR, TR + FR)
    return {
        "precision": prec,
        "recall": rec,
        "f1": _div(2 * prec * rec, prec + rec),
        "frr": _div(FR, FR + TA),
        "far": 1 - rec if TR + FA else 0.0,
        "correct_diagnosis": _div(cd, cd + de),
        "detection_accuracy": _div(TA + TR, TA + TR + FR + FA),
        "per": _div(c["per_edits"], c["per_len"]),
        "n_correct_phones": TA + FR,
        "n_error_phones": TR + FA,
    }


# ---------------------------------------------------------------------------
# 2. Haraka metrics (position, type and word level)
# ---------------------------------------------------------------------------


def position_labels(canon: list[str], obs: list[str], tanwin: list[bool] | None = None
                    ) -> list[ErrorType | None]:
    """One label per canonical phone: the error type observed there, or None.

    Insertions are attached to the preceding canonical phone (a vowel inserted
    after a consonant = SUKUN_ADD on that consonant); a leading insertion is
    attached to the first phone. Substitutions/deletions take precedence.
    """
    a_c, a_o = align(canon, obs)
    labels: list[ErrorType | None] = [None] * len(canon)
    k = -1  # index of the last canonical phone seen
    pending_ins: ErrorType | None = None
    for x, y in zip(a_c, a_o):
        if x == EPS:
            t = classify(EPS, y)
            if k >= 0:
                if labels[k] is None:
                    labels[k] = t
            else:
                pending_ins = pending_ins or t
            continue
        k += 1
        is_tan = bool(tanwin[k]) if tanwin else False
        t = classify(x, y, exp_is_tanwin=is_tan)
        if t is not None:
            labels[k] = t
        elif k == 0 and pending_ins is not None:
            labels[0] = pending_ins
    return labels


def haraka_counts(u: Utterance) -> Counter:
    c: Counter = Counter()
    truth = position_labels(u.canonical, u.annotation, u.tanwin)
    pred = position_labels(u.canonical, u.prediction, u.tanwin)
    for t, p in zip(truth, pred):
        if t is not None:
            c[f"type_n::{t.value}"] += 1
            if p is not None:
                c[f"type_hit::{t.value}"] += 1
                if p == t:
                    c[f"type_exact::{t.value}"] += 1
        if p is not None:
            c[f"ptype_n::{p.value}"] += 1
            if t is not None:
                c[f"ptype_true::{p.value}"] += 1
        c["pos_tp"] += t is not None and p is not None
        c["pos_fp"] += t is None and p is not None
        c["pos_fn"] += t is not None and p is None
        c["pos_tn"] += t is None and p is None

    # word level
    if u.word_of is not None:
        nw = (max(u.word_of) + 1) if u.word_of else 0
        tw = [False] * nw
        pw = [False] * nw
        for k, w in enumerate(u.word_of):
            tw[w] |= truth[k] is not None
            pw[w] |= pred[k] is not None
        for t, p in zip(tw, pw):
            c["w_tp"] += t and p
            c["w_fp"] += (not t) and p
            c["w_fn"] += t and (not p)
            c["w_tn"] += (not t) and (not p)
    return c


def haraka_summary(c: Counter) -> dict:
    out = {}
    tp, fp, fn = c["pos_tp"], c["pos_fp"], c["pos_fn"]
    p, r = _div(tp, tp + fp), _div(tp, tp + fn)
    out["pos_precision"], out["pos_recall"], out["pos_f1"] = p, r, _div(2 * p * r, p + r)
    wtp, wfp, wfn, wtn = c["w_tp"], c["w_fp"], c["w_fn"], c["w_tn"]
    wp, wr = _div(wtp, wtp + wfp), _div(wtp, wtp + wfn)
    out["word_precision"], out["word_recall"], out["word_f1"] = wp, wr, _div(2 * wp * wr, wp + wr)
    out["false_alerts_per_100w"] = 100 * _div(wfp, wfp + wtn)
    out["n_words"] = wtp + wfp + wfn + wtn
    out["n_correct_words"] = wfp + wtn
    per_type = {}
    for t in ErrorType:
        n = c[f"type_n::{t.value}"]
        pn = c[f"ptype_n::{t.value}"]
        if n or pn:
            per_type[t.value] = {
                "n_true": n,
                "recall": _div(c[f"type_hit::{t.value}"], n) if n else None,
                "type_accuracy": _div(c[f"type_exact::{t.value}"], c[f"type_hit::{t.value}"])
                if c[f"type_hit::{t.value}"] else None,
                "n_pred": pn,
                "precision": _div(c[f"ptype_true::{t.value}"], pn) if pn else None,
            }
    out["per_type"] = per_type
    return out


# ---------------------------------------------------------------------------
# 3. Aggregation, bootstrap, selection score
# ---------------------------------------------------------------------------


def utterance_counts(u: Utterance) -> Counter:
    c = iqra_counts(u.canonical, u.annotation, u.prediction)
    c.update(haraka_counts(u))
    return c


def summarise(c: Counter) -> dict:
    out = iqra_summary(c)
    out.update(haraka_summary(c))
    return out


def selection_score(f1: float, frr: float, max_dialect_fa100: float) -> float:
    """Brief §6.3: false alarms above 2% cost double; dialect false alerts cost."""
    return f1 - 2.0 * max(0.0, frr - 0.02) - 0.5 * max_dialect_fa100 / 100.0


HEADLINE = ["f1", "precision", "recall", "frr", "far", "correct_diagnosis", "per",
            "word_f1", "false_alerts_per_100w", "pos_f1"]


# Decision (project lead, 2026-11-25): in addition to brief §6.3, every dialect
# group must have <= 5 false alerts per 100 correctly-read words.
MAX_FALSE_ALERTS_PER_100W = 5.0


def evaluate(utts: list[Utterance], n_boot: int = 1000, seed: int = 0,
             frr_max_per_dialect: float = 0.03,
             fa100_max_per_dialect: float = MAX_FALSE_ALERTS_PER_100W) -> dict:
    per_utt = [utterance_counts(u) for u in utts]
    total: Counter = Counter()
    by_spk: dict[str, Counter] = {}
    by_dia: dict[str, Counter] = {}
    for u, c in zip(utts, per_utt):
        total.update(c)
        by_spk.setdefault(u.speaker, Counter()).update(c)
        by_dia.setdefault(u.dialect, Counter()).update(c)
    res = summarise(total)
    res["n_utts"] = len(utts)
    res["n_speakers"] = len(by_spk)
    res["by_dialect"] = {d: _flat(summarise(c)) for d, c in sorted(by_dia.items())}
    max_fa = max((v["false_alerts_per_100w"] for v in res["by_dialect"].values()), default=0.0)
    res["max_dialect_false_alerts_per_100w"] = max_fa
    res["selection_score"] = selection_score(res["f1"], res["frr"], max_fa)
    res["constraint_frr_per_dialect_ok"] = all(
        v["frr"] <= frr_max_per_dialect for v in res["by_dialect"].values())
    res["constraint_false_alerts_per_dialect_ok"] = all(
        v["false_alerts_per_100w"] <= fa100_max_per_dialect for v in res["by_dialect"].values())
    res["constraints_ok"] = (res["constraint_frr_per_dialect_ok"]
                             and res["constraint_false_alerts_per_dialect_ok"])
    res["ci95"] = bootstrap(by_spk, n_boot, seed) if n_boot and len(by_spk) > 1 else {}
    return res


def bootstrap(by_spk: dict[str, Counter], n_boot: int = 1000, seed: int = 0) -> dict:
    """95% percentile CIs, resampling speakers with replacement."""
    rng = random.Random(seed)
    spk = sorted(by_spk)
    samples: dict[str, list[float]] = {k: [] for k in HEADLINE}
    for _ in range(n_boot):
        c: Counter = Counter()
        for _ in spk:
            c.update(by_spk[rng.choice(spk)])
        s = summarise(c)
        for k in HEADLINE:
            samples[k].append(s[k])
    out = {}
    for k, v in samples.items():
        v.sort()
        out[k] = [v[int(0.025 * (len(v) - 1))], v[int(0.975 * (len(v) - 1))]]
    return out


def _flat(d: dict) -> dict:
    return {k: v for k, v in d.items() if k != "per_type"}


def _div(a: float, b: float) -> float:
    return a / b if b else 0.0
