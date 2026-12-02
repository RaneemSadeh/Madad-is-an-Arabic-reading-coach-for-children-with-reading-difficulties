"""Scorer unit tests on synthetic posteriors (tests only; never reported)."""
from haraka.e1_listen.decode_constrained import ErrorGraphDecoder, free_decode
from haraka.e1_listen.synthetic import make_posteriors
from haraka.taxonomy import ErrorType as E
from haraka.text.phonetiser import phonetise

TEXT = "كَتَبَ الْوَلَدُ الدَّرْسَ"


def canon_words():
    p = phonetise(TEXT)
    return p.symbols, [ph.word for ph in p.phones]


def test_free_decode_recovers_said():
    canon, _ = canon_words()
    assert free_decode(make_posteriors(canon)) == canon


def test_s4_correct_reading_no_errors():
    canon, w = canon_words()
    r = ErrorGraphDecoder().decode(make_posteriors(canon, noise=0.3), canon, w)
    assert r.errors() == [] and r.prediction == canon


def test_s4_finds_vowel_substitution():
    canon, w = canon_words()
    said = list(canon)
    said[1] = "i"                         # كِتَبَ
    r = ErrorGraphDecoder().decode(make_posteriors(said), canon, w)
    errs = r.errors()
    assert len(errs) == 1 and errs[0].k == 1 and errs[0].type == E.HARAKA_SUB and errs[0].said == "i"
    assert errs[0].margin > 0


def test_s4_finds_shadda_drop_and_sukun_add():
    canon, w = canon_words()
    k_dd = canon.index("dd")
    said = list(canon)
    said[k_dd] = "d"
    r = ErrorGraphDecoder().decode(make_posteriors(said), canon, w)
    assert [(e.k, e.type) for e in r.errors()] == [(k_dd, E.SHADDA_DROP)]
    # vowel inserted after the sukun of the r in الدَّرْسَ
    k_r = len(canon) - 1 - canon[::-1].index("r")
    said = canon[:k_r + 1] + ["a"] + canon[k_r + 1:]
    r = ErrorGraphDecoder().decode(make_posteriors(said), canon, w)
    assert [(e.k, e.type) for e in r.errors()] == [(k_r, E.SUKUN_ADD)]


def test_s4_word_skip():
    canon, w = canon_words()
    said = [p for p, wi in zip(canon, w) if wi != 1]
    r = ErrorGraphDecoder().decode(make_posteriors(said), canon, w)
    assert {e.type for e in r.errors()} == {E.WORD_SKIP}
    assert all(e.k in [k for k in range(len(w)) if w[k] == 1] for e in r.errors())


def test_s4_dialect_variant_accepted_only_in_fluency():
    canon = phonetise("قَالَ").symbols           # q aa l a
    said = ["<"] + canon[1:]                     # Levantine hamza
    lp = make_posteriors(said)
    r = ErrorGraphDecoder(mode="fluency", dialect="levantine").decode(lp, canon)
    assert r.errors() == [] and r.slots[0].type == E.DIALECT_OK and r.prediction == canon
    r = ErrorGraphDecoder(mode="strict_msa").decode(lp, canon)
    assert r.errors() and r.errors()[0].k == 0


def test_s4_ignores_implausible_noise_more_than_s1():
    """An ambiguous segment (40% competitor mass) must not be flagged by S4."""
    canon, w = canon_words()
    lp = make_posteriors(canon, p=0.9, confusable={3: ("x", 0.45)})
    assert ErrorGraphDecoder().decode(lp, canon, w).errors() == []


# ---- S2 / S3 -------------------------------------------------------------
from haraka.e1_listen.gop import gop_ctc_free, gop_forced  # noqa: E402


def _planted():
    canon, w = canon_words()
    said = list(canon)
    said[1] = "i"
    return canon, said


def test_s2_s3_correct_reading_no_errors():
    canon, _ = canon_words()
    lp = make_posteriors(canon, noise=0.3)
    assert gop_forced(lp, canon).errors() == []
    assert gop_ctc_free(lp, canon).errors() == []


def test_s2_s3_find_vowel_substitution():
    canon, said = _planted()
    lp = make_posteriors(said)
    for fn in (gop_forced, gop_ctc_free):
        errs = fn(lp, canon).errors()
        assert [(e.k, e.type, e.said) for e in errs] == [(1, E.HARAKA_SUB, "i")], fn.__name__


def test_s3_finds_deletion_and_insertion():
    canon, _ = canon_words()
    k_r = len(canon) - 1 - canon[::-1].index("r")
    said = canon[:k_r + 1] + ["a"] + canon[k_r + 1:]
    errs = gop_ctc_free(make_posteriors(said), canon).errors()
    assert [(e.k, e.type) for e in errs] == [(k_r, E.SUKUN_ADD)]
    said = canon[:1] + canon[2:]                     # first vowel dropped
    errs = gop_ctc_free(make_posteriors(said), canon).errors()
    assert [(e.k, e.type) for e in errs] == [(1, E.SUKUN_DROP)]
