<p align="center">
  <img src="docs/figures/hero.png" alt="Madad: an AI reading coach that sees the word under the child's finger and hears every short vowel" width="100%">
</p>

<p align="center">
  <b>مَدَد · Madad</b> is an Arabic reading coach for children with reading difficulties.<br>
  A camera ring <b>sees</b> the word under the child's finger. A speech model <b>hears</b> how it is read, down to the short vowel.<br>
  An adaptive coach <b>removes tashkeel step by step</b>, and the specialist gets a <b>draft plan</b> to edit and approve.
</p>

<p align="center">
  <img alt="PER 13.1%" src="https://img.shields.io/badge/phone%20error-13.1%25%20on%20unseen%20speakers-ff5b35?style=flat-square">
  <img alt="False alerts" src="https://img.shields.io/badge/false%20alerts-1.5%20per%20100%20words-ff8a3d?style=flat-square">
  <img alt="No child data" src="https://img.shields.io/badge/training%20data-adults%20only%2C%20open%20licences-4e2449?style=flat-square">
  <img alt="Offline" src="https://img.shields.io/badge/runs-offline%20on%20CPU-4a6cff?style=flat-square">
  <img alt="Python" src="https://img.shields.io/badge/python-3.11-3776ab?style=flat-square">
  <img alt="ADC26" src="https://img.shields.io/badge/ADC26-Kuwait%20Dyslexia%20Association-6b3a62?style=flat-square">
</p>

<p align="center">
  <img src="docs/media/madad_demo.gif" alt="Animated demo: a child points at a word with the Madad ring; the ring camera boxes the word, the microphone hears a missing shadda, and the child tries again" width="85%"><br>
  <sub>3D animation of the prototype: big view → zoom to the book → the ring's live camera view. <a href="docs/media/madad_ring_demo.mp4">Full-quality MP4</a></sub>
</p>

---

## Why Madad

In Arabic, short vowels carry meaning: **دَرَسَ** (he studied), **دَرَّسَ** (he taught) and **دُرِسَ** (it was studied) differ only in their marks. Children with reading difficulties struggle with exactly these marks. Yet school books drop tashkeel within a year or two, and nobody has time to listen to every child read aloud every day.

| The gap | What Madad does |
|---|---|
| No one listens daily | A speech model checks every word the child reads aloud, sound by sound |
| Tashkeel disappears overnight | A 4-level ladder removes marks only from words the child has mastered |
| Dialect is flagged as error | A dialect guard accepts known variants and never relaxes on vowels |
| The specialist starts from a blank page | Daily indicators become a draft plan: up to 3 goals, exercises, order |

> **Madad is a training and screening aid, not a diagnosis.** Its outputs are reading indicators for teachers and specialists; every decision stays with the specialist.

## How it works

<p align="center"><img src="docs/figures/journey.png" alt="One reading moment: the child points and reads, Madad sees the word and hears every sound, the coach adapts and the specialist gets a draft plan" width="92%"></p>

The page gives the expected sounds, so the listener only has to judge each sound, not guess the word:

<p align="center"><img src="docs/figures/listener.png" alt="Listener pipeline: audio, frozen XLS-R, TCN head, 68 phone probabilities, forced alignment to the page word, goodness of pronunciation, with a worked example of a missing shadda" width="92%"></p>

<p align="center"><img src="docs/figures/errors.png" alt="Six error types with example words and catch rates: short vowels 52%, sukun 15%, shadda 95%, long vowels 65%, dots 91%, similar sounds 88%" width="92%"></p>

<p align="center"><img src="docs/figures/ladder.png" alt="Adaptive tashkeel ladder: four levels from full tashkeel to none, word by word, with mastery, mistake and spaced-review rules" width="92%"></p>

