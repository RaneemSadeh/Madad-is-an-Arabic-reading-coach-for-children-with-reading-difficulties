"""DER / WER for diacritisation (with and without case endings)."""
from __future__ import annotations

from collections import Counter

from haraka.text.diacritics import canonical_marks, split_letters, strip_diacritics
from haraka.text.normalise import normalise


def _units(text: str) -> list[list[tuple[str, str]]]:
    return [[(c, canonical_marks(m)) for c, m in split_letters(w)] for w in normalise(text).split()]


def der_counts(ref: str, hyp: str, min_ref_coverage: float = 0.0) -> Counter:
    """Counts over letters that carry a mark in the reference.

    Requires identical letters (run the guard first). Words whose reference
    coverage is below ``min_ref_coverage`` are skipped (partially diacritised refs).
    """
    c: Counter = Counter()
    R, H = _units(ref), _units(hyp)
    if [strip_diacritics("".join(ch for ch, _ in w)) for w in R] != \
       [strip_diacritics("".join(ch for ch, _ in w)) for w in H]:
        c["skipped_sentences"] += 1
        return c
    for rw, hw in zip(R, H):
        marked = sum(1 for _, m in rw if m)
        if not rw or marked / len(rw) < min_ref_coverage:
            continue
        w_err = w_err_nc = False
        for i, ((_, rm), (_, hm)) in enumerate(zip(rw, hw)):
            if not rm:
                continue
            last = i == len(rw) - 1
            err = rm != hm
            c["n"] += 1
            c["err"] += err
            w_err |= err
            if not last:
                c["n_nc"] += 1
                c["err_nc"] += err
                w_err_nc |= err
        c["words"] += 1
        c["werr"] += w_err
        c["werr_nc"] += w_err_nc
    return c


def summarise(c: Counter) -> dict:
    d = lambda a, b: round(100 * c[a] / c[b], 2) if c[b] else None  # noqa: E731
    return {"DER": d("err", "n"), "DER_no_case": d("err_nc", "n_nc"), "WER": d("werr", "words"),
            "WER_no_case": d("werr_nc", "words"), "letters": c["n"], "words": c["words"],
            "skipped_sentences": c["skipped_sentences"]}
