# ruff: noqa: E501
"""Build colab/haraka_e1_train_colab.ipynb (self-contained; code embedded as base64 zip).

Colab specifics: work in /content; results and checkpoints go to Google Drive
(MyDrive/haraka_runs) so nothing is lost if the free session disconnects.
"""
import base64
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
b64 = base64.b64encode(subprocess.check_output(["git", "archive", "--format=zip", "HEAD"], cwd=ROOT)).decode()
COMMIT = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT).decode().strip()


def md(s):
    return {"cell_type": "markdown", "metadata": {}, "source": s}


def code(s):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s}


cells = [
    md("# Haraka E1 — training run on Google Colab\n\n"
       "1. Menu **Runtime → Change runtime type → T4 GPU → Save**.\n"
       "2. Menu **Runtime → Run all**. Allow Google Drive access when asked (results are saved to *MyDrive/haraka_runs*).\n"
       "3. Keep this browser tab open (~3 h). At the end, send back **MyDrive/haraka_runs/haraka_results.zip**.\n\n"
       "Only licence-clean data is used (Common Voice Arabic, CC0)."),
    code("!nvidia-smi || echo 'NO GPU: Runtime -> Change runtime type -> T4 GPU'\n"
         "from google.colab import drive\ndrive.mount('/content/drive')\n"
         "import os; os.makedirs('/content/drive/MyDrive/haraka_runs', exist_ok=True)"),
    code(f"import base64, io, zipfile, os\nZ = '{b64}'\n"
         "os.makedirs('/content/haraka', exist_ok=True)\n"
         "zipfile.ZipFile(io.BytesIO(base64.b64decode(Z))).extractall('/content/haraka')\n"
         "os.chdir('/content/haraka')\n"
         "import shutil\n"
         "if os.path.isdir('experiments') and not os.path.islink('experiments'):\n"
         "    shutil.rmtree('experiments')\n"
         "if not os.path.exists('experiments'):\n"
         "    os.symlink('/content/drive/MyDrive/haraka_runs', 'experiments')\n"
         f"open('COMMIT', 'w').write('{COMMIT}')\n"
         "print(os.listdir('.'))"),
    code("# run a step, show its output live, keep a full log in Drive, and STOP the notebook if it fails\n"
         "import subprocess, sys\n"
         "LOG = '/content/drive/MyDrive/haraka_runs/colab_log.txt'\n"
         "def sh(cmd):\n"
         "    print('$', cmd, flush=True)\n"
         "    with open(LOG, 'a') as log:\n"
         "        log.write(f'\\n$ {cmd}\\n')\n"
         "        p = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)\n"
         "        for line in p.stdout:\n"
         "            log.write(line); log.flush()\n"
         "            if 'Warning' not in line and '%|' not in line:\n"
         "                print(line, end='', flush=True)\n"
         "    if p.wait() != 0:\n"
         "        raise RuntimeError(f'FAILED (exit {p.returncode}): {cmd}. Send a screenshot of the lines above, '\n"
         "                           'or the file MyDrive/haraka_runs/colab_log.txt')"),
    code("sh(\"pip install -q 'transformers>=4.46' huggingface_hub soundfile catt-tashkeel pyyaml\")"),
    code("sh('python scripts/download_data.py --groups models cv')"),
    code("sh('python scripts/extract_cv_audio.py')"),
    code("sh('python -m scripts.prepare_cv --no-ed')\nsh('cp data/manifests/cv_stats.json experiments/')"),
    code("sh('python -m pytest -q tests')"),
    code("# ~2-3 h. If Colab disconnects: reconnect and Run all again; training resumes from the last checkpoint.\n"
         "sh('python -m haraka.e1_listen.train configs/e1_kaggle_b1_frozen_tcn.yaml')"),
    code("import glob\nrun = [d for d in sorted(glob.glob('experiments/*_e1_kaggle_b1_frozen_tcn')) if os.path.exists(d + '/best.pt')][-1]\n"
         "print(run)\nsh(f'python -m scripts.eval_e1_cv {run} --n 1200')"),
    code("!cd /content/drive/MyDrive/haraka_runs && zip -qr haraka_results.zip . -x 'haraka_results.zip'\n"
         "!ls -la /content/drive/MyDrive/haraka_runs"),
]
nb = {"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3"},
                                   "accelerator": "GPU", "colab": {"gpuType": "T4"}},
      "nbformat": 4, "nbformat_minor": 5}
out = ROOT / "colab" / "haraka_e1_train_colab.ipynb"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(nb, indent=1))
print(out, round(out.stat().st_size / 1e6, 2), "MB")
