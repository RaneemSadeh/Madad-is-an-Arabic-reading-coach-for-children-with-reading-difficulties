"""Train an E1 head on cached frozen-encoder features (CPU is enough).

    python -m haraka.e1_listen.train_cached configs/e1_cpu_cached_tcn.yaml [--fresh]

Same outputs as train.py (experiments/<date>_e1_<name>/: config.yaml, git_commit.txt,
data_manifest.json, train_log.jsonl, best.pt by dev PER, last.pt, metrics.json, notes.md).
Only clips whose features exist are used, and the counts/hours actually used are recorded.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import random
import subprocess
import time
from pathlib import Path

import numpy as np
import torch
import yaml

from haraka.e1_listen.cached import HeadModel, feat_dir
from haraka.e1_listen.decode_constrained import free_decode
from haraka.e1_listen.train import batches_by_duration, read_manifest
from haraka.e1_listen.vocab import IDX
from haraka.text.alignment import align, ops

ROOT = Path(__file__).resolve().parents[2]


class _DS(torch.utils.data.Dataset):
    def __init__(self, rows, batches, fdir):
        self.rows, self.batches, self.fdir = rows, batches, fdir

    def __len__(self):
        return len(self.batches)

    def __getitem__(self, i):
        rs = [self.rows[j] for j in self.batches[i]]
        fs = [np.load(self.fdir / f"{r['id']}.npy") for r in rs]
        lens = torch.tensor([len(f) for f in fs])
        x = torch.zeros(len(fs), int(lens.max()), fs[0].shape[1], dtype=torch.float16)
        for k, f in enumerate(fs):
            x[k, :len(f)] = torch.from_numpy(f)
        tg = [torch.tensor([IDX[p] for p in r["phonemes"].split()]) for r in rs]
        return x, lens, torch.cat(tg), torch.tensor([len(t) for t in tg])


def _loader(rows, batches, fdir, workers):
    return torch.utils.data.DataLoader(_DS(rows, batches, fdir), batch_size=None, shuffle=False,
                                       num_workers=workers, persistent_workers=False)


@torch.no_grad()
def dev_per(model, rows, fdir, batch_seconds):
    model.eval()
    e = n = 0
    bs = batches_by_duration(rows, batch_seconds, random.Random(0))
    for b, (x, lens, _, _) in zip(bs, _loader(rows, bs, fdir, 1)):
        lp, ol = model(x, lens)
        for j, i in enumerate(b):
            ref = rows[i]["phonemes"].split()
            e += sum(o != "C" for o in ops(*align(ref, free_decode(lp[j, :ol[j]].numpy()))))
            n += len(ref)
    model.train()
    return e / max(1, n)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--fresh", action="store_true")
    a = ap.parse_args()
    cfg = yaml.safe_load(Path(a.config).read_text())
    seed = cfg.get("seed", 0)
    random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(cfg.get("threads", 4))
    fdir = feat_dir(cfg["features"])
    have = {p.stem for p in fdir.glob("*.npy")}
    filt = cfg.get("filters", {})
    train = [r for m in cfg["train_manifests"] for r in read_manifest(m, filt) if r["id"] in have]
    dev = [r for r in read_manifest(cfg["dev_manifest"], {"max_duration": 20}) if r["id"] in have]
    if cfg.get("max_train_utts"):
        train = random.Random(seed).sample(train, min(len(train), cfg["max_train_utts"]))
    if cfg.get("max_dev_utts"):
        dev = random.Random(seed).sample(dev, min(len(dev), cfg["max_dev_utts"]))
    tr_spk, dv_spk = {r["speaker"] for r in train}, {r["speaker"] for r in dev}
    if tr_spk & dv_spk:
        raise SystemExit(f"speaker leakage: {len(tr_spk & dv_spk)} speakers in both train and dev")
    if not train or not dev:
        raise SystemExit("no cached features yet: run python -m scripts.cache_feats")

    tag = f"_e1_{cfg['name']}"
    unfinished = [d for d in sorted((ROOT / "experiments").glob(f"*{tag}"))
                  if (d / "last.pt").exists() and not (d / "metrics.json").exists()]
    run = unfinished[-1] if unfinished and not a.fresh else ROOT / "experiments" / f"{dt.date.today().isoformat()}{tag}"
    run.mkdir(parents=True, exist_ok=True)
    (run / "config.yaml").write_text(yaml.safe_dump(cfg, allow_unicode=True))
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()
    except Exception:  # noqa: BLE001
        commit = "unknown"
    (run / "git_commit.txt").write_text(commit + "\n")
    (run / "data_manifest.json").write_text(json.dumps({
        "features": cfg["features"], "train_manifests": cfg["train_manifests"], "dev_manifest": cfg["dev_manifest"],
        "filters": filt, "n_train": len(train), "n_dev": len(dev), "train_speakers": len(tr_spk),
        "dev_speakers": len(dv_spk), "train_hours": round(sum(r.get("duration") or 0 for r in train) / 3600, 2)},
        indent=2))
    print(f"train {len(train)} clips / {len(tr_spk)} speakers, dev {len(dev)} clips", flush=True)

    model = HeadModel(1024, cfg.get("head", "tcn"), cfg.get("head_dim", 384), cfg.get("dropout", 0.1),
                      cfg.get("time_mask_p", 0.05))
    opt = torch.optim.AdamW(model.parameters(), lr=cfg.get("head_lr", 1e-3), weight_decay=cfg.get("weight_decay", 0.01))
    steps, warm = cfg.get("max_steps", 6000), cfg.get("warmup_steps", 300)
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1.0, (s + 1) / warm) * 0.5 * (1 + math.cos(math.pi * min(1.0, s / steps))))
    ctc = torch.nn.CTCLoss(blank=0, zero_infinity=True)
    rng = random.Random(seed)
    step, best = 0, float("inf")
    if (run / "last.pt").exists() and not a.fresh:
        ck = torch.load(run / "last.pt", weights_only=False)
        model.load_state_dict(ck["model"])
        opt.load_state_dict(ck["opt"])
        sched.load_state_dict(ck["sched"])
        step, best = ck["step"], ck["best"]
        rng.setstate(ck["rng"])
        print(f"resumed at step {step}", flush=True)
    log = (run / "train_log.jsonl").open("a")
    t0 = time.time()
    model.train()
    bsec = cfg.get("batch_seconds", 200)
    while step < steps:
        bs = batches_by_duration(train, bsec, rng)
        for x, lens, tg, tl in _loader(train, bs, fdir, cfg.get("workers", 2)):
            lp, ol = model(x, lens)
            loss = ctc(lp.transpose(0, 1), tg, ol, tl)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            sched.step()
            opt.zero_grad(set_to_none=True)
            step += 1
            if step % cfg.get("log_every", 50) == 0 or step == 1:
                log.write(json.dumps({"step": step, "loss": round(loss.item(), 4),
                                      "elapsed_s": round(time.time() - t0)}) + "\n")
                log.flush()
                print(f"step {step} loss {loss.item():.3f} {round(time.time() - t0)}s", flush=True)
            if step % cfg.get("eval_every", 1000) == 0 or step == steps:
                per = dev_per(model, dev, fdir, bsec)
                log.write(json.dumps({"step": step, "dev_per": round(per, 4)}) + "\n")
                log.flush()
                print(f"step {step} dev PER {per:.4f}", flush=True)
                if per < best:
                    best = per
                    torch.save({"model": model.state_dict(), "cfg": cfg, "step": step, "dev_per": per}, run / "best.pt")
            if step % cfg.get("checkpoint_every", 500) == 0 or step == steps:
                torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(),
                            "step": step, "best": best, "rng": rng.getstate()}, run / "last.pt.tmp")
                (run / "last.pt.tmp").replace(run / "last.pt")
            if step >= steps:
                break
    (run / "metrics.json").write_text(json.dumps({"best_dev_per": best, "steps": step,
                                                  "train_time_s": round(time.time() - t0)}, indent=2))
    if not (run / "notes.md").exists():
        (run / "notes.md").write_text("# notes\n\nHypothesis:\n\nResult:\n\nConclusion:\n")
    print("done", run, flush=True)


if __name__ == "__main__":
    main()
