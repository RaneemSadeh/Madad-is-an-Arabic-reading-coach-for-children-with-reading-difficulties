# Decisions log (project lead approvals)

| Date | Decision | Effect |
|---|---|---|
| 2026-11-25 | Volunteer guide and consent form approved | Recording may start (`scripts/record_cli.py`); consent blanks to be filled by the lead |
| 2026-11-25 | Arabic Little STT (children's recordings) may be used **for evaluation only** | Never for training; evaluation of child robustness only |
| 2026-11-25 | **Train only on licence-clean data.** IqraEval data (CC-BY-NC-4.0) is used for benchmarking/comparison only | Shipped E1 is trained on Common Voice Arabic (CC0, relabelled by us), ClArTTS (CC-BY-4.0), volunteers, our SILMA synthetic errors |
| 2026-11-25 | **Extra selection constraint:** ≤ 5 false alerts per 100 correctly-read words for every dialect group | `eval/metrics.py: constraints_ok`; reason: FRR 2% ≈ 11 false alerts/100 words |

## 2026-11-29 — Competition material (ADC26 social posts + 5 links)
**Posts (organisers' framing):** after an assessment the specialist starts a plan from a blank page; a system could read results, compare with similar cases and propose a *draft* (goals, exercises, order). "The draft is not a plan": the specialist edits; the decision stays fully human. Gains: time, consistency within a centre, a reference to measure against. Warning: screening tools, not verdicts.
**Decision:** add E10 `haraka/e10_reports/draft_plan.py`: a draft plan for the specialist from Haraka's measured indicators (rule-based and explainable; exercise bank in `exercise_bank.yaml` for specialists to edit; "similar cases" = plans previously approved by specialists at the same centre; `compare()` records what the specialist kept/removed/added, which is the centre's measure of draft usefulness). No diagnosis words (banned-word gate passes). Fits the brief's "indicators, never a diagnosis".
**Links: none used for training or evaluation.**
| Link | What it is | Licence | Decision |
|---|---|---|---|
| zenodo.org/records/13332134 (ETDD70) | eye-tracking, 70 Czech children aged 9–10, half with a dyslexia diagnosis | CC-BY-4.0 | not used: children's data, different modality and language. Cite as related work. |
| dl.acm.org/doi/10.1007/978-3-031-75823-2_3 | the ETDD70 paper (Sedmidubsky et al., 2024) | paper | cite in SCIENTIFIC_BASIS |
| kaggle luzrello/dyslexia | could not be opened here (Kaggle blocked); known as Rello et al. 2020 online game-based screening data, Spanish, mostly children | unverified | not used: children's data, not Arabic reading |
| kaggle synthetic-dyslexia-handwriting-dataset | could not be opened; handwriting images by its title | unverified | not used: handwriting is outside Haraka's scope |
| kaggle onsmanel/dyslexie-data | could not be opened; French title | unverified | not used until checked; likely out of scope |
Reason: brief rule "no children's data", and Haraka listens to Arabic reading aloud; none of these is Arabic speech.