| Module | Code | What it does |
|---|---|---|
| **Ring camera (E11)** | [`haraka/e11_ring/`](haraka/e11_ring) | RapidOCR + PP-OCRv5 Arabic finds word boxes, picks the box above the calibrated fingertip, and matches it to the known page text with letter folding and edit distance |
| **Phonetiser** | [`haraka/text/phonetiser.py`](haraka/text/phonetiser.py) | Diacritised text → 68 IqraEval phones (99.8% agreement with the reference) |
| **Diacritiser (E4)** | [`haraka/e4_tashkeel/`](haraka/e4_tashkeel) | CATT restores tashkeel on new text; a guard rejects any letter change; disagreements go to a teacher |
| **Listener (E1)** | [`haraka/e1_listen/`](haraka/e1_listen) | Frozen XLS-R-300M + TCN head, CTC over 68 phones + blank |
| **Error scorer** | [`haraka/e1_listen/`](haraka/e1_listen) | Four scorers compared on the same tests; forced-alignment GOP (τ = 4) chosen under the false-alert limit |
| **Dialect guard (E3)** | [`haraka/e3_dialect/`](haraka/e3_dialect) | Accepted dialect variants (e.g. qaf, jim) in fluency mode; zero tolerance on vowels |
| **Adaptive coach (E9)** | [`haraka/e9_adapt/`](haraka/e9_adapt), [`sim/`](sim) | 4-level tashkeel ladder, spaced review (1-3-7-14 days), referral suggested only when progress stays slow over two measurements |
| **Draft plan (E10)** | [`haraka/e10_reports/`](haraka/e10_reports) | Up to 3 measurable goals with exercises; the specialist edits and approves, and kept/removed items are logged |

## Results

<p align="center"><img src="docs/figures/data.png" alt="Data and evaluation rules: Common Voice adults train the model; unseen speakers, children's recordings and IqraEval only measure it" width="92%"></p>

<p align="center"><img src="docs/figures/results.png" alt="Results: 13.1% phone error rate, 1.5 false alerts per 100 words, 99.8% phonetiser agreement" width="92%"></p>

**Listener, Common Voice Arabic test, speakers never seen in training**

| Model | Training data | Test | Phone error rate | False alerts / 100 words (S2, τ=4) |
|---|---|---|---|---|
| v0 (CPU, cached features) | 4.7 h · 224 speakers | 1,412 clips · 487 speakers | 16.9% (16.0–18.1) | 2.8 |
| **b1 (laptop GPU)** | **50.9 h · 476 speakers** | 1,401 clips · 478 speakers | **13.1% (12.1–14.2)** | **1.5** |

On v0, a controlled-error test was run: real recordings, with one sound changed in the expected text. It shows S2 τ=4 catches **49% of errors**, and **78% of its alerts are real errors**. It is strongest on dropped shadda (95%), dots (91%) and similar sounds (88%), and weakest on an added vowel over a sukun, which is the next thing to fix. Full tables, confidence intervals and scorer comparisons: [`reports/RESULTS.md`](reports/RESULTS.md).

| Other components | Result | Measured on |
|---|---|---|
| Phonetiser vs IqraEval reference | 99.8% (1,810 / 1,813 words) | IqraEval reference sample |
| Auto-diacritisation (CATT) | 3.05% diacritic error rate | human-diacritised sentences |
| Ring camera finds the right word | 74–78% (partial or no tashkeel), 28% (full tashkeel) | simulated camera views |
| Adaptive coach, correct decision | 93% of runs | simulated children, 8 weeks |

Simulation figures describe the design, not outcomes for real children.

## Principles

- **No children's data in training, ever.** The listener learns from adult volunteers' speech (Common Voice Arabic, CC0). Children's recordings (Little STT) are used for evaluation only.
- **Speaker-disjoint splits.** No speaker appears in both training and testing. Test sets are evaluated once.
- **Honest numbers.** Nothing measured on synthetic audio is reported as a result. Every number comes with its test set and confidence interval.
- **Open licences only.** Research-only data (IqraEval, CC-BY-NC) is used for benchmarking, never for training. See [`LICENSES.md`](LICENSES.md).
- **The specialist decides.** The draft plan is labelled «مسودة خطة — ليست خطة» (a draft plan, not a plan).

