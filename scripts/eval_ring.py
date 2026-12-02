"""Evaluate E11 (ring camera word pointing) on SIMULATED camera views.

    python -m scripts.eval_ring [--n 60] [--out experiments/<date>_e11_ring_sim]

No real ring-camera footage exists yet, so frames are rendered: real sentences (Common Voice
test sentences with human tashkeel, CC0), Noto Sans Arabic (OFL), at the 4 tashkeel ladder
levels, then a ring-camera-like crop around a target word (target just above the fingertip,
neighbouring words visible), random rotation, perspective, blur, lighting gradient and noise.
Measures: target word identified (top-1) per ladder level, OCR letter accuracy, latency.
SIMULATED: an engineering check of the pipeline, not a field result. Real footage is needed.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from haraka.e11_ring.pointer import RingPointer, letters, similarity
from haraka.text.diacritics import SHADDA, split_letters
from haraka.text.normalise import normalise

ROOT = Path(__file__).resolve().parents[1]
FONTS = [ROOT / "sim/fonts/NotoSansArabic-400.ttf", ROOT / "sim/fonts/NotoSansArabic-700.ttf"]


def at_level(word: str, level: int) -> str:
    """Ladder levels: 1 full tashkeel, 2 hard spots (shadda + last letter), 3 shadda only, 4 none."""
    if level == 1:
        return word
    units = split_letters(word)
    out = []
    for k, (c, m) in enumerate(units):
        keep = (level == 2 and (SHADDA in m or k == len(units) - 1)) or (level == 3 and SHADDA in m)
        out.append(c + (m if keep else ""))
    return "".join(out)


def render(words: list[str], target: int, rng: random.Random):
    """Render a line, crop like a ring camera (target word above the tip), degrade."""
    size = rng.choice([40, 48, 56, 64])
    font = ImageFont.truetype(str(rng.choice(FONTS)), size)
    line = " ".join(words)
    W = int(font.getlength(line, direction="rtl", language="ar")) + 200
    img = Image.new("L", (W, size * 4), 255)
    d = ImageDraw.Draw(img)
    d.text((W - 100, size), line, font=font, fill=0, anchor="ra", direction="rtl", language="ar")
    # x-span of the target word: measure the prefix (RTL: words before target are to the right)
    pre = " ".join(words[:target])
    x_end = W - 100 - (font.getlength(pre + " ", direction="rtl", language="ar") if target else 0)
    x_start = x_end - font.getlength(words[target], direction="rtl", language="ar")
    cx = (x_start + x_end) / 2 + rng.uniform(-0.2, 0.2) * (x_end - x_start)
    cw, ch = int(size * rng.uniform(7, 10)), int(size * 3.2)      # ring camera field of view
    top = int(size * rng.uniform(0.2, 0.6))
    left = int(cx - cw / 2)
    crop = Image.new("L", (cw, ch), 255)
    crop.paste(img.crop((left, top, left + cw, top + ch)), (0, 0))
    crop = crop.rotate(rng.uniform(-8, 8), resample=Image.BICUBIC, fillcolor=255)
    a = np.asarray(crop, dtype=float)
    a = a * np.linspace(rng.uniform(0.6, 1.0), rng.uniform(0.85, 1.0), a.shape[1])[None]   # lighting gradient
    a = a + np.random.default_rng(rng.randrange(1 << 30)).normal(0, rng.uniform(2, 10), a.shape)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(rng.uniform(0, 1.4)))
    tip = (0.5, 0.92)
    return np.asarray(out.convert("RGB")), tip


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=60, help="frames per ladder level")
    ap.add_argument("--out", default=f"experiments/{dt.date.today().isoformat()}_e11_ring_sim")
    a = ap.parse_args()
    rows = [json.loads(x) for x in (ROOT / "data/manifests/cv_test.jsonl").read_text(encoding="utf-8").splitlines()]
    sents = sorted({r["text"] for r in rows if r["diac_source"] == "human" and 4 <= len(r["text"].split()) <= 10})
    rp = RingPointer()
    rng = random.Random(0)
    res = {}
    for level in (1, 2, 3, 4):
        ok = n = 0
        lat, lsim, miss = [], [], 0
        for _ in range(a.n):
            page = normalise(rng.choice(sents)).split()
            t = rng.randrange(len(page))
            shown = [at_level(w, level) for w in page]
            frame, tip = render(shown, t, rng)
            rp.tip, rp.page_words, rp.last_index = tip, page, None
            t0 = time.time()
            hit = rp.point(frame)
            lat.append(time.time() - t0)
            n += 1
            if hit.ocr is None:
                miss += 1
                continue
            lsim.append(similarity(hit.ocr.text, page[t]))
            # correct if the identified page word has the same letters as the target (repeated words count)
            ok += hit.page_index is not None and letters(page[hit.page_index]) == letters(page[t])
        res[f"level_{level}"] = {"frames": n, "word_identified_pct": round(100 * ok / n, 1),
                                 "no_word_found_pct": round(100 * miss / n, 1),
                                 "ocr_letter_similarity": round(float(np.mean(lsim)) if lsim else 0.0, 3),
                                 "latency_s_median": round(float(np.median(lat)), 2)}
        print(level, res[f"level_{level}"], flush=True)
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps({"simulated": True, "n_sentences": len(sents), "results": res},
                                                 indent=2))
    print("wrote", out / "metrics.json")


if __name__ == "__main__":
    main()
