"""Simulation v2: the human's virtual children driving the REAL adaptive engine.

Reuses the child model, profiles and detectors of sim/harakat_sim.py, but:
  - the system side is haraka/e9_adapt (scheduler, mastery, decisions)
  - deterministic: no iteration over Python sets (results reproduce exactly)
  - compares referral rules (one vs two consecutive measurements) and mastery
    models (ratio vs BKT); detector parameters can be replaced by E1's measured
    per-feature recall and false-alarm rates (--detector-json).

    python sim/haraka_sim_v2.py [--runs 300] [--detector-json experiments/.../sim_detector.json]
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "sim"))

import harakat_sim as v1  # noqa: E402

from haraka.e9_adapt import mastery as M  # noqa: E402
from haraka.e9_adapt.config import FEATURES  # noqa: E402
from haraka.e9_adapt.decisions import Decision, decide  # noqa: E402
from haraka.e9_adapt.scheduler import Scheduler  # noqa: E402


class Child(v1.Child):
    def read(self, word, level):
        errors = {f for f in sorted(word) if self.rng.random() < self.feature_error_prob(f, level)}
        dialect = self.rng.random() < self.p.dialect_rate
        return errors, dialect

    def learn(self, word, level, true_errors, detected_errors):
        lr = self.p.learn_rate * v1.LEVEL_TRANSFER[level]
        for f in sorted(word):
            if f in true_errors and f in detected_errors:
                self.mastery[f] += lr * (1 - self.mastery[f])
            elif f not in true_errors:
                self.mastery[f] += lr * 0.25 * (1 - self.mastery[f])

    def forget(self):
        for f in FEATURES:
            self.mastery[f] -= v1.FORGET_PER_DAY * self.mastery[f]


def detect(det, rng, word, true_errors, dialect):
    found = {f for f in sorted(true_errors) if rng.random() < det.sensitivity[f]}
    fa = False
    if not true_errors and rng.random() < det.false_alarm:
        found.add(rng.choice(sorted(word)))
        fa = True
    if dialect and not det.dialect_aware and rng.random() < det.dialect_flag_rate:
        if not true_errors:
            fa = True
        found.add(rng.choice([f for f in ("similar", "haraka") if f in word] or ["haraka"]))
    return found, fa


def benchmark(child, det, bank, rng, level):
    idx = rng.sample(range(len(bank)), v1.BENCHMARK_WORDS)
    true_ok = seen_ok = 0
    for i in idx:
        err, dia = child.read(bank[i], level)
        found, _ = detect(det, rng, bank[i], err, dia)
        true_ok += not err
        seen_ok += not found
    return 100 * true_ok / v1.BENCHMARK_WORDS, 100 * seen_ok / v1.BENCHMARK_WORDS


def run_cycle(profile, det, seed, mastery="ratio"):
    rng = random.Random(seed)
    bank = v1.make_word_bank(rng)
    child = Child(profile, rng)
    sched, est = Scheduler(bank, rng), M.make(mastery)
    true_b, seen_b = [], []
    planned = done = fa = attempts = 0
    for day in range(v1.DAYS + 1):
        if day % v1.BENCHMARK_EVERY == 0:
            tb, sb = benchmark(child, det, bank, rng, 4)
            true_b.append(tb)
            seen_b.append(sb)
        if day == v1.DAYS:
            break
        if day % 7 in v1.SCHOOL_DAYS:
            planned += 1
            if rng.random() < profile.adherence:
                done += 1
                for i in sched.plan(day, est.weakest()):
                    word, lvl = bank[i], sched.states[i].level
                    err, dia = child.read(word, lvl)
                    found, f_a = detect(det, rng, word, err, dia)
                    attempts += 1
                    fa += f_a
                    for f in sorted(word):
                        est.observe(f, f in found)
                    child.learn(word, lvl, err, found)
                    sched.update(i, day, bool(found))
        child.forget()
    adh = done / planned
    return {"true": true_b, "seen": seen_b, "adherence": adh,
            "decision_one": decide(seen_b, adh, "one"), "decision_two": decide(seen_b, adh, "two"),
            "decision_avg2": decide(seen_b, adh, "avg2"),
            "fa_rate": fa / max(1, attempts)}


EXPECTED = {"sara": {Decision.PROGRESSING, Decision.REACHED_TARGET},
            "omar": {Decision.PROGRESSING, Decision.REACHED_TARGET},
            "layan": {Decision.REFER}, "yousef": {Decision.REACHED_TARGET},
            "maryam": {Decision.LOW_ADHERENCE}}


def summarise(runs, prof_key, rule):
    dec = Counter(r[f"decision_{rule}"] for r in runs)
    n = len(runs)
    ok = sum(dec[d] for d in EXPECTED[prof_key]) / n
    return {"decisions": {d.value: round(100 * c / n, 1) for d, c in dec.most_common()},
            "correct_decision_pct": round(100 * ok, 1),
            "true_gain": round(float(np.mean([r["true"][-1] - r["true"][0] for r in runs])), 1),
            "false_alerts_per_100w": round(100 * float(np.mean([r["fa_rate"] for r in runs])), 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=300)
    ap.add_argument("--detector-json", help="E1-measured detector: {sensitivity:{...}, false_alarm, dialect_aware}")
    ap.add_argument("--out", default=str(ROOT / "experiments" / "sim_v2"))
    a = ap.parse_args()
    dets = {k: v1.DETECTORS[k] for k in ("good", "weak", "no_dialect")}
    if a.detector_json:
        d = json.loads(Path(a.detector_json).read_text())
        dets["e1_measured"] = v1.Detector("E1 measured", d["sensitivity"], d["false_alarm"],
                                          d.get("dialect_aware", True))
    res = {}
    for dk, det in dets.items():
        for mk in ("ratio", "bkt"):
            for prof in v1.PROFILES:
                runs = [run_cycle(prof, det, 10_000 + r, mk) for r in range(a.runs)]
                for rule in ("one", "two", "avg2"):
                    res[f"{dk}|{mk}|{rule}|{prof.key}"] = summarise(runs, prof.key, rule)
            print(dk, mk, "done", flush=True)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    # compact table
    lines = ["| detector | mastery | rule | " + " | ".join(p.key for p in v1.PROFILES) + " | mean correct |",
             "|---|---|---|" + "---|" * (len(v1.PROFILES) + 1)]
    for dk in dets:
        for mk in ("ratio", "bkt"):
            for rule in ("one", "two", "avg2"):
                vals = [res[f"{dk}|{mk}|{rule}|{p.key}"]["correct_decision_pct"] for p in v1.PROFILES]
                lines.append(f"| {dk} | {mk} | {rule} | " + " | ".join(f"{v:.0f}%" for v in vals)
                             + f" | {np.mean(vals):.1f}% |")
    (out / "decisions_table.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
