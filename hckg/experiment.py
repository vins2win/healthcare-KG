"""Run all three experiments and write results/ and paper/generated/.

    python3 -m hckg.experiment --seeds 10
    python3 -m hckg.experiment --latex-only     # regenerate LaTeX from results/summary.json
"""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import time
from collections import defaultdict
from pathlib import Path

from . import drift, extraction
from .discovery import METHODS, discover
from .sources import LABELS, LOCAL, NONE, SENSITIVE, generate_source
from .terminology import SYSTEMS, build

ROOT = Path(__file__).resolve().parent.parent
N_SOURCES = 20
K_MAIN = 50
K_SWEEP = (5, 10, 25, 50, 100, 200)
NOISE_SWEEP = (0.0, 0.1, 0.2, 0.3, 0.4)
NAMINGS = ("clean", "mixed", "cryptic")
COVERAGES = (0.4, 0.6, 0.8, 1.0)
COV_MAIN = 0.8
HALLUC = (0.0, 0.05, 0.1, 0.2)
STREAMS = 250


# ---------------- statistics ----------------
_T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
         14: 2.145, 19: 2.093, 29: 2.045}


def ci(xs: list[float]) -> tuple[float, float]:
    """Mean and 95% t half-width across seeds."""
    m = statistics.mean(xs)
    if len(xs) < 2:
        return m, 0.0
    t = _T975.get(len(xs) - 1, 1.96)
    return m, t * statistics.stdev(xs) / math.sqrt(len(xs))


def macro_f1(pairs: list[tuple[str, str]]) -> float:
    f = []
    for lab in LABELS:
        tp = sum(1 for t, p in pairs if t == lab and p == lab)
        fp = sum(1 for t, p in pairs if t != lab and p == lab)
        fn = sum(1 for t, p in pairs if t == lab and p != lab)
        if tp + fp + fn:
            f.append(2 * tp / (2 * tp + fp + fn))
    return statistics.mean(f)


# ---------------- E1 ----------------
def e1_eval(sources, term, method: str, k: int, seed: int) -> dict:
    r = random.Random(f"disc-{seed}-{method}-{k}")
    pairs, code_ok, ver_ok, ver1, shaped_ok, n_code, n_shaped = [], 0, 0, 0, 0, 0, 0
    leak, leak_cols, sent_code = 0, 0, []
    for src in sources:
        for c in src.columns:
            d = discover(method, c, term, k, r)
            pairs.append((c.label, d.label))
            if c.label in SYSTEMS:
                n_code += 1
                sent_code.append(len(d.sent))
                if d.label == c.label:
                    code_ok += 1
                    ver_ok += d.version == c.version
                    ver1 += abs(d.version - c.version) <= 1
            if c.shaped:
                n_shaped += 1
                shaped_ok += d.label == LOCAL
            if c.kind in SENSITIVE and d.sent:
                leak += len(d.sent)
                leak_cols += 1
    return {"macro_f1": macro_f1(pairs), "system_acc": code_ok / n_code, "version_acc": ver_ok / n_code,
            "version_pm1": ver1 / n_code, "shaped_acc": shaped_ok / max(1, n_shaped),
            "leak_per_source": leak / len(sources), "leak_cols_per_source": leak_cols / len(sources),
            "sent_per_code_col": statistics.mean(sent_code) if sent_code else 0.0,
            "local_f1": _label_f1(pairs, LOCAL), "none_f1": _label_f1(pairs, NONE)}


def _label_f1(pairs, lab) -> float:
    tp = sum(1 for t, p in pairs if t == lab and p == lab)
    fp = sum(1 for t, p in pairs if t != lab and p == lab)
    fn = sum(1 for t, p in pairs if t == lab and p != lab)
    return 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 1.0


