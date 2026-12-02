"""Haraka MSA phonetiser with grapheme provenance.

Written from scratch for Haraka. Output follows the IqraEval phoneme inventory
(68 units: Buckwalter-style consonants, doubled symbols for gemination, and
plain/emphatic short and long vowels a/A, u/U, i/I, aa/AA, uu/UU, ii/II), so
that our labels are compatible with IqraEval-labelled training data.

Two modes:
  * ``compat="iqra"``  reproduces the conventions of the IqraEval reference
    labels (including a few known quirks), for training-label consistency.
  * ``compat="haraka"`` (default for assessment) fixes the quirks listed in
    ``HARAKA_FIXES``; every difference is documented in
    ``haraka/text/PHONETISER.md``.

Every output phone carries the span of source characters (indices into the
*normalised* input text) that produced it, so an error on a phone can be
mapped back to a letter or a diacritic (fatha/kasra/damma/sukun/shadda).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from haraka.text.diacritics import AR2BW
from haraka.text.normalise import normalise

# --- Inventory ----------------------------------------------------------------
CONSONANTS = [
    "b", "t", "^", "j", "H", "x", "d", "*", "r", "z", "s", "$", "S", "D", "T",
    "Z", "E", "g", "f", "q", "k", "l", "m", "n", "h", "w", "y", "<",
]
VOWELS = ["a", "A", "u", "U", "i", "I", "aa", "AA", "uu", "UU", "ii", "II"]
PHONES = CONSONANTS + [c + c for c in CONSONANTS] + VOWELS  # 68 units
SHORT_VOWELS = {"a", "A", "u", "U", "i", "I"}
LONG_VOWELS = {"aa", "AA", "uu", "UU", "ii", "II"}
GEMINATES = {c + c for c in CONSONANTS}

HARAKA_FIXES = {
    "wasl_after_prefix": "hamzat-wasl alif after the prefixes wa-/fa- is silent "
                         "(وَاسْتَعَادَ -> w a s t ..., not w aa s t ...)",
    "initial_wasl_vowel": "utterance-initial hamzat wasl is pronounced with a "
                          "glottal stop + vowel (اسْتَعَادَ -> < i s t ...)",
    "wa_long_alif": "after wa-/fa-/ka-, an alif followed by a voweled lam is a long "
                    "vowel, not the definite article (وَالِدٌ -> w aa l i d u n)",
    "tanwin_fath_before_alif": "modern spelling puts fathatan on the letter before "
                               "the alif (كِتَابًا); the alif is silent -> k i t aa b a n",
    "initial_allah": "utterance-initial اللَّه uses the fixed pronunciation (< a ll AA h u)",
}

# --- Rule tables (Buckwalter) ---------------------------------------------------
_UNAMBIG = {c: c for c in "b*TmtrZn^zEhjsgHqfxS$dDk"}
_UNAMBIG.update({">": "<", "'": "<", "}": "<", "&": "<", "<": "<"})
_DIAC = set("oauiFNK~")
_DIAC_NO_SHADDA = set("oauiFNK")
_LONG = {"aa", "AA", "ii", "II", "uu", "UU"}
_EMPHATICS = set("DSTZgxq")
_FWD_EMPHATICS = set("gx")
_CONS = set(">|<}&'btjHxd*rzs$SDTZEgfqklmnh^") | {"|"}
_VOWEL_LETTERS = set("AYwyaui")

# Words with fixed irregular pronunciations, keyed by consonant skeleton.
# Each entry is a list of alternatives; the first whose last phone matches the
# word's final vowel is chosen (else the first). Standard MSA pronunciations.
_FIXED: dict[str, list[str]] = {
    "h*A": ["h aa * aa", "h aa * a"],
    "bh*A": ["b i h aa * aa", "b i h aa * a"],
    "kh*A": ["k a h aa * aa", "k a h aa * a"],
    "fh*A": ["f a h aa * aa", "f a h aa * a"],
    "h*h": ["h aa * i h i", "h aa * i h"],
    "bh*h": ["b i h aa * i h i", "b i h aa * i h"],
    "kh*h": ["k a h aa * i h i", "k a h aa * i h"],
    "fh*h": ["f a h aa * i h i", "f a h aa * i h"],
    "h*An": ["h aa * aa n i", "h aa * aa n"],
    "h&lA'": ["h aa < u l aa < i", "h aa < u l aa <"],
    "*lk": ["* aa l i k a", "* aa l i k"],
    "b*lk": ["b i * aa l i k a", "b i * aa l i k"],
    "k*lk": ["k a * aa l i k a", "k a * aa l i k"],
    "*lkm": ["* aa l i k u m"],
    ">wl}k": ["< u l aa < i k a", "< u l aa < i k"],
    "Th": ["T aa h a"],
    "lkn": ["l aa k i nn a", "l aa k i n"],
    "lknh": ["l aa k i nn a h u"],
    "lknhm": ["l aa k i nn a h u m"],
    "lknk": ["l aa k i nn a k a", "l aa k i nn a k i"],
    "lknkm": ["l aa k i nn a k u m"],
    "lknkmA": ["l aa k i nn a k u m aa"],
    "lknnA": ["l aa k i nn a n aa"],
    "AlrHmn": ["rr a H m aa n i", "rr a H m aa n"],
    "Allh": ["ll aa h i", "ll aa h", "ll AA h u", "ll AA h a", "ll AA h", "ll A"],
    "h*yn": ["h aa * a y n i", "h aa * a y n"],
    "Aw": ["< a w"],
    ">w": ["< a w"],
    "Alf": ["< a l f"],
    ">lf": ["< a l f"],
    "b>lf": ["b i < a l f"],
    "f>lf": ["f a < a l f"],
    "wAlf": ["w a < a l f"],
    "w>lf": ["w a < a l f"],
    "wb>lf": ["w a b i < a l f"],
    "nt": ["n i t"],
    "fydyw": ["v i d y uu"],
    "lndn": ["l A n d u n"],
}
# wa- prefixed variants of the demonstratives etc.
for _k in ["h*A", "bh*A", "kh*A", "h*h", "bh*h", "kh*h", "h*An", "h&lA'", "*lk",
           "b*lk", "k*lk", "*lkm", ">wl}k", "Th", "lkn", "lknh", "lknhm", "lknk",
           "lknkm", "lknkmA", "lknnA", "AlrHmn", "Allh", "h*yn"]:
    _FIXED["w" + _k] = ["w a " + p for p in _FIXED[_k]]
# Haraka-mode extra fixed words (utterance-initial al- gets a hamza first).
_FIXED_HARAKA: dict[str, list[str]] = {
    ">llh": ["< a ll aa h i", "< a ll AA h u", "< a ll AA h a", "< a ll AA h"],
}
_FIXED_SKELETON_RE = re.compile(r"[^h*Ahn'>wl}kmyTtfdb]")


# --- Data classes ---------------------------------------------------------------
@dataclass
class Phone:
    sym: str
    word: int                 # word index in the normalised text
    span: tuple[int, int]     # inclusive char span in the normalised text
    fixed: bool = False       # came from the irregular-word table

    def __repr__(self) -> str:  # compact
        return f"{self.sym}@{self.word}[{self.span[0]}:{self.span[1]}]"


@dataclass
class Phonetisation:
    text: str                       # normalised input text
    phones: list[Phone] = field(default_factory=list)
    word_spans: list[tuple[int, int]] = field(default_factory=list)

    @property
    def symbols(self) -> list[str]:
        return [p.sym for p in self.phones]

    def string(self) -> str:
        return " ".join(self.symbols)

    def word_phones(self, w: int) -> list[Phone]:
        return [p for p in self.phones if p.word == w]


# --- Span-tracking string ----------------------------------------------------------
Tok = tuple[str, tuple[int, int]]


def _union(spans: list[tuple[int, int]]) -> tuple[int, int]:
    return (min(s for s, _ in spans), max(e for _, e in spans))


def _rsub(toks: list[Tok], pattern: str, repl: str) -> list[Tok]:
    """re.sub over a token list, carrying source spans.

    ``repl`` may contain group references ``\\1``. Literal replacement chars get
    the span of the matched chars that are not copied from a group (or the whole
    match if every char is copied).
    """
    s = "".join(c for c, _ in toks)
    out: list[Tok] = []
    pos = 0
    parts = re.split(r"(\\\d)", repl)
    for m in re.finditer(pattern, s):
        out.extend(toks[pos:m.start()])
        grp_idx: set[int] = set()
        for p in parts:
            if re.fullmatch(r"\\\d", p):
                g = int(p[1])
                grp_idx.update(range(m.start(g), m.end(g)))
        lit_src = [toks[i][1] for i in range(m.start(), m.end()) if i not in grp_idx]
        if not lit_src:
            lit_src = [toks[i][1] for i in range(m.start(), m.end())] or [
                toks[min(m.start(), len(toks) - 1)][1]]
        lit_span = _union(lit_src)
        for p in parts:
            if not p:
                continue
            if re.fullmatch(r"\\\d", p):
                g = int(p[1])
                out.extend(toks[m.start(g):m.end(g)])
            else:
                out.extend((c, lit_span) for c in p)
        pos = m.end()
    out.extend(toks[pos:])
    return out


def _replace(toks: list[Tok], old: str, new: str) -> list[Tok]:
    return _rsub(toks, re.escape(old), new.replace("\\", "\\\\"))


# --- Main -------------------------------------------------------------------------
def phonetise(text: str, compat: str = "haraka", already_normalised: bool = False
              ) -> Phonetisation:
    if compat not in ("iqra", "haraka"):
        raise ValueError(compat)
    norm = text if already_normalised else normalise(text)
    res = Phonetisation(text=norm)
    toks: list[Tok] = [(AR2BW.get(c, c), (i, i)) for i, c in enumerate(norm)]
    haraka = compat == "haraka"

    if haraka:
        toks = _haraka_pre_fixes(toks)

    # Lam-alif typed with the marks after the alif (لاَّ = l A ~ a): the marks belong to the lam.
    # iqra mode moves only a shadda (otherwise the output has "aaaa", outside the 68 phones) and
    # keeps the reference's reading of a bare vowel on the alif; haraka mode moves both.
    lam_alif = r"(l)(A)(~[aui]?|[aui]~?)" if haraka else r"(l)(A)(~[aui]?|[aui]~)"
    toks = _rsub(toks, lam_alif, r"\1\3\2")

    # Normalisation (order matters; mirrors the label conventions).
    toks = _replace(toks, "AF", "F")
    toks = _replace(toks, "o", "")
    toks = _replace(toks, "aA", "A")
    toks = _replace(toks, "aY", "Y")
    toks = _rsub(toks, r"([^\-]) A", r"\1 ")
    toks = _replace(toks, "F", "an")
    toks = _replace(toks, "N", "un")
    toks = _replace(toks, "K", "in")
    toks = _replace(toks, "|", ">A")
    toks = _rsub(toks, r"Ai", "<i")
    toks = _rsub(toks, r"Aa", ">a")
    toks = _rsub(toks, r"Au", ">u")
    toks = _rsub(toks, r"^Al", ">al")
    toks = _rsub(toks, r"^>([^auAw])", r">a\1")
    toks = _rsub(toks, r" >([^auAw ])", r" >a\1")
    toks = _rsub(toks, r"<([^i])", r"<i\1")
    toks = _rsub(toks, r" A([^aui])", r" \1")
    toks = _rsub(toks, r"^A([^aui])", r"\1")

    # Split into words (spaces), keeping word index aligned with norm words.
    words: list[list[Tok]] = [[]]
    for t in toks:
        if t[0] == " ":
            words.append([])
        else:
            words[-1].append(t)
    words = [w for w in words if w]
    for wi, w in enumerate(words):
        res.word_spans.append(_union([sp for _, sp in w]))
        res.phones.extend(_phonetise_word(w, wi, haraka))
    return res


def _haraka_pre_fixes(toks: list[Tok]) -> list[Tok]:
    """Fixes applied on the raw Buckwalter string (sukun still present)."""
    # Hamzat wasl after wa-/fa- (word start): [wf] a A C o  -> drop the alif.
    toks = _rsub(toks, r"(^| )([wf]a)A([^aiuoAYwyl~ ]o)", r"\1\2\3")
    toks = _rsub(toks, r"(^| )([wf]a)A([^aiuoAYwyl~ ][^aiuo~ ]*~)", r"\1\2\3")
    # wa-/fa-/ka- + alif + voweled lam: long vowel (use Y, which yields aa).
    toks = _rsub(toks, r"(^| )([wfk]a)A(l[aiu])", r"\1\2Y\3")
    # Fathatan on the letter before a final alif: the alif is silent.
    toks = _rsub(toks, r"FA(?= |$)", "F")
    # Utterance-initial wasl alif before a consonant cluster (not al-): add
    # hamza + vowel (damma if the 2nd consonant has damma, else kasra).
    s = "".join(c for c, _ in toks)
    m = re.match(r"A([^aiuolAY~ ]o?)([^aiuo~ ])(~?)([aiu])", s)
    if m and m.group(1).endswith("o"):
        v = "u" if m.group(4) == "u" else "i"
        toks = [("<", toks[0][1]), (v, toks[0][1])] + toks[1:]
    return toks


def _fixed_pron(word: str, haraka: bool = False) -> list[str] | None:
    sk = _FIXED_SKELETON_RE.sub("", word)
    table = {**_FIXED, **_FIXED_HARAKA} if haraka else _FIXED
    if sk not in table:
        return None
    alts = table[sk]
    last = word[-1] if word else ""
    if last == "a":
        ok = {"a", "A"}
    elif last == "A":
        ok = {"aa"}
    elif last == "u":
        ok = {"u"}
    elif last == "i":
        ok = {"i"}
    elif last in _UNAMBIG:
        ok = {_UNAMBIG[last]}
    else:
        ok = set()
    for a in alts:
        if a.split(" ")[-1] in ok:
            return a.split(" ")
    return alts[0].split(" ")


def _phonetise_word(wtoks: list[Tok], wi: int, haraka: bool = False) -> list[Phone]:
    word = "".join(c for c, _ in wtoks)
    wspan = _union([sp for _, sp in wtoks])
    fixed = _fixed_pron(word, haraka)
    if fixed is not None:
        phones = [Phone(s, wi, wspan, fixed=True) for s in fixed]
        return _housekeeping(phones)

    pad = [("b", wspan), ("b", wspan)] + wtoks + [("e", wspan), ("e", wspan)]
    w = "".join(c for c, _ in pad)
    out: list[Phone] = []
    emph = False

    def add(sym: str, i: int) -> None:
        if sym:
            out.append(Phone(sym, wi, pad[i][1]))

    for i in range(2, len(w) - 2):
        c, c1, c2, c_1, c_2 = w[i], w[i + 1], w[i + 2], w[i - 1], w[i - 2]
        if (c in _CONS or c in "wy") and c not in _EMPHATICS:
            emph = False
        if c in _EMPHATICS:
            emph = True
        if c1 in _EMPHATICS and c1 not in _FWD_EMPHATICS:
            emph = True

        if c in _UNAMBIG:
            add(_UNAMBIG[c], i)
        if c == "l":
            omit = (c1 not in _DIAC and c1 not in _VOWEL_LETTERS and c2 == "~" and
                    (c_1 in "Alb" or (c_1 in _DIAC and c_2 in "Alb")))
            if not omit:
                add("l", i)
            else:
                # assimilated lam: attach its span to the next (sun) letter
                pad[i + 1] = (pad[i + 1][0], _union([pad[i][1], pad[i + 1][1]]))
        if c == "~" and c_1 not in "wy" and out:
            last = out[-1]
            if last.sym in _LONG:
                # shadda typed on a long-vowel letter. Lam-alif (لاَّ, typed lam+alif+shadda) means the
                # lam is geminate; otherwise (e.g. diacritiser noise on alif maqsura) the shadda is dropped.
                if len(out) > 1 and out[-2].sym == "l" and c_1 == "A":
                    out[-2].sym = "ll"
                    out[-2].span = _union([out[-2].span, pad[i][1]])
            else:
                last.sym = last.sym + last.sym
                last.span = _union([last.span, pad[i][1]])
        if c == "p":
            if c1 in _DIAC:
                add("t", i)
        if c in _VOWEL_LETTERS:
            _vowel_rules(c, c1, c2, c_1, c_2, emph, i, add, out, pad)
    return _housekeeping(out)


def _vowel_rules(c, c1, c2, c_1, c_2, emph, i, add, out, pad):
    if c in "wy":
        long_ = ("UU" if emph else "uu") if c == "w" else ("II" if emph else "ii")
        long_plain = "uu" if c == "w" else "ii"
        if (c1 in _DIAC_NO_SHADDA or c1 in "AY" or
                (c1 in "wy" and c2 not in _DIAC and c2 not in "Awy") or
                (c_1 in _DIAC_NO_SHADDA and (c1 in _CONS or c1 == "e"))):
            if ((c == "w" and c_1 == "u" and c1 not in "aiAY") or
                    (c == "y" and c_1 == "i" and c1 not in "auAY")):
                add(long_, i)
            elif c1 == "A" and c == "w" and c2 == "e":
                add(long_plain, i)
            else:
                add(c, i)
        elif c1 == "~":
            if c_1 == "a" or (c == "w" and c_1 in "iy") or (c == "y" and c_1 in "wu"):
                add(c, i)
                add(c, i)
                # the shadda belongs to this geminate
                out[-1].span = _union([out[-1].span, pad[i + 1][1]])
            else:
                add(long_plain, i)
                add(c, i)
                out[-1].span = _union([out[-1].span, pad[i + 1][1]])
        else:
            add(long_, i)
    elif c in "ui":
        add((c.upper() if emph else c), i)
    else:  # a, A, Y
        if c == "A" and c_1 in "wk" and c_2 == "b" and c1 == "l":
            add("a", i)
        elif c == "A" and c_1 in "ui":
            pass
        elif c == "A" and c_1 == "w" and c1 == "e":
            pass
        elif c in "AY" and c1 == "e":
            add("AA" if emph else "aa", i)
        else:
            if c == "a":
                add("A" if emph else "a", i)
            else:
                add("AA" if emph else "aa", i)


def _housekeeping(ph: list[Phone]) -> list[Phone]:
    """Merge duplicate vowels and w/y, as in the label conventions."""
    to_delete: list[int] = []
    prev = ""
    for i in range(len(ph)):
        letter = ph[i].sym
        if letter in ("aa", "uu", "ii", "AA", "UU", "II") and prev.lower() == letter[1:].lower():
            to_delete.append(i - 1)
            ph[i].sym = ph[i - 1].sym[0] + ph[i - 1].sym
            ph[i].span = _union([ph[i - 1].span, ph[i].span])
        if letter in ("u", "i") and prev.lower() == letter.lower() and i > 0:
            to_delete.append(i - 1)
            ph[i].sym = ph[i - 1].sym
            ph[i].span = _union([ph[i - 1].span, ph[i].span])
        if letter in ("y", "w") and prev == letter:
            ph[i - 1].sym = ph[i - 1].sym + ph[i - 1].sym
            ph[i - 1].span = _union([ph[i - 1].span, ph[i].span])
            to_delete.append(i)
        if letter == "a" and prev == letter:
            ph[i - 1].span = _union([ph[i - 1].span, ph[i].span])
            to_delete.append(i)
        prev = letter
    for i in sorted(set(to_delete), reverse=True):
        del ph[i]
    return ph


def phoneme_string(text: str, compat: str = "haraka") -> str:
    return phonetise(text, compat=compat).string()
