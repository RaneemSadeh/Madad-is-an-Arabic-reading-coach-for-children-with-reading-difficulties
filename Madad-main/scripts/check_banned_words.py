"""CI gate: parent/teacher-facing text must not contain diagnosis words (brief §7 E10).

Scans haraka/e10_reports/ and every *.yaml/*.txt/*.json template under haraka/
(except the banned-word list itself in taxonomy.py). Specialist-facing docs in
reports/ are allowed to use these words.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from haraka.taxonomy import BANNED_WORDS  # noqa: E402


def main() -> int:
    targets = list((ROOT / "haraka" / "e10_reports").rglob("*"))
    for ext in ("*.yaml", "*.txt", "*.json"):
        targets += list((ROOT / "haraka").rglob(ext))
    bad = []
    for p in targets:
        if not p.is_file() or p.suffix == ".pyc":
            continue
        text = p.read_text(encoding="utf-8").lower()
        for w in BANNED_WORDS:
            if w.lower() in text:
                bad.append(f"{p.relative_to(ROOT)}: contains banned word '{w}'")
    if bad:
        print("\n".join(bad))
        return 1
    print("banned-word check OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