def e1_seed(seed: int) -> dict:
    term = build(seed)
    out: dict = {"main": {}, "naming": {}, "budget": {}, "noise": {}}

    def sources(naming="mixed", noise=0.05):
        r = random.Random(f"src-{seed}-{naming}-{noise}")
        return [generate_source(term, r, i, naming=naming, noise=noise) for i in range(N_SOURCES)]

    main = sources()
    out["n_columns"] = sum(len(s.columns) for s in main)
    out["n_code_columns"] = sum(c.label in SYSTEMS for s in main for c in s.columns)
    out["n_shaped"] = sum(c.shaped for s in main for c in s.columns)
    for m in METHODS:
        out["main"][m] = e1_eval(main, term, m, K_MAIN, seed)
    for nm in NAMINGS:
        srcs = sources(nm)
        out["naming"][nm] = {m: e1_eval(srcs, term, m, K_MAIN, seed)["macro_f1"] for m in METHODS}
    for k in K_SWEEP:
        out["budget"][k] = {m: e1_eval(main, term, m, k, seed) for m in ("FP-ALL", "FP-GATED")}
    for z in NOISE_SWEEP:
        srcs = sources(noise=z)
        out["noise"][z] = {m: e1_eval(srcs, term, m, K_MAIN, seed) for m in ("PATTERN", "FP-GATED")}
    return out


# ---------------- E2 ----------------
def e2_seed(seed: int) -> list[dict]:
    return drift.run(build(seed), STREAMS, seed)


# ---------------- E3 ----------------
def e3_seed(seed: int) -> dict:
    out = {"coverage": {c: extraction.run(seed, c) for c in COVERAGES}, "halluc": {}}
    for h in HALLUC:
        rates = dict(extraction.DEFAULT_RATES, halluc_entity=h)
        out["halluc"][h] = extraction.run(seed, COV_MAIN, rates)
    return out


