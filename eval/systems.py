"""Systems the harness can evaluate.

A *system* maps one manifest item -> predicted phone sequence (what it thinks
was said). Scorers that output per-phone verdicts (GOP, error-graph decoding)
express them the same way: canonical sequence with flagged phones replaced by
the detected realisation (or deleted). This keeps every candidate comparable
under one harness.
"""
from __future__ import annotations

import json
import random
from collections.abc import Callable
from pathlib import Path
from typing import Protocol


class System(Protocol):
    name: str

    def predict(self, item: dict, canonical: list[str]) -> list[str]: ...


class CanonicalSystem:
    """Accepts everything (predicts the expected sequence). F1 = 0, FRR = 0."""
    name = "canonical"

    def predict(self, item, canonical):
        return list(canonical)


class OracleSystem:
    """Predicts the human annotation. Upper bound / harness sanity check only."""
    name = "oracle"

    def predict(self, item, canonical):
        return list(item["_annotation"])


class RandomFlagSystem:
    """Flags each phone with prob p by substituting a random other phone."""

    def __init__(self, p: float = 0.1, seed: int = 0):
        from haraka.text.phonetiser import PHONES
        self.p, self.rng, self.phones = p, random.Random(seed), PHONES
        self.name = f"random_p{p}"

    def predict(self, item, canonical):
        return [self.rng.choice([x for x in self.phones if x != c]) if self.rng.random() < self.p
                else c for c in canonical]


class PredictionFileSystem:
    """Reads predictions from a JSONL file: {"id":..., "prediction": "a b c"}."""

    def __init__(self, path: str):
        self.name = f"file:{Path(path).stem}"
        self.preds = {}
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if line.strip():
                d = json.loads(line)
                p = d["prediction"]
                self.preds[d["id"]] = p.split() if isinstance(p, str) else p

    def predict(self, item, canonical):
        return self.preds[item["id"]]


_REGISTRY: dict[str, Callable[[str], System]] = {
    "canonical": lambda arg: CanonicalSystem(),
    "oracle": lambda arg: OracleSystem(),
    "random": lambda arg: RandomFlagSystem(float(arg or 0.1)),
    "file": lambda arg: PredictionFileSystem(arg),
}


def register(prefix: str, factory: Callable[[str], System]) -> None:
    _REGISTRY[prefix] = factory


def load_system(spec: str) -> System:
    """'canonical' | 'oracle' | 'random:0.05' | 'file:preds.jsonl' | '<registered>:<arg>'."""
    prefix, _, arg = spec.partition(":")
    if prefix not in _REGISTRY:
        # lazily import model families that self-register
        try:
            import haraka.e1_listen.systems  # noqa: F401
        except ImportError:
            pass
    if prefix not in _REGISTRY:
        raise KeyError(f"unknown system '{prefix}'. Known: {sorted(_REGISTRY)}")
    return _REGISTRY[prefix](arg)
