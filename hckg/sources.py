"""Synthetic source databases: code columns with a known code system and version, local code columns and
sensitive non-code columns, under clean or cryptic (legacy) column naming."""
from __future__ import annotations

import random
import string
from dataclasses import dataclass

from .terminology import N_VERSIONS, SYSTEMS, Terminology, _gen

LOCAL = "LOCAL"
NONE = "NONE"
LABELS = SYSTEMS + (LOCAL, NONE)
NONCODE = ("PATIENT_ID", "ENCOUNTER_ID", "DATE", "NUMERIC", "FREE_TEXT", "PERSON_NAME")
SENSITIVE = set(NONCODE)  # values that must never leave the local profiler

CLEAN_NAMES = {
    "ICD10GM": ["diagnosis_icd10gm", "icd10gm_code", "dx_icd_gm"],
    "ICD10WHO": ["icd10_who_code", "diag_icd_who", "cause_of_death_icd_who"],
    "OPS": ["ops_code", "procedure_ops", "proc_code"],
    "LOINC": ["loinc_code", "lab_loinc", "test_loinc"],
    "SNOMED": ["snomed_ct_id", "sct_concept", "finding_sctid"],
    "ATC": ["atc_code", "drug_atc", "substance_atc"],
    "PZN": ["pzn", "pharma_central_number", "product_pzn"],
    LOCAL: ["local_lab_code", "ward_code", "admission_type_cd", "order_status_kz"],
    "PATIENT_ID": ["patient_id", "pid", "person_nr"],
    "ENCOUNTER_ID": ["encounter_id", "case_no", "visit_id"],
    "DATE": ["event_date", "admission_date", "recorded_at"],
    "NUMERIC": ["value_numeric", "result_value", "dose_amount"],
    "FREE_TEXT": ["comment", "note_text", "remark"],
    "PERSON_NAME": ["patient_name", "physician_name", "contact_name"],
}
_SUR = ["Berg", "Novak", "Silva", "Okafor", "Lindqvist", "Moreau", "Rossi", "Kowalski", "Haddad", "Tanaka"]
_GIV = ["Ana", "Ben", "Chloe", "Dario", "Eva", "Femi", "Greta", "Hugo", "Iris", "Jonas"]
_WORDS = ["patient", "stable", "reports", "pain", "follow", "up", "in", "two", "weeks", "no", "fever", "seen",
          "by", "on", "call", "team", "plan", "discussed", "with", "family", "dose", "adjusted"]


@dataclass
class Column:
    name: str
    kind: str              # code system, LOCAL, or a NONCODE kind
    version: int | None    # coding version for code-system columns
    values: list[str]
    shaped: bool = False   # local catalogue imitating a standard code format

    @property
    def label(self) -> str:
        return self.kind if self.kind in SYSTEMS or self.kind == LOCAL else NONE


@dataclass
class Source:
    name: str
    columns: list[Column]


def _zipf_cum(n: int, s: float = 1.1) -> list[float]:
    cum, t = [], 0.0
    for i in range(n):
        t += 1.0 / (i + 1) ** s
        cum.append(t)
    return cum


def _local_code(r: random.Random) -> str:
    x = r.random()
    if x < 0.35:
        return "".join(r.choice(string.ascii_uppercase) for _ in range(r.randint(3, 5)))
    if x < 0.7:
        return "".join(r.choice(string.ascii_uppercase) for _ in range(2)) + str(r.randint(10, 999))
    if x < 0.85:
        return f"{r.choice(string.ascii_uppercase)}{r.randint(100, 999)}"  # ICD-shaped after normalisation
    return r.choice(["STAT", "AMB", "NOTF", "TEILST", "VOR", "NACH", "INT", "IMC"])


def _noisy(code: str, system: str, version: int, term: Terminology, r: random.Random,
           noise: float, local_pool: list[str]) -> str:
    if r.random() >= noise:
        return code
    x = r.random()
    if x < 0.4:  # recoverable formatting noise
        y = r.random()
        if y < 0.4:
            return code.lower()
        if y < 0.7:
            return f" {code} "
        return code.replace(".", "") if system.startswith("ICD") else code.lower()
    if x < 0.7:  # typo
        i = r.randrange(len(code))
        ch = code[i]
        rep = r.choice(string.digits) if ch.isdigit() else r.choice(string.ascii_uppercase) if ch.isalpha() else ch
        return code[:i] + rep + code[i + 1:]
    if x < 0.85 and version >= 2:  # legacy code retired before this version
        old = term.versions[system][version - 2] - term.versions[system][version]
        if old:
            return r.choice(sorted(old))
    return r.choice(local_pool)


