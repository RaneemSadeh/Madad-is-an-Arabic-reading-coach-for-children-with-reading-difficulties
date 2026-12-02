"""Plausible alternatives per expected phone (used by S3 and S4).

Every alternative carries the taxonomy type it would represent and a cost class,
so the decoder only considers errors a child plausibly makes (fewer false alarms).
"""
from __future__ import annotations

from dataclasses import dataclass

from haraka.e3_dialect.guard import allowed_variants
from haraka.taxonomy import DOT_GROUPS, SIMILAR_PAIRS, ErrorType
from haraka.text.alignment import category
from haraka.text.phonetiser import CONSONANTS, PHONES

_PH = set(PHONES)
SHORT_PLAIN = ["a", "u", "i"]
LONG_PLAIN = ["aa", "uu", "ii"]


@dataclass(frozen=True)
class Alt:
    phone: str | None          # None = deletion
    type: ErrorType
    cost_class: str            # key into the penalty table


def _emph_pair(v: str) -> set[str]:
    """a <-> A etc.: allophones, treated as the expected phone itself."""
    return {v.lower(), v.upper()} if v.lower() != v.upper() else {v}


def alternatives(exp: str, mode: str = "fluency", dialect: str | None = None,
                 allow_delete: bool = True) -> list[Alt]:
    c = category(exp)
    out: list[Alt] = []
    if c == "short":
        q = exp.lower()
        for v in SHORT_PLAIN:
            if v != q:
                out.append(Alt(v, ErrorType.HARAKA_SUB, "vowel_sub"))
        out.append(Alt(q + q, ErrorType.LONG_VOWEL, "length"))
        if allow_delete:
            out.append(Alt(None, ErrorType.SUKUN_DROP, "vowel_del"))
    elif c == "long":
        q = exp[0].lower()
        out.append(Alt(q, ErrorType.LONG_VOWEL, "length"))
        for v in LONG_PLAIN:
            if v[0] != q:
                out.append(Alt(v, ErrorType.HARAKA_SUB, "vowel_sub"))
        if allow_delete:
            out.append(Alt(None, ErrorType.LONG_VOWEL, "vowel_del"))
    elif c in ("consonant", "geminate"):
        base = exp[0] if c == "geminate" else exp
        gem = c == "geminate"
        if gem:
            out.append(Alt(base, ErrorType.SHADDA_DROP, "shadda"))
        else:
            out.append(Alt(base + base, ErrorType.SHADDA_ADD, "shadda"))
        seen = {exp}
        for g in DOT_GROUPS:
            if base in g:
                for p in sorted(g - {base}):
                    q = p + p if gem else p
                    if q in _PH and q not in seen:
                        out.append(Alt(q, ErrorType.DOTS, "consonant_sub"))
                        seen.add(q)
        for a, b in SIMILAR_PAIRS:
            p = b if a == base else a if b == base else None
            if p:
                q = p + p if gem else p
                if q in _PH and q not in seen:
                    out.append(Alt(q, ErrorType.SIMILAR_SOUND, "consonant_sub"))
                    seen.add(q)
        # dialect realisations: accepted (cost 0) in fluency mode; ordinary
        # letter errors in strict_msa mode (they must stay visible there)
        for v in sorted(allowed_variants(dialect if mode == "fluency" else None).get(exp, ())):
            if v in _PH and v not in seen:
                if mode == "fluency":
                    out.append(Alt(v, ErrorType.DIALECT_OK, "dialect"))
                else:
                    out.append(Alt(v, ErrorType.LETTER_SUB, "consonant_sub"))
                seen.add(v)
        if allow_delete:
            out.append(Alt(None, ErrorType.OMISSION, "consonant_del"))
    return out


def is_sukun_slot(phones: list[str], k: int) -> bool:
    """Consonant followed by a consonant (or utterance end): a vowel inserted here = SUKUN_ADD."""
    if category(phones[k]) not in ("consonant", "geminate"):
        return False
    return k + 1 < len(phones) and phones[k + 1] in CONSONANTS + [x + x for x in CONSONANTS]


DEFAULT_PENALTIES = {   # nats; tuned on dev sets later
    "vowel_sub": 3.0, "length": 3.0, "vowel_del": 4.0, "shadda": 3.0,
    "consonant_sub": 4.0, "consonant_del": 6.0, "dialect": 0.0,
    "insert_vowel": 4.0, "word_skip": 8.0,
}
