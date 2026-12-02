"""Hand-made toy cases for eval/metrics.py (brief §13.3)."""
import pytest

from eval.metrics import Utterance, evaluate, iqra_counts, iqra_summary, position_labels, selection_score
from haraka.taxonomy import ErrorType as E

CANON = "k a t a b a".split()   # كَتَبَ


def summ(canon, human, pred):
    return iqra_summary(iqra_counts(canon, human, pred))


def test_perfect_reader_perfect_system():
    s = summ(CANON, CANON, CANON)
    assert s["frr"] == 0 and s["n_error_phones"] == 0 and s["per"] == 0


def test_all_correct_reading_system_flags_everything():
    wrong = ["q"] * len(CANON)
    s = summ(CANON, CANON, wrong)
    assert s["frr"] == 1.0
    assert s["precision"] == 0.0


def test_one_substitution_detected_and_diagnosed():
    human = "k i t a b a".split()   # fatha -> kasra on first letter
    s = summ(CANON, human, human)
    assert s["recall"] == 1.0 and s["precision"] == 1.0 and s["f1"] == 1.0
    assert s["correct_diagnosis"] == 1.0 and s["frr"] == 0.0


def test_one_substitution_detected_wrong_diagnosis():
    human = "k i t a b a".split()
    pred = "k u t a b a".split()
    s = summ(CANON, human, pred)
    assert s["recall"] == 1.0 and s["correct_diagnosis"] == 0.0


def test_one_substitution_missed():
    human = "k i t a b a".split()
    s = summ(CANON, human, CANON)
    assert s["recall"] == 0.0 and s["far"] == 1.0


def test_one_deletion():
    human = "k a t b a".split()     # vowel dropped (read as sukun)
    s = summ(CANON, human, human)
    assert s["recall"] == 1.0 and s["correct_diagnosis"] == 1.0
    labels = position_labels(CANON, human)
    assert labels.count(E.SUKUN_DROP) == 1


def test_insertion_after_sukun():
    canon = "k a t b a".split()
    human = "k a t a b a".split()
    labels = position_labels(canon, human)
    assert labels[2] == E.SUKUN_ADD


def test_types():
    canon = "b a tt a".split()
    assert position_labels(canon, "b a t a".split())[2] == E.SHADDA_DROP
    assert position_labels(canon, "n a tt a".split())[0] == E.DOTS
    assert position_labels(canon, "b aa tt a".split())[1] == E.LONG_VOWEL
    assert position_labels(canon, "b A tt a".split())[1] is None  # emphatic allophone
    assert position_labels("s a".split(), "S a".split())[0] == E.SIMILAR_SOUND


def test_dialect_variant_not_counted_in_fluency_mode(tmp_path):
    from haraka.e3_dialect.guard import normalise_observed
    canon = "q a l a".split()       # قَلَ
    said = "< a l a".split()        # Levantine hamza for qaf
    obs, ok = normalise_observed(canon, said, "fluency", "levantine")
    assert obs == canon and ok == [0]
    obs, ok = normalise_observed(canon, said, "strict_msa")
    assert obs == said and ok == []
    # vowels are never excused
    obs, _ = normalise_observed(canon, "q i l a".split(), "fluency", "levantine")
    assert obs == "q i l a".split()


def test_word_level_and_false_alerts():
    u = Utterance("u1", "s1", canonical="k a t a b a".split(), annotation="k a t a b a".split(),
                  prediction="k a t a b i".split(), dialect="gulf",
                  word_of=[0, 0, 0, 1, 1, 1])
    r = evaluate([u], n_boot=0)
    assert r["false_alerts_per_100w"] == 50.0
    assert r["by_dialect"]["gulf"]["false_alerts_per_100w"] == 50.0


def test_bootstrap_ci_brackets_point_estimate():
    utts = []
    for s in range(6):
        human = "k i t a b a".split() if s % 2 else CANON
        pred = human if s < 4 else CANON
        utts.append(Utterance(f"u{s}", f"s{s}", CANON, human, pred, word_of=[0] * 6))
    r = evaluate(utts, n_boot=200)
    lo, hi = r["ci95"]["recall"]
    assert lo <= r["recall"] <= hi


def test_selection_score():
    assert selection_score(0.7, 0.02, 0.0) == pytest.approx(0.7)
    assert selection_score(0.7, 0.05, 4.0) == pytest.approx(0.7 - 0.06 - 0.02)
