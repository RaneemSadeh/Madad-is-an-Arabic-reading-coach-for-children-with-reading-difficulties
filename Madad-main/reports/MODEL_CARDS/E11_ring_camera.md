# Model card — E11 ring camera (word under the fingertip)

**What it does:** Arabic OCR with word boxes (RapidOCR + PaddleOCR PP-OCRv5 mobile Arabic, Apache-2.0, ONNX, CPU) → the word box just above the calibrated fingertip position → matched (letters only, OCR confusions folded, reading order as tie-break) to the page Madad gave the child → the page's diacritised word → phonetiser → expected phones for E1.
**Why match to the page:** the OCR reads undiacritised Arabic well but not tashkeel; the page supplies the correct tashkeel.
**Results (simulated views only):** `experiments/2026-11-29_e11_ring_sim/metrics.json`: word identified 78% / 74% / 78% at ladder levels 2–4, 28% with full tashkeel (level 1); median 1.5 s per frame on CPU.
**Limits:** no real ring footage yet; full tashkeel is the weak case (planned: combine with reading order and with what E1 hears); handwriting not supported.
