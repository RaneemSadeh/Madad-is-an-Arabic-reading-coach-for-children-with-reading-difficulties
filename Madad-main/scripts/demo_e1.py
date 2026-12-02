"""Listening demo (E1): a recording + the text it should be -> which words look misread.

    python -m scripts.demo_e1 <run_dir> --audio reading.wav --text "ذَهَبَ الْوَلَدُ إِلَى الْمَدْرَسَةِ"
    python -m scripts.demo_e1 <run_dir> --cv-test 5        # 5 random unseen Common Voice test clips

Prints, per word: expected sounds, what the model heard (free decoding), and the verdict per
sound (error type + confidence margin) from the chosen scorer (S2, tau 4; or S4). Indicators only, never a verdict
about the child. For the demo video: a short adult recording read correctly, then the same text
read with one deliberate vowel error.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from haraka.e1_listen.decode_constrained import ErrorGraphDecoder, free_decode
from haraka.e1_listen.gop import gop_forced
from haraka.e1_listen.systems import E1System
from haraka.taxonomy import ARABIC_LABEL, ErrorType
from haraka.text.phonetiser import phonetise

ROOT = Path(__file__).resolve().parents[1]


def card(words: list[str], verdicts: list[str | None], path: str) -> None:
    """Result card for the video: green = read as written, red = check this word (+ error type)."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(str(ROOT / "sim/fonts/NotoSansArabic-700.ttf"), 54)
    g = ImageFont.truetype(str(ROOT / "sim/fonts/NotoSansArabic-400.ttf"), 28)
    widths = [f.getlength(w, direction="rtl", language="ar") + 40 for w in words]
    W, x = int(sum(widths)) + 80, None
    img = Image.new("RGB", (max(W, 700), 230), (250, 248, 242))
    d = ImageDraw.Draw(img)
    x = img.width - 40
    for w, wd, v in zip(words, widths, verdicts):
        col = (30, 140, 60) if v is None else (200, 40, 40)
        d.text((x, 50), w, font=f, fill=col, anchor="ra", direction="rtl", language="ar")
        if v:
            d.text((x - wd / 2 + 20, 150), v, font=g, fill=col, anchor="ma", direction="rtl", language="ar")
        x -= wd
    img.save(path)


def show(sysm: E1System, item: dict, text: str, scale: float, png: str | None = None, scorer: str = "s2",
         tau: float = 4.0) -> None:
    ph = phonetise(text)
    canon, word_of = ph.symbols, [p.word for p in ph.phones]
    lp = sysm.logp(item)
    heard = free_decode(lp)
    res = (gop_forced(lp, canon, tau) if scorer == "s2"
           else ErrorGraphDecoder(penalty_scale=scale).decode(lp, canon, word_of, with_margins=True))
    words = ph.text.split()
    print(f"\nالنص: {text}\nheard (free decoding): {' '.join(heard)}")
    verdicts: list[str | None] = []
    for wi, w in enumerate(words):
        slots = [s for s in res.slots if word_of[s.k] == wi]
        errs = [s for s in slots if s.type not in (None, ErrorType.DIALECT_OK)]
        exp = " ".join(canon[s.k] for s in slots)
        if errs:
            why = "; ".join(f"{ARABIC_LABEL.get(s.type, s.type)}: {s.expected}->{s.said or '∅'} (margin {s.margin:.1f})"
                            for s in errs)
            print(f"  ✗ {w:<14} [{exp}]  {why}")
            verdicts.append("، ".join(dict.fromkeys(ARABIC_LABEL.get(s.type, str(s.type)) for s in errs)))
        else:
            print(f"  ✓ {w:<14} [{exp}]")
            verdicts.append(None)
    if png:
        card(words, verdicts, png)
        print("card:", png)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--audio")
    ap.add_argument("--text")
    ap.add_argument("--cv-test", type=int, default=0)
    ap.add_argument("--scorer", default="s2", choices=["s2", "s4"],
                    help="s2 = forced-alignment GOP (chosen: best F1 within 5 false alerts/100 words)")
    ap.add_argument("--tau", type=float, default=4.0, help="S2 threshold")
    ap.add_argument("--scale", type=float, default=2.0, help="S4 penalty scale (higher = fewer flags)")
    ap.add_argument("--png", help="also save a result card image (for the video)")
    a = ap.parse_args()
    sysm = E1System(a.run_dir)
    if a.audio:
        item = {"id": f"demo:{a.audio}", "audio": str(Path(a.audio).resolve())}
        show(sysm, item, a.text, a.scale, a.png, a.scorer, a.tau)
    rows = [json.loads(x) for x in (ROOT / "data/manifests/cv_test.jsonl").read_text(encoding="utf-8").splitlines()]
    rows = [r for r in rows if r["diac_source"] == "human"]
    for r in random.Random(1).sample(rows, a.cv_test):
        show(sysm, r, r["text"], a.scale, None, a.scorer, a.tau)


if __name__ == "__main__":
    main()
