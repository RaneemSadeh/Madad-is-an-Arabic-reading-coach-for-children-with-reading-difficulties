# E1 design — listening and error detection

## Problem
Input: audio + the expected diacritised text. Output: for every expected phone, a verdict (correct / error type) with a confidence, mapped back to a letter or diacritic. We already know the text, so this is **verification, not recognition**. The cost that matters most is false alarms on correct readers of any dialect: FRR, and false alerts per 100 words.

## Acoustic model
CTC phone recogniser over the IqraEval 68-phone inventory (+ blank): a self-supervised encoder (XLS-R-300M first) with a small head (linear / BiLSTM / TCN / Transformer; weighted layer sum vs last layer). It outputs frame log-posteriors `L[T, V]`. **Every scorer below consumes only `L`**, so scorers and backbones can be compared independently.

Training data must be licence-clean (`LICENSES.md`): Common Voice Arabic (CC0) relabelled by us (CATT tashkeel → our phonetiser), ClArTTS, our volunteers, our synthetic SILMA errors. IqraEval (CC-BY-NC) is used for benchmarking only.

## Scorers (all implemented, all compared by the harness)
| ID | File | Idea | Expected failure mode |
|---|---|---|---|
| S1 | `decode_constrained.py: free_decode` | greedy CTC → NW alignment to the expected sequence | the LM-free recogniser over-flags (insertions/substitutions on noisy frames) → high FRR |
| S2 | `gop.py: gop_forced` | forced-align the expected sequence; per segment GOP = mean log P(expected) − mean max log P(competitor) | alignment errors spread to neighbours; deletions hard to see |
| S3 | `gop.py: gop_ctc_free` | alignment-free: log P(expected seq) vs log P(seq with one plausible substitution/deletion at k), via CTC forward | cost O(N·K) CTC passes; restricted to plausible alternatives |
| S4 | `decode_constrained.py: ErrorGraphDecoder` | per-utterance token DAG: the expected path plus only plausible alternatives per slot (vowel confusions, sukun↔vowel, shadda drop/add, dot partners, similar sounds, E3 dialect variants at cost 0, vowel insertion after a sukun consonant, phone and word skips), each with a penalty. CTC Viterbi over the DAG; the arcs taken are the errors | penalties need tuning; an error outside the plausible set is invisible (by design: fewer false alarms) |
| S5 | S4 + rescoring | error-arc priors from error statistics (n-gram over error types / phone context) | needs real error data |
| S6 | `fusion.py` | logistic regression / GBM over per-slot features (S2 GOP, S3 LPR, S4 margin, duration, E2 agreement, dialect flag), calibrated per phone class | needs dev_volunteer labels |

### S4 details
- **Graph.** Slot k has nodes {canonical (cost 0), alternatives (cost λ_type)}. Edges: every node of slot k → every node of slot k+1; skip edges k → k+2 (phone deletion, cost λ_del); optional insertion nodes between slots (only vowels after a consonant followed by a consonant, i.e. a sukun position: SUKUN_ADD, cost λ_ins); word-skip edges from the last slot of word w−1 to the first slot of word w+1 (cost λ_skip).
- **CTC over a DAG.** Each node a has states (blank-before_a, label_a), plus a final blank. Transitions: stay, blank_a→label_a, label_a→blank_c / label_c for successors c (label_c only if the label differs: CTC rule). Entering a node adds its edge and node cost. Viterbi with padded predecessor matrices (numpy, O(T·S·M)).
- **Confidence.** For each flagged slot, the margin = (best path score with the slot forced to canonical) − (best path score), in nats. Used for calibration and fusion.
- **Dialect.** In `fluency` mode, E3 variants are cost-0 alternatives labelled DIALECT_OK (never reported as errors). Vowels never get dialect alternatives.

## Calibration
Thresholds (λ for S4, τ for S2/S3) are tuned on dev sets only, per phone class (short vowel / long vowel / geminate / consonant), to meet the false-alarm constraint. Platt/isotonic calibration on margins, plus reliability diagrams.

## Plan
1. All scorers unit-tested on synthetic posteriors (`synthetic.py`). Tests only, never reported.
2. B1 frozen XLS-R + linear/TCN head on licence-clean data → real posteriors → harness on `iqra_extra_dev`/QuranMB (research comparison) and the volunteer dev set.
3. Grid: scorer × head × schedule, chosen by the selection rule.