# ---------------- aggregation ----------------
def aggregate(e1: list[dict], e2: list[list[dict]], e3: list[dict]) -> dict:
    S: dict = {"seeds": len(e1), "e1": {}, "e2": {}, "e3": {}}
    S["e1"]["n_columns"] = ci([x["n_columns"] for x in e1])[0]
    S["e1"]["n_code_columns"] = ci([x["n_code_columns"] for x in e1])[0]
    S["e1"]["n_shaped"] = ci([x["n_shaped"] for x in e1])[0]
    keys = list(e1[0]["main"]["NAME"])
    S["e1"]["main"] = {m: {k: ci([x["main"][m][k] for x in e1]) for k in keys} for m in METHODS}
    S["e1"]["naming"] = {nm: {m: ci([x["naming"][nm][m] for x in e1]) for m in METHODS} for nm in NAMINGS}
    S["e1"]["budget"] = {str(k): {m: {q: ci([x["budget"][k][m][q] for x in e1]) for q in keys}
                                  for m in ("FP-ALL", "FP-GATED")} for k in K_SWEEP}
    S["e1"]["noise"] = {str(z): {m: {q: ci([x["noise"][z][m][q] for x in e1]) for q in keys}
                                 for m in ("PATTERN", "FP-GATED")} for z in NOISE_SWEEP}

    rows = [r for seed_rows in e2 for r in seed_rows]
    agg = defaultdict(lambda: {"n": 0, "det": 0, "delay": [], "fa": 0, "pre": 0})
    for r in rows:
        a = agg[(r["detector"], r["event"])]
        a["n"] += 1
        a["det"] += r["detected"]
        a["fa"] += r["false_alarms"]
        a["pre"] += r["pre_months"]
        if r["delay"] is not None:
            a["delay"].append(r["delay"])
    S["e2"] = {"streams": len(rows) // len(drift.DETECTORS), "by": {}}
    for d in drift.DETECTORS:
        S["e2"]["by"][d] = {}
        fa = pre = 0
        for ev in drift.EVENTS:
            a = agg[(d, ev)]
            fa += a["fa"]
            pre += a["pre"]
            S["e2"]["by"][d][ev] = {"n": a["n"], "detect": a["det"] / a["n"],
                                    "delay": statistics.mean(a["delay"]) if a["delay"] else None}
        S["e2"]["by"][d]["false_alarm_per100"] = 100 * fa / pre

    pk = ("precision", "recall", "anchored", "nodes_per_concept", "review")
    S["e3"]["coverage"] = {}
    for c in COVERAGES:
        node = {p: {k: ci([x["coverage"][c][p][k] for x in e3]) for k in pk} for p in extraction.PIPELINES}
        node["queue"] = {k: ci([x["coverage"][c]["queue"][k] for x in e3]) for k in ("candidates", "genuine_share")}
        node["fuzzy_halluc_anchored"] = ci([x["coverage"][c]["fuzzy_halluc_anchored"]["share"] for x in e3])
        S["e3"]["coverage"][str(c)] = node
    S["e3"]["halluc"] = {}
    for h in HALLUC:
        node = {p: {k: ci([x["halluc"][h][p][k] for x in e3]) for k in pk} for p in extraction.PIPELINES}
        node["fuzzy_halluc_anchored"] = ci([x["halluc"][h]["fuzzy_halluc_anchored"]["share"] for x in e3])
        S["e3"]["halluc"][str(h)] = node
    return S


# ---------------- LaTeX ----------------
def _f(x, d=3) -> str:
    return f"{x:.{d}f}"


def _pm(mc, d=3, pct=False) -> str:
    m, h = mc
    if pct:
        return f"{100 * m:.1f} $\\pm$ {100 * h:.1f}"
    return f"{m:.{d}f} $\\pm$ {h:.{d}f}"


def _num(x: float) -> str:
    return f"{x:,.0f}".replace(",", "{,}")


def write_latex(S: dict, gen: Path) -> None:
    gen.mkdir(parents=True, exist_ok=True)
    M = S["e1"]["main"]
    mac = []

    def macro(name, val):
        mac.append(f"\\newcommand{{\\HK{name}}}{{{val}}}")

    tag = {"NAME": "Name", "PATTERN": "Pattern", "FP-ALL": "FpAll", "FP-GATED": "FpGated"}
    macro("seeds", S["seeds"])
    macro("nsources", N_SOURCES)
    macro("ncols", _num(S["e1"]["n_columns"]))
    macro("ncodecols", _num(S["e1"]["n_code_columns"]))
    macro("kmain", K_MAIN)
    for m in METHODS:
        t = tag[m]
        macro(f"F{t}", _f(M[m]["macro_f1"][0]))
        macro(f"Sys{t}", f"{100 * M[m]['system_acc'][0]:.1f}")
        macro(f"Ver{t}", f"{100 * M[m]['version_acc'][0]:.1f}")
        macro(f"Verpm{t}", f"{100 * M[m]['version_pm1'][0]:.1f}")
        macro(f"Shaped{t}", f"{100 * M[m]['shaped_acc'][0]:.1f}")
        macro(f"Leak{t}", _num(M[m]["leak_per_source"][0]))
        macro(f"Sent{t}", f"{M[m]['sent_per_code_col'][0]:.1f}")
    for nm in NAMINGS:
        for m in METHODS:
            macro(f"F{tag[m]}{nm.capitalize()}", _f(S["e1"]["naming"][nm][m][0]))
    B = S["e1"]["budget"]
    for k in K_SWEEP:
        w = {5: "Five", 10: "Ten", 25: "TwentyFive", 50: "Fifty", 100: "Hundred", 200: "TwoHundred"}[k]
        macro(f"VerK{w}", f"{100 * B[str(k)]['FP-GATED']['version_acc'][0]:.1f}")
    N = S["e1"]["noise"]
    macro("FPatternNoiseMax", _f(N[str(NOISE_SWEEP[-1])]["PATTERN"]["macro_f1"][0]))
    macro("FGatedNoiseMax", _f(N[str(NOISE_SWEEP[-1])]["FP-GATED"]["macro_f1"][0]))
    macro("VerGatedNoiseMax", f"{100 * N[str(NOISE_SWEEP[-1])]['FP-GATED']['version_acc'][0]:.1f}")
    macro("noisemax", f"{NOISE_SWEEP[-1]:.1f}")

    E2 = S["e2"]["by"]
    macro("streams", _num(S["e2"]["streams"]))
    dt = {"SCHEMA-HASH": "Hash", "RESOLUTION": "Res", "FINGERPRINT": "Fp"}
    et = {"VERSION_UPGRADE": "Upg", "FORMAT_BREAK": "Brk", "CODE_SWAP": "Swp", "SCHEMA_RENAME": "Ren"}
    for d in drift.DETECTORS:
        macro(f"FA{dt[d]}", f"{E2[d]['false_alarm_per100']:.2f}")
        for ev, e in et.items():
            macro(f"Det{dt[d]}{e}", f"{100 * E2[d][ev]['detect']:.1f}")
        dl = E2[d]["VERSION_UPGRADE"]["delay"]
        macro(f"Delay{dt[d]}Upg", "--" if dl is None else f"{dl:.1f}")

    C = S["e3"]["coverage"]
    cm = C[str(COV_MAIN)]
    macro("covmain", f"{COV_MAIN:.1f}")
    words = ("zero", "one", "two", "three", "four", "five")
    for i, p in enumerate(extraction.PIPELINES):
        q, p = p, "P" + words[i]  # LaTeX macro names cannot contain digits
        macro(f"Prec{p}", f"{100 * cm[q]['precision'][0]:.1f}")
        macro(f"Rec{p}", f"{100 * cm[q]['recall'][0]:.1f}")
        macro(f"Rev{p}", _num(cm[q]["review"][0]))
    macro("NodesPzero", f"{cm['P0']['nodes_per_concept'][0]:.2f}")
    macro("FuzzyHalluc", f"{100 * cm['fuzzy_halluc_anchored'][0]:.1f}")
    macro("RecPthreeCovLow", f"{100 * C[str(COVERAGES[0])]['P3']['recall'][0]:.1f}")
    macro("RecPthreeCovFull", f"{100 * C[str(COVERAGES[-1])]['P3']['recall'][0]:.1f}")
    macro("PrecPoneCovLow", f"{100 * C[str(COVERAGES[0])]['P1']['precision'][0]:.1f}")
    macro("QueueGenuineCovLow", f"{100 * C[str(COVERAGES[0])]['queue']['genuine_share'][0]:.1f}")
    macro("covlow", f"{COVERAGES[0]:.1f}")
    macro("RevSave", f"{100 * (1 - cm['P5']['review'][0] / cm['P4']['review'][0]):.0f}")
    (gen / "numbers.tex").write_text("\n".join(mac) + "\n")

    # --- E1 tables
    lines = [r"\begin{tabular}{lcccccc}", r"\toprule",
             r"Method & Macro-$F_1$ & System acc. (\%) & House-code acc. (\%) & Version exact (\%) & "
             r"Version $\pm1$ (\%) & Sensitive values sent / source \\", r"\midrule"]
    for m in METHODS:
        x = M[m]
        lines.append(f"{m} & {_pm(x['macro_f1'])} & {_pm(x['system_acc'], pct=True)} & "
                     f"{_pm(x['shaped_acc'], pct=True)} & {_pm(x['version_acc'], pct=True)} & "
                     f"{_pm(x['version_pm1'], pct=True)} & {x['leak_per_source'][0]:.0f} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (gen / "tab_e1_main.tex").write_text("\n".join(lines) + "\n")

    lines = [r"\begin{tabular}{l" + "c" * len(METHODS) + "}", r"\toprule",
             "Column naming & " + " & ".join(METHODS) + r" \\", r"\midrule"]
    for nm in NAMINGS:
        lines.append(nm + " & " + " & ".join(_pm(S["e1"]["naming"][nm][m]) for m in METHODS) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (gen / "tab_e1_naming.tex").write_text("\n".join(lines) + "\n")

    lines = [r"\begin{tabular}{rcccc}", r"\toprule",
             r"$k$ & Version exact (\%) & Version $\pm1$ (\%) & Values sent / code column & "
             r"Sensitive values sent / source (FP-ALL) \\", r"\midrule"]
    for k in K_SWEEP:
        g, a = B[str(k)]["FP-GATED"], B[str(k)]["FP-ALL"]
        lines.append(f"{k} & {_pm(g['version_acc'], pct=True)} & {_pm(g['version_pm1'], pct=True)} & "
                     f"{g['sent_per_code_col'][0]:.1f} & {a['leak_per_source'][0]:.0f} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (gen / "tab_e1_budget.tex").write_text("\n".join(lines) + "\n")

    lines = [r"\begin{tabular}{rcccc}", r"\toprule",
             r"Noise rate & PATTERN macro-$F_1$ & FP-GATED macro-$F_1$ & FP-GATED system acc. (\%) & "
             r"FP-GATED version exact (\%) \\", r"\midrule"]
    for z in NOISE_SWEEP:
        p, g = N[str(z)]["PATTERN"], N[str(z)]["FP-GATED"]
        lines.append(f"{z:.1f} & {_pm(p['macro_f1'])} & {_pm(g['macro_f1'])} & {_pm(g['system_acc'], pct=True)} & "
                     f"{_pm(g['version_acc'], pct=True)} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (gen / "tab_e1_noise.tex").write_text("\n".join(lines) + "\n")

    # --- E2 table
    evs = [e for e in drift.EVENTS if e != "NONE"]
    pretty = {"VERSION_UPGRADE": "Version upgrade", "FORMAT_BREAK": "Interface break (30\\,\\%)",
              "CODE_SWAP": "Code-system swap", "SCHEMA_RENAME": "Schema rename"}
    lines = [r"\begin{tabular}{l" + "c" * len(drift.DETECTORS) + "}", r"\toprule",
             "Event & " + " & ".join(drift.DETECTORS) + r" \\", r"\midrule"]
    for ev in evs:
        cells = []
        for d in drift.DETECTORS:
            a = E2[d][ev]
            cells.append(f"{100 * a['detect']:.1f}" + ("" if a["delay"] is None else f" ({a['delay']:.1f})"))
        lines.append(pretty[ev] + " & " + " & ".join(cells) + r" \\")
    lines.append(r"\midrule")
    lines.append(r"False alarms / 100 column-months & " +
                 " & ".join(f"{E2[d]['false_alarm_per100']:.2f}" for d in drift.DETECTORS) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (gen / "tab_e2.tex").write_text("\n".join(lines) + "\n")

    # --- E3 tables
    lines = [r"\begin{tabular}{llccccc}", r"\toprule",
             r"& Pipeline & Precision (\%) & Recall (\%) & Anchored nodes & Nodes / concept & Triples reviewed \\",
             r"\midrule"]
    for p in extraction.PIPELINES:
        x = cm[p]
        lines.append(f"{p} & {extraction.PIPE_NAMES[p]} & {_pm(x['precision'], pct=True)} & "
                     f"{_pm(x['recall'], pct=True)} & {100 * x['anchored'][0]:.0f}\\,\\% & "
                     f"{x['nodes_per_concept'][0]:.2f} & {x['review'][0]:.0f} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (gen / "tab_e3_main.tex").write_text("\n".join(lines) + "\n")

    lines = [r"\begin{tabular}{rcccccc}", r"\toprule",
             r"Lexicon coverage & P1 prec. & P3 prec. & P3 recall & P5 prec. & P5 recall & "
             r"Queue (genuine \%) \\", r"\midrule"]
    for c in COVERAGES:
        x = C[str(c)]
        lines.append(f"{c:.1f} & {100 * x['P1']['precision'][0]:.1f} & {100 * x['P3']['precision'][0]:.1f} & "
                     f"{100 * x['P3']['recall'][0]:.1f} & {100 * x['P5']['precision'][0]:.1f} & "
                     f"{100 * x['P5']['recall'][0]:.1f} & {x['queue']['candidates'][0]:.0f} "
                     f"({100 * x['queue']['genuine_share'][0]:.0f}) \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (gen / "tab_e3_cov.tex").write_text("\n".join(lines) + "\n")

    H = S["e3"]["halluc"]
    lines = [r"\begin{tabular}{rccccc}", r"\toprule",
             r"Hallucinated-entity rate & P0 prec. & P1 prec. & P3 prec. & P5 prec. & "
             r"Hallucinations anchored by P1 (\%) \\", r"\midrule"]
    for h in HALLUC:
        x = H[str(h)]
        lines.append(f"{h:.2f} & " + " & ".join(f"{100 * x[p]['precision'][0]:.1f}" for p in ("P0", "P1", "P3", "P5"))
                     + f" & {100 * x['fuzzy_halluc_anchored'][0]:.1f} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (gen / "tab_e3_halluc.tex").write_text("\n".join(lines) + "\n")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--latex-only", action="store_true")
    a = ap.parse_args(argv)
    out = ROOT / "results"
    if a.latex_only:
        write_latex(json.loads((out / "summary.json").read_text()), ROOT / "paper" / "generated")
        return
    t0 = time.time()
    seeds = list(range(a.seeds))
    e1 = [e1_seed(s) for s in seeds]
    print(f"E1 done ({time.time() - t0:.0f}s)")
    e2 = [e2_seed(s) for s in seeds]
    print(f"E2 done ({time.time() - t0:.0f}s)")
    e3 = [e3_seed(s) for s in seeds]
    print(f"E3 done ({time.time() - t0:.0f}s)")
    S = aggregate(e1, e2, e3)
    S["runtime_s"] = round(time.time() - t0, 1)
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(S, indent=1))
    (out / "drift_rows.json").write_text(json.dumps([r for x in e2 for r in x]))
    write_latex(S, ROOT / "paper" / "generated")
    print(json.dumps({m: {k: round(v[0], 3) for k, v in S["e1"]["main"][m].items()} for m in METHODS}, indent=1))


if __name__ == "__main__":
    main()
