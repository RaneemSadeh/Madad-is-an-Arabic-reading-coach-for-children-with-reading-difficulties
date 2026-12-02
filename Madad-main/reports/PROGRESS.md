# Haraka — Progress Report

_Last update: 2026-11-25 (day 1, evening)_

## Summary
Day-1 foundations are done and tested: repo, licence gate, taxonomy, phonetiser, **evaluation harness + metrics**, synthetic error generator, recording and labelling tools, volunteer split tool, E3 dialect guard (v0). The harness runs end-to-end on dummy systems, which is the brief's day 1–2 exit criterion.
**Model training has not started.** It is blocked on Hugging Face access and a GPU (see Blockers).

## What works (with numbers)

| Item | Status | Evidence |
|---|---|---|
| Repo layout, `pyproject.toml` (Py 3.11), ruff, CI workflow | ✅ | `ruff check .` clean |
| Licence gate (`scripts/check_licenses.py` + `licenses_allowlist.yaml`) | ✅ | test proves it blocks `utter-project/mHuBERT-147` |
| Banned-words gate (no diagnosis words in parent/teacher text) | ✅ | `scripts/check_banned_words.py` |
| `haraka/taxonomy.py` | ✅ | one shared error taxonomy, letter groups for DOTS/SIMILAR |
| Phonetiser (written from scratch, with letter/diacritic provenance) | ✅ | **99.83% identical** to IqraEval's reference on 1,813 sentences (target 99.5%); all 3 differences are malformed input that we normalise; 100% on well-formed text. Details: `haraka/text/PHONETISER.md` |
| `haraka` phonetiser mode | ✅ | fixes 5 pronunciation quirks of the reference labels (wasl after wa-/fa-, وَالِد, كِتَابًا, …), each with a test |
| `eval/metrics.py` | ✅ | IQRA P/R/F1/FRR/FAR/Correct-Diagnosis/PER **match the official IqraEval scorer exactly** on 400 random utterances (`tests/test_metrics_conformance.py`); plus per-error-type recall/precision, word-level F1, false alerts / 100 correct words per dialect, speaker bootstrap 95% CIs, selection score §6.3 |
| `eval/harness.py` | ✅ | manifests → `metrics.json`, `confusions.csv`, `details.tsv`; synthetic sets auto-flagged `reportable: false` |
| E3 dialect guard v0 (`variants.yaml`, `guard.py`) | ✅ | strict_msa / fluency modes; vowels never excused (tested) |
| `scripts/make_synthetic_errors.py` | ✅ | text-level injection of 9 error types with exact labels |
| `scripts/record_cli.py`, `scripts/label_cli.py`, `scripts/make_volunteer_splits.py` | ✅ (needs a mic to try) | consent + adult gates; random speaker IDs; frozen speaker-disjoint splits (≥30% test per dialect), tested |
| Volunteer guide + consent **drafts** | ✅ draft | `reports/volunteers/` (for you to approve + legal review) |
| Your simulation in `sim/` | ✅ runs | see finding 2 |
| Tests | ✅ | 25 passed, 1 opt-in conformance test (passes locally) |

Harness smoke numbers (toy set: text-level synthetic labels, no audio, **not reportable**, sanity only): accept-all F1 0.00 / FRR 0.00 · oracle F1 1.00 · random 5% flags F1 0.05.

## Update (day 1, late) — numbers in `reports/RESULTS.md`
- Decisions recorded in `reports/DECISIONS.md` (clean data only; ≤5 false alerts/100 words per dialect, now enforced as `constraints_ok` in the harness).
- **E4:** CATT encoder-only beats encoder-decoder on human tashkeel (DER 3.05% vs 3.87% on Common Voice, 3.83% vs 4.73% on ClArTTS). Where both agree, DER drops to 1.5–2.3%. Letter guard: 0 repairs needed.
- **E9:** simulation ported onto the real adaptive engine, now exactly reproducible. New referral rule `avg2` (mean of the last two measurements) was best in all 6 settings and is now the default.
- **E1:** all 4 scorers (S1–S4) + model (4 heads, layer sum, freezing options) + training script + harness integration. CPU smoke runs pass. Real training needs a GPU (CPU: ~90 s per step).
- **Common Voice → clean training data:** audio extracted (91k clips). Labelling in progress (human tashkeel when ≥95% complete, else CATT-EO + guard; ED/EO agreement stored as a label-confidence signal). Speaker-disjoint (dev/test speakers removed from training). Age filter: 'teens' excluded; unknown-age clips kept (see question).

