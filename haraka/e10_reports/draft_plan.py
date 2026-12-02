"""Draft intervention plan for the specialist (ADC26 framing: "the draft is not a plan").

Haraka reads the child's measured reading-error indicators, compares them with plans
that specialists at the same centre already approved for similar profiles, and
proposes a DRAFT: goals, exercises and order. The specialist removes, adds and
reorders; only the specialist's version is a plan. Every edit is recorded, so the
centre can later measure how useful the drafts were (`compare`).

Rules (deterministic and simple, so a specialist can see why each item is there):
  - a feature needs >= MIN_ATTEMPTS observed attempts, otherwise it is listed as
    "not enough evidence" instead of being guessed;
  - a feature becomes a goal if its error rate >= GOAL_RATE; at most MAX_GOALS goals;
  - order follows FOUNDATION_ORDER (short vowels -> sukun -> shadda -> long vowels ->
    dot letters -> similar sounds), the sequence the tashkeel ladder is built on;
  - target per goal: halve the error rate, never below TARGET_FLOOR, within CYCLE_WEEKS;
  - similar cases: k nearest approved plans by error-rate profile (Euclidean);
    their kept goals and outcomes are shown, never copied silently.
Output is indicators and suggestions only, never a verdict about the child.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from pathlib import Path

import yaml

from haraka.e9_adapt.config import FEATURES, LEVELS, WORDS_PER_SESSION
from haraka.e9_adapt.decisions import Decision, decide

BANK = yaml.safe_load((Path(__file__).with_name("exercise_bank.yaml")).read_text(encoding="utf-8"))
FOUNDATION_ORDER = ["haraka", "sukun", "shadda", "long", "dots", "similar"]
MIN_ATTEMPTS = 20
GOAL_RATE = 0.10
MAX_GOALS = 3
TARGET_FLOOR = 0.05
CYCLE_WEEKS = 4
SESSION_MINUTES = 15
K_SIMILAR = 3
assert sorted(FOUNDATION_ORDER) == sorted(FEATURES)


@dataclass
class Goal:
    feature: str
    name: str
    text: str
    rate_now: float
    rate_target: float
    exercises: list[dict]


@dataclass
class SimilarCase:
    case_id: str
    distance: float
    goals: list[str]
    outcome: str


@dataclass
class DraftPlan:
    goals: list[Goal]
    not_enough_evidence: list[str]
    no_goal_needed: list[str]
    levels: dict[str, int]
    indicator: str
    similar: list[SimilarCase] = field(default_factory=list)

    def goal_ids(self) -> list[str]:
        return [g.feature for g in self.goals]

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ApprovedCase:
    """A plan a specialist approved earlier at this centre (stored with consent, no names)."""
    case_id: str
    rates: dict[str, float]
    goals: list[str]
    outcome: str = ""


def _rates(profile: dict[str, tuple[int, int]]):
    rates, thin = {}, []
    for f in FEATURES:
        err, att = profile.get(f, (0, 0))
        if att < MIN_ATTEMPTS:
            thin.append(f)
        else:
            rates[f] = err / att
    return rates, thin


def similar_cases(rates: dict[str, float], library: list[ApprovedCase], k: int = K_SIMILAR) -> list[SimilarCase]:
    out = []
    for c in library:
        common = [f for f in rates if f in c.rates]
        if not common:
            continue
        d = math.sqrt(sum((rates[f] - c.rates[f]) ** 2 for f in common) / len(common))
        out.append(SimilarCase(c.case_id, round(d, 3), list(c.goals), c.outcome))
    return sorted(out, key=lambda s: (s.distance, s.case_id))[:k]


def draft(profile: dict[str, tuple[int, int]], levels: dict[str, int], history: list[float],
          adherence: float, library: list[ApprovedCase] | None = None) -> DraftPlan:
    """profile: feature -> (errors, attempts) measured by Haraka in the last cycle."""
    rates, thin = _rates(profile)
    cand = [f for f in FOUNDATION_ORDER if f in rates and rates[f] >= GOAL_RATE]
    # keep the MAX_GOALS highest rates, then present them in foundation order
    keep = set(sorted(cand, key=lambda f: (-rates[f], FOUNDATION_ORDER.index(f)))[:MAX_GOALS])
    order = [f for f in FOUNDATION_ORDER if f in keep]
    # every goal gets its first exercise; leftover session minutes go to further exercises, in goal order
    chosen = {f: [BANK[f]["exercises"][0]] for f in order}
    minutes = sum(c[0]["minutes"] for c in chosen.values())
    for f in order:
        for e in BANK[f]["exercises"][1:]:
            if minutes + e["minutes"] <= SESSION_MINUTES:
                chosen[f].append(e)
                minutes += e["minutes"]
    goals = []
    for f in order:
        b, ex = BANK[f], chosen[f]
        target = max(TARGET_FLOOR, rates[f] / 2)
        text = (f"{b['goal']}: تخفيض الأخطاء من {round(100 * rates[f])}٪ إلى {round(100 * target)}٪ أو أقل "
                f"خلال {CYCLE_WEEKS} أسابيع، بقياس حركة على كلمات جديدة")
        goals.append(Goal(f, b["name"], text, round(rates[f], 3), round(target, 3), ex))
    dec = decide(history, adherence) if len(history) >= 2 else None
    indicator = {
        None: "لا توجد قياسات كافية بعد",
        Decision.PROGRESSING: "يتقدّم",
        Decision.REACHED_TARGET: "بلغ الهدف",
        Decision.LOW_ADHERENCE: "التدريب أقل من المطلوب: القياس غير كافٍ للحكم على التقدّم",
        Decision.REFER: "التقدّم أبطأ من المتوقع في قياسين: يُقترح تقييم متخصص",
    }[dec]
    no_goal = [f for f in FOUNDATION_ORDER if f in rates and f not in keep]
    return DraftPlan(goals, thin, no_goal, dict(levels), indicator, similar_cases(rates, library or []))


def to_markdown(p: DraftPlan) -> str:
    L = ["# مسودة خطة — ليست خطة", "",
         "> هذه مسودة يقترحها النظام من قياسات القراءة. يراجعها المختص، فيحذف ما لا يناسب ويضيف ما يعرفه عن "
         "الطفل ولا يعرفه النظام. القرار للمختص بالكامل. النتائج مؤشرات قراءة، وليست حكمًا على الطفل.", "",
         f"**مؤشر التقدّم:** {p.indicator}", "", "## الأهداف المقترحة (بالترتيب)"]
    if not p.goals:
        L.append("- لا يوجد هدف مقترح: كل المهارات المقاسة دون حدّ الأخطاء.")
    for i, g in enumerate(p.goals, 1):
        L.append(f"{i}. **{g.name}** — {g.text}")
        L += [f"   - {e['text']} ({e['minutes']} د)" for e in g.exercises]
    L += ["", "## مستوى التشكيل الحالي لكل مهارة"]
    L += [f"- {BANK[f]['name']}: {LEVELS.get(lv, lv)}" for f in FOUNDATION_ORDER if (lv := p.levels.get(f))]
    if p.not_enough_evidence:
        L += ["", "## لا تكفي القياسات للحكم (تحتاج قراءات أكثر)"]
        L += [f"- {BANK[f]['name']}" for f in p.not_enough_evidence]
    L += ["", "## حالات مشابهة معتمدة في المركز"]
    if not p.similar:
        L.append("- لا توجد خطط معتمدة مشابهة بعد. تُبنى هذه القاعدة من الخطط التي يعتمدها المختصون.")
    for s in p.similar:
        L.append(f"- حالة {s.case_id} (فرق {s.distance}): أهدافها {', '.join(BANK[g]['name'] for g in s.goals)}"
                 + (f" — النتيجة: {s.outcome}" if s.outcome else ""))
    return "\n".join(L) + "\n"


def compare(draft_goals: list[str], approved_goals: list[str]) -> dict:
    """How much of the draft the specialist kept: the centre's measure of draft usefulness."""
    kept = [g for g in draft_goals if g in approved_goals]
    return {"kept": kept, "removed": [g for g in draft_goals if g not in approved_goals],
            "added": [g for g in approved_goals if g not in draft_goals],
            "kept_pct": round(100 * len(kept) / max(1, len(draft_goals)), 1),
            "same_order": [g for g in approved_goals if g in kept] == kept}


__all__ = ["ApprovedCase", "DraftPlan", "Goal", "compare", "draft", "similar_cases", "to_markdown",
           "WORDS_PER_SESSION"]
