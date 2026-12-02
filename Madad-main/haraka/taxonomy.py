"""Shared error taxonomy for every Haraka engine (brief §3.2).

The system outputs *reading-error indicators*, never a diagnosis.
"""
from __future__ import annotations

from enum import StrEnum


class ErrorType(StrEnum):
    HARAKA_SUB = "HARAKA_SUB"        # short vowel substituted (fatha/kasra/damma)
    SUKUN_ADD = "SUKUN_ADD"          # vowel added where there is a sukun
    SUKUN_DROP = "SUKUN_DROP"        # vowel dropped (read as sukun)
    SHADDA_DROP = "SHADDA_DROP"      # gemination missing
    SHADDA_ADD = "SHADDA_ADD"        # gemination added
    TANWIN = "TANWIN"                # tanwin error
    DOTS = "DOTS"                    # dot-letter confusion
    SIMILAR_SOUND = "SIMILAR_SOUND"  # similar-sounding letters
    LONG_VOWEL = "LONG_VOWEL"        # long vowel shortened / short lengthened
    LETTER_SUB = "LETTER_SUB"        # other consonant substitution
    OMISSION = "OMISSION"            # phoneme omitted
    INSERTION = "INSERTION"          # phoneme inserted
    REVERSAL = "REVERSAL"            # letter order reversed in a word
    WORD_SKIP = "WORD_SKIP"          # fluency events (logged, scored separately)
    REPEAT = "REPEAT"
    SELF_CORRECT = "SELF_CORRECT"
    DIALECT_OK = "DIALECT_OK"        # accepted dialect variant: NOT an error


FLUENCY_TYPES = {ErrorType.WORD_SKIP, ErrorType.REPEAT, ErrorType.SELF_CORRECT}
NOT_ERRORS = {ErrorType.DIALECT_OK}

ARABIC_LABEL = {
    ErrorType.HARAKA_SUB: "حركة",
    ErrorType.SUKUN_ADD: "سكون",
    ErrorType.SUKUN_DROP: "سكون",
    ErrorType.SHADDA_DROP: "شدّة",
    ErrorType.SHADDA_ADD: "شدّة",
    ErrorType.TANWIN: "تنوين",
    ErrorType.DOTS: "نقاط",
    ErrorType.SIMILAR_SOUND: "أصوات متقاربة",
    ErrorType.LONG_VOWEL: "مدّ",
    ErrorType.LETTER_SUB: "حرف",
    ErrorType.OMISSION: "حذف",
    ErrorType.INSERTION: "إضافة",
    ErrorType.REVERSAL: "قلب",
    ErrorType.WORD_SKIP: "تخطّي كلمة",
    ErrorType.REPEAT: "تكرار",
    ErrorType.SELF_CORRECT: "تصحيح ذاتي",
    ErrorType.DIALECT_OK: "لهجة",
}

# Feature groups used by the adaptive engine (E9) and the simulation.
FEATURE_OF = {
    ErrorType.HARAKA_SUB: "haraka",
    ErrorType.TANWIN: "haraka",
    ErrorType.SUKUN_ADD: "sukun",
    ErrorType.SUKUN_DROP: "sukun",
    ErrorType.SHADDA_DROP: "shadda",
    ErrorType.SHADDA_ADD: "shadda",
    ErrorType.DOTS: "dots",
    ErrorType.SIMILAR_SOUND: "similar",
    ErrorType.LONG_VOWEL: "long",
}

# --- Letter confusion groups (Arabic letters) --------------------------------
# Dot-letter families: same skeleton (rasm), differ only by dots.
DOT_GROUPS_LETTERS = [
    "بتثني", "جحخ", "دذ", "رز", "سش", "صض", "طظ", "عغ", "فق",
]
# Similar-sounding pairs.
SIMILAR_PAIRS_LETTERS = [
    ("س", "ص"), ("ت", "ط"), ("د", "ض"), ("ذ", "ظ"), ("ه", "ح"), ("ء", "ع"),
    ("ك", "ق"), ("ز", "ظ"), ("ث", "س"), ("ذ", "ز"),
]

# Same groups in IqraEval/Buckwalter phoneme symbols (singletons, no gemination).
LETTER2PHONE = {
    "ب": "b", "ت": "t", "ث": "^", "ج": "j", "ح": "H", "خ": "x", "د": "d",
    "ذ": "*", "ر": "r", "ز": "z", "س": "s", "ش": "$", "ص": "S", "ض": "D",
    "ط": "T", "ظ": "Z", "ع": "E", "غ": "g", "ف": "f", "ق": "q", "ك": "k",
    "ل": "l", "م": "m", "ن": "n", "ه": "h", "و": "w", "ي": "y", "ء": "<",
}
DOT_GROUPS = [
    {LETTER2PHONE[c] for c in g if c in LETTER2PHONE} for g in DOT_GROUPS_LETTERS
]
SIMILAR_PAIRS = [(LETTER2PHONE[a], LETTER2PHONE[b]) for a, b in SIMILAR_PAIRS_LETTERS]

# Words that must never appear in parent/teacher-facing output (brief §7 E10, rule 7).
BANNED_WORDS = [
    "dyslexia", "dyslexic", "disorder", "diagnosis", "diagnose", "diagnosed",
    "عسر القراءة", "تشخيص", "مرض", "علاج",
]