## Update (day 1, evening)
- **Volunteer guide + consent: approved by the project lead.** Recording can start (`scripts/record_cli.py`).
- **Licences checked on the HF cards:** every IqraEval dataset is **CC-BY-NC-4.0** → research/benchmark only (brief §2). Clean replacements downloaded: Common Voice Arabic (CC0; it is the audio inside Iqra_train), ClArTTS (CC-BY-4.0), BAREC (CC-BY-SA-4.0), XLS-R-300M (Apache-2.0). XLS-R-1B and SILMA (`harfby/silma-tts`) confirmed Apache-2.0. → Our volunteers are the **only licence-clean real-error data**.
- **Downloaded** (7.3 GB in `data/`, not committed): XLS-R-300M, Common Voice 19 Arabic, ClArTTS, BAREC, QuranMB.v1 (`IqraEval/open_testset`: audio + IDs only; reference labels must be fetched separately). Iqra_Extra_IS26 needs an HF token + accepting its terms.
- **E1 scorers built and unit-tested on synthetic posteriors** (tests only): S1 free decoding, **S4 error-graph decoding** (CTC Viterbi over a per-utterance graph of plausible errors, dialect variants at cost 0 in fluency mode, vowel insertion at sukun positions, word skips, per-error confidence margins). Design: `haraka/e1_listen/design.md`. 32 tests pass.
- **Real measurement:** XLS-R-300M forward pass on this CPU: **RTF 0.76** (3.9 s clip in 2.96 s). OK for a CPU demo, too slow to train on ~80 h here → GPU still needed.

## Findings worth your attention

