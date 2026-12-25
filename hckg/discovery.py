"""Column-level code-system and version discovery (pipeline step 3) under four strategies.

NAME          metadata only (column-name rules); nothing leaves the profiler
PATTERN       local pattern + check-digit profile; nothing leaves the profiler
FP-ALL        terminology fingerprinting of a distinct sample of *every* column (no privacy gate)
FP-GATED      proposed: local pattern/check-digit gate, then fingerprinting of a bounded sample of
              distinct, code-shaped values of gated columns only; specificity and name-prior tie-breaks
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

from .sources import LOCAL, NONE, Column
from .terminology import N_VERSIONS, SYSTEMS, Terminology, format_ok, normalise

METHODS = ("NAME", "PATTERN", "FP-ALL", "FP-GATED")
TAU_P = 0.6     # share of locally sampled distinct values that must be code-shaped for one system
TAU_R = 0.5     # minimum resolution rate to accept a (system, version)
LOCAL_SAMPLE = 200
EPS = 1e-9

_NAME_RULES = [
    (("icd", "gm"), "ICD10GM"), (("icd", "who"), "ICD10WHO"), (("icd",), "ICD10GM"), (("dx",), "ICD10GM"),
    (("diag",), "ICD10GM"), (("ops",), "OPS"), (("proc",), "OPS"), (("loinc",), "LOINC"), (("snomed",), "SNOMED"),
    (("sct",), "SNOMED"), (("atc",), "ATC"), (("pzn",), "PZN"), (("pharma",), "PZN"),
    (("code",), LOCAL), (("_cd",), LOCAL), (("_kz",), LOCAL),
]


def name_prior(name: str) -> str | None:
    n = name.lower()
    for keys, label in _NAME_RULES:
        if all(k in n for k in keys):
            return label
    return None


@dataclass
class Profile:
    sample: list[str]          # normalised distinct values (local only)
    distinct_ratio: float
    letter_share: float
    token_share: float
    max_len: int


def profile(col: Column, r: random.Random) -> Profile:
    vals = [normalise(v) for v in col.values]
    distinct = sorted(set(vals))
    sample = r.sample(distinct, min(LOCAL_SAMPLE, len(distinct)))
    n = max(1, len(sample))
    return Profile(
        sample=sample,
        distinct_ratio=len(distinct) / max(1, len(vals)),
        letter_share=sum(any(c.isalpha() for c in v) for v in sample) / n,
        token_share=sum(" " not in v for v in sample) / n,
        max_len=max((len(v) for v in sample), default=0),
    )


def code_like(p: Profile) -> bool:
    """Short alphanumeric tokens with low cardinality: a local code or enumeration column."""
    return p.token_share >= 0.95 and p.letter_share >= 0.8 and p.distinct_ratio <= 0.3 and p.max_len <= 12


def pattern_rates(sample: list[str]) -> dict[str, float]:
    n = max(1, len(sample))
    return {s: sum(format_ok(s, v) for v in sample) / n for s in SYSTEMS}


@dataclass
class Decision:
    label: str
    version: int | None = None
    interval: tuple[int, int] | None = None
    sent: list[str] = field(default_factory=list)  # values disclosed to an external service


def _tie_system(cands: set[str], prior: str | None, term: Terminology) -> str:
    if prior in cands:
        return prior
    return min(cands, key=lambda s: (term.size(s), s))  # most specific explanation of the data


def choose(rates: dict[tuple[str, int], float], prior: str | None, term: Terminology):
    best = max(rates.values())
    s = _tie_system({s for (s, _), x in rates.items() if x >= best - EPS}, prior, term)
    vers = [v for (ss, v), x in rates.items() if ss == s and x >= best - EPS]
    return s, max(vers), (min(vers), max(vers)), best


def _fallback(p: Profile, sent=None) -> Decision:
    return Decision(LOCAL if code_like(p) else NONE, sent=sent or [])


def discover(method: str, col: Column, term: Terminology, k: int, r: random.Random) -> Decision:
    prior = name_prior(col.name)
    if method == "NAME":
        if prior in SYSTEMS:
            return Decision(prior, N_VERSIONS - 1, (N_VERSIONS - 1, N_VERSIONS - 1))
        return Decision(prior or NONE)
    p = profile(col, r)
    ext = p.sample[:k]  # bounded sample of distinct values for the external service
    if method == "PATTERN":
        pr = pattern_rates(p.sample)
        best = max(pr.values())
        if best < TAU_P:
            return _fallback(p)
        s = _tie_system({s for s, x in pr.items() if x >= best - EPS}, prior, term)
        return Decision(s, N_VERSIONS - 1, (0, N_VERSIONS - 1))
    if method == "FP-ALL":
        rates = term.resolution(ext)
        s, v, iv, best = choose(rates, prior, term)
        if best >= TAU_R:
            return Decision(s, v, iv, sent=list(ext))
        return _fallback(p, list(ext))
    if method == "FP-GATED":
        pr = pattern_rates(p.sample)
        best_p = max(pr.values())
        if best_p < TAU_P:
            return _fallback(p)
        cands = [s for s in SYSTEMS if pr[s] >= 0.5 * best_p]
        sent = [v for v in ext if any(format_ok(s, v) for s in cands)]
        if not sent:
            return Decision(LOCAL)
        s, v, iv, best = choose(term.resolution(sent, cands), prior, term)
        if best >= TAU_R:
            return Decision(s, v, iv, sent=sent)
        return Decision(LOCAL, sent=sent)
    raise KeyError(method)
