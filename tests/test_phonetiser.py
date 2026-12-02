from haraka.text.phonetiser import PHONES, phoneme_string, phonetise


def test_inventory_size():
    assert len(PHONES) == 68 and len(set(PHONES)) == 68


def test_basic_words():
    assert phoneme_string("كَتَبَ") == "k a t a b a"
    assert phoneme_string("مِمَّا") == "m i mm aa"
    assert phoneme_string("قَدْ") == "q A d"


def test_sun_letter_assimilation_and_provenance():
    p = phonetise("وَرَجَّحَ التَّقْرِيرُ")
    assert p.string().startswith("w a r a jj a H a tt A q r ii r u")
    tt = [ph for ph in p.phones if ph.sym == "tt"][0]
    src = p.text[tt.span[0]:tt.span[1] + 1]
    assert "ل" in src and "ت" in src and "ّ" in src  # lam + ta + shadda


def test_short_vowel_maps_to_its_mark():
    p = phonetise("كَتَبَ")
    for ph in p.phones:
        if ph.sym == "a":
            assert p.text[ph.span[0]:ph.span[1] + 1] == "َ"


def test_tanwin():
    assert phoneme_string("كِتَابٌ") == "k i t aa b u n"
    assert phoneme_string("كِتَابًا") == "k i t aa b a n"
    assert phoneme_string("كِتَابًا", "iqra") == "k i t aa b a n aa"  # reference convention


def test_haraka_fix_wasl_after_wa():
    assert phoneme_string("وَانْتِشَارِ", "iqra").startswith("w aa n")
    assert phoneme_string("وَانْتِشَارِ", "haraka").startswith("w a n")
    # real long vowel is untouched
    assert phoneme_string("وَالِدٌ", "haraka").startswith("w aa l")


def test_mark_order_normalised():
    # fatha typed before shadda must give the same result as shadda first
    assert phoneme_string("مِمَّا") == phoneme_string("مِمَّا")


def test_fixed_words():
    assert phoneme_string("هَذَا") == "h aa * aa"
    assert phoneme_string("اللَّهُ") == "< a ll AA h u"  # utterance-initial Allah


def test_shadda_on_lam_alif_and_long_vowels():
    from haraka.e1_listen.vocab import IDX
    assert phoneme_string("إِلاَّ") == "< i ll aa"
    assert phoneme_string("إِلاَّ", "iqra") == "< i ll aa"
    assert phoneme_string("مُبَالاَةُ") == "m u b aa l aa t u"   # haraka mode: fatha on alif is the lam's
    for t in ["الْمُوسِيقَىِّ", "عَلَىٍّ", "وَلاَّهُ"]:           # diacritiser noise must stay in the vocabulary
        for mode in ("haraka", "iqra"):
            assert all(p in IDX for p in phoneme_string(t, mode).split())
