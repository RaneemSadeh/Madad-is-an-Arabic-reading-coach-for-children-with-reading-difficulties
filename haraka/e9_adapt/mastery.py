"""Per-feature skill estimates from detected errors.

RatioMastery : the simulation's original estimate (flagged / seen, with priors).
BKTMastery   : Bayesian Knowledge Tracing per feature (Corbett & Anderson 1995),
               observation = "feature flagged in this word attempt". Detector
               false alarms are absorbed by the slip parameter.
"""
from __future__ import annotations

from haraka.e9_adapt.config import FEATURES


class RatioMastery:
    name = "ratio"

    def __init__(self):
        self.seen = {f: 1.0 for f in FEATURES}
        self.flagged = {f: 0.3 for f in FEATURES}

    def observe(self, f: str, flagged: bool) -> None:
        self.seen[f] += 1
        self.flagged[f] += flagged

    def weakest(self) -> str:
        return max(FEATURES, key=lambda f: (self.flagged[f] / self.seen[f], -FEATURES.index(f)))

    def p_mastered(self, f: str) -> float:
        return 1 - self.flagged[f] / self.seen[f]


class BKTMastery:
    name = "bkt"

    def __init__(self, p_init=0.3, p_learn=0.05, p_slip=0.08, p_guess=0.25):
        self.p = {f: p_init for f in FEATURES}
        self.learn, self.slip, self.guess = p_learn, p_slip, p_guess

    def observe(self, f: str, flagged: bool) -> None:
        L = self.p[f]
        if flagged:     # P(L | error)
            post = L * self.slip / (L * self.slip + (1 - L) * (1 - self.guess))
        else:           # P(L | correct)
            post = L * (1 - self.slip) / (L * (1 - self.slip) + (1 - L) * self.guess)
        self.p[f] = post + (1 - post) * self.learn

    def weakest(self) -> str:
        return min(FEATURES, key=lambda f: (self.p[f], FEATURES.index(f)))

    def p_mastered(self, f: str) -> float:
        return self.p[f]


def make(name: str):
    return {"ratio": RatioMastery, "bkt": BKTMastery}[name]()
