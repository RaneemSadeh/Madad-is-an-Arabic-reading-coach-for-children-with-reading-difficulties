"""Second-pass labelling: what was ACTUALLY said (planned != performed).

    python scripts/label_cli.py --dir recordings/ [--labeller L1]

For every unlabelled take: plays the audio, shows the text and the planned
errors, and asks per word:  [enter] = as planned,  c = read correctly,
d = different (type the word as it was actually said, with tashkeel),
plus any extra unplanned error words. Writes `annotation` into the take JSON:
text_said (diacritised), annotation_phn (phonetised), per-word labels.
Mode A takes are labelled the same way (to catch real slips).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from haraka.text.normalise import normalise  # noqa: E402
from haraka.text.phonetiser import phonetise  # noqa: E402


def play(wav: Path) -> None:
    try:
        import sounddevice as sd
        import soundfile as sf
        audio, sr = sf.read(wav)
        sd.play(audio, sr)
        sd.wait()
    except Exception as e:  # noqa: BLE001
        print(f"  (could not play audio: {e}; open {wav} yourself)")


def label_take(meta: dict, wav: Path, labeller: str) -> dict:
    ref = meta["text"].split()
    planned = meta["text_planned"].split()
    said = list(ref)
    labels = ["correct"] * len(ref)
    print("=" * 60)
    print(meta["id"], "mode", meta["mode"])
    print("  text:    ", meta["text"])
    if meta["planned_errors"]:
        print("  planned: ", meta["text_planned"])
    while True:
        play(wav)
        if input("  replay? (r = replay, enter = continue) ").strip() != "r":
            break
    for e in meta["planned_errors"]:
        w = e["word"]
        a = input(f"  word {w + 1} planned '{planned[w]}' ({e['type']}): "
                  f"[enter]=as planned, c=correct, d=different: ").strip()
        if a == "c":
            labels[w] = "correct_despite_plan"
        elif a == "d":
            said[w] = normalise(input("    type what was said (with tashkeel): "))
            labels[w] = "different"
        else:
            said[w] = planned[w]
            labels[w] = "as_planned"
    while True:
        extra = input("  any OTHER word misread? number, or enter for none: ").strip()
        if not extra:
            break
        try:
            w = int(extra) - 1
            said[w] = normalise(input(f"    word {w + 1} '{ref[w]}' was said as: "))
            labels[w] = "unplanned_error"
        except (ValueError, IndexError):
            print("    invalid word number")
    text_said = " ".join(said)
    return {"text_said": text_said, "annotation_phn": phonetise(text_said).string(),
            "word_labels": labels, "labeller": labeller}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="recordings")
    ap.add_argument("--labeller", default="L1")
    a = ap.parse_args()
    for js in sorted(Path(a.dir).rglob("spk_*_*.json")):
        meta = json.loads(js.read_text(encoding="utf-8"))
        if meta.get("annotation_status") == "labelled":
            continue
        meta["annotation"] = label_take(meta, js.with_suffix(".wav"), a.labeller)
        meta["annotation_status"] = "labelled"
        js.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print("All takes labelled.")


if __name__ == "__main__":
    main()
