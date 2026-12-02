# Madad — Results

Rules: speaker-disjoint splits; nothing measured on synthetic audio is reported; test sets are evaluated once. Every number links to its run folder in `experiments/` (not committed, reproducible from the scripts and configs).

## E1 — Listening and error detection
### E1 b1 — laptop GPU run, full 51 h (best model so far)
Run: laptop RTX 3050 (4 GB, fp16), config `configs/e1_laptop_b1_frozen_tcn.yaml`; evaluation files in `reports/runs/2026-11-29_e1_laptop_b1_frozen_tcn/`. Same architecture as v0 (frozen XLS-R-300M, layer sum, TCN head 384), trained on **all 50.94 h / 476 speakers** (44,095 clips ≤ 12 s), 12,000 steps, 2 h 38 min. Best dev PER **10.49%** (800 dev clips, 58 speakers). The weights file (best.pt) stayed on the laptop; it is not in this repository.

**Test: Common Voice test, 1,401 clips, 478 speakers never seen in training** (sample drawn on the laptop, so not the identical 1,412-clip sample used for v0).

| Metric | Value |
|---|---|
| PER (vowels included) | **13.09%** (95% CI 12.11–14.17%, speaker bootstrap) |
| RTF on the laptop GPU | 0.025 (40× faster than real time) |

False-alarm proxy (243 human-diacritised clips, 79 speakers; assumes the text was read exactly, so an upper bound):

| Scorer | False alerts / 100 words | 95% CI | Within the 5/100 limit |
|---|---|---|---|
| S1 free decoding | 26.64 | 23.8–29.8 | no |
| S2 forced-alignment GOP τ=2 | 6.38 | 4.9–7.7 | no |
| **S2 forced-alignment GOP τ=4** | **1.50** | 0.8–2.2 | **yes** |
| S3 CTC-GOP τ=4 | 4.17 | 2.9–5.3 | yes (narrowly) |
| S4 error graph ×1 | 4.50 | 3.3–5.5 | yes (narrowly) |
| S4 error graph ×2 | 0.85 | 0.4–1.3 | yes |

Not yet measured for b1: the controlled-error test (recall/precision), because the weights are not on this machine. Until it is, the scorer choice stays the one made on v0 (S2, τ=4), whose false alerts drop from 2.8 (v0) to 1.5 (b1). b1 replaces v0 as the reported listener: lower PER on unseen speakers, trained on 11× more data, same tests otherwise.

### E1 v0 (CPU, 4.7 h; first submission model)
Run: `experiments/2026-11-29_e1_cpu_cached_tcn_v0` (config `configs/e1_cpu_cached_tcn_v0.yaml`). Frozen XLS-R-300M (mean of layers 15–18, features cached on CPU) + TCN head (384). Trained on **4.66 h / 224 speakers** of Common Voice train (the part cached before the deadline). Best dev PER 14.42% at step 500. Stopped at step 1000 because dev PER was flat (14.51%) while training loss kept falling (overfitting on 4.7 h).

**Test: Common Voice test, 1,412 clips, 487 speakers never seen in training** (`eval_cv_test.json`).

| Metric | Value |
|---|---|
| PER (free decoding) | **16.9%** (95% CI over speakers 16.0–18.1%) |

**Scorer comparison.** Same model, same clips.
- *Controlled errors*: 243 human-diacritised test clips (79 speakers). Each has 2 variants, each with one sound changed in the expected text (real audio).
- *False alerts*: the same 243 clips with the unchanged text. Readers are assumed to read as written, so this is an upper bound.

| Scorer | F1 | Recall | Precision | False alerts / 100 words | ≤ 5 ? |
|---|---|---|---|---|---|
| S1 free decoding + alignment | 0.43 | 98.5% | 27.3% | 39.3 | no |
| S2 forced-alignment GOP τ=1 | 0.58 | 71.0% | 48.9% | 13.6 | no |
| S2 τ=2 | 0.64 | 65.7% | 61.7% | 7.9 | no |
| **S2 τ=4** | **0.60** | **48.6%** | **77.8%** | **2.8** | **yes** |
| S3 alignment-free CTC-GOP τ=4 | 0.60 | 59.0% | 60.6% | 6.4 | no |
| S4 error graph ×0.5 | 0.56 | 73.5% | 44.6% | 16.2 | no |
| S4 error graph ×1 | 0.64 | 65.3% | 63.3% | 7.0 | no |
| S4 error graph ×2 | 0.46 | 31.5% | 82.8% | 1.2 | yes |

**Decision:** the rule picks the best F1 among scorers with ≤ 5 false alerts per 100 words, which is **S2 τ=4** (F1 0.60; 2.8 false alerts). Without the constraint, S4 ×1 and S2 τ=2 would score higher F1, but at 7–8 false alerts per 100 words. The thresholds were fixed before the test run, and nothing was tuned on test.

Recall per error type for S2 τ=4:

| Error type | Recall |
|---|---|
| SHADDA_DROP | 95% |
| DOTS | 91% |
| SIMILAR_SOUND | 88% |
| LONG_VOWEL | 65% |
| HARAKA_SUB | 52% |
| SUKUN_DROP | 15% |
| SUKUN_ADD | 0% |
| INSERTION | 0% |

