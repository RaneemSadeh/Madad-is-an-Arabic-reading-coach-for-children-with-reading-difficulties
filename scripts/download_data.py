"""Download models and datasets into data/ (not committed). Licences: see LICENSES.md.

    python scripts/download_data.py --groups models clean research

clean    : shippable data (Common Voice Arabic CC0, ClArTTS CC-BY-4.0, BAREC CC-BY-SA-4.0)
research : IqraEval sets (CC-BY-NC-4.0) -> benchmarking/comparison ONLY, never in shipped models
models   : allowlisted backbones
"""
from __future__ import annotations

import argparse
from pathlib import Path

from huggingface_hub import snapshot_download

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

GROUPS = {
    "models": [
        ("model", "facebook/wav2vec2-xls-r-300m", None),
    ],
    "clean": [
        ("dataset", "fsicoli/common_voice_19_0",
         ["transcript/ar/*", "audio/ar/train/*", "audio/ar/dev/*", "audio/ar/test/*", "audio/ar/other/*"]),
        ("dataset", "MBZUAI/ClArTTS", None),
        ("dataset", "CAMeL-Lab/BAREC-Shared-Task-2025-sent", None),
    ],
    "research": [  # CC-BY-NC-4.0: research/benchmark only
        ("dataset", "IqraEval/open_testset", None),
        ("dataset", "IqraEval/Iqra_Extra_IS26", None),
    ],
    "cv": [
        ("dataset", "fsicoli/common_voice_19_0",
         ["transcript/ar/*", "audio/ar/train/*", "audio/ar/dev/*", "audio/ar/test/*", "audio/ar/other/*"]),
    ],
    "silma": [("model", "harfby/silma-tts", None)],
    "xlsr1b": [("model", "facebook/wav2vec2-xls-r-1b", None)],
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--groups", nargs="+", default=["models", "clean", "research"])
    a = ap.parse_args()
    for g in a.groups:
        for kind, rid, patterns in GROUPS[g]:
            dst = DATA / ("models" if kind == "model" else "datasets") / rid.replace("/", "__")
            print(f"[{g}] {rid} -> {dst}", flush=True)
            try:
                snapshot_download(rid, repo_type=kind, local_dir=dst, allow_patterns=patterns,
                                  max_workers=8)
                print(f"  ok {rid}", flush=True)
            except Exception as e:  # noqa: BLE001
                print(f"  FAILED {rid}: {type(e).__name__}: {str(e)[:200]}", flush=True)


if __name__ == "__main__":
    main()
