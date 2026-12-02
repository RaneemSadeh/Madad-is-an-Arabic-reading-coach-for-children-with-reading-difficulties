import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run(script):
    return subprocess.run([sys.executable, str(ROOT / "scripts" / script)], capture_output=True, text=True)


def test_licence_gate_passes_on_repo():
    assert _run("check_licenses.py").returncode == 0


def test_licence_gate_catches_research_only_model(tmp_path, monkeypatch):
    bad = ROOT / "haraka" / "_tmp_bad_model.py"
    bad.write_text('m = AutoModel.from_pretrained("utter-project/mHuBERT-147")\n')
    try:
        r = _run("check_licenses.py")
        assert r.returncode == 1 and "mHuBERT-147" in r.stdout
    finally:
        bad.unlink()


def test_banned_words_gate():
    assert _run("check_banned_words.py").returncode == 0
