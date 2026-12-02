"""Letter-preservation guard (brief §7 E4, mandatory).

A diacritiser may only ADD marks. Strip marks from its output: the letters must
equal the normalised input letters. If not, repair by re-attaching the output's
marks to the input letters through an alignment, and log it as a hallucination.
"""
from __future__ import annotations

from dataclasses import dataclass

from haraka.text.alignment import EPS, align
from haraka.text.diacritics import split_letters, strip_diacritics
from haraka.text.normalise import normalise


@dataclass
class GuardResult:
    text: str            # safe diacritised text (letters == input letters)
    ok: bool             # True if the model output already preserved the letters
    repaired: bool


def _letters(s: str) -> str:
    return strip_diacritics(s).replace(" ", " ")


def guard(input_text: str, output_text: str) -> GuardResult:
    inp = normalise(strip_diacritics(input_text))
    out = normalise(output_text)
    if strip_diacritics(out) == inp:
        return GuardResult(out, True, False)
    # repair: align letter sequences (spaces included) and carry marks over
    out_units = [(c, m) for c, m in split_letters(out)]
    a1, a2 = align(list(inp), [c for c, _ in out_units])
    res, j = [], 0
    for x, y in zip(a1, a2):
        if y != EPS:
            marks = out_units[j][1]
            j += 1
        else:
            marks = ""
        if x == EPS:
            continue
        res.append(x + (marks if y == x and x != " " else ""))
    text = "".join(res)
    assert strip_diacritics(text) == inp
    return GuardResult(normalise(text), False, True)
