# ruff: noqa: E501
"""Build kaggle/haraka_e1_train.ipynb: a single self-contained notebook.

The repository (git HEAD) is embedded as a base64 zip, so the user only uploads
one file to Kaggle. Needs Kaggle settings: Accelerator = GPU, Internet = On.
"""
import base64
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
zipdata = subprocess.check_output(["git", "archive", "--format=zip", "HEAD"], cwd=ROOT)
b64 = base64.b64encode(zipdata).decode()


def md(s):
    return {"cell_type": "markdown", "metadata": {}, "source": s}


def code(s):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s}


cells = [
    md("# Haraka E1 — training run on Kaggle\n\nSettings (right panel): **Accelerator: GPU** (T4 x2 or P100), "
       "**Internet: On**. Then *Run All*. Takes ~3–4 h. At the end, download **haraka_results.zip** from the "
       "Output tab and send it back.\n\nOnly licence-clean data is used (Common Voice Arabic, CC0)."),
    code("!nvidia-smi\n!df -h /kaggle/working /tmp | tail -2"),
    code(f"import base64, io, zipfile, os\nZ = '{b64}'\n"
         "os.makedirs('/kaggle/working/haraka', exist_ok=True)\n"
         "zipfile.ZipFile(io.BytesIO(base64.b64decode(Z))).extractall('/kaggle/working/haraka')\n"
         "os.makedirs('/tmp/haraka_data', exist_ok=True)\n"
         "if not os.path.exists('/kaggle/working/haraka/data'):\n"
         "    os.symlink('/tmp/haraka_data', '/kaggle/working/haraka/data')\n"
         "os.chdir('/kaggle/working/haraka'); print(os.listdir('.'))"),
    code("!pip install -q 'transformers>=4.46' huggingface_hub soundfile catt-tashkeel pyyaml 2>&1 | tail -2"),
    code("%cd /kaggle/working/haraka\n!python scripts/download_data.py --groups models cv 2>&1 | grep -E '^\\[|ok |FAILED'"),
    code("!python scripts/extract_cv_audio.py"),
    code("!python -m scripts.prepare_cv --no-ed 2>&1 | grep -E '^(train|dev|test)'\n!cat data/manifests/cv_stats.json"),
    code("!python -m pytest -q tests 2>&1 | tail -2"),
    code("!python -m haraka.e1_listen.train configs/e1_kaggle_b1_frozen_tcn.yaml 2>&1 | grep -E 'step|done|Error|Traceback'"),
    code("import glob\nrun = sorted(glob.glob('experiments/*_e1_kaggle_b1_frozen_tcn'))[-1]\nprint(run)\n"
         "!python -m scripts.eval_e1_cv {run} --n 1200 2>&1 | grep -E '^PER|^S[1-4]|Error|Traceback'"),
    code("!cp data/manifests/cv_stats.json experiments/\n"
         "!cd /kaggle/working/haraka && zip -qr /kaggle/working/haraka_results.zip experiments\n"
         "!ls -la /kaggle/working/haraka_results.zip"),
]
nb = {"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                   "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
out = ROOT / "kaggle" / "haraka_e1_train.ipynb"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(nb, indent=1))
print(out, round(out.stat().st_size / 1e6, 2), "MB")
