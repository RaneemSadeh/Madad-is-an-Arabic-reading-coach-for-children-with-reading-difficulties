"""E3 dialect guard: stop dialectal consonant realisations counting as errors.

Modes
  strict_msa : nothing is excused.
  fluency    : consonant variants from variants.yaml are accepted (DIALECT_OK).
Short vowels are never excused (the diacritised text is the reference).
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

from haraka.text.alignment import EPS, align, category

VARIANTS_PATH = Path(__file__).with_name("variants.yaml")


@lru_cache(maxsize=4)
def load_variants(path: str = str(VARIANTS_PATH)) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def allowed_variants(dialect: str | None = None, path: str = str(VARIANTS_PATH)
                     ) -> dict[str, set[str]]:
    """canonical phone -> set of accepted observed phones (incl. geminates).

    With a known dialect, only that dialect's set is used; with None/'unknown',
    the union of all consonant variants is used.
    """
    cfg = load_variants(path)
    table: dict[str, set[str]]
    if dialect and dialect in cfg.get("dialects", {}):
        table = {k: set(v) for k, v in cfg["dialects"][dialect].items()}
    else:
        table = {k: set(v["variants"]) for k, v in cfg["consonants"].items()}
    out = dict(table)
    for k, vs in table.items():
        out[k + k] = {v + v for v in vs}
    return out


def is_dialect_ok(exp: str, obs: str, table: dict[str, set[str]]) -> bool:
    if category(exp) in ("short", "long"):
        return False  # never excuse vowels
    return obs in table.get(exp, ())


def normalise_observed(canon: list[str], obs: list[str], mode: str = "fluency",
                       dialect: str | None = None) -> tuple[list[str], list[int]]:
    """Replace accepted dialect variants in ``obs`` by the canonical phone.

    Returns (new_obs, canonical indices that were DIALECT_OK).
    """
    if mode == "strict_msa":
        return list(obs), []
    if mode != "fluency":
        raise ValueError(mode)
    table = allowed_variants(dialect)
    a_c, a_o = align(canon, obs)
    out: list[str] = []
    ok: list[int] = []
    k = -1
    for x, y in zip(a_c, a_o):
        if x != EPS:
            k += 1
        if y == EPS:
            continue
        if x != EPS and x != y and is_dialect_ok(x, y, table):
            out.append(x)
            ok.append(k)
        else:
            out.append(y)
    return out, ok
