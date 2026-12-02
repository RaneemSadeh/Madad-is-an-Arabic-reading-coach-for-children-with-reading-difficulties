"""Sequence alignment and phone-level error classification.

``align`` reproduces the Needleman-Wunsch alignment used by the IqraEval
scorer (match +1, mismatch -1, gap -1, same traceback order), so that our
metrics are comparable with the IQRA leaderboard.

``classify`` maps one aligned (expected, observed) pair to the Haraka error
taxonomy, using phone categories (consonant / geminate / short / long vowel).
"""
from __future__ import annotations

from haraka.taxonomy import DOT_GROUPS, SIMILAR_PAIRS, ErrorType
from haraka.text.phonetiser import CONSONANTS, GEMINATES, LONG_VOWELS, SHORT_VOWELS

EPS = "<eps>"


def align(seq1: list[str], seq2: list[str]) -> tuple[list[str], list[str]]:
    """IqraEval-compatible global alignment. Returns (a1, a2) with EPS gaps."""
    n, m = len(seq1), len(seq2)
    gap = -1
    score = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        score[i][0] = gap * i
    for j in range(n + 1):
        score[0][j] = gap * j

    def ms(a: str, b: str) -> int:
        if a == b:
            return 1
        return -1

    for i in range(1, m + 1):
        row, prow = score[i], score[i - 1]
        b = seq2[i - 1]
        for j in range(1, n + 1):
            row[j] = max(prow[j - 1] + ms(seq1[j - 1], b), prow[j] + gap, row[j - 1] + gap)
    a1: list[str] = []
    a2: list[str] = []
    i, j = m, n
    while i > 0 and j > 0:
        cur = score[i][j]
        if cur == score[i - 1][j - 1] + ms(seq1[j - 1], seq2[i - 1]):
            a1.append(seq1[j - 1])
            a2.append(seq2[i - 1])
            i -= 1
            j -= 1
        elif cur == score[i][j - 1] + gap:
            a1.append(seq1[j - 1])
            a2.append(EPS)
            j -= 1
        else:
            a1.append(EPS)
            a2.append(seq2[i - 1])
            i -= 1
    while j > 0:
        a1.append(seq1[j - 1])
        a2.append(EPS)
        j -= 1
    while i > 0:
        a1.append(EPS)
        a2.append(seq2[i - 1])
        i -= 1
    return a1[::-1], a2[::-1]


def ops(a1: list[str], a2: list[str]) -> list[str]:
    return ["D" if x != EPS and y == EPS else "I" if x == EPS and y != EPS
            else "S" if x != y else "C" for x, y in zip(a1, a2)]


# --- Phone categories -------------------------------------------------------------
def category(p: str) -> str:
    if p in SHORT_VOWELS:
        return "short"
    if p in LONG_VOWELS:
        return "long"
    if p in GEMINATES:
        return "geminate"
    if p in CONSONANTS:
        return "consonant"
    return "other"


def vowel_quality(p: str) -> str:
    """a/A/aa/AA -> 'a' etc. (emphatic colouring is allophonic)."""
    return p[0].lower()


def base_consonant(p: str) -> str:
    return p[0] if p in GEMINATES else p


def equivalent(a: str, b: str) -> bool:
    """Phones that are the same phoneme for Haraka purposes (emphatic allophones)."""
    if a == b:
        return True
    ca, cb = category(a), category(b)
    return ca == cb and ca in ("short", "long") and vowel_quality(a) == vowel_quality(b)


def _in_same_group(a: str, b: str, groups) -> bool:
    return any(a in g and b in g for g in groups)


def classify(exp: str, obs: str, next_exp_is_tanwin_n: bool = False,
             exp_is_tanwin: bool = False) -> ErrorType | None:
    """Classify one aligned pair. ``exp``/``obs`` may be EPS. None = no error."""
    if exp != EPS and obs != EPS and equivalent(exp, obs):
        return None
    if exp == EPS and obs == EPS:
        return None
    if exp == EPS:  # insertion
        if category(obs) in ("short", "long"):
            return ErrorType.SUKUN_ADD
        return ErrorType.INSERTION
    ce = category(exp)
    if obs == EPS:  # deletion
        if exp_is_tanwin:
            return ErrorType.TANWIN
        if ce == "short":
            return ErrorType.SUKUN_DROP
        if ce == "long":
            return ErrorType.LONG_VOWEL
        return ErrorType.OMISSION
    co = category(obs)
    if ce in ("short", "long") and co in ("short", "long"):
        if vowel_quality(exp) == vowel_quality(obs):
            return ErrorType.LONG_VOWEL
        if exp_is_tanwin:
            return ErrorType.TANWIN
        return ErrorType.HARAKA_SUB
    if ce in ("consonant", "geminate") and co in ("consonant", "geminate"):
        be, bo = base_consonant(exp), base_consonant(obs)
        if be == bo:
            return ErrorType.SHADDA_DROP if ce == "geminate" else ErrorType.SHADDA_ADD
        if _in_same_group(be, bo, DOT_GROUPS):
            return ErrorType.DOTS
        if (be, bo) in SIMILAR_PAIRS or (bo, be) in SIMILAR_PAIRS:
            return ErrorType.SIMILAR_SOUND
        return ErrorType.LETTER_SUB
    return ErrorType.LETTER_SUB
