"""Anchored LLM knowledge extraction (pipeline of Figure 10) as a controlled simulation.

A synthetic L2 knowledge base (diseases, drugs, genes, phenotypes; pseudo-word names with synonyms) yields true
triples that are mentioned in a corpus. An extractor is modelled as a noisy channel with explicit error types;
its *rates are parameters*, not estimates for any particular model. The experiment measures what each gate of the
pipeline removes, what it costs in recall, and how much human review it leaves.

Pipelines
P0 UNCONSTRAINED   mint a node per surface string, accept every triple (text-to-triples without anchoring)
P1 FUZZY-LINK      link mentions to the nearest lexicon entry (character-trigram Jaccard >= 0.5)
P2 ANCHOR          exact (normalised) lexicon linking; unlinked mentions become terminology candidates
P3 ANCHOR+SCHEMA   P2 plus predicate whitelist and domain/range constraints
P4 +REVIEW         P3 plus four-eyes review of every candidate triple
P5 +SUPPORT>=2     P3; triples with >= 2 independent supporting mentions auto-approved, the rest reviewed
"""
from __future__ import annotations

import random
from collections import defaultdict
from dataclasses import dataclass

PIPELINES = ("P0", "P1", "P2", "P3", "P4", "P5")
PIPE_NAMES = {"P0": "Unconstrained", "P1": "Fuzzy linking", "P2": "Anchor (exact linking)",
              "P3": "Anchor + schema", "P4": "Anchor + schema + review", "P5": "Anchor + schema + support/review"}
TYPES = ("Disease", "Drug", "Gene", "Phenotype")
SCHEMA = {"treats": ("Drug", "Disease"), "has_phenotype": ("Disease", "Phenotype"),
          "affects": ("Drug", "Gene"), "gene_associated_with_condition": ("Gene", "Disease")}
N_TRUE = {"treats": 120, "has_phenotype": 150, "affects": 100, "gene_associated_with_condition": 120}
FREE_PREDICATES = ("is used for", "may cause", "is linked to", "helps with", "interacts with")
DEFAULT_RATES = {"halluc_entity": 0.08, "free_predicate": 0.08, "domain_range": 0.05, "reversed": 0.04,
                 "spurious": 0.08}
REVIEW_SENS, REVIEW_FRR = 0.95, 0.03   # reviewer rejects a false triple / wrongly rejects a true one

_SYL = ["ka", "lo", "ren", "vi", "sta", "mor", "tel", "qua", "ni", "dex", "bra", "sul", "pha", "tor", "zen",
        "mi", "gal", "por", "ves", "tri", "lan", "cor", "du", "fe", "xi", "ro", "bel", "nu", "ta", "gor"]


def _word(r: random.Random, n: int | None = None) -> str:
    return "".join(r.choice(_SYL) for _ in range(n or r.randint(2, 3)))


def _names(t: str, w: str, w2: str, r: random.Random) -> list[str]:
    W = w.capitalize()
    n = r.randint(1, 9)
    if t == "Disease":
        return [f"{W}osis", f"{W}osis syndrome", f"{w[:3].upper()}D", f"{W}otic disease"]
    if t == "Drug":
        return [f"{w}mab", f"{w2.capitalize()}ex", f"{w}mab sodium", f"SYN-{r.randint(100, 999)}"]
    if t == "Gene":
        return [f"{w[:3].upper()}{n}", f"{W} kinase {n}", f"{w[:3].upper()}{n} protein", f"{W}in {n}"]
    return [f"Abnormal {w}ia", f"{W}ia", f"Increased {w}", f"{W}ic sign"]


@dataclass
class KB:
    concepts: dict[str, str]               # id -> type
    names: dict[str, list[str]]            # id -> [preferred, synonyms...]
    truth: set[tuple[str, str, str]]
    by_type: dict[str, list[str]]

    def oracle(self) -> dict[str, str]:
        return {n.casefold(): cid for cid, ns in self.names.items() for n in ns}


