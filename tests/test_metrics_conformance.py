"""Our IQRA metrics must equal the official IqraEval scorer.

Runs only when HARAKA_IQRA_EVAL_REPO points at a clone of
https://github.com/Iqra-Eval/interspeech_IqraEval (test-only; that code has no
licence file, so it is never vendored or shipped).
"""
import os
import random
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

from eval.metrics import iqra_counts, iqra_summary
from haraka.text.phonetiser import PHONES

REPO = os.environ.get("HARAKA_IQRA_EVAL_REPO")
pytestmark = pytest.mark.skipif(not REPO, reason="set HARAKA_IQRA_EVAL_REPO to run")


def _mutate(seq, rng, p):
    out = []
    for x in seq:
        r = rng.random()
        if r < p / 3:
            continue
        if r < 2 * p / 3:
            out.append(rng.choice(PHONES))
        elif r < p:
            out += [x, rng.choice(PHONES)]
        else:
            out.append(x)
    return out


def test_matches_official_scorer(tmp_path: Path):
    sys.path.insert(0, str(Path(REPO) / "mdd_eval"))
    from align_data import get_align  # official

    rng = random.Random(1)
    total = Counter()
    files = {k: open(tmp_path / k, "w") for k in ["ref_our_detail", "ref_human_detail", "human_our_detail"]}
    for n in range(400):
        canon = [rng.choice(PHONES[:40] + ["a", "i", "u", "aa"]) for _ in range(rng.randint(5, 30))]
        human = _mutate(canon, rng, 0.15)
        pred = _mutate(human, rng, 0.15) if n % 3 else list(canon)
        k = f"utt{n:04d}"
        files["ref_our_detail"].write("\n".join(get_align(k, canon, pred)) + "\n")
        files["ref_human_detail"].write("\n".join(get_align(k, canon, human)) + "\n")
        files["human_our_detail"].write("\n".join(get_align(k, human, pred)) + "\n")
        total.update(iqra_counts(canon, human, pred))
    for f in files.values():
        f.close()
    out = subprocess.run(
        [sys.executable, "-I", str(Path(REPO) / "mdd_eval" / "ins_del_cor_sub_analysis.py"),
         "--align-folder", str(tmp_path) + "/"], capture_output=True, text=True, check=True).stdout
    official = {m.group(1): float(m.group(2)) for m in
                re.finditer(r"^([A-Za-z0-9 \-]+?):\s+([0-9.]+)", out, re.M)}
    ours = iqra_summary(total)
    assert ours["recall"] == pytest.approx(official["Recall"], abs=1e-4)
    assert ours["precision"] == pytest.approx(official["Precision"], abs=1e-4)
    assert ours["f1"] == pytest.approx(official["f1-score"], abs=1e-4)
    assert ours["frr"] == pytest.approx(official["False Rejection Rate"], abs=1e-4)
    assert ours["correct_diagnosis"] == pytest.approx(official["Correct Diagnosis"], abs=1e-4)
