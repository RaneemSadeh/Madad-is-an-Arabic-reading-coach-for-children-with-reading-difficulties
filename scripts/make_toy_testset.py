"""Build eval/testsets/toy.jsonl (no audio; phone-level synthetic labels).

For harness smoke tests only. reportable=false: never quote these numbers.
"""
import json
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
tmp = ROOT / "experiments" / "_toy_syn.jsonl"
tmp.parent.mkdir(exist_ok=True)
subprocess.run([sys.executable, "-m", "scripts.make_synthetic_errors", "--input",
                str(ROOT / "data_texts" / "haraka_starter_texts.txt"), "--out", str(tmp),
                "--per-sentence", "2", "--correct-copies", "2", "--seed", "0"], check=True, cwd=ROOT)
rng = random.Random(0)
dialects = ["gulf", "levantine", "egyptian"]
out = []
for i, line in enumerate(tmp.read_text(encoding="utf-8").splitlines()):
    d = json.loads(line)
    spk = f"toy_spk{i % 9}"
    out.append({"id": d["id"], "speaker": spk, "dialect": dialects[int(spk[-1]) % 3],
                "audio": None, "text": d["text_ref"], "annotation_phn": d["annotation_phn"],
                "errors": d["errors"], "source": "synthetic_text", "reportable": False})
dst = ROOT / "eval" / "testsets" / "toy.jsonl"
dst.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in out) + "\n", encoding="utf-8")
tmp.unlink()
print(f"wrote {len(out)} items to {dst}")
