"""Live ring-camera demo (E11): point at a word, see it identified, vowelled and turned into sounds.

    python -m scripts.ring_demo [--camera 0] [--page data_texts/demo_page.txt] [--tip 0.5,0.92]
    python -m scripts.ring_demo --image photo.jpg --page data_texts/demo_page.txt

Window: green box = word under the fingertip (red dot = calibrated fingertip position).
Bottom panel: OCR letters -> page word (with tashkeel) -> expected phones (what E1 listens for).
Keys: q quit, space freeze/unfreeze, c set fingertip to the mouse position (calibration).
Runs on CPU (~1.5 s per OCR pass); the last result stays on screen between passes.
"""
from __future__ import annotations

import argparse
import threading
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from haraka.e11_ring.pointer import RingPointer
from haraka.text.phonetiser import phonetise

ROOT = Path(__file__).resolve().parents[1]
FONT = ImageFont.truetype(str(ROOT / "sim/fonts/NotoSansArabic-700.ttf"), 30)
LATIN = ImageFont.load_default(size=20)


def panel(frame: np.ndarray, hit, tip) -> np.ndarray:
    h, w = frame.shape[:2]
    out = frame.copy()
    if hit and hit.ocr:
        x0, y0, x1, y1 = map(int, hit.ocr.box)
        cv2.rectangle(out, (x0, y0), (x1, y1), (0, 200, 0), 3)
    cv2.circle(out, (int(tip[0] * w), int(tip[1] * h)), 8, (0, 0, 255), -1)
    bar = Image.new("RGB", (w, 130), (25, 25, 25))
    d = ImageDraw.Draw(bar)
    if hit and hit.ocr:
        word = hit.page_word or hit.ocr.text
        phones = phonetise(word).string() if word else ""
        d.text((w - 10, 6), word, font=FONT, fill=(255, 255, 255), anchor="ra", direction="rtl", language="ar")
        d.text((10, 14), "word on the page:", font=LATIN, fill=(200, 200, 200))
        d.text((w - 10, 50), hit.ocr.text, font=FONT.font_variant(size=24), fill=(170, 170, 170), anchor="ra",
               direction="rtl", language="ar")
        d.text((10, 56), f"camera read (match {hit.match:.2f}):", font=LATIN, fill=(170, 170, 170))
        d.text((10, 98), f"sounds E1 listens for: {phones}", font=LATIN, fill=(120, 220, 120))
    else:
        d.text((10, 50), "no word above the fingertip", font=LATIN, fill=(220, 120, 120))
    return np.vstack([out, cv2.cvtColor(np.asarray(bar), cv2.COLOR_RGB2BGR)])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--camera", type=int, default=0)
    ap.add_argument("--image")
    ap.add_argument("--page", help="text file with the (diacritised) page the child is reading")
    ap.add_argument("--tip", default="0.5,0.92")
    a = ap.parse_args()
    tip = tuple(float(v) for v in a.tip.split(","))
    page = Path(a.page).read_text(encoding="utf-8") if a.page else None
    rp = RingPointer(tip=tip, page_text=page)

    if a.image:
        img = cv2.imread(a.image)
        hit = rp.point(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        print("OCR:", hit.ocr.text if hit.ocr else None, "| page word:", hit.page_word,
              "| phones:", phonetise(hit.page_word).string() if hit.page_word else "")
        cv2.imwrite("ring_demo_out.png", panel(img, hit, tip))
        print("wrote ring_demo_out.png")
        return

    cap = cv2.VideoCapture(a.camera)
    state = {"frame": None, "hit": None, "busy": False, "frozen": False, "mouse": (0, 0)}

    def worker(f):
        state["hit"] = rp.point(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
        state["busy"] = False

    def on_mouse(ev, x, y, *_):
        state["mouse"] = (x, y)

    cv2.namedWindow("Haraka ring")
    cv2.setMouseCallback("Haraka ring", on_mouse)
    while True:
        if not state["frozen"]:
            ok, f = cap.read()
            if not ok:
                time.sleep(0.05)
                continue
            state["frame"] = f
            if not state["busy"]:
                state["busy"] = True
                threading.Thread(target=worker, args=(f.copy(),), daemon=True).start()
        cv2.imshow("Haraka ring", panel(state["frame"], state["hit"], rp.tip))
        k = cv2.waitKey(30) & 0xFF
        if k == ord("q"):
            break
        if k == ord(" "):
            state["frozen"] = not state["frozen"]
        if k == ord("c") and state["frame"] is not None:
            h, w = state["frame"].shape[:2]
            rp.tip = (state["mouse"][0] / w, min(state["mouse"][1] / h, 1.0))
            print("fingertip set to", rp.tip)
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
