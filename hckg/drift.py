"""Schema and terminology drift monitoring over monthly loads of a mapped code column (pipeline step 12).

Events (persist from month t_e): a terminology version upgrade at the source, a partial interface break (a share
of values replaced by internal surrogate numbers), a code swap (the column now carries another system), a pure
schema rename, or nothing.

Detectors
SCHEMA-HASH   alarm when the structural schema hash changes
RESOLUTION    alarm when the resolution rate under the approved (system, version) falls below its baseline
              by more than three baseline or binomial standard deviations (and at least 0.05)
FINGERPRINT   proposed: SCHEMA-HASH or RESOLUTION, or a *later* version of the approved system explains the
              batch strictly better than the approved version in two consecutive months
"""
from __future__ import annotations

import random
import statistics

from .discovery import choose
from .sources import _local_code, _noisy, _zipf_cum, other_system_values
from .terminology import N_VERSIONS, SYSTEMS, Terminology, normalise

EVENTS = ("NONE", "VERSION_UPGRADE", "FORMAT_BREAK", "CODE_SWAP", "SCHEMA_RENAME")
DETECTORS = ("SCHEMA-HASH", "RESOLUTION", "FINGERPRINT")
MONTHS, BATCH, K, BASE, WINDOW = 24, 300, 50, 3, 6
BREAK_SHARE = 0.3


def _orders(term: Terminology, s: str, v: int, r: random.Random) -> tuple[list[str], list[str]]:
    """Stable popularity ranking for version v and v+1 (new codes inserted at random ranks)."""
    o = sorted(term.versions[s][v])
    r.shuffle(o)
    nxt = term.versions[s][min(v + 1, N_VERSIONS - 1)]
    o1 = [c for c in o if c in nxt]
    for c in sorted(nxt - term.versions[s][v]):
        o1.insert(r.randrange(len(o1) + 1), c)
    return o, o1


def stream(term: Terminology, event: str, t_e: int, r: random.Random):
    s = r.choice(SYSTEMS)
    v = r.randrange(N_VERSIONS - 1)
    o, o1 = _orders(term, s, v, r)
    cum, cum1 = _zipf_cum(len(o)), _zipf_cum(len(o1))
    local_pool = [_local_code(r) for _ in range(20)]
    swap = other_system_values(term, s, BATCH * MONTHS, r)
    out = []
    for t in range(MONTHS):
        after = event != "NONE" and t >= t_e
        if event == "VERSION_UPGRADE" and after:
            vals = [_noisy(c, s, v + 1, term, r, 0.05, local_pool) for c in r.choices(o1, cum_weights=cum1, k=BATCH)]
        else:
            vals = [_noisy(c, s, v, term, r, 0.05, local_pool) for c in r.choices(o, cum_weights=cum, k=BATCH)]
        if after and event == "FORMAT_BREAK":
            vals = [str(r.randint(100_000, 999_999)) if r.random() < BREAK_SHARE else x for x in vals]
        if after and event == "CODE_SWAP":
            vals = swap[t * BATCH:(t + 1) * BATCH]
        schema = "dx_code:varchar(16)" if not (after and event == "SCHEMA_RENAME") else "diag_cd:varchar(32)"
        out.append((schema, vals))
    return s, v, out


def _sample(vals: list[str], r: random.Random, k: int = K) -> list[str]:
    d = sorted({normalise(x) for x in vals})
    return r.sample(d, min(k, len(d)))


def monitor(term: Terminology, batches, r: random.Random) -> dict[str, list[bool]]:
    pooled: list[str] = []
    for _, vals in batches[:BASE]:
        pooled += vals
    s_a, v_a, _, _ = choose(term.resolution(_sample(pooled, r, 3 * K)), None, term)
    base_rates = [term.resolution(_sample(vals, r), (s_a,))[(s_a, v_a)] for _, vals in batches[:BASE]]
    mu = statistics.mean(base_rates)
    sd = statistics.pstdev(base_rates)
    h0 = batches[0][0]
    alarms = {d: [False] * MONTHS for d in DETECTORS}
    streak = 0
    for t in range(BASE, MONTHS):
        schema, vals = batches[t]
        smp = _sample(vals, r)
        rates = term.resolution(smp, (s_a,))
        a_hash = schema != h0
        a_res = rates[(s_a, v_a)] < mu - max(3 * sd, 3 * (mu * (1 - mu) / K) ** 0.5, 0.05)
        later = any(rates[(s_a, u)] > rates[(s_a, v_a)] + 1e-9 for u in range(v_a + 1, N_VERSIONS))
        streak = streak + 1 if later else 0
        alarms["SCHEMA-HASH"][t] = a_hash
        alarms["RESOLUTION"][t] = a_res
        alarms["FINGERPRINT"][t] = a_hash or a_res or streak >= 2
    return alarms


def run(term: Terminology, n_streams: int, seed: int) -> list[dict]:
    r = random.Random(f"drift-{seed}")
    rows = []
    for i in range(n_streams):
        ev = EVENTS[i % len(EVENTS)]
        t_e = r.randint(8, 16)
        s, v, batches = stream(term, ev, t_e, r)
        al = monitor(term, batches, r)
        for d in DETECTORS:
            pre = range(BASE, t_e) if ev != "NONE" else range(BASE, MONTHS)
            fa = sum(al[d][t] for t in pre)
            first = next((t for t in range(t_e, min(MONTHS, t_e + WINDOW)) if al[d][t]), None) if ev != "NONE" else None
            rows.append({"seed": seed, "event": ev, "detector": d, "system": s, "version": v,
                         "pre_months": len(pre), "false_alarms": fa,
                         "detected": first is not None, "delay": None if first is None else first - t_e})
    return rows
