"""Train an E1 CTC phone model from a YAML config.

    python -m haraka.e1_listen.train configs/e1_b1_frozen_linear.yaml [--smoke]

Writes experiments/<date>_e1_<name>/: config.yaml, git_commit.txt, data_manifest.json,
train_log.jsonl, best.pt (by dev PER), metrics.json, notes.md (fill in by hand).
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

from haraka.e1_listen.decode_constrained import free_decode
from haraka.e1_listen.models import CTCPhoneModel
from haraka.e1_listen.vocab import IDX
from haraka.text.alignment import align, ops

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
SR = 16000


# ---------------------------------------------------------------------------
# data
# ---------------------------------------------------------------------------
def load_audio(path: str) -> np.ndarray:
    import soundfile as sf
    p = Path(path)
    if not p.is_absolute():
        p = DATA / p
    wav, sr = sf.read(str(p), dtype="float32", always_2d=True)
    wav = wav.mean(1)
    if sr != SR:
        import torchaudio.functional as taf
        wav = taf.resample(torch.from_numpy(wav), sr, SR).numpy()
    return wav


def read_manifest(path: str, filt: dict) -> list[dict]:
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    rows = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
    out = []
    for r in rows:
        if r.get("duration") and r["duration"] > filt.get("max_duration", 15.0):
            continue
        if r.get("catt_agree", 1.0) < filt.get("min_catt_agree", 0.0):
            continue
        if filt.get("human_diac_only") and r.get("diac_source") != "human":
            continue
        if "phonemes" in r and any(p not in IDX for p in r["phonemes"].split()):
            continue   # label outside the phone set (old manifests); never crash training on it
        out.append(r)
    return out


def batches_by_duration(rows: list[dict], max_seconds: float, rng: random.Random):
    """Length-bucketed batches: sort by duration in shuffled chunks, then pack."""
    idx = list(range(len(rows)))
    rng.shuffle(idx)
    chunks = [idx[i:i + 2000] for i in range(0, len(idx), 2000)]
    batches = []
    for ch in chunks:
        ch.sort(key=lambda i: rows[i].get("duration") or 5.0)
        cur, longest = [], 0.0
        for i in ch:
            d = rows[i].get("duration") or 5.0
            if cur and max(longest, d) * (len(cur) + 1) > max_seconds:
                batches.append(cur)
                cur, longest = [], 0.0
            cur.append(i)
            longest = max(longest, d)
        if cur:
            batches.append(cur)
    rng.shuffle(batches)
    return batches


def collate(rows: list[dict], augment=None):
    wavs = [load_audio(r["audio"]) for r in rows]
    if augment:
        wavs = [augment(w) for w in wavs]
    lens = torch.tensor([len(w) for w in wavs])
    x = torch.zeros(len(wavs), int(lens.max()))
    for i, w in enumerate(wavs):
        x[i, :len(w)] = torch.from_numpy((w - w.mean()) / (w.std() + 1e-7))
    tg = [torch.tensor([IDX[p] for p in r["phonemes"].split()]) for r in rows]
    return x, lens, torch.cat(tg), torch.tensor([len(t) for t in tg])


class _BatchDS(torch.utils.data.Dataset):
    """Each item is one pre-packed batch, so DataLoader workers decode audio in parallel."""

    def __init__(self, rows, batches):
        self.rows, self.batches = rows, batches

    def __len__(self):
        return len(self.batches)

    def __getitem__(self, i):
        return collate([self.rows[j] for j in self.batches[i]])


def loader(rows, batches, workers: int):
    return torch.utils.data.DataLoader(_BatchDS(rows, batches), batch_size=None, shuffle=False,
                                       num_workers=workers, prefetch_factor=4 if workers else None,
                                       persistent_workers=False)


def trainable_state(model) -> dict:
    """Frozen encoder weights are not saved (reloaded from the pretrained path)."""
    keep = {n for n, p in model.named_parameters() if p.requires_grad or not n.startswith("encoder.")}
    return {k: v for k, v in model.state_dict().items() if k in keep or not k.startswith("encoder.")}


# ---------------------------------------------------------------------------
# eval
# ---------------------------------------------------------------------------
@torch.no_grad()
def evaluate_per(model, rows, device, max_seconds, amp_dtype):
    model.eval()
    edits = total = 0
    bs = batches_by_duration(rows, max_seconds, random.Random(0))
    for b, (x, lens, _, _) in zip(bs, loader(rows, bs, 2)):
        with torch.autocast(device.type, dtype=amp_dtype, enabled=amp_dtype is not None):
            lp, ol = model(x.to(device), lens.to(device))
        lp = lp.float().cpu().numpy()
        for j, i in enumerate(b):
            hyp = free_decode(lp[j, :ol[j]])
            ref = rows[i]["phonemes"].split()
            edits += sum(o != "C" for o in ops(*align(ref, hyp)))
            total += len(ref)
    model.train()
    return edits / max(1, total)


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--smoke", action="store_true", help="tiny run: few utts/steps, CPU-friendly")
    ap.add_argument("--fresh", action="store_true", help="do not resume an unfinished run of this config")
    a = ap.parse_args()
    cfg = yaml.safe_load(Path(a.config).read_text())
    if a.smoke:
        cfg.update(cfg.get("smoke", {}))
    seed = cfg.get("seed", 0)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    amp_dtype = None
    if device.type == "cuda":
        amp_dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    scaler = torch.amp.GradScaler("cuda", enabled=amp_dtype == torch.float16)

    filt = cfg.get("filters", {})
    train = [r for m in cfg["train_manifests"] for r in read_manifest(m, filt)]
    dev = read_manifest(cfg["dev_manifest"], {"max_duration": 20})
    if cfg.get("max_train_utts"):
        train = random.Random(seed).sample(train, min(len(train), cfg["max_train_utts"]))
    if cfg.get("max_dev_utts"):
        dev = random.Random(seed).sample(dev, min(len(dev), cfg["max_dev_utts"]))
    tr_spk, dv_spk = {r["speaker"] for r in train}, {r["speaker"] for r in dev}
    overlap = tr_spk & dv_spk
    if overlap:
        raise SystemExit(f"speaker leakage: {len(overlap)} speakers in both train and dev")

    tag = f"_e1_{cfg['name']}{'_smoke' if a.smoke else ''}"
    unfinished = [d for d in sorted((ROOT / "experiments").glob(f"*{tag}"))
                  if (d / "last.pt").exists() and not (d / "metrics.json").exists()]
    run = unfinished[-1] if unfinished and not a.fresh else ROOT / "experiments" / f"{dt.date.today().isoformat()}{tag}"
    run.mkdir(parents=True, exist_ok=True)
    (run / "config.yaml").write_text(yaml.safe_dump(cfg, allow_unicode=True))
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()
    except Exception:  # noqa: BLE001
        commit = (ROOT / "COMMIT").read_text().strip() if (ROOT / "COMMIT").exists() else "unknown"
    (run / "git_commit.txt").write_text(commit + "\n")
    (run / "data_manifest.json").write_text(json.dumps({
        "train_manifests": cfg["train_manifests"], "dev_manifest": cfg["dev_manifest"], "filters": filt,
        "n_train": len(train), "n_dev": len(dev), "train_speakers": len(tr_spk), "dev_speakers": len(dv_spk),
        "train_hours": round(sum(r.get("duration") or 0 for r in train) / 3600, 2)}, indent=2))

    model = CTCPhoneModel(cfg["encoder"], cfg.get("head", "linear"), cfg.get("head_dim", 256),
                          cfg.get("layer_sum", True), cfg.get("freeze", "all")).to(device)
    enc_params = [p for p in model.encoder.parameters() if p.requires_grad]
    head_params = [p for n, p in model.named_parameters() if not n.startswith("encoder.") and p.requires_grad]
    groups = [{"params": head_params, "lr": cfg.get("head_lr", 1e-3)}]
    if enc_params:
        groups.append({"params": enc_params, "lr": cfg.get("encoder_lr", 3e-5)})
    opt = torch.optim.AdamW(groups, weight_decay=cfg.get("weight_decay", 0.01))
    steps = cfg.get("max_steps", 20000)
    warm = cfg.get("warmup_steps", 500)
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1.0, (s + 1) / warm) * 0.5 * (1 + math.cos(math.pi * min(1.0, s / steps))))
    ctc = torch.nn.CTCLoss(blank=0, zero_infinity=True)
    rng = random.Random(seed)
    step, best, log = 0, float("inf"), (run / "train_log.jsonl").open("a")
    if (run / "last.pt").exists() and not a.fresh:
        ck = torch.load(run / "last.pt", map_location=device, weights_only=False)
        model.load_state_dict(ck["model"], strict=False)
        opt.load_state_dict(ck["opt"])
        sched.load_state_dict(ck["sched"])
        step, best = ck["step"], ck["best"]
        rng.setstate(ck["rng"])
        print(f"resumed {run.name} at step {step} (best dev PER {best:.4f})", flush=True)
    skipped_oom = 0
    t0 = time.time()
    model.train()
    while step < steps:
        bs = batches_by_duration(train, cfg.get("batch_seconds", 200), rng)
        for x, lens, tg, tl in loader(train, bs, cfg.get("workers", 0)):
            try:
                with torch.autocast(device.type, dtype=amp_dtype, enabled=amp_dtype is not None):
                    lp, ol = model(x.to(device), lens.to(device))
                loss = ctc(lp.float().transpose(0, 1), tg.to(device), ol, tl.to(device))
                scaler.scale(loss).backward()
            except torch.OutOfMemoryError:
                opt.zero_grad(set_to_none=True)
                lp = loss = None
                torch.cuda.empty_cache()
                skipped_oom += 1
                print(f"step {step}: GPU out of memory on a {x.shape[0]}x{x.shape[1]} batch, skipped "
                      f"({skipped_oom} so far)", flush=True)
                if skipped_oom > 50:
                    raise SystemExit("too many out-of-memory batches: lower batch_seconds in the config") from None
                continue
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_([p for g in groups for p in g["params"]], 5.0)
            scaler.step(opt)
            scaler.update()
            sched.step()
            opt.zero_grad(set_to_none=True)
            step += 1
            if step % cfg.get("log_every", 50) == 0 or step == 1:
                print(f"step {step} loss {loss.item():.3f} {round(time.time() - t0)}s", flush=True)
                log.write(json.dumps({"step": step, "loss": round(loss.item(), 4),
                                      "elapsed_s": round(time.time() - t0)}) + "\n")
                log.flush()
            if step % cfg.get("eval_every", 1000) == 0 or step == steps:
                per = evaluate_per(model, dev, device, cfg.get("batch_seconds", 200), amp_dtype)
                log.write(json.dumps({"step": step, "dev_per": round(per, 4)}) + "\n")
                log.flush()
                print(f"step {step} loss {loss.item():.3f} dev PER {per:.4f}", flush=True)
                if per < best:
                    best = per
                    torch.save({"model": trainable_state(model), "cfg": cfg, "step": step, "dev_per": per},
                               run / "best.pt")
            if step % cfg.get("checkpoint_every", 500) == 0 or step == steps:
                torch.save({"model": trainable_state(model), "opt": opt.state_dict(), "sched": sched.state_dict(),
                            "step": step, "best": best, "rng": rng.getstate()}, run / "last.pt.tmp")
                (run / "last.pt.tmp").replace(run / "last.pt")
            if step >= steps:
                break
    (run / "metrics.json").write_text(json.dumps({"best_dev_per": best, "steps": step, "skipped_oom": skipped_oom,
                                                  "train_time_s": round(time.time() - t0)}, indent=2))
    if not (run / "notes.md").exists():
        (run / "notes.md").write_text("# notes\n\nHypothesis:\n\nResult:\n\nConclusion:\n")
    print("done", run)


if __name__ == "__main__":
    main()