def build_kb(r: random.Random, per_type: int = 80) -> KB:
    concepts, names, by_type, seen = {}, {}, defaultdict(list), set()
    for t in TYPES:
        i = 0
        while len(by_type[t]) < per_type:
            ns = _names(t, _word(r), _word(r), r)
            if any(n.casefold() in seen for n in ns):
                continue
            seen.update(n.casefold() for n in ns)
            cid = f"SYN.{t[:3].upper()}:{i:04d}"
            i += 1
            concepts[cid], names[cid] = t, ns
            by_type[t].append(cid)
    truth = set()
    for p, (d, rg) in SCHEMA.items():
        while sum(1 for x in truth if x[1] == p) < N_TRUE[p]:
            truth.add((r.choice(by_type[d]), p, r.choice(by_type[rg])))
    return KB(concepts, names, truth, dict(by_type))


def lexicon(kb: KB, coverage: float, r: random.Random) -> dict[str, str]:
    """Spine lexicon: every preferred label, and each synonym with probability `coverage`."""
    lex = {}
    for cid, ns in kb.names.items():
        lex[ns[0].casefold()] = cid
        for n in ns[1:]:
            if r.random() < coverage:
                lex[n.casefold()] = cid
    return lex


def _fake(kb: KB, r: random.Random, t: str) -> str:
    """A plausible entity name that denotes no concept: a perturbed name of another concept or a new word."""
    oracle = kb.oracle()
    while True:
        if r.random() < 0.5:
            base = r.choice(kb.names[r.choice(kb.by_type[t])])
            i = r.randrange(len(base))
            cand = base[:i] + r.choice("aeiouxz") + base[i + 1:]
        else:
            cand = _names(t, _word(r), _word(r), r)[0]
        if cand.casefold() not in oracle:
            return cand


@dataclass
class Mention:
    s: str
    p: str
    o: str
    doc: int
    error: str | None


def corpus(kb: KB, rates: dict[str, float], r: random.Random) -> list[Mention]:
    out, doc = [], 0
    types = list(rates)
    cum, acc = [], 0.0
    for k in types:
        acc += rates[k]
        cum.append(acc)
    for (s, p, o) in sorted(kb.truth):
        for _ in range(r.randint(1, 3)):
            doc += 1
            ms, mo = r.choice(kb.names[s]), r.choice(kb.names[o])
            x = r.random()
            err = next((types[i] for i, c in enumerate(cum) if x < c), None)
            if err == "halluc_entity":
                if r.random() < 0.5:
                    ms = _fake(kb, r, kb.concepts[s])
                else:
                    mo = _fake(kb, r, kb.concepts[o])
                out.append(Mention(ms, p, mo, doc, err))
            elif err == "free_predicate":
                out.append(Mention(ms, r.choice(FREE_PREDICATES), mo, doc, err))
            elif err == "domain_range":
                wrong = r.choice([t for t in TYPES if t != SCHEMA[p][1]])
                out.append(Mention(ms, p, r.choice(kb.names[r.choice(kb.by_type[wrong])]), doc, err))
            elif err == "reversed":
                out.append(Mention(mo, p, ms, doc, err))
            elif err == "spurious":
                d, rg = SCHEMA[p]
                while True:
                    fs, fo = r.choice(kb.by_type[d]), r.choice(kb.by_type[rg])
                    if (fs, p, fo) not in kb.truth:
                        break
                out.append(Mention(r.choice(kb.names[fs]), p, r.choice(kb.names[fo]), doc, err))
            else:
                out.append(Mention(ms, p, mo, doc, None))
    return out


def _tri(s: str) -> set[str]:
    s = f"  {s.casefold()} "
    return {s[i:i + 3] for i in range(len(s) - 2)}


class FuzzyLinker:
    def __init__(self, lex: dict[str, str]):
        self.entries = [(n, cid, _tri(n)) for n, cid in lex.items()]
        self.lex = lex
        self.cache: dict[str, str | None] = {}

    def __call__(self, m: str) -> str | None:
        k = m.casefold()
        if k in self.lex:
            return self.lex[k]
        if k not in self.cache:
            q = _tri(m)
            best, bid = 0.0, None
            for _, cid, t in self.entries:
                j = len(q & t) / len(q | t)
                if j > best:
                    best, bid = j, cid
            self.cache[k] = bid if best >= 0.5 else None
        return self.cache[k]


