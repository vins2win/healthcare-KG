"""Synthetic, versioned code systems in real code formats.

No licensed terminology content is used: every code is generated from the public *format* of a code system
(pattern and, where defined, check-digit algorithm). Versions evolve by retiring and adding codes, so that the
version a source was coded with can only be recovered from the codes it actually uses.
"""
from __future__ import annotations

import random
import re
import string
from dataclasses import dataclass

SYSTEMS = ("ICD10GM", "ICD10WHO", "OPS", "LOINC", "SNOMED", "ATC", "PZN")
N_VERSIONS = 6
RETIRE, ADD = 0.03, 0.05

# ---------------- check digits ----------------
_VD = [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9], [1, 2, 3, 4, 0, 6, 7, 8, 9, 5], [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
       [3, 4, 0, 1, 2, 8, 9, 5, 6, 7], [4, 0, 1, 2, 3, 9, 5, 6, 7, 8], [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
       [6, 5, 9, 8, 7, 1, 0, 4, 3, 2], [7, 6, 5, 9, 8, 2, 1, 0, 4, 3], [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
       [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]]
_VP = [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9], [1, 5, 7, 6, 2, 8, 3, 0, 9, 4], [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
       [8, 9, 1, 6, 0, 4, 3, 5, 2, 7], [9, 4, 5, 3, 1, 2, 7, 6, 8, 0], [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
       [2, 7, 9, 3, 8, 0, 6, 4, 1, 5], [7, 0, 4, 6, 9, 1, 3, 2, 5, 8]]
_VINV = [0, 4, 3, 2, 1, 5, 6, 7, 8, 9]


def verhoeff_digit(num: str) -> int:
    c = 0
    for i, ch in enumerate(reversed(num)):
        c = _VD[c][_VP[(i + 1) % 8][int(ch)]]
    return _VINV[c]


def verhoeff_ok(num: str) -> bool:
    c = 0
    for i, ch in enumerate(reversed(num)):
        c = _VD[c][_VP[i % 8][int(ch)]]
    return c == 0


def luhn_digit(num: str) -> int:
    """LOINC check digit (mod 10, Luhn-equivalent)."""
    total = 0
    for i, ch in enumerate(reversed(num)):
        d = int(ch)
        if i % 2 == 0:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return (10 - total % 10) % 10


def pzn_digit(num7: str) -> int:
    """PZN-8 check digit (weights 1..7, mod 11); 10 means the number is not assignable."""
    return sum(int(c) * (i + 1) for i, c in enumerate(num7)) % 11


# ---------------- formats ----------------
PATTERNS = {
    "ICD10GM": re.compile(r"^[A-Z]\d{2}(\.\d{1,2})?$"),
    "ICD10WHO": re.compile(r"^[A-Z]\d{2}(\.\d)?$"),
    "OPS": re.compile(r"^\d-\d{3}(\.\d{1,2})?$"),
    "LOINC": re.compile(r"^\d{3,5}-\d$"),
    "SNOMED": re.compile(r"^[1-9]\d{5,17}$"),
    "ATC": re.compile(r"^[A-Z]\d{2}[A-Z]{2}\d{2}$"),
    "PZN": re.compile(r"^\d{8}$"),
}


def format_ok(system: str, code: str) -> bool:
    """Pattern plus check digit / structural rule where the code system defines one."""
    if not PATTERNS[system].match(code):
        return False
    if system == "LOINC":
        num, chk = code.split("-")
        return luhn_digit(num) == int(chk)
    if system == "SNOMED":
        return code[-3:-1] == "00" and verhoeff_ok(code)
    if system == "PZN":
        return pzn_digit(code[:7]) == int(code[7])
    return True


_ICD_NODOT = re.compile(r"^[A-Z]\d{3,4}$")


def normalise(value: str) -> str:
    """Generic, system-agnostic clean-up: case, whitespace and the missing ICD dot."""
    s = value.strip().upper()
    if _ICD_NODOT.match(s):
        s = s[:3] + "." + s[3:]
    return s


# ---------------- generators ----------------
_LET = [c for c in string.ascii_uppercase if c != "U"]


def _icd3(r: random.Random) -> str:
    return f"{r.choice(_LET)}{r.randint(0, 99):02d}"


def _gen(system: str, r: random.Random) -> str:
    if system == "ICD10WHO":
        return _icd3(r) + (f".{r.randint(0, 9)}" if r.random() < 0.75 else "")
    if system == "ICD10GM":
        x = r.random()
        return _icd3(r) + ("" if x < 0.2 else f".{r.randint(0, 9)}" if x < 0.7 else f".{r.randint(0, 99):02d}")
    if system == "OPS":
        base = f"{r.choice('135689')}-{r.randint(0, 999):03d}"
        x = r.random()
        return base + ("" if x < 0.2 else f".{r.randint(0, 9)}" if x < 0.6 else f".{r.randint(0, 99):02d}")
    if system == "LOINC":
        num = str(r.randint(100, 99999))
        return f"{num}-{luhn_digit(num)}"
    if system == "SNOMED":
        item = str(r.randint(10 ** 3, 10 ** 9 - 1))
        body = item + "00"
        return body + str(verhoeff_digit(body))
    if system == "ATC":
        return (f"{r.choice('ABCDGHJLMNPRSV')}{r.randint(1, 99):02d}"
                f"{r.choice(string.ascii_uppercase)}{r.choice(string.ascii_uppercase)}{r.randint(1, 99):02d}")
    if system == "PZN":
        while True:
            body = f"{r.randint(0, 9_999_999):07d}"
            d = pzn_digit(body)
            if d < 10:
                return body + str(d)
    raise KeyError(system)


SIZES = {"ICD10GM": 2600, "ICD10WHO": 2000, "OPS": 2000, "LOINC": 2000, "SNOMED": 3000, "ATC": 1500, "PZN": 3000}


@dataclass
class Terminology:
    """`versions[system][v]` is the frozen set of active codes in release v (0 = oldest)."""
    versions: dict[str, list[frozenset[str]]]

    def size(self, system: str, v: int = -1) -> int:
        return len(self.versions[system][v])

    def resolution(self, codes: list[str], systems=SYSTEMS) -> dict[tuple[str, int], float]:
        """Share of distinct codes that resolve in each (system, version): the fingerprint."""
        if not codes:
            return {}
        n = len(codes)
        return {(s, v): sum(c in vs for c in codes) / n
                for s in systems for v, vs in enumerate(self.versions[s])}

    def known(self) -> frozenset[str]:
        """Every code of every system and version (cached)."""
        if not hasattr(self, "_known"):
            self._known = frozenset().union(*(self.ever(s) for s in SYSTEMS))
        return self._known

    def ever(self, system: str) -> set[str]:
        out: set[str] = set()
        for vs in self.versions[system]:
            out |= vs
        return out


def build(seed: int) -> Terminology:
    r = random.Random(f"term-{seed}")
    used: set[str] = set()

    def fresh(system: str, n: int, gen=None) -> set[str]:
        out: set[str] = set()
        while len(out) < n:
            c = (gen or _gen)(system, r)
            if c not in used:
                used.add(c)
                out.add(c)
        return out

    def evolve(system: str, v0: set[str], gen=None) -> list[frozenset[str]]:
        vers = [frozenset(v0)]
        cur = set(v0)
        for _ in range(1, N_VERSIONS):
            cur -= set(r.sample(sorted(cur), int(RETIRE * len(cur))))
            cur |= fresh(system, int(ADD * len(cur)), gen)
            vers.append(frozenset(cur))
        return vers

    # ICD-10-WHO and ICD-10-GM share most codes; GM adds 5-character national extensions.
    shared = fresh("ICD10WHO", 1900)
    who_only = fresh("ICD10WHO", 100)
    gm_ext = set()
    four = sorted(c for c in shared if len(c) == 5)
    for c in r.sample(four, 700):
        k = f"{c}{r.randint(0, 9)}"
        if k not in used:
            used.add(k)
            gm_ext.add(k)
    versions = {
        "ICD10WHO": evolve("ICD10WHO", shared | who_only),
        "ICD10GM": evolve("ICD10GM", shared | gm_ext),
    }
    for s in ("OPS", "LOINC", "SNOMED", "ATC", "PZN"):
        versions[s] = evolve(s, fresh(s, SIZES[s]))
    return Terminology(versions)