1. **Phone-level FRR understates what a teacher sees.** On the toy set, flagging 5% of correct phones gave **29 false alerts per 100 correct words**, because a word has ~6 phones. Roughly: false alerts/100w ≈ 100·(1−(1−FRR)^6). FRR 2% (the brief's target) still means **~11 false alerts per 100 words**. Your simulation's "good" detector (3.9/100w) needs a phone FRR of **≈0.7%**. So I'll treat the word-level false-alert rate as the primary false-alarm constraint, and report FRR alongside it. Proposal: keep the §6.3 formula, and add the constraint "false alerts ≤ 5 per 100 words for every dialect". **Your decision.**
2. **The simulation isn't bit-reproducible.** It loops over Python sets, whose order changes with hash randomisation, so each run uses its random numbers in a different order. Re-running your file gave wrong referrals of 3/62/76% vs your 5/66/78% (good/weak/no-dialect). The conclusions are unchanged. The E9 port will iterate in sorted order, so results become exactly reproducible.

## Blockers / what I need from you
1. ~~Hugging Face is blocked~~ **fixed.** Was: by this cloud environment's network policy: `huggingface.co` returns 403, and `download.pytorch.org` is also blocked; PyPI and GitHub work. Without HF I can't download XLS-R, the IqraEval datasets, CATT, SILMA or BAREC. **Fix:** in the environment settings (cloud environment menu → Edit → Network access), add `huggingface.co`, `cdn-lfs.huggingface.co`, `cas-bridge.xethub.hf.co` and `*.hf.co` to Allowed domains, or choose broader access. Docs: https://code.claude.com/docs/en/cloud-environments#network-access
2. **HF token** (read scope) for gated datasets/models (IqraEval may be gated).
3. **GPU.** This container is CPU-only (4 cores, 15 GB RAM). Frozen-encoder XLS-R experiments are possible on CPU only at toy scale. Which GPU do you have (Colab Pro / Kaggle / cloud)? Option: I write the training scripts here and you (or a GPU session) run them.
4. **Missing attachments.** Only the brief and the simulation arrived. The **plan PDF, dataset report, Datasets_and_Models_and_Tuning.pdf and Licences.pdf did not come through**. Please re-attach them.
5. **Licence confirmations (VERIFY items):** IqraEval data/models (needed for E1 training!), XLS-R-1B, Omnilingual, w2v-BERT 2.0, NVIDIA FastConformer, Sadeed, NAMAA, Qari/Baseer. Also: may I use Arabic Little STT (children's data) **for evaluation only**? Until you say yes, I won't touch it.
6. **Volunteers:** approve the guide and consent drafts, then start recording, even 5–10 adults per dialect helps. Also please have a native speaker check the tashkeel of `data_texts/haraka_starter_texts.txt` (24 sentences I wrote).
7. **Submission deadline** (assumed ~6 Dec 2026).

## Next steps (in order)
1. As soon as HF works: download scripts + manifests for Iqra_train / Iqra_Extra / QuranMB, speaker-disjoint `iqra_extra_dev`, `data/SPLITS.md`.
2. E1 code that needs no downloads, so it's ready when data arrives: CTC model wrapper, S1 (free decoding + NW), S2 (forced alignment + GOP), S3 (alignment-free CTC-GOP), `design.md` + implementation of S4 (error-graph decoding). Unit-tested on synthetic posteriors.
3. E9: port the simulation into `haraka/e9_adapt/` (deterministic, with the two-measurement referral rule), then BKT / half-life regression comparison.
4. E4 tashkeel guard + ladder renderer (CATT once downloadable).

## Update (day 1, night) — clean E1 training data ready
Common Voice 19 Arabic (CC0), labelled with human tashkeel where ≥95% complete, else CATT-EO + letter guard; phonemes from our phonetiser. Teens excluded. Speaker-disjoint (0 overlap checked at train time).

| Split | Clips | Hours | Speakers | Human tashkeel |
|---|---|---|---|---|
| train (CV train+other minus dev/test speakers) | 44,099 | 50.96 | 476 | 9.6% |
| dev | 9,986 | 12.31 | 58 | 5.6% |
| test | 10,021 | 12.13 | 956 | 2.4% (243 clips, 79 speakers) |

- `catt_full_agree` is not meaningful in this run (`--no-ed` skipped the second model).
- Fixed: the false-alarm proxy now always uses **all 243** human-diacritised test clips (the random sample alone would have had ~29). Colab notebook rebuilt.
- Training runs on Google Colab (Kaggle phone verification stuck). Waiting for `haraka_results.zip`.

## Update (day 5) — E10 draft plan for the specialist
- Organisers' posts say the ideal AI output is a **draft plan the specialist edits**. Built `haraka/e10_reports/draft_plan.py`: measured indicators → up to 3 measurable goals (halve the error rate in 4 weeks, floor 5%), exercises within a 15-minute session, foundation order (vowels → sukun → shadda → long → dots → similar sounds), "not enough evidence" when a skill has <20 attempts, progress indicator from E9 (avg2 rule), similar approved cases, and `compare()` to measure how much of each draft specialists keep. Arabic output headed "مسودة خطة — ليست خطة". 4 new tests; 46 pass.
- The 5 links reviewed: none usable (children's data / other languages / other modalities). See DECISIONS.md.
- E1 training still waits on the Colab run.

## Update (day 5) — first Colab run: crashed at step 1, cause found and fixed
- `haraka_results.zip` held only `train_log.jsonl` with step 1 (loss 26.2) and no checkpoint. Replaying the real data loader here reproduced the crash: `KeyError: 'aaaa'`.
- **Cause:** a shadda typed on the alif of lam-alif (إِلاَّ → "l aaaa"), plus diacritiser noise on alif maqsura (الْمُوسِيقَىِّ), produced phones outside the 68-phone set. Only 92 of 64,106 clips were affected (69 train / 11 dev / 12 test), but the first batch containing one crashed training. The notebook's output filter hid the error message.
- **Fixes:** phonetiser (lam-alif marks belong to the lam; shadda on other long vowels dropped; reference agreement unchanged at 1810/1813; new test); data prep and the manifest reader drop any label with an unknown phone; training skips out-of-memory batches, checkpoints every 500 steps and **resumes** after a disconnect (tested); the notebook now shows all output, keeps a full log at `MyDrive/haraka_runs/colab_log.txt`, and stops at the first failing step.

## Update (day 5, submission day) — E1 v0 measured, ring camera, submission material
- **E1 v0:** frozen XLS-R-300M features cached on CPU (no GPU needed), TCN head trained on 4.66 h / 224 speakers.
  - **PER 16.9%** (CI 16.0–18.1%) on 1,412 clips from 487 unseen speakers.
  - Chosen scorer **S2 τ=4**: F1 0.60 on controlled errors; **2.8 false alerts per 100 words** (limit 5).
  - Weak spot: vowel insertion at sukun.
  - Full table: RESULTS.md.
- **E11 ring camera (new):** OCR word under the fingertip, matched to the page's diacritised text. On simulated views it finds the right word in 74–78% of frames at ladder levels 2–4, but only 28% with full tashkeel. Live demo: `scripts/ring_demo.py`.
- **Demos:** `scripts/ring_demo.py`, `scripts/demo_e1.py` (result card), E10 draft plan.
- **Submission:** `reports/submission/` holds:
  - Arabic form texts;
  - the video script;
  - the participation file (Word);
  - the animated HTML deck (also published as an artifact).
- **Running now:** caching more training audio for E1 v1. v1 replaces v0 only if it is better on the same tests.

## 2026-11-30 — b1 results and public README
- Laptop GPU run b1 (51 h, 476 speakers): PER 13.1% (12.1–14.2) on 478 unseen speakers; S2 τ=4 false alerts 1.5/100 words. Now the reported listener (`reports/RESULTS.md`). Weights stay on the laptop; controlled-error test for b1 still to run.
- CPU v1 caching stopped (container restart); superseded by b1.
- New README with four figures (`docs/figures/`, rendered from HTML with `node docs/figures/render.js`). Demo GIF slot ready at `docs/media/haraka_demo.gif`.
