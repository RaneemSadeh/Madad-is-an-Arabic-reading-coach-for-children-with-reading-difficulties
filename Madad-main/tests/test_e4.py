from haraka.e4_tashkeel.guard import guard
from haraka.e4_tashkeel.metrics import der_counts, summarise
from haraka.text.diacritics import strip_diacritics


def test_guard_passes_clean_output():
    r = guard("كتب الولد", "كَتَبَ الْوَلَدُ")
    assert r.ok and not r.repaired


def test_guard_repairs_hallucinated_letter():
    r = guard("كتب الولد", "كَتَبَتْ الْوَلَدُ")       # model added a letter
    assert r.repaired and strip_diacritics(r.text) == "كتب الولد"
    assert r.text.startswith("كَتَبَ")


def test_der():
    s = summarise(der_counts("كَتَبَ الْوَلَدُ", "كَتَبَ الْوَلَدِ"))
    assert s["DER"] > 0 and s["DER_no_case"] == 0.0 and s["WER"] == 50.0
