# Model card — E1 listener (reading-error indicators)

**What it does:** turns a recording of someone reading aloud into Arabic phone posteriors (68 phones + blank), then compares them with the phones expected from the diacritised text, sound by sound (scorers S1–S4; S4 = error-graph decoding with dialect variants and per-error confidence margins).
**Output:** reading-error indicators per word (error type + confidence). Never a diagnosis.

| Item | Value |
|---|---|
| Encoder | facebook/wav2vec2-xls-r-300m (Apache-2.0), frozen; mean of hidden layers 15–18 |
| Head | 4-block dilated TCN (384 channels), CTC |
| Training data | Common Voice 19 Arabic (CC0), adults only ('teens' excluded); speaker-disjoint from dev/test |
| Labels | human tashkeel when ≥95% complete, else CATT encoder-only + letter guard; phones from our phonetiser |
| Not used for training | IqraEval data (CC-BY-NC, benchmark only), any children's data |
| Results | `reports/RESULTS.md` (PER with speaker CIs; false alerts / 100 words; controlled-error recall per type) |

**Known limits:** adult voices only (children not yet tested); labels partly automatic (CATT); Common Voice sentences are not school texts; false-alarm figures are measured on clips assumed read as written (upper bound); controlled errors are simulated on the text side (real audio), not real reading errors.
**Intended use:** daily practice support with teacher/specialist oversight; the confidence margin decides whether a flag is shown.
