"""Text normalisation for diacritised Arabic input."""
from __future__ import annotations

import re
import unicodedata

from haraka.text.diacritics import (
    ALL_MARKS,
    SUPERSCRIPT_ALEF,
    TATWEEL,
    canonical_marks,
)

# Alef wasla and other presentation variants mapped to their plain letters.
_CHAR_MAP = {
    "ٱ": "ا",  # alef wasla -> alef
    "ی": "ي",  # Farsi yeh -> yeh
    "ک": "ك",  # keheh -> kaf
    "ـ": "",        # tatweel
}
_PUNCT_RE = re.compile(r"[^ء-ْٰ\s]")
_SPACE_RE = re.compile(r"\s+")


def normalise(text: str, keep_dagger_alef: bool = False) -> str:
    """Normalise diacritised Arabic text for the phonetiser.

    - NFKC-safe character mapping (alef wasla, Farsi yeh, tatweel)
    - remove punctuation, digits, Latin characters
    - put marks in canonical order on each letter (shadda first)
    - collapse whitespace
    """
    text = unicodedata.normalize("NFC", text)
    text = "".join(_CHAR_MAP.get(c, c) for c in text)
    if not keep_dagger_alef:
        text = text.replace(SUPERSCRIPT_ALEF, "")
    text = _PUNCT_RE.sub(" ", text)
    text = _SPACE_RE.sub(" ", text).strip()
    return reorder_marks(text)


def reorder_marks(text: str) -> str:
    out: list[str] = []
    buf = ""
    for c in text:
        if c in ALL_MARKS:
            buf += c
        else:
            if buf:
                out.append(canonical_marks(buf))
                buf = ""
            out.append(c)
    if buf:
        out.append(canonical_marks(buf))
    return "".join(out)


def words(text: str) -> list[str]:
    return [w for w in text.split(" ") if w]


__all__ = ["normalise", "reorder_marks", "words", "TATWEEL", "SUPERSCRIPT_ALEF"]