def code_values(term: Terminology, system: str, version: int, n_rows: int, r: random.Random,
                noise: float, restrict: int | None = None) -> list[str]:
    """Zipf-distributed codes of one version; `restrict` limits the column to a small value set."""
    active = sorted(term.versions[system][version])
    r.shuffle(active)
    if restrict:
        active = active[:restrict]
    cum = _zipf_cum(len(active))
    local_pool = [_local_code(r) for _ in range(20)]
    return [_noisy(c, system, version, term, r, noise, local_pool)
            for c in r.choices(active, cum_weights=cum, k=n_rows)]


VALUE_SET = 0.2      # share of code columns restricted to a small value set (3-15 distinct codes)
SHAPED_LOCAL = 0.35  # share of local catalogues whose codes imitate a standard format (house catalogues)


def shaped_local_pool(term: Terminology, system: str, n: int, r: random.Random) -> list[str]:
    """In-house codes in the format of a standard system that do not exist in any of its versions."""
    known = term.known()
    out: set[str] = set()
    while len(out) < n:
        c = _gen(system, r)
        if c not in known:
            out.add(c)
    return sorted(out)


def _noncode(kind: str, n: int, r: random.Random) -> list[str]:
    if kind == "PATIENT_ID":
        pool = [f"{r.randint(10_000_000, 99_999_999)}" for _ in range(max(1, n // 3))]
        return [r.choice(pool) for _ in range(n)]
    if kind == "ENCOUNTER_ID":
        pool = [f"E{r.randint(1_000_000, 9_999_999)}" for _ in range(max(1, n // 2))]
        return [r.choice(pool) for _ in range(n)]
    if kind == "DATE":
        return [f"20{r.randint(15, 25)}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}" for _ in range(n)]
    if kind == "NUMERIC":
        return [f"{r.lognormvariate(1.5, 0.8):.1f}" for _ in range(n)]
    if kind == "FREE_TEXT":
        return [" ".join(r.choice(_WORDS) for _ in range(r.randint(3, 9))) for _ in range(n)]
    if kind == "PERSON_NAME":
        return [f"{r.choice(_SUR)}, {r.choice(_GIV)}" for _ in range(n)]
    raise KeyError(kind)


def _name(kind: str, r: random.Random, naming: str, used: set[str]) -> str:
    cryptic = naming == "cryptic" or (naming == "mixed" and r.random() < 0.5)
    while True:
        if cryptic:
            nm = f"{r.choice(['COL', 'FLD', 'F', 'ATTR', 'X', 'Z'])}_{r.randint(1, 99):02d}"
        else:
            nm = r.choice(CLEAN_NAMES[kind])
        if nm not in used:
            used.add(nm)
            return nm
        if not cryptic:
            nm = f"{nm}_{r.randint(2, 9)}"
            if nm not in used:
                used.add(nm)
                return nm


def generate_source(term: Terminology, r: random.Random, idx: int, n_rows: int = 400,
                    naming: str = "mixed", noise: float = 0.05) -> Source:
    period = r.randrange(N_VERSIONS)
    cols: list[Column] = []
    used: set[str] = set()
    for s in SYSTEMS:
        if r.random() < 0.6:
            v = period if r.random() < 0.8 else r.randrange(N_VERSIONS)
            restrict = r.randint(3, 15) if r.random() < VALUE_SET else None
            cols.append(Column(_name(s, r, naming, used), s, v, code_values(term, s, v, n_rows, r, noise, restrict)))
    for _ in range(r.randint(1, 3)):
        shaped = r.random() < SHAPED_LOCAL
        if shaped:
            pool = shaped_local_pool(term, r.choice(("ICD10GM", "OPS", "ATC")), r.randint(15, 80), r)
        else:
            pool = [_local_code(r) for _ in range(r.randint(8, 80))]
        cum = _zipf_cum(len(pool), 0.9)
        cols.append(Column(_name(LOCAL, r, naming, used), LOCAL, None, r.choices(pool, cum_weights=cum, k=n_rows),
                           shaped))
    for k in NONCODE:
        cols.append(Column(_name(k, r, naming, used), k, None, _noncode(k, n_rows, r)))
    r.shuffle(cols)
    return Source(f"S{idx:02d}", cols)


def other_system_values(term: Terminology, system: str, n: int, r: random.Random) -> list[str]:
    """Values from a *different* system (used to simulate a re-configured interface)."""
    other = r.choice([s for s in SYSTEMS if s != system and not (s.startswith("ICD") and system.startswith("ICD"))])
    return code_values(term, other, N_VERSIONS - 1, n, r, 0.0)


__all__ = ["Column", "Source", "LABELS", "LOCAL", "NONE", "SENSITIVE", "generate_source", "code_values",
           "other_system_values"]
