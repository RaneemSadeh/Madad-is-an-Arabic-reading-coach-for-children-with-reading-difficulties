"""CI gate: production code (haraka/) may only reference allowlisted model IDs.

Scans haraka/**/*.py and haraka/**/*.yaml for strings that look like Hugging
Face repo IDs ("org/name") passed to loaders, and fails if any is not in the
`allowed` list of licenses_allowlist.yaml (glob patterns allowed).
"""
from __future__ import annotations

import fnmatch
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LOADER_RE = re.compile(
    r"""(?:from_pretrained|load_dataset|snapshot_download|hf_hub_download|pipeline|model_id\s*=|"""
    r"""MODEL_ID\s*=|repo_id\s*=)\s*\(?\s*["']([A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-*]+)["']""")


def main() -> int:
    cfg = yaml.safe_load((ROOT / "licenses_allowlist.yaml").read_text())
    allowed = cfg.get("allowed", [])
    bad = []
    for p in list((ROOT / "haraka").rglob("*.py")) + list((ROOT / "haraka").rglob("*.yaml")):
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for m in LOADER_RE.finditer(line):
                mid = m.group(1)
                if not any(fnmatch.fnmatch(mid, pat) for pat in allowed):
                    bad.append(f"{p.relative_to(ROOT)}:{n}: '{mid}' not in licenses_allowlist.yaml:allowed")
    if bad:
        print("\n".join(bad))
        return 1
    print("licence check OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
