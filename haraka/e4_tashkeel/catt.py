"""CATT diacritisers (Apache-2.0, github.com/abjadai/catt), always behind the guard."""
from __future__ import annotations

from functools import lru_cache

from haraka.e4_tashkeel.guard import GuardResult, guard
from haraka.text.diacritics import strip_diacritics


@lru_cache(maxsize=2)
def _model(kind: str):
    from catt_tashkeel import CATTEncoderDecoder, CATTEncoderOnly
    return CATTEncoderDecoder() if kind == "ed" else CATTEncoderOnly()


def diacritise(texts: list[str], kind: str = "ed", batch_size: int = 32) -> list[GuardResult]:
    plain = [strip_diacritics(t) for t in texts]
    out = _model(kind).do_tashkeel_batch(plain, batch_size=batch_size, verbose=False)
    return [guard(p, o) for p, o in zip(plain, out)]
