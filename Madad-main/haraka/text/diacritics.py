"""Arabic diacritic constants and helpers."""
from __future__ import annotations

FATHATAN, DAMMATAN, KASRATAN = "ً", "ٌ", "ٍ"
FATHA, DAMMA, KASRA = "َ", "ُ", "ِ"
SHADDA, SUKUN = "ّ", "ْ"
SUPERSCRIPT_ALEF = "ٰ"
TATWEEL = "ـ"

SHORT_VOWELS = {FATHA, DAMMA, KASRA}
TANWIN = {FATHATAN, DAMMATAN, KASRATAN}
HARAKAT = SHORT_VOWELS | TANWIN | {SHADDA, SUKUN}
ALL_MARKS = HARAKAT | {SUPERSCRIPT_ALEF}

NAME = {
    FATHA: "fatha", DAMMA: "damma", KASRA: "kasra", SUKUN: "sukun", SHADDA: "shadda",
    FATHATAN: "fathatan", DAMMATAN: "dammatan", KASRATAN: "kasratan",
    SUPERSCRIPT_ALEF: "dagger_alef",
}

# Arabic letters <-> Buckwalter (1:1, used by the phonetiser).
AR2BW = {
    "ب": "b", "ذ": "*", "ط": "T", "م": "m", "ت": "t",
    "ر": "r", "ظ": "Z", "ن": "n", "ث": "^", "ز": "z",
    "ع": "E", "ه": "h", "ج": "j", "س": "s", "غ": "g",
    "ح": "H", "ق": "q", "ف": "f", "خ": "x", "ص": "S",
    "ش": "$", "د": "d", "ض": "D", "ك": "k", "أ": ">",
    "ء": "'", "ئ": "}", "ؤ": "&", "إ": "<", "آ": "|",
    "ا": "A", "ى": "Y", "ة": "p", "ي": "y", "ل": "l",
    "و": "w", FATHATAN: "F", DAMMATAN: "N", KASRATAN: "K", FATHA: "a",
    DAMMA: "u", KASRA: "i", SHADDA: "~", SUKUN: "o",
}
BW2AR = {v: k for k, v in AR2BW.items()}


def to_buckwalter(s: str) -> str:
    return "".join(AR2BW.get(c, c) for c in s)


def from_buckwalter(s: str) -> str:
    return "".join(BW2AR.get(c, c) for c in s)


def is_mark(c: str) -> bool:
    return c in ALL_MARKS


def strip_diacritics(s: str) -> str:
    return "".join(c for c in s if c not in ALL_MARKS and c != TATWEEL)


def split_letters(word: str) -> list[tuple[str, str]]:
    """Split a diacritised word into (letter, marks) units. Leading marks are dropped."""
    units: list[tuple[str, str]] = []
    for c in word:
        if is_mark(c):
            if units:
                units[-1] = (units[-1][0], units[-1][1] + c)
        elif c != TATWEEL:
            units.append((c, ""))
    return units


def canonical_marks(marks: str) -> str:
    """Order marks on one letter as: shadda first, then the vowel/sukun/tanwin.

    Unicode NFC puts fatha before shadda; the phonetiser expects shadda first.
    Duplicate marks are removed.
    """
    seen: list[str] = []
    for m in marks:
        if m not in seen:
            seen.append(m)
    seen.sort(key=lambda m: 0 if m == SHADDA else 1)
    return "".join(seen)
