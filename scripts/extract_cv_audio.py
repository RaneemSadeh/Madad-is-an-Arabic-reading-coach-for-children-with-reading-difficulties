"""Extract Common Voice Arabic mp3s from the HF tar shards into data/cv_ar/<split>/."""
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "datasets" / "fsicoli__common_voice_19_0" / "audio" / "ar"
DST = ROOT / "data" / "cv_ar"

for split_dir in sorted(SRC.iterdir()):
    out = DST / split_dir.name
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for tf in sorted(split_dir.glob("*.tar")):
        with tarfile.open(tf) as t:
            for m in t:
                if m.isfile() and m.name.endswith(".mp3") and "/" in m.name and ".." not in m.name:
                    target = out / Path(m.name).name
                    if not target.exists():
                        with t.extractfile(m) as fsrc:
                            target.write_bytes(fsrc.read())
                    n += 1
    print(split_dir.name, n)