- The vowel-insertion types are the weak spot; they are the target of the vowel-focused listener (E2).
- S4's graph covers them better (SUKUN_DROP 85% at ×1).

Limits:
- Adult voices only.
- Only 4.7 h of training data.
- Labels are partly automatic (CATT).
- The controlled errors are text-side simulations on real audio, not real reading errors.
- The false-alert figures are an upper bound.
- CPU encoder speed (measured separately): RTF ≈ 0.11 for the 18-layer forward pass on 4 cores, after warm-up.

## E11 — Ring camera (simulated views)
Run: `experiments/2026-11-29_e11_ring_sim` (`python -m scripts.eval_ring --n 50`). 50 rendered frames per tashkeel level. Each uses a real sentence, a ring-camera-like crop, rotation, blur, lighting and noise. **Simulated, not field data.**

| Page tashkeel level | Word identified | No word found | Median latency (CPU) |
|---|---|---|---|
| 1 full | 28% | 36% | 1.59 s |
| 2 hard spots | 78% | 6% | 1.51 s |
| 3 shadda only | 74% | 16% | 1.60 s |
| 4 none | 78% | 18% | 1.53 s |

- The OCR (PP-OCRv5 mobile Arabic) reads undiacritised text well and full tashkeel badly.
- Planned fix: use the reading order and what E1 hears to pick the word.

Infrastructure facts (measured):
| Item | Value |
|---|---|
| Phonetiser vs IqraEval reference (1,813 sentences) | 99.83% identical sequences (100% on well-formed text) |
| Our IQRA metrics vs official scorer (400 random utterances) | identical P/R/F1/FRR/CD |
| XLS-R-300M inference on 4 CPU cores | RTF 0.76 |

## E4 — Tashkeel engine
Run: `experiments/2026-11-25_e4_catt_compare` (`python -m scripts.eval_tashkeel`). References are **human** tashkeel. DER over letters the reference marks; "no case" excludes each word's last letter.

| Test set | System | DER | DER no case | WER | WER no case | Guard repairs |
|---|---|---|---|---|---|---|
| ClArTTS test (205 sent., classical) | CATT encoder-decoder | 4.73 | 3.57 | 11.37 | 6.43 | 0% |
| | **CATT encoder-only** | **3.83** | **2.62** | **10.15** | **5.28** | 0% |
| | ED∩EO agreement (91.0% of words auto-accepted) | 2.27 | 1.61 | 5.45 | 2.85 | — |
| Common Voice test, hand-diacritised (400 sent.) | CATT encoder-decoder | 3.87 | 2.84 | 10.56 | 5.91 | 0% |
| | **CATT encoder-only** | **3.05** | **2.36** | **8.92** | **5.32** | 0% |
| | ED∩EO agreement (89.7% of words auto-accepted) | 1.53 | 1.08 | 4.34 | 2.31 | — |

Conclusions:
- **Encoder-only wins on both sets**, the opposite of the CATT README's claim. Choice: EO as the default diacritiser.
- When ED and EO agree, the error rate halves. Product rule: auto-accept agreed words; send disagreements (~10% of words) to the teacher for review.
- Limits: CV sentences may overlap with CATT's training text (unknown), so this may be optimistic. Children's school-style sentences have not been tested yet; this needs a human-verified set.

## E9 — Adaptive engine (simulation v2, reproducible)
Run: `experiments/2026-11-25_e9_sim_v2` (`python sim/haraka_sim_v2.py --runs 300`). The human's virtual children (`sim/harakat_sim.py`) drive the real `haraka/e9_adapt` code. Table: % of 300 cycles in which the end-of-cycle decision matched the expected one.

| Detector | Mastery | Referral rule | Sara | Omar | Layan | Yousef | Maryam | Mean |
|---|---|---|---|---|---|---|---|---|
| good | ratio | one (original) | 96 | 98 | 70 | 96 | 98 | 91.4 |
| good | ratio | two (AND of last 2) | 100 | 98 | **49** | 96 | 98 | 88.0 |
| good | ratio | **avg2 (mean of last 2)** | 99 | 98 | **76** | 96 | 98 | **93.3** |
| good | bkt | avg2 | 100 | 98 | 73 | 95 | 98 | 92.8 |
| weak | ratio | one / two / avg2 | 71/85/76 | 89/95/92 | 74/52/80 | 35/35/35 | 97/97/97 | 73.3/72.7/75.9 |
| no_dialect | ratio | one / two / avg2 | 92/97/96 | 98/98/98 | 77/56/80 | 1/1/1 | 97/97/97 | 72.9/69.8/74.3 |

Conclusions:
- **`avg2` was best in all 6 detector × mastery settings** and is now the default (`haraka/e9_adapt/decisions.py`). With the good detector, Yousef's wrong referrals drop from 4.3% to 0.7% and Sara's from 4.3% to 0.3–1%, and Layan is caught more often (70 → 76%).
- "Two consecutive" as an AND (the literal reading of the earlier note) halves Layan's referrals, so it was rejected.
- BKT ≈ the original ratio estimate, so we keep the simpler one (tie rule).
- **The detector matters far more than the decision rule.** With a dialect-blind detector, Yousef (normal reader, strong dialect) never gets the right decision (1%). This is the case for E3.
- Next: replace the hand-set detector with E1's measured per-feature recall and false-alarm rates (`--detector-json`) once E1 is trained.
