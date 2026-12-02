"""End-of-cycle decisions shown to the teacher (indicators, never a diagnosis).

Rules (from the simulation's findings):
  - adherence < MIN_ADHERENCE                         -> LOW_ADHERENCE
  - last measurement >= TARGET                         -> REACHED_TARGET
  - "concern" at a measurement = below target AND (gain since start < MIN_GAIN
    OR at this rate the target is not reached within CYCLES_AHEAD more cycles)
  - REFER_FOR_SPECIALIST_REVIEW only if concern holds at the LAST TWO
    measurements (rule="two"), or at the last one (rule="one", the original)
    or on the MEAN of the last two measurements (rule="avg2": same noise
    reduction without the stricter AND)
  - otherwise                                          -> PROGRESSING
"""
from __future__ import annotations

from enum import StrEnum

from haraka.e9_adapt.config import CYCLES_AHEAD, MIN_ADHERENCE, MIN_GAIN_POINTS, TARGET_ACCURACY


class Decision(StrEnum):
    PROGRESSING = "progressing"
    REACHED_TARGET = "reached_target"
    REFER = "refer_for_specialist_review"
    LOW_ADHERENCE = "low_adherence"


def _concern(history: list[float], j: float, cur: float | None = None) -> bool:
    cur = history[int(j)] if cur is None else cur
    gain = cur - history[0]
    if cur >= TARGET_ACCURACY:
        return False
    # rate is per cycle (whole history = one cycle); scale to the measurement's position
    frac = j / (len(history) - 1)
    gain_cycle = gain / frac if frac > 0 else 0.0
    return gain_cycle < MIN_GAIN_POINTS or (TARGET_ACCURACY - cur) > CYCLES_AHEAD * gain_cycle


def decide(history: list[float], adherence: float, rule: str = "avg2") -> Decision:
    """Default rule avg2: chosen in sim v2 (experiments/2026-11-25_e9_sim_v2), best in all 6 settings."""
    if adherence < MIN_ADHERENCE:
        return Decision.LOW_ADHERENCE
    if history[-1] >= TARGET_ACCURACY:
        return Decision.REACHED_TARGET
    last = len(history) - 1
    if rule == "one":
        concern = _concern(history, last)
    elif rule == "avg2":
        concern = _concern(history, last - 0.5, (history[-1] + history[-2]) / 2)
    else:
        concern = _concern(history, last) and _concern(history, last - 1)
    return Decision.REFER if concern else Decision.PROGRESSING
