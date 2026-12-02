"""Evaluate a trained E1 model on real, unseen Common Voice speakers.

    python -m scripts.eval_e1_cv <run_dir> [--n 1500]

1. PER (free decoding) on the CV *test* split (speakers never seen in training),
   with a 95% bootstrap CI over speakers.
3. CONTROLLED-ERROR test (real audio, simulated errors on the TEXT side): on the same
   correctly-read clips we change one sound in the EXPECTED text (scripts/make_synthetic_errors,
   2 variants per clip, fixed seed). The audio then disagrees with the expected text exactly at
   that spot, which is what a reading error looks like to a scorer. Gives recall/precision per
   error type on real voices. Labelled "controlled" everywhere: it does not replace real child
   or volunteer errors.
2. False-alarm PROXY for every scorer (S1-S4, several thresholds): on test clips
   whose text is human-diacritised, we assume the reader read it as written and
   count flags (FRR, false alerts per 100 words). Readers can slip, so this
   over-estimates false alarms; it is labelled "proxy" in every output.
Writes <run_dir>/eval_cv_test.json
"""
from __future__ import annotations

import argparse
import json
import random
import time
from collections import Counter
from pathlib import Path

from eval.metrics import Utterance, evaluate
from haraka.e1_listen.decode_constrained import ErrorGraphDecoder, free_decode
from haraka.e1_listen.gop import gop_ctc_free, gop_forced
from haraka.e1_listen.systems import E1System
from haraka.e1_listen.train import read_manifest
from haraka.text.alignment import align, ops
from haraka.text.phonetiser import phonetise
from scripts.make_synthetic_errors import DEFAULT_WEIGHTS, make

ROOT = Path(__file__).resolve().parents[1]


def _r(x, nd=4):
    return None if x is None else round(x, nd)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--n", type=int, default=1500)
    ap.add_argument("--manifest", default="data/manifests/cv_test.jsonl")
    a = ap.parse_args()
    sysm = E1System(a.run_dir)
    rows = read_manifest(a.manifest, {"max_duration": 15})
    # random sample for PER, plus EVERY human-diacritised clip (only ~2% of test) for the false-alarm proxy
    picked = random.Random(0).sample(rows, min(a.n, len(rows)))
    ids = {r["id"] for r in picked}
    picked += [r for r in rows if r.get("diac_source") == "human" and r["id"] not in ids]
    rows = picked
    t0 = time.time()
    audio_s = 0.0
    lps = {}
    for r in rows:
        lps[r["id"]] = sysm.logp(r)
        audio_s += r.get("duration") or 0
    infer_s = time.time() - t0
    # 1) PER with speaker bootstrap
    per_spk: dict[str, Counter] = {}
    for r in rows:
        ref = r["phonemes"].split()
        hyp = free_decode(lps[r["id"]])
        c = per_spk.setdefault(r["speaker"], Counter())
        c["e"] += sum(o != "C" for o in ops(*align(ref, hyp)))
        c["n"] += len(ref)
    tot = sum(per_spk.values(), Counter())
    rng = random.Random(0)
    spk = sorted(per_spk)
    boots = []
    for _ in range(1000):
        s = Counter()
        for _ in spk:
            s.update(per_spk[rng.choice(spk)])
        boots.append(s["e"] / s["n"])
    boots.sort()
    out = {"run": a.run_dir, "n_utts": len(rows), "n_speakers": len(spk), "audio_hours": round(audio_s / 3600, 2),
           "per": round(tot["e"] / tot["n"], 4), "per_ci95": [round(boots[25], 4), round(boots[974], 4)],
           "rtf": round(infer_s / max(1, audio_s), 3)}
    print("PER", out["per"], out["per_ci95"], flush=True)
    # 2) false-alarm proxy on human-diacritised clips
    hum = [r for r in rows if r.get("diac_source") == "human"]
    def s2(t):
        return lambda lp, c, w: gop_forced(lp, c, t).prediction

    def s3(t):
        return lambda lp, c, w: gop_ctc_free(lp, c, t).prediction

    def s4(x):
        return lambda lp, c, w: ErrorGraphDecoder(penalty_scale=x).decode(lp, c, w, with_margins=False).prediction

    scorers = {"S1_free": lambda lp, c, w: free_decode(lp)}
    scorers.update({f"S2_gop_tau{t}": s2(t) for t in (1, 2, 4)})
    scorers.update({f"S3_ctcgop_tau{t}": s3(t) for t in (1, 2, 4)})
    scorers.update({f"S4_graph_x{x}": s4(x) for x in (0.5, 1, 2)})
    fa = {}
    for name, fn in scorers.items():
        utts = []
        for r in hum:
            ph = phonetise(r["text"])
            canon, word_of = ph.symbols, [p.word for p in ph.phones]
            pred = fn(lps[r["id"]], canon, word_of)
            utts.append(Utterance(r["id"], r["speaker"], canon, list(canon), pred, word_of=word_of))
        m = evaluate(utts, n_boot=300)
        fa[name] = {"frr_proxy": round(m["frr"], 4),
                    "false_alerts_per_100w_proxy": round(m["false_alerts_per_100w"], 2),
                    "ci95_false_alerts": [round(x, 2) for x in m["ci95"].get("false_alerts_per_100w", [0, 0])]}
        print(name, fa[name], flush=True)
    # 3) controlled errors: expected text altered, audio unchanged
    rng = random.Random(0)
    ctrl = []
    for r in hum:
        for v in range(2):
            m = make(r["text"], rng, 1, DEFAULT_WEIGHTS)
            if not m["errors"] or m["canonical_phn"] == m["annotation_phn"]:
                continue
            ph = phonetise(m["text_aug"])
            ctrl.append((r, f"{r['id']}#{v}", ph.symbols, [p.word for p in ph.phones], m["canonical_phn"].split()))
    ce = {}
    for name, fn in scorers.items():
        utts = [Utterance(cid, r["speaker"], canon, said, fn(lps[r["id"]], canon, w), word_of=w)
                for r, cid, canon, w, said in ctrl]
        m = evaluate(utts, n_boot=300)
        ce[name] = {k: _r(m[k]) for k in ("precision", "recall", "f1", "word_recall", "word_precision",
                                                 "frr", "false_alerts_per_100w")}
        ce[name]["ci95_f1"] = [round(x, 4) for x in m["ci95"].get("f1", [0, 0])]
        ce[name]["per_type_recall"] = {t: _r(v["recall"]) for t, v in m["per_type"].items()}
        print("controlled", name, {k: ce[name][k] for k in ("precision", "recall", "f1")}, flush=True)
    out["controlled_errors"] = {"n_utts": len(ctrl), "note": "real audio; one sound changed in the expected text",
                                "scorers": ce}
    out["false_alarm_proxy"] = {"n_utts": len(hum), "n_speakers": len({r["speaker"] for r in hum}),
                                "note": "assumes readers read the human-diacritised text exactly; upper bound",
                                "scorers": fa}
    Path(a.run_dir, "eval_cv_test.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