## Quick start

```bash
uv venv -p 3.11 .venv && . .venv/bin/activate
uv pip install -e ".[dev]"     # core + tests
uv pip install -e ".[ml]"      # models: torch, transformers, rapidocr ...
pytest -q
```

### Demos

```bash
# Ring camera, live webcam: point at a word on the printed page (press c and click to set the fingertip)
python -m scripts.ring_demo --page data_texts/demo_page.txt
python -m scripts.ring_demo --image photo.jpg --page data_texts/demo_page.txt

# Listening: a recording + its text -> which words look misread, plus a result card
python -m scripts.demo_e1 experiments/<run> --audio reading.wav \
  --text "ذَهَبَ الْوَلَدُ إِلَى الْمَدْرَسَةِ" --png card.png

# Specialist draft plan from measured indicators
python -c "from haraka.e10_reports.draft_plan import *; print(to_markdown(draft({'sukun': (30, 100)}, {'sukun': 1}, [40, 52], 0.9)))"
```

### Reproduce the listener

```bash
python scripts/download_data.py --groups models cv
python scripts/extract_cv_audio.py
python -m scripts.prepare_cv --no-ed                         # clean labels, speaker-disjoint splits

# GPU: same recipe as b1 (b1 itself used extra 4 GB memory options not yet merged here)
python -m haraka.e1_listen.train configs/e1_kaggle_b1_frozen_tcn.yaml
# or CPU only: cache frozen features, then train the head
python -m scripts.cache_feats --hours-budget 8
python -m haraka.e1_listen.train_cached configs/e1_cpu_cached_tcn.yaml

python -m scripts.eval_e1_cv experiments/<run> --n 1200     # PER, false-alarm proxy, controlled errors
python -m scripts.eval_ring --n 50                          # ring camera, simulated views
```

Notebook builders for Colab and Kaggle live in [`colab/`](colab) and [`kaggle/`](kaggle).

## Repository layout

```
haraka/          the package: taxonomy, text/ (phonetiser), e1_listen, e4 tashkeel, e10_reports, e11_ring ...
eval/            evaluation harness, IQRA-style metrics, manifests
scripts/         data preparation, training helpers, evaluation, demos
configs/         experiment configs (one YAML per run)
sim/             simulated-children model of the adaptive coach
reports/         RESULTS.md, PROGRESS.md, DECISIONS.md, model cards, submission material
docs/figures/    README figures (HTML sources + render.js)
tests/           pytest suite
```

Figures are rendered from HTML: `node docs/figures/render.js`. The 3D animation source is in `docs/animation/` (three.js; the three third-party models are not committed, see its README).

The Python package keeps its working name `haraka`.

## Roadmap

- [x] Phonetiser, diacritiser guard, evaluation harness with speaker bootstraps
- [x] Listener v0 (CPU) and b1 (51 h, laptop GPU), four scorers compared
- [x] Ring-camera word finder (OCR + page matching), simulated evaluation
- [x] Adaptive ladder and specialist draft plan
- [ ] Controlled-error test and IqraEval benchmark for b1 (choose between S2 and S4)
- [ ] Children's speech check on Little STT (evaluation only)
- [ ] Real ring-camera footage; reading-order and audio cues for fully diacritised pages
- [ ] Recordings from consenting adult volunteers with dialect coverage

## Acknowledgements

Built for the **ADC26** competition of the Kuwait Dyslexia Association. It relies on Common Voice Arabic (CC0), XLS-R (Apache-2.0), CATT (Apache-2.0), RapidOCR / PP-OCR (Apache-2.0), and the IqraEval phone inventory and benchmark. Every source and licence is listed in [`LICENSES.md`](LICENSES.md).
