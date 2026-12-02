# Licences — every model, dataset and code source used

Rule (brief §2): only ✅ items may ship inside `haraka/`. Research-only items are never shipped or distilled from. Updated each time a dependency is added. CI (`scripts/check_licenses.py`) blocks unlisted model IDs in `haraka/`.

| Item | Type | Licence | Link | Where used | Ships? |
|---|---|---|---|---|---|
| IqraEval MSA_phonetiser (Halabi-derived) | code | **none (no licence file)** | github.com/Iqra-Eval/MSA_phonetiser | test oracle only (scratch, not in repo) | ⛔ no |
| IqraEval interspeech_IqraEval scorer | code | **none (no licence file)** | github.com/Iqra-Eval/interspeech_IqraEval | conformance test oracle only (`tests/test_metrics_conformance.py`, opt-in via env var) | ⛔ no |
| IqraEval 68-phone inventory | phoneme set | facts/standard (symbols only) | vocab/sws_arabic.txt | `haraka/text/phonetiser.py` (re-typed list) | ✅ (inventory only) |
| Haraka starter texts | text | ours (written for this project) | `data_texts/` | toy test set, recording tool | ✅ |
| Noto Sans Arabic | font | SIL OFL 1.1 | fonts.google.com/noto | `sim/` charts | ✅ |
| numpy, scipy, pyyaml, scikit-learn, pandas, soundfile | libs | BSD / MIT | PyPI | everywhere | ✅ |
| PyTorch, torchaudio | libs | BSD-3 | PyPI | E1 (planned) | ✅ |

## Checked on the Hugging Face cards (2026-11-25)
| Item | Licence | Decision |
|---|---|---|
| IqraEval/Iqra_train, Iqra_TTS, Iqra_Extra_IS26, open_testset (QuranMB.v1), QuranMB.v2 | **CC-BY-NC-4.0** | ⛔ research only: benchmark/compare with the literature, never inside the shipped model, never as a distillation teacher (brief §2) — unless the organisers grant written permission |
| IqraEval/Iqra_wav2vec2_base | Apache-2.0 card, but trained on NC data | ⛔ reference point only |
| facebook/wav2vec2-xls-r-300m / -1b | Apache-2.0 | ✅ |
| fsicoli/common_voice_19_0 (Common Voice Arabic mirror) | CC0-1.0 | ✅ clean replacement for Iqra_train audio (Iqra_train is CV-Ar audio + IqraEval labels) |
| MBZUAI/ClArTTS | CC-BY-4.0 | ✅ credit required |
| halabi2016/arabic_speech_corpus | CC-BY-4.0 | ✅ credit required |
| CAMeL-Lab/BAREC-Shared-Task-2025-sent | CC-BY-SA-4.0 | ✅ credit + share-alike |
| harfby/silma-tts | Apache-2.0 | ✅ |

## Planned
| Item | Licence status | Planned use |
|---|---|---|
| CATT / CATT-Whisper | Apache-2.0 ✅ | E4, E2 |
| BAREC | CC-BY-SA-4.0 ✅ (credit + share-alike) | E5 level judge |
