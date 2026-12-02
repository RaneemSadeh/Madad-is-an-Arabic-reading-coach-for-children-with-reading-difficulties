"""Speaker-disjoint splits of the volunteer recordings (brief §5.2).

    python scripts/make_volunteer_splits.py --dir recordings/ [--test 0.3 --dev 0.2 --seed 13]

Per dialect group, speakers are shuffled with a fixed seed and assigned:
>= test share -> test_volunteer, then dev share -> dev_volunteer, rest -> train.
Writes eval/testsets/{train,dev,test}_volunteer.jsonl, correct_dialect.jsonl
(Mode-A takes of TEST speakers, labelled correct) and child_proxy is derived
later by augmentation. Also writes data/SPLITS.md. Only labelled takes are used.
The split is frozen: re-running with new speakers keeps old assignments
(stored in eval/testsets/volunteer_speakers.json).
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def assign(speakers_by_dialect: dict[str, list[str]], frozen: dict[str, str],
           test: float, dev: float, seed: int) -> dict[str, str]:
    out = dict(frozen)
    for dia, spks in sorted(speakers_by_dialect.items()):
        new = sorted(s for s in spks if s not in out)
        random.Random(f"{seed}-{dia}").shuffle(new)
        cur = [s for s in spks if s in out]
        n = len(spks)
        need_test = max(0, math.ceil(test * n) - sum(out[s] == "test" for s in cur))
        need_dev = max(0, math.ceil(dev * n) - sum(out[s] == "dev" for s in cur))
        for s in new:
            if need_test > 0:
                out[s], need_test = "test", need_test - 1
            elif need_dev > 0:
                out[s], need_dev = "dev", need_dev - 1
            else:
                out[s] = "train"
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="recordings")
    ap.add_argument("--test", type=float, default=0.3)
    ap.add_argument("--dev", type=float, default=0.2)
    ap.add_argument("--seed", type=int, default=13)
    a = ap.parse_args()
    takes = []
    for js in sorted(Path(a.dir).rglob("spk_*_*.json")):
        m = json.loads(js.read_text(encoding="utf-8"))
        if m.get("annotation_status") != "labelled":
            continue
        m["audio"] = str(js.with_suffix(".wav"))
        takes.append(m)
    by_dia = defaultdict(set)
    for t in takes:
        by_dia[t["dialect"]].add(t["speaker"])
    frozen_p = ROOT / "eval" / "testsets" / "volunteer_speakers.json"
    frozen = json.loads(frozen_p.read_text()) if frozen_p.exists() else {}
    split = assign({d: sorted(s) for d, s in by_dia.items()}, frozen, a.test, a.dev, a.seed)
    frozen_p.write_text(json.dumps(split, indent=2, sort_keys=True))
    sets = defaultdict(list)
    for t in takes:
        item = {"id": t["id"], "speaker": t["speaker"], "dialect": t["dialect"], "audio": t["audio"],
                "text": t["text"], "annotation_phn": t["annotation"]["annotation_phn"],
                "mode": t["mode"], "duration": t.get("duration"), "source": "volunteer"}
        s = split[t["speaker"]]
        sets[f"{s}_volunteer"].append(item)
        if s == "test" and t["mode"] == "A" and all(
                lab == "correct" for lab in t["annotation"]["word_labels"]):
            sets["correct_dialect"].append(item)
    for name, items in sets.items():
        (ROOT / "eval" / "testsets" / f"{name}.jsonl").write_text(
            "\n".join(json.dumps(x, ensure_ascii=False) for x in items) + "\n", encoding="utf-8")
    lines = ["# Volunteer splits (speaker-disjoint, frozen)\n", "| dialect | train | dev | test |",
             "|---|---|---|---|"]
    for d in sorted(by_dia):
        c = {k: sum(split[s] == k for s in by_dia[d]) for k in ("train", "dev", "test")}
        lines.append(f"| {d} | {c['train']} | {c['dev']} | {c['test']} |")
    lines.append("\n`test_volunteer` is evaluated ONCE per final candidate (freeze rule, brief §9).")
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "SPLITS.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
