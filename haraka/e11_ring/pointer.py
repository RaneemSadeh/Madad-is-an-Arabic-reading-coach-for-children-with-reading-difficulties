"""E11 ring camera: which word is the child pointing at?

The camera sits on a finger ring and looks along the finger at the page, so the fingertip
is at a fixed spot in every frame (`tip`, calibrated once per ring; default bottom-centre).
Pipeline per frame:
  1. Arabic OCR with word boxes (RapidOCR + PaddleOCR PP-OCRv5 mobile Arabic, Apache-2.0, ONNX, CPU).
  2. Pick the word box just above the fingertip (the finger points from below).
  3. Match the OCR'd letters to the words of the page Haraka gave the child (letters only:
     OCR reads undiacritised text reliably but not tashkeel). The page supplies the
     fully diacritised word, which goes to the phonetiser -> expected phones for E1.
     Reading order breaks ties: words just after the last matched word are preferred.
Without a page (free reading), the OCR'd word is returned undiacritised (E4 can add tashkeel).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import numpy as np

from haraka.text.normalise import normalise

_DIAC = re.compile(r"[ً-ْٰـ]")
_FOLD = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"})


def letters(word: str) -> str:
    """Letters only, with the spellings OCR confuses most folded together."""
    return re.sub(r"[^ء-ي]", "", _DIAC.sub("", word)).translate(_FOLD)


def similarity(a: str, b: str) -> float:
    """1 - normalised Levenshtein distance on folded letters."""
    a, b = letters(a), letters(b)
    if not a or not b:
        return 0.0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return 1 - prev[-1] / max(len(a), len(b))


@dataclass
class OcrWord:
    text: str                       # logical (reading) order
    box: tuple[float, float, float, float]   # x0, y0, x1, y1 in pixels
    score: float


@dataclass
class Hit:
    ocr: OcrWord | None
    page_index: int | None = None   # index into the page's words
    page_word: str | None = None    # diacritised word from the page
    match: float = 0.0
    candidates: list[OcrWord] = field(default_factory=list)


def pick_box(words: list[OcrWord], w: int, h: int, tip=(0.5, 0.92), max_dist=0.35) -> OcrWord | None:
    """Word box nearest to the fingertip, preferring boxes above it (the finger points up at the text)."""
    tx, ty = tip[0] * w, tip[1] * h
    best, best_d = None, float("inf")
    for o in words:
        x0, y0, x1, y1 = o.box
        dx = 0.0 if x0 <= tx <= x1 else min(abs(tx - x0), abs(tx - x1))
        dy = ty - y1 if y1 <= ty else (y1 - ty) * 3.0       # boxes below the tip are penalised
        d = (dx * dx + max(dy, 0) ** 2) ** 0.5 / max(w, h)
        if d < best_d:
            best, best_d = o, d
    return best if best_d <= max_dist else None


def match_page(ocr_text: str, page_words: list[str], last_index: int | None = None,
               min_match: float = 0.6) -> tuple[int | None, float]:
    """Best page word for the OCR'd letters; ties broken toward the next words in reading order."""
    best_i, best_s = None, -1.0
    for i, pw in enumerate(page_words):
        s = similarity(ocr_text, pw)
        if last_index is not None:
            gap = i - last_index
            s += 0.05 if gap in (0, 1, 2) else (0.02 if 0 < gap <= 6 else 0.0)
        if s > best_s:
            best_i, best_s = i, s
    raw = similarity(ocr_text, page_words[best_i]) if best_i is not None else 0.0
    return (best_i, raw) if raw >= min_match else (None, raw)


def _flatten(x):
    """RapidOCR word results are nested (lines -> words); a word is (text, score, quad)."""
    if not x:
        return
    if isinstance(x, (tuple, list)) and len(x) == 3 and isinstance(x[0], str):
        if x[0] and x[2] is not None:
            yield x
        return
    if isinstance(x, (tuple, list)):
        for y in x:
            yield from _flatten(y)


class RingPointer:
    def __init__(self, tip=(0.5, 0.92), page_text: str | None = None):
        from rapidocr import LangRec, ModelType, OCRVersion, RapidOCR
        self.ocr = RapidOCR(params={"Rec.lang_type": LangRec.ARABIC, "Rec.ocr_version": OCRVersion.PPOCRV5,
                                    "Rec.model_type": ModelType.MOBILE})
        self.tip = tip
        self.page_words = normalise(page_text).split() if page_text else []
        self.last_index: int | None = None

    def read_words(self, img: np.ndarray | str) -> tuple[list[OcrWord], int, int]:
        r = self.ocr(img, return_word_box=True)
        h, w = (r.img.shape[:2] if r.img is not None else (1, 1))
        out = []
        for txt, sc, quad in _flatten(r.word_results):
            q = np.asarray(quad, dtype=float)
            # word boxes come in visual (left-to-right) order with reversed letters
            out.append(OcrWord(txt[::-1], (q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max()), float(sc)))
        return out, w, h

    def point(self, img: np.ndarray | str) -> Hit:
        words, w, h = self.read_words(img)
        o = pick_box(words, w, h, self.tip)
        if o is None:
            return Hit(None, candidates=words)
        if not self.page_words:
            return Hit(o, candidates=words)
        i, s = match_page(o.text, self.page_words, self.last_index)
        if i is not None:
            self.last_index = i
        return Hit(o, i, self.page_words[i] if i is not None else None, s, words)
