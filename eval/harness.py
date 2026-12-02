"""THE Haraka benchmark runner (brief §6).

    python -m eval.harness --system <spec> --testset <name|path.jsonl> [--run-id ID]
                           [--mode fluency|strict_msa] [--boot 1000]

Writes experiments/<run_id>/eval/<testset>/{metrics.json, confusions.csv,
details.tsv}. Manifest items (JSONL, paths only, never audio in git):

    {"id", "speaker", "dialect", "audio", "text",
     "annotation_phn"?,   # what was actually said; absent = read correctly
     "canonical_phn"?,    # override; else phonetised from text
     "source", "reportable"?}

Test sets built from synthetic audio/labels must set "reportable": false;
the harness propagates that flag into metrics.json and RESULTS tables refuse
non-reportable numbers.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import subprocess
import time
from collections import Counter
from pathlib import Path

from eval.metrics import Utterance, evaluate
from eval.systems import System, load_system
from haraka.e3_dialect.guard import normalise_observed
from haraka.text.alignment import EPS, align
from haraka.text.diacritics import TANWIN
from haraka.text.phonetiser import phonetise

ROOT = Path(__file__).resolve().parents[1]
TESTSETS = ROOT / "eval" / "testsets"
NON_REPORTABLE = {"synthetic_dev", "toy"}


def load_manifest(name_or_path: str) -> tuple[str, list[dict]]:
    p = Path(name_or_path)
    if not p.exists():
        p = TESTSETS / f"{name_or_path}.jsonl"
    items = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
    return p.stem, items


def expected(item: dict, compat: str = "haraka") -> tuple[list[str], list[int], list[bool]]:
    """Canonical phones, word index per phone, tanwin flag per phone."""
    ph = phonetise(item["text"], compat=compat)
    if item.get("canonical_phn"):
        canon = item["canonical_phn"].split()
        if canon != ph.symbols:  # override: re-map word indices by alignment
            a1, a2 = align(ph.symbols, canon)
            word_of, tan, k = [], [], -1
            last_w = 0
            for x, y in zip(a1, a2):
                if x != EPS:
                    k += 1
                    last_w = ph.phones[k].word
                if y != EPS:
                    word_of.append(last_w)
                    tan.append(x != EPS and _is_tanwin(ph, k))
            return canon, word_of, tan
    word_of = [p.word for p in ph.phones]
    tan = [_is_tanwin(ph, i) for i in range(len(ph.phones))]
    return ph.symbols, word_of, tan


def _is_tanwin(ph, i: int) -> bool:
    s, e = ph.phones[i].span
    return any(c in TANWIN for c in ph.text[s:e + 1])


def run(system: System, testset: str, run_id: str | None = None, mode: str = "fluency",
        n_boot: int = 1000, out_root: Path | None = None, compat: str = "haraka",
        write: bool = True) -> dict:
    name, items = load_manifest(testset)
    utts: list[Utterance] = []
    latencies = []
    audio_sec = 0.0
    for it in items:
        canon, word_of, tan = expected(it, compat)
        ann = it["annotation_phn"].split() if it.get("annotation_phn") else list(canon)
        it["_annotation"] = ann
        t0 = time.perf_counter()
        it["_word_of"] = word_of
        pred = system.predict(it, canon)
        latencies.append(time.perf_counter() - t0)
        audio_sec += float(it.get("duration", 0.0))
        dia = it.get("dialect", "unknown")
        # E3: accepted dialect variants are not errors (both in truth and prediction)
        ann_n, _ = normalise_observed(canon, ann, mode, dia)
        pred_n, _ = normalise_observed(canon, pred, mode, dia)
        utts.append(Utterance(id=it["id"], speaker=it.get("speaker", it["id"]),
                              canonical=canon, annotation=ann_n, prediction=pred_n,
                              dialect=dia, word_of=word_of, tanwin=tan))
    res = evaluate(utts, n_boot=n_boot)
    reportable = name not in NON_REPORTABLE and all(it.get("reportable", True) for it in items)
    res.update({
        "system": system.name, "testset": name, "mode": mode, "phonetiser": compat,
        "reportable": reportable,
        "latency_total_s": sum(latencies),
        "rtf": (sum(latencies) / audio_sec) if audio_sec else None,
        "timestamp": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
        "git_commit": _git_commit(),
    })
    if write:
        run_id = run_id or f"{dt.date.today().isoformat()}_eval_{system.name}"
        run_id = re.sub(r"[^A-Za-z0-9_.-]", "_", run_id)
        out = (out_root or ROOT / "experiments") / run_id / "eval" / name
        out.mkdir(parents=True, exist_ok=True)
        (out / "metrics.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
        _write_confusions(utts, out / "confusions.csv")
        _write_details(utts, out / "details.tsv")
        res["_out_dir"] = str(out)
    return res


def _write_confusions(utts: list[Utterance], path: Path) -> None:
    conf: Counter = Counter()
    for u in utts:
        a_c, a_p = align(u.annotation, u.prediction)
        for x, y in zip(a_c, a_p):
            if x != y:
                conf[(x, y)] += 1
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["said", "predicted", "count"])
        for (x, y), n in conf.most_common():
            w.writerow([x, y, n])


def _write_details(utts: list[Utterance], path: Path) -> None:
    with path.open("w", encoding="utf-8") as f:
        f.write("id\tspeaker\tdialect\tcanonical\tannotation\tprediction\n")
        for u in utts:
            f.write("\t".join([u.id, u.speaker, u.dialect, " ".join(u.canonical),
                               " ".join(u.annotation), " ".join(u.prediction)]) + "\n")


def _git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                       stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return "uncommitted"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--system", required=True)
    ap.add_argument("--testset", required=True)
    ap.add_argument("--run-id")
    ap.add_argument("--mode", default="fluency", choices=["fluency", "strict_msa"])
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--phonetiser", default="haraka", choices=["haraka", "iqra"])
    a = ap.parse_args()
    res = run(load_system(a.system), a.testset, a.run_id, a.mode, a.boot, compat=a.phonetiser)
    keys = ["f1", "precision", "recall", "frr", "far", "correct_diagnosis", "per", "word_f1",
            "false_alerts_per_100w", "max_dialect_false_alerts_per_100w", "selection_score"]
    print(json.dumps({k: res[k] for k in keys} | {"reportable": res["reportable"],
                                                  "out": res.get("_out_dir")}, indent=2))


if __name__ == "__main__":
    main()
