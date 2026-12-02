from scripts.make_volunteer_splits import assign


def test_speaker_disjoint_and_test_share():
    spk = {"gulf": [f"g{i}" for i in range(10)], "egyptian": [f"e{i}" for i in range(7)]}
    s = assign(spk, {}, 0.3, 0.2, 13)
    assert set(s) == set(spk["gulf"]) | set(spk["egyptian"])
    for ss in spk.values():
        assert sum(s[x] == "test" for x in ss) >= 0.3 * len(ss)


def test_split_is_frozen_when_speakers_added():
    s1 = assign({"gulf": [f"g{i}" for i in range(10)]}, {}, 0.3, 0.2, 13)
    s2 = assign({"gulf": [f"g{i}" for i in range(14)]}, s1, 0.3, 0.2, 13)
    assert all(s2[k] == v for k, v in s1.items())
