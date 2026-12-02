import random

from haraka.e9_adapt.decisions import Decision, decide
from haraka.e9_adapt.mastery import BKTMastery, RatioMastery
from haraka.e9_adapt.scheduler import Scheduler


def test_ladder_fades_after_three_correct_days_and_returns_on_error():
    s = Scheduler([frozenset({"haraka"})], random.Random(0))
    s.plan(0, "haraka")
    for day in (0, 1, 2):
        s.update(0, day, flagged=False)
    assert s.states[0].level == 2
    s.update(0, 3, flagged=True)
    assert s.states[0].level == 1 and s.states[0].interval_idx == 0


def test_same_day_corrects_count_once():
    s = Scheduler([frozenset({"haraka"})], random.Random(0))
    s.plan(0, "haraka")
    for _ in range(5):
        s.update(0, 0, flagged=False)
    assert s.states[0].level == 1


def test_decisions():
    assert decide([50, 60, 70, 80, 92], 0.9) == Decision.REACHED_TARGET
    assert decide([50, 60, 70, 80, 85], 0.3) == Decision.LOW_ADHERENCE
    assert decide([30, 32, 33, 35, 36], 0.9, "one") == Decision.REFER
    assert decide([30, 32, 33, 35, 36], 0.9, "two") == Decision.REFER
    # one noisy low point at the end: "one" refers, "two" does not
    assert decide([40, 45, 50, 58, 52], 0.9, "one") == Decision.REFER
    assert decide([40, 45, 50, 58, 52], 0.9, "two") == Decision.PROGRESSING


def test_mastery_models_find_weakest():
    for m in (RatioMastery(), BKTMastery()):
        for _ in range(30):
            m.observe("dots", True)
            m.observe("haraka", False)
        assert m.weakest() == "dots"
