"""Common Voice Arabic (CC0) -> licence-clean E1 training manifests.

    python scripts/prepare_cv.py [--exclude-unknown-age] [--limit N]

- Speaker-disjoint: CV dev/test speakers are removed from the training pool;
  training pool = CV train + other (minus those speakers).
- No children's data: clips with age 'teens' (may include minors) are always
  dropped; with --exclude-unknown-age, clips without an age are dropped too.
- Labels: if the human sentence is >= 95% diacritised, the human marks are used
  (diac_source=human); otherwise CATT encoder-only (best on our E4 comparison),
  always behind the letter-preservation guard (diac_source=catt_eo). The
  encoder-decoder output is also computed: `catt_agree` = fraction of words on
  which ED and EO agree (a label-confidence signal used for filtering experiments).
- Phonemes from our phonetiser (haraka mode).
Writes data/manifests/cv_{train,dev,test}.jsonl (+ stats).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from haraka.e1_listen.vocab import IDX
from haraka.e4_tashkeel.catt import diacritise
from haraka.text.diacritics import split_letters
from haraka.text.normalise import normalise
from haraka.text.phonetiser import phonetise

ROOT = Path(__file__).resolve().parents[1]
CV = ROOT / "data" / "datasets" / "fsicoli__common_voice_19_0"
OUT = ROOT / "data" / "manifests"


def coverage(text: str) -> float:
    units = [u for w in normalise(text).split() for u in split_letters(w)]
    # letters that never take a mark in standard full tashkeel: long-vowel alif/alif maqsura
    countable = [(c, m) for c, m in units if c not in "اى"]
    return sum(1 for _, m in countable if m) / max(1, len(countable))


def load(split: str) -> pd.DataFrame:
    df = pd.read_csv(CV / "transcript" / "ar" / f"{split}.tsv", sep="\t", quoting=3, low_memory=False)
    df["cv_split"] = split
    return df


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exclude-unknown-age", action="store_true")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--no-ed", action="store_true", help="skip the slow encoder-decoder agreement pass")
    a = ap.parse_args()
    dur = pd.read_csv(CV / "transcript" / "ar" / "clip_durations.tsv", sep="\t")
    dur = dict(zip(dur["clip"], dur["duration[ms]"] / 1000))
    dev, test = load("dev"), load("test")
    held = set(dev.client_id) | set(test.client_id)
    pool = pd.concat([load("train"), load("other")])
    n0 = len(pool)
    pool = pool[~pool.client_id.isin(held)]
    parts = {"train": pool, "dev": dev, "test": test}
    stats = {"train_pool_before_speaker_filter": n0}
    OUT.mkdir(parents=True, exist_ok=True)
    for name, df in parts.items():
        df = df.dropna(subset=["sentence"])
        n_all = len(df)
        df = df[df.age.fillna("NA") != "teens"]
        if a.exclude_unknown_age:
            df = df[df.age.notna()]
        if a.limit:
            df = df.head(a.limit)
        sents = df.sentence.astype(str).tolist()
        uniq = sorted(set(sents))
        cov = {s: coverage(s) for s in uniq}
        need = [s for s in uniq if cov[s] < 0.95]
        eo = dict(zip(need, [g.text for g in diacritise(need, "eo")])) if need else {}
        ed = eo if a.no_ed else (dict(zip(need, [g.text for g in diacritise(need, "ed")])) if need else {})
        rows, hours, oov = [], 0.0, 0
        for r in df.itertuples():
            s = str(r.sentence)
            if cov[s] >= 0.95:
                text, src, agree = normalise(s), "human", 1.0
            else:
                text, src = eo[s], "catt_eo"
                ew, dw = eo[s].split(), ed[s].split()
                agree = sum(x == y for x, y in zip(ew, dw)) / max(1, len(ew))
            ph = phonetise(text)
            if not ph.phones:
                continue
            if any(p not in IDX for p in ph.symbols):   # never let an unknown phone reach training
                oov += 1
                continue
            d = dur.get(r.path, 0.0)
            hours += d / 3600
            rows.append({
                "id": r.path.rsplit(".", 1)[0], "speaker": r.client_id[:16], "audio": f"cv_ar/{r.cv_split}/{r.path}",
                "cv_split": r.cv_split, "duration": d, "text_orig": s, "text": text, "diac_source": src,
                "catt_agree": round(agree, 3), "phonemes": ph.string(),
                "age": None if pd.isna(r.age) else r.age, "accent": None if pd.isna(r.accents) else r.accents,
                "source": "common_voice_19_ar", "licence": "CC0-1.0",
            })
        (OUT / f"cv_{name}.jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in rows) + "\n",
                                             encoding="utf-8")
        stats[name] = {"clips_before_age_filter": n_all, "clips": len(rows), "dropped_unknown_phone": oov,
                       "hours": round(hours, 2),
                       "speakers": len({x["speaker"] for x in rows}),
                       "human_diac_pct": round(100 * sum(x["diac_source"] == "human" for x in rows)
                                               / max(1, len(rows)), 1),
                       "catt_full_agree_pct": round(100 * sum(x["catt_agree"] == 1.0 for x in rows)
                                                    / max(1, len(rows)), 1)}
        print(name, stats[name], flush=True)
    stats["exclude_unknown_age"] = a.exclude_unknown_age
    (OUT / "cv_stats.json").write_text(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
