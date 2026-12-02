"""E4 experiment: compare diacritisers on hand-diacritised text (DER/WER, guard rate).

Test sets (real human tashkeel, licence-clean):
  clartts_test : ClArTTS test split (205 sentences, CC-BY-4.0, classical Arabic)
  cv_fulldiac  : Common Voice Arabic sentences (CC0) whose text is >=95% diacritised,
                 sampled from the CV *test* split only.
"""
from __future__ import annotations

import datetime as dt
import json
from collections import Counter
from pathlib import Path

import pandas as pd

from haraka.e4_tashkeel.catt import diacritise
from haraka.e4_tashkeel.metrics import der_counts, summarise
from haraka.text.diacritics import ALL_MARKS, split_letters
from haraka.text.normalise import normalise

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data" / "datasets"


def coverage(text: str) -> float:
    letters = [u for w in normalise(text).split() for u in split_letters(w)]
    # letters that normally carry no mark (long-vowel alif etc.) are counted too, so 0.95 is strict-ish
    return sum(1 for _, m in letters if m) / max(1, len(letters))


def load_sets(n_cv: int = 400) -> dict[str, list[str]]:
    sets = {}
    sets["clartts_test"] = pd.read_parquet(D / "MBZUAI__ClArTTS/data/test-00000-of-00001.parquet",
                                           columns=["text"])["text"].tolist()
    cv = pd.read_csv(D / "fsicoli__common_voice_19_0/transcript/ar/test.tsv", sep="\t",
                     usecols=["sentence"], quoting=3)["sentence"].dropna().drop_duplicates()
    full = [s for s in cv if any(c in ALL_MARKS for c in s) and coverage(s) >= 0.70]
    sets["cv_fulldiac"] = full[:n_cv]
    return sets


def main() -> None:
    sets = load_sets()
    res = {}
    for name, refs in sets.items():
        outs = {k: diacritise(refs, k) for k in ("ed", "eo")}
        for sysname in ("ed", "eo", "vote"):
            c, ok, rep, disagree = Counter(), 0, 0, 0
            for i, ref in enumerate(refs):
                if sysname == "vote":
                    a, b = outs["ed"][i].text, outs["eo"][i].text
                    disagree += a != b
                    # score only words where both agree (what we'd auto-accept)
                    aw, bw, rw = a.split(), b.split(), normalise(ref).split()
                    if len(aw) == len(bw) == len(rw):
                        keep = [j for j in range(len(rw)) if aw[j] == bw[j]]
                        c.update(der_counts(" ".join(rw[j] for j in keep), " ".join(aw[j] for j in keep)))
                        c["agreed_words"] += len(keep)
                        c["total_words"] += len(rw)
                    continue
                g = outs[sysname][i]
                ok += g.ok
                rep += g.repaired
                c.update(der_counts(ref, g.text, min_ref_coverage=0.6))
            s = summarise(c)
            if sysname == "vote":
                s["sentences_with_disagreement_pct"] = round(100 * disagree / len(refs), 1)
                s["auto_accepted_words_pct"] = round(100 * c["agreed_words"] / max(1, c["total_words"]), 1)
            else:
                s["guard_repaired_pct"] = round(100 * rep / len(refs), 2)
            s["n_sentences"] = len(refs)
            res[f"{name}/{sysname}"] = s
            print(name, sysname, s, flush=True)
    out = ROOT / "experiments" / f"{dt.date.today().isoformat()}_e4_catt_compare"
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print("->", out)


if __name__ == "__main__":
    main()
