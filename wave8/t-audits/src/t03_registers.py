#!/usr/bin/env python3
"""T03 - register and section decomposition (DECISIVE_TESTS.md section 5).

S_dep, F7b, h2 and G computed separately for Currier A/B and for the six S1
sections, in ZL and IT. Heterogeneity is judged against random partitions of
the same lines into strata of the same sizes.

Writes ../data/t03_registers.json. Read-only on all inputs.
"""
import json
import os

import numpy as np

import common as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "t03_registers.json")
SHARED = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
NPERM = 999
NNULL = 100
NPERM_NULL = 9
SEC_ORDER = ["herbal", "astronomical", "cosmological", "biological",
             "pharmaceutical", "recipes"]


def build(recs, register, section):
    """Attach register/section; return list of (record, register, section)."""
    rows = []
    for r in recs:
        if not C.is_paragraph(r):
            continue
        rows.append((r, register.get(r["page"]), section.get(r["page"])))
    return rows


def lines_of(rows, pred):
    recs = [r for r, reg, sec in rows if pred(reg, sec)]
    return C.token_lines(recs, C.eva_greedy, C.eva_allowed(), True, 1)


def delta_fast(lines, rng, nperm=NPERM_NULL):
    a, b, lid = C.dep_pairs(lines)
    if len(a) < 10:
        return float("nan")
    x, kx = C.encode(a)
    y, ky = C.encode(b)
    k = max(kx, ky)
    obs = C.mi_codes(x, y, k, k)
    null = np.empty(nperm)
    for i in range(nperm):
        yp = C.permute_within_groups(rng, lid, y)
        null[i] = C.mi_codes(x, yp, k, k)
    return float(obs - null.mean())


def f7b_no_se(lines):
    return C.f7b(lines, with_se=False)["nmi"]


def main():
    section = C.load_section_map()
    out = {}
    for name, raw in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
        register = C.currier_from_raw(os.path.join(SHARED, raw))
        recs = C.load_tokens(name)
        rows = build(recs, register, section)
        out[name] = {"n_lines": len(rows),
                     "n_no_register": sum(1 for _, reg, _ in rows if reg is None),
                     "n_no_section": sum(1 for _, _, sec in rows if sec is None)}
        strata = {}
        strata["A"] = lines_of(rows, lambda reg, sec: reg == "A")
        strata["B"] = lines_of(rows, lambda reg, sec: reg == "B")
        for sec in SEC_ORDER:
            strata[sec] = lines_of(rows, lambda reg, s, sec=sec: s == sec)
        res = {}
        for nm, lines in strata.items():
            r = C.sdep(lines, nperm=NPERM)
            f = C.f7b(lines)
            h = C.h2(lines)
            g = (C.markov_gain([["".join(w) for w in line] for line in lines])
                 if len(lines) >= 20 else {"G": float("nan"), "fold_sd": float("nan")})
            res[nm] = {"n_lines": len(lines),
                       "delta": r["delta"], "norm": r["norm"], "p": r["p"],
                       "n_pairs": r["n_pairs"],
                       "f7b": f["nmi"], "f7b_se": f["se"], "f7b_lines": f["n_lines"],
                       "h2": h, "G": g["G"], "G_sd": g["fold_sd"]}
            print(name, nm, "lines", len(lines), "delta", round(r["delta"], 4),
                  "f7b", round(f["nmi"], 4), "h2", round(h, 3), "G", round(g["G"], 4),
                  flush=True)
        out[name]["strata"] = res

        # null: random partitions with the same stratum sizes
        all_lines = lines_of(rows, lambda reg, sec: reg in ("A", "B"))
        sizes = [len(strata[k]) for k in ("A", "B")]
        rng_choice = np.random.default_rng(C.SEED)
        rng_perm = np.random.default_rng(C.SEED + 1)
        null_range = {"delta": [], "f7b": [], "h2": []}
        for t in range(NNULL):
            idx = rng_choice.permutation(len(all_lines))
            parts = [all_lines[i] for i in idx[: sizes[0]]], [all_lines[i] for i in idx[sizes[0]: sizes[0] + sizes[1]]]
            vals = {"delta": [], "f7b": [], "h2": []}
            for part in parts:
                vals["delta"].append(delta_fast(part, rng_perm))
                vals["f7b"].append(f7b_no_se(part))
                vals["h2"].append(C.h2(part))
            for k in vals:
                arr = np.array(vals[k], dtype=float)
                null_range[k].append(float(np.nanmax(arr) - np.nanmin(arr)))
        sec_sizes = [len(strata[s]) for s in SEC_ORDER]
        null_range_sec = {"delta": [], "f7b": [], "h2": []}
        for t in range(NNULL):
            idx = rng_choice.permutation(len(all_lines))
            parts = []
            start = 0
            for sz in sec_sizes:
                parts.append([all_lines[i] for i in idx[start:start + sz]])
                start += sz
            vals = {"delta": [], "f7b": [], "h2": []}
            for part in parts:
                vals["delta"].append(delta_fast(part, rng_perm))
                vals["f7b"].append(f7b_no_se(part))
                vals["h2"].append(C.h2(part))
            for k in vals:
                arr = np.array(vals[k], dtype=float)
                null_range_sec[k].append(float(np.nanmax(arr) - np.nanmin(arr)))
        out[name]["null_register"] = null_range
        out[name]["null_section"] = null_range_sec

        # observed ranges
        obs = {"register": {}, "section": {}}
        for k in ("delta", "f7b", "h2"):
            av, bv = [res["A"][k], res["B"][k]]
            arr = np.array([av, bv], dtype=float)
            obs["register"][k] = float(np.nanmax(arr) - np.nanmin(arr))
            arr = np.array([res[s][k] for s in SEC_ORDER], dtype=float)
            obs["section"][k] = float(np.nanmax(arr) - np.nanmin(arr))
        out[name]["observed_range"] = obs

        het = {}
        for scope in ("register", "section"):
            het[scope] = {}
            for k in ("delta", "f7b", "h2"):
                p99 = float(np.percentile(out[name]["null_" + scope][k], 99))
                het[scope][k] = {"observed": obs[scope][k], "null_p99": p99,
                                 "heterogeneous": bool(obs[scope][k] > p99)}
        out[name]["heterogeneity"] = het
        reg_h = any(het["register"][k]["heterogeneous"] for k in het["register"])
        sec_h = any(het["section"][k]["heterogeneous"] for k in het["section"])
        out[name]["pattern"] = ("both" if reg_h and sec_h else
                                "register-carried" if reg_h else
                                "section-carried" if sec_h else "uniform")
        print(name, "PATTERN", out[name]["pattern"], json.dumps(het, indent=0)[:400],
              flush=True)
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