def evaluate(kb: KB, lex: dict[str, str], ments: list[Mention], r: random.Random) -> dict[str, dict]:
    oracle = kb.oracle()
    mentioned = {(s, p, o) for (s, p, o) in kb.truth}
    fuzzy = FuzzyLinker(lex)
    res: dict[str, dict] = {}

    # P0: nodes are surface strings
    # Precision is scored after oracle de-duplication, so that it is comparable with the linked pipelines;
    # the fragmentation (surface-string nodes per real concept) is reported separately.
    str0 = {(m.s.casefold(), m.p, m.o.casefold()) for m in ments}
    acc0 = {(oracle.get(s, s), p, oracle.get(o, o)) for s, p, o in str0}
    corr0 = acc0 & kb.truth
    nodes0 = {x for t in str0 for x in (t[0], t[2])}
    concepts0 = {oracle[x] for x in nodes0 if x in oracle}
    res["P0"] = {"accepted": len(acc0), "correct": len(corr0), "recall_hits": len(corr0),
                 "anchored": 0.0, "nodes_per_concept": len(nodes0) / max(1, len(concepts0)), "review": 0}

    def linked(link) -> dict[tuple[str, str, str], set[int]]:
        out: dict[tuple[str, str, str], set[int]] = defaultdict(set)
        for m in ments:
            s, o = link(m.s), link(m.o)
            if s and o:
                out[(s, m.p, o)].add(m.doc)
        return out

    exact = lambda m: lex.get(m.casefold())  # noqa: E731
    for name, link in (("P1", fuzzy), ("P2", exact)):
        acc = linked(link)
        corr = {t for t in acc if t in kb.truth}
        res[name] = {"accepted": len(acc), "correct": len(corr), "recall_hits": len(corr), "anchored": 1.0,
                     "nodes_per_concept": 1.0, "review": 0}

    acc2 = linked(exact)
    acc3 = {t: d for t, d in acc2.items()
            if t[1] in SCHEMA and kb.concepts[t[0]] == SCHEMA[t[1]][0] and kb.concepts[t[2]] == SCHEMA[t[1]][1]}
    corr3 = {t for t in acc3 if t in kb.truth}
    res["P3"] = {"accepted": len(acc3), "correct": len(corr3), "recall_hits": len(corr3), "anchored": 1.0,
                 "nodes_per_concept": 1.0, "review": 0}

    def review(t) -> bool:
        return r.random() >= (REVIEW_FRR if t in kb.truth else REVIEW_SENS)

    acc4 = {t for t in acc3 if review(t)}
    c4 = sum(t in kb.truth for t in acc4)
    res["P4"] = {"accepted": len(acc4), "correct": c4, "recall_hits": c4, "anchored": 1.0,
                 "nodes_per_concept": 1.0, "review": len(acc3)}
    auto = {t for t, d in acc3.items() if len(d) >= 2}
    rev = [t for t in acc3 if t not in auto]
    acc5 = auto | {t for t in rev if review(t)}
    c5 = sum(t in kb.truth for t in acc5)
    res["P5"] = {"accepted": len(acc5), "correct": c5, "recall_hits": c5, "anchored": 1.0,
                 "nodes_per_concept": 1.0, "review": len(rev)}

    for v in res.values():
        v["precision"] = v["correct"] / v["accepted"] if v["accepted"] else 1.0
        v["recall"] = v["recall_hits"] / len(mentioned)
    # terminology-candidate queue under the anchoring rule
    unl = {x for m in ments for x in (m.s, m.o) if x.casefold() not in lex}
    genuine = sum(x.casefold() in oracle for x in unl)
    res["queue"] = {"candidates": len(unl), "genuine": genuine,
                    "genuine_share": genuine / len(unl) if unl else 0.0}
    # how many hallucinated mentions did fuzzy linking anchor to a real concept?
    hm = [x for m in ments if m.error == "halluc_entity" for x in (m.s, m.o) if x.casefold() not in oracle]
    res["fuzzy_halluc_anchored"] = {"share": sum(fuzzy(x) is not None for x in hm) / len(hm) if hm else 0.0}
    return res


def run(seed: int, coverage: float = 0.7, rates: dict[str, float] | None = None) -> dict[str, dict]:
    r = random.Random(f"kb-{seed}")
    kb = build_kb(r)
    lex = lexicon(kb, coverage, random.Random(f"lex-{seed}-{coverage}"))
    ments = corpus(kb, rates or DEFAULT_RATES, random.Random(f"corpus-{seed}"))
    return evaluate(kb, lex, ments, random.Random(f"review-{seed}"))
