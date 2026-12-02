"""Volunteer recording tool (ADULT volunteers only, after signed consent).

    pip install sounddevice soundfile
    python scripts/record_cli.py --out recordings/ --texts data_texts/haraka_starter_texts.txt

For every session it asks for: consent confirmation, adult confirmation,
self-reported dialect, device. A random speaker ID is created; no name is stored.

Mode A: read the text correctly (in your natural accent).
Mode B: read with the planned errors shown (one or two words per sentence).

Each take is saved as <out>/<speaker>/<take_id>.wav (16 kHz mono) and
<take_id>.json with text, mode, planned errors, dialect, device, timestamp.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.make_synthetic_errors import DEFAULT_WEIGHTS, make  # noqa: E402

SR = 16000
DIALECTS = {"1": "gulf", "2": "levantine", "3": "egyptian", "4": "other"}
TYPE_HELP = {
    "HARAKA_SUB": "change the short vowel / غيّر الحركة",
    "SUKUN_ADD": "add a vowel where there is a sukun / أضف حركة مكان السكون",
    "SUKUN_DROP": "drop the vowel (read it with sukun) / اقرأ الحرف ساكنًا",
    "SHADDA_DROP": "do not double the letter / لا تشدّد الحرف",
    "SHADDA_ADD": "double the letter / شدّد الحرف",
    "DOTS": "read the other dotted letter / اقرأ الحرف المنقوط الآخر",
    "SIMILAR_SOUND": "read the similar-sounding letter / اقرأ الحرف المشابه في الصوت",
    "LONG_VOWEL": "change the vowel length / غيّر طول المدّ",
    "OMISSION": "skip this letter / احذف هذا الحرف",
}


def record(seconds_max: float = 30.0):
    import numpy as np
    import sounddevice as sd

    input("  ENTER to start recording, then ENTER again to stop ... ")
    frames = []

    def cb(indata, n, t, status):
        frames.append(indata.copy())

    with sd.InputStream(samplerate=SR, channels=1, dtype="float32", callback=cb):
        input("  ● recording ... ENTER to stop ")
    audio = np.concatenate(frames)[:, 0] if frames else np.zeros(0, dtype="float32")
    return audio[: int(seconds_max * SR)]


def ask(prompt: str, valid: set[str] | None = None) -> str:
    while True:
        a = input(prompt).strip()
        if valid is None or a in valid:
            return a


def main() -> None:
    import soundfile as sf

    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="recordings")
    ap.add_argument("--texts", default=str(ROOT / "data_texts" / "haraka_starter_texts.txt"))
    ap.add_argument("--n", type=int, default=20, help="sentences per session")
    ap.add_argument("--mode-b-share", type=float, default=0.5)
    ap.add_argument("--seed", type=int)
    a = ap.parse_args()

    print("Haraka volunteer recording — adults only.")
    if ask("Has this volunteer signed the consent form? (y/n) ", {"y", "n"}) != "y":
        sys.exit("Stop: consent is required before recording.")
    if ask("Is the volunteer 18 or older? (y/n) ", {"y", "n"}) != "y":
        sys.exit("Stop: Haraka records adult volunteers only.")
    dia = DIALECTS[ask("Home dialect: 1 Gulf/Kuwaiti  2 Levantine/Jordanian  3 Egyptian  4 other: ",
                       set(DIALECTS))]
    dia_note = input("Dialect details (optional, e.g. city): ").strip()
    device = input("Microphone/device (e.g. 'iPhone 13', 'laptop mic'): ").strip()
    spk = "spk_" + secrets.token_hex(4)
    out = Path(a.out) / spk
    out.mkdir(parents=True, exist_ok=True)
    (out / "speaker.json").write_text(json.dumps(
        {"speaker": spk, "dialect": dia, "dialect_note": dia_note, "device": device,
         "consent_confirmed": True, "adult_confirmed": True,
         "created": dt.datetime.now().isoformat(timespec="seconds")}, ensure_ascii=False, indent=2))
    rng = random.Random(a.seed)
    texts = [x.strip() for x in Path(a.texts).read_text(encoding="utf-8").splitlines() if x.strip()]
    rng.shuffle(texts)
    print(f"\nSpeaker ID: {spk}  (no names are stored)\n")
    for k, text in enumerate(texts[: a.n]):
        mode = "B" if rng.random() < a.mode_b_share else "A"
        item = make(text, rng, rng.randint(1, 2), DEFAULT_WEIGHTS) if mode == "B" else \
            {"text_ref": text, "text_aug": text, "errors": []}
        print("=" * 60)
        print(f"[{k + 1}/{a.n}] MODE {mode}: " + ("read correctly, in your natural accent" if mode == "A"
                                              else "read WITH the planned errors below"))
        print("\n    " + item["text_ref"] + "\n")
        if mode == "B":
            ws_ref, ws_aug = item["text_ref"].split(), item["text_aug"].split()
            for e in item["errors"]:
                print(f"  word {e['word'] + 1}: {ws_ref[e['word']]}  →  say: {ws_aug[e['word']]}"
                      f"   ({TYPE_HELP.get(e['type'], e['type'])})")
        while True:
            audio = record()
            if ask("  keep this take? (y = keep, r = redo) ", {"y", "r"}) == "y":
                break
        take = f"{spk}_{k:03d}_{mode}"
        sf.write(out / f"{take}.wav", audio, SR, subtype="PCM_16")
        meta = {"id": take, "speaker": spk, "dialect": dia, "mode": mode, "device": device,
                "text": item["text_ref"], "text_planned": item["text_aug"],
                "planned_errors": item["errors"], "duration": len(audio) / SR,
                "recorded": dt.datetime.now().isoformat(timespec="seconds"),
                "annotation_status": "unlabelled"}
        (out / f"{take}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
    print(f"\nDone. Files in {out}. Next: python scripts/label_cli.py --dir {a.out}")


if __name__ == "__main__":
    main()
