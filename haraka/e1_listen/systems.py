"""Harness systems for E1: 'e1:<run_dir>[,scorer=s4][,mode=fluency]'.

Loads best.pt from an experiment folder, computes log-posteriors once per item
(cached in memory), and applies the chosen scorer (s1 free, s2 forced GOP,
s3 CTC-GOP, s4 error graph). Registered on import by eval.systems.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import torch

from eval.systems import register
from haraka.e1_listen.decode_constrained import ErrorGraphDecoder, free_decode
from haraka.e1_listen.gop import gop_ctc_free, gop_forced
from haraka.e1_listen.models import CTCPhoneModel
from haraka.e1_listen.train import load_audio


class E1System:
    def __init__(self, spec: str):
        parts = spec.split(",")
        self.run = Path(parts[0])
        opts = dict(p.split("=", 1) for p in parts[1:])
        self.scorer = opts.get("scorer", "s4")
        self.mode = opts.get("mode", "fluency")
        self.tau = float(opts.get("tau", 2.0))
        self.scale = float(opts.get("scale", 1.0))
        ck = torch.load(self.run / "best.pt", map_location="cpu", weights_only=False)
        c = ck["cfg"]
        self.features = c.get("features")       # cached-feature run (train_cached.py)
        if self.features:
            from haraka.e1_listen.cached import HeadModel
            self.model = HeadModel(1024, c.get("head", "tcn"), c.get("head_dim", 384))
            self.model.load_state_dict(ck["model"])
        else:
            self.model = CTCPhoneModel(c["encoder"], c.get("head", "linear"), c.get("head_dim", 256),
                                       c.get("layer_sum", True), "all")
            missing, unexpected = self.model.load_state_dict(ck["model"], strict=False)
            assert not unexpected and all(k.startswith("encoder.") for k in missing), (missing[:5], unexpected[:5])
        self.model.eval()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        self.name = f"e1:{self.run.name}:{self.scorer}:{self.mode}"
        self._cache: dict[str, np.ndarray] = {}

    @torch.no_grad()
    def logp(self, item: dict) -> np.ndarray:
        if item["id"] not in self._cache and self.features:
            from haraka.e1_listen.cached import features
            f = torch.from_numpy(features(self.features, item))[None].to(self.device)
            lp, ol = self.model(f, torch.tensor([f.shape[1]], device=self.device))
            self._cache[item["id"]] = lp[0, :ol[0]].float().cpu().numpy()
        if item["id"] not in self._cache:
            w = load_audio(item["audio"])
            x = torch.from_numpy((w - w.mean()) / (w.std() + 1e-7))[None].to(self.device)
            lp, ol = self.model(x, torch.tensor([x.shape[1]], device=self.device))
            self._cache[item["id"]] = lp[0, :ol[0]].float().cpu().numpy()
        return self._cache[item["id"]]

    def predict(self, item, canonical):
        lp = self.logp(item)
        dia = item.get("dialect")
        if self.scorer == "s1":
            return free_decode(lp)
        if self.scorer == "s2":
            return gop_forced(lp, canonical, self.tau, self.mode, dia).prediction
        if self.scorer == "s3":
            return gop_ctc_free(lp, canonical, self.tau, self.mode, dia).prediction
        word_of = item.get("_word_of")
        dec = ErrorGraphDecoder(mode=self.mode, dialect=dia, penalty_scale=self.scale)
        return dec.decode(lp, canonical, word_of, with_margins=False).prediction


register("e1", lambda arg: E1System(arg))
