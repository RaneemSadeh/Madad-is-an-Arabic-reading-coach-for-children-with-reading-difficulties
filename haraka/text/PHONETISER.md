# Haraka phonetiser — design and validation

**What:** `haraka/text/phonetiser.py` turns diacritised MSA text into the IqraEval 68-phone inventory and records, for every phone, the source characters (letter/diacritic span) that produced it. That span is how a phone error becomes "the kasra on the 2nd letter of word 3".

**Why our own:** IqraEval's reference phonetiser (github.com/Iqra-Eval/MSA_phonetiser, derived from github.com/nawarhalabi/Arabic-Phonetiser) has **no licence file**, so we can't ship it. It also gives no grapheme provenance. We wrote ours from scratch and use the reference **only as a test oracle** (never vendored, never shipped).

## Validation against the reference (brief §13.2: target ≥ 99.5% identical sequences)
Test data: `sample.csv` from the MSA_phonetiser repo (1,813 news-style sentences; not committed — no licence).

| Mode | Identical to reference | Notes |
|---|---|---|
| `iqra` | **1810 / 1813 = 99.83%** | all 3 differences are malformed input (tanwin typed before shadda; duplicated fatha). Our normaliser fixes mark order, the reference doesn't. On well-formed text: 100%. |
| `haraka` | 1782 / 1813 (98.3%) | the 31 extra differences are intentional fixes, listed below |

Re-run: `python -I <scratch>/run_ref.py <MSA_phonetiser> sample.csv ref.tsv`, then compare with `phoneme_string(text, "iqra")` (procedure in `reports/PROGRESS.md`).

## Modes
- `iqra`: reproduces the label conventions of IqraEval data (use it to relabel/compare with Iqra_train, QuranMB).
- `haraka` (default for assessment): fixes pronunciation quirks a child-reading coach must get right:

| Fix | Example | iqra | haraka |
|---|---|---|---|
| silent wasl alif after wa-/fa- | وَانْتِشَارِ | w **aa** n t i … | w **a** n t i … |
| initial wasl pronounced | اصْطَفَّ | S T a ff a | **< I** S T a ff a |
| wa + alif + voweled lam is long | وَالِدٌ | w **a** l i d u n | w **aa** l i d u n |
| fathatan before final alif (modern spelling) | كِتَابًا | … b a n **aa** | … b a n |
| sentence-initial Allah | اللَّهُ | < a l ll a h u | < a ll AA h u |
| mark order (both modes) | لَّ typed fatha-first | l l aa | ll a |

**Open question (experiment for E1):** should we relabel IqraEval training text with `haraka` mode? It's more correct, but differs from the official labels used for the QuranMB benchmark. Plan: train with official labels; test `haraka`-relabelled stage 2 as one experiment.

## Known limits
- Emphatic vowel colouring (a/A, u/U…) follows the reference's context rules. For Haraka verdicts a↔A is treated as the same phoneme (`alignment.equivalent`).
- Pausal forms (waqf) are not applied: case endings are always pronounced as written. The tashkeel is the reference.
- `variants.yaml` symbols G/J (/g/, /ʒ/) are not in the 68-phone set; see E3.
