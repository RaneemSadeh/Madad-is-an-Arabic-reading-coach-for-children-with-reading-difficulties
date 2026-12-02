"""Cache frozen XLS-R features on CPU so E1 heads can be trained without a GPU.

    python -m scripts.cache_feats [--hours-budget 1.8]

Feature = mean of encoder hidden states LAYERS (fp16, [T, 1024]) per clip, written to
data/feats/xlsr300m_l15-18/<id>.npy. Resumable (existing files are skipped), so it can run
in several chunks. Order: dev sample, test sample (+ every human-diacritised test clip),
then the training set in a shuffled order, so a partial cache is still a speaker-diverse subset.
The encoder is truncated after the last needed layer (faster).
"""
from __future__ import annotations

import argparse
import json
import random
import time
from pathlib import Path

import numpy as np
import torch

from haraka.e1_listen.models import make_encoder
from haraka.e1_listen.train import load_audio, read_manifest

ROOT = Path(__file__).resolve().parents[1]
LAYERS = (15, 16, 17, 18)            # hidden_states index (0 = CNN output after projection)
NAME = "xlsr300m_l15-18"
OUT = ROOT / "data" / "feats" / NAME
ENCODER = "data/models/facebook__wav2vec2-xls-r-300m"


def plan() -> list[dict]:
    dev = read_manifest("data/manifests/cv_dev.jsonl", {"max_duration": 20})
    dev = random.Random(0).sample(dev, min(800, len(dev)))
    test_all = read_manifest("data/manifests/cv_test.jsonl", {"max_duration": 15})
    test = random.Random(0).sample(test_all, min(1200, len(test_all)))
    ids = {r["id"] for r in test}
    test += [r for r in test_all if r.get("diac_source") == "human" and r["id"] not in ids]
    train = read_manifest("data/manifests/cv_train.jsonl", {"max_duration": 12.0})
    random.Random(0).shuffle(train)
    return dev + test + train


@torch.inference_mode()
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours-budget", type=float, default=1.8, help="stop after this many wall-clock hours")
    a = ap.parse_args()
    torch.set_num_threads(4)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "meta.json").write_text(json.dumps({"encoder": ENCODER, "layers": LAYERS, "reduce": "mean",
                                               "dtype": "float16", "frame_rate_hz": 50}, indent=1))
    enc = make_encoder(ENCODER).eval()
    enc.encoder.layers = enc.encoder.layers[:max(LAYERS)]
    todo = [r for r in plan() if not (OUT / f"{r['id']}.npy").exists()]
    print("to do:", len(todo), "clips", flush=True)
    t0, audio = time.time(), 0.0
    for i, r in enumerate(todo):
        w = torch.from_numpy(load_audio(r["audio"]))
        w = ((w - w.mean()) / (w.std() + 1e-7))[None]
        hs = enc(w, output_hidden_states=True).hidden_states
        f = torch.stack([hs[k][0] for k in LAYERS]).mean(0).to(torch.float16).numpy()
        tmp = OUT / f"{r['id']}.tmp.npy"
        np.save(tmp, f)
        tmp.replace(OUT / f"{r['id']}.npy")
        audio += r.get("duration") or 0
        if i % 500 == 0:
            el = time.time() - t0
            print(f"{i}/{len(todo)} clips, {audio / 3600:.2f} h audio, RTF {el / max(audio, 1):.3f}", flush=True)
        if time.time() - t0 > a.hours_budget * 3600:
            print("time budget reached; rerun to continue", flush=True)
            return
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
