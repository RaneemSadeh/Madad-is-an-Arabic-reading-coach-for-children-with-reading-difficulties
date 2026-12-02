from haraka.e10_reports.draft_plan import ApprovedCase, compare, draft, to_markdown
from haraka.taxonomy import BANNED_WORDS

PROFILE = {"haraka": (5, 100), "sukun": (30, 100), "shadda": (12, 40), "long": (2, 50),
           "dots": (25, 80), "similar": (3, 10)}
LEVELS = {"haraka": 3, "sukun": 1, "shadda": 1, "long": 4, "dots": 2, "similar": 2}


def test_goals_thresholds_order_and_evidence():
    p = draft(PROFILE, LEVELS, [40, 45, 50, 58, 52], 0.9)
    # sukun 30%, dots 31%, shadda 30% -> 3 goals in foundation order; similar has only 10 attempts
    assert p.goal_ids() == ["sukun", "shadda", "dots"]
    assert p.not_enough_evidence == ["similar"]
    assert p.no_goal_needed == ["haraka", "long"]
    assert p.goals[0].rate_target == 0.15
    assert sum(e["minutes"] for g in p.goals for e in g.exercises) <= 15


def test_target_floor_and_max_goals():
    prof = {f: (12, 100) for f in PROFILE}
    p = draft(prof, LEVELS, [50, 60], 0.9)
    assert len(p.goals) == 3 and all(g.rate_target == 0.06 for g in p.goals)
    p = draft({"haraka": (6, 100)}, LEVELS, [50, 60], 0.9)
    assert p.goals == []


def test_similar_cases_and_text():
    lib = [ApprovedCase("A", {"sukun": 0.3, "dots": 0.3}, ["sukun", "dots"], "تحسّن"),
           ApprovedCase("B", {"sukun": 0.0, "dots": 0.0}, ["haraka"])]
    p = draft(PROFILE, LEVELS, [40, 45, 50, 58, 52], 0.9, lib)
    assert [s.case_id for s in p.similar] == ["A", "B"]
    md = to_markdown(p)
    assert "ليست خطة" in md and "القرار للمختص" in md
    assert not any(w.lower() in md.lower() for w in BANNED_WORDS)


def test_low_history_and_compare():
    assert draft(PROFILE, LEVELS, [40], 0.9).indicator.startswith("لا توجد")
    c = compare(["sukun", "shadda", "dots"], ["dots", "sukun", "long"])
    assert c["kept"] == ["sukun", "dots"] and c["removed"] == ["shadda"] and c["added"] == ["long"]
    assert c["kept_pct"] == 66.7 and c["same_order"] is False
