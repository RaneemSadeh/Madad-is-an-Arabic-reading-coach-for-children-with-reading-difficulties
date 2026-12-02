"""Word-level ladder (سلّم الحركات) and spaced review. Deterministic given an rng."""
from __future__ import annotations

import random
from dataclasses import dataclass

from haraka.e9_adapt.config import INTERVALS, MAX_REVIEWS_PER_SESSION, STREAK_TO_FADE, WORDS_PER_SESSION


@dataclass
class WordState:
    level: int = 1            # 1 = full tashkeel ... 4 = none
    streak_days: int = 0
    last_correct_day: int = -1
    interval_idx: int = 0
    due: int = 0


class Scheduler:
    def __init__(self, bank: list[frozenset[str]], rng: random.Random):
        self.bank, self.rng = bank, rng
        self.states: dict[int, WordState] = {}

    def plan(self, day: int, target_feature: str) -> list[int]:
        due = sorted((i for i, s in self.states.items() if s.due <= day),
                     key=lambda i: (self.states[i].due, i))[:MAX_REVIEWS_PER_SESSION]
        plan = list(due)
        fresh = [i for i in range(len(self.bank)) if i not in self.states]
        self.rng.shuffle(fresh)
        fresh.sort(key=lambda i: target_feature not in self.bank[i])   # stable: weak feature first
        for i in fresh:
            if len(plan) >= WORDS_PER_SESSION:
                break
            self.states[i] = WordState(due=day)
            plan.append(i)
        return plan

    def update(self, i: int, day: int, flagged: bool) -> None:
        st = self.states[i]
        if flagged:                                   # more tashkeel, restart review
            st.level = max(1, st.level - 1)
            st.streak_days = 0
            st.interval_idx = 0
        else:
            if st.last_correct_day != day:
                st.streak_days += 1
                st.last_correct_day = day
            if st.streak_days >= STREAK_TO_FADE and st.level < 4:
                st.level += 1                         # less tashkeel
                st.streak_days = 0
            st.interval_idx = min(st.interval_idx + 1, len(INTERVALS) - 1)
        st.due = day + INTERVALS[st.interval_idx]

    def level_share(self) -> dict[int, float]:
        n = max(1, len(self.states))
        return {lv: sum(s.level == lv for s in self.states.values()) / n for lv in (1, 2, 3, 4)}
