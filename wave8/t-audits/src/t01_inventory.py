#!/usr/bin/env python3
"""T01 - glyph-inventory robustness of S_dep (DECISIVE_TESTS.md section 5).

Inventories: I1 EVA-greedy (baseline), I2 EVA-single (no digraphs),
I3 v101 mapped to EVA (crosswalk from crosswalk.py), I4 stroke-minimal
(I2 + pre-registered decomposition table, with per-rule sensitivity).

Controls under every inventory: SYN-COPY (copy prob 0.30) and SYN-IND (0.00),
generated from the ZL line lengths and the inventory's own unit marginals.

Writes ../data/t01_inventory.json. Read-only on all inputs.
"""
import json
import os

import numpy as np

import common as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "t01_inventory.json")
NPERM = 999
BOOT = 500


def make_control(lines, copy_p, seed):
    """Synthetic lines: same line lengths, i.i.d. units from the marginal,
    first unit copied from the previous word's last unit with prob copy_p."""
    rng = np.random.default_rng(seed)
    units = [u for line in lines for w in line for u in w]
    vocab, counts = np.unique(units, return_counts=True)
    p = counts / counts.sum()
    lengths = [[len(w) for w in line] for line in lines]
    out = []
    prev_last = None
    for lens in lengths:
        line = []
        for L in lens:
            w = list(rng.choice(vocab, size=L, p=p))
            if prev_last is not None and rng.random() < copy_p:
                w[0] = prev_last
            line.append(w)
            prev_last = w[-1]
        out.append(line)
    return out


def run(name, lines):
    res = C.sdep(lines, nperm=NPERM)
    boot = C.bootstrap_sdep(lines, res["null_mean"], draws=BOOT)
    res["boot_delta_mean"] = boot["delta_mean"]
    res["boot_ci99"] = boot["ci99"]
    print(name, {k: res[k] for k in ("n_pairs", "alphabet", "delta", "norm", "p")},
          "CI", res["boot_ci99"], flush=True)
    return res


def main():
    out = {}
    zl = C.load_tokens("ZL")
    it = C.load_tokens("IT")
    gc = C.load_tokens("GC")
    allowed = C.eva_allowed()

    inventories = {}
    for nm, recs in (("ZL", zl), ("IT", it)):
        inventories[(nm, "I1")] = C.token_lines(recs, C.eva_greedy, allowed, True, 1)
        inventories[(nm, "I2")] = C.token_lines(recs, C.eva_single, allowed, True, 1)
        inventories[(nm, "I4")] = C.token_lines(recs, C.stroke_minimal, allowed, True, 1)

    # I3: GC mapped through the crosswalk (edge mapping primary, full 1:1 secondary)
    with open(os.path.join(HERE, "..", "data", "crosswalk.json")) as fh:
        cw = json.load(fh)
    init, final, full = cw["edge_initial"], cw["edge_final"], cw["full_1to1"]

    gc_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789+")

    def gc_split(tok):
        if not tok or any(ch not in gc_chars for ch in tok):
            return []
        out = [init.get(tok[0], {}).get("eva", "gc:" + tok[0])]
        for ch in tok[1:-1]:
            out.append(full.get(ch, {}).get("eva", "gc:" + ch))
        if len(tok) > 1:
            out.append(final.get(tok[-1], {}).get("eva", "gc:" + tok[-1]))
        return out

    units_gc = set()
    for m in list(init.values()) + list(final.values()) + list(full.values()):
        units_gc.add(m["eva"])
    inventories[("GC", "I3")] = C.token_lines(gc, gc_split, units_gc, True, 1)

    for (nm, inv), lines in inventories.items():
        out["%s_%s" % (nm, inv)] = run("%s %s" % (nm, inv), lines)
        # controls (ZL-based only)
        if nm == "ZL":
            out["%s_%s_SYNCOPY" % (nm, inv)] = run("%s %s SYN-COPY" % (nm, inv),
                                                  make_control(lines, 0.30, C.SEED))
            out["%s_%s_SYNIND" % (nm, inv)] = run("%s %s SYN-IND" % (nm, inv),
                                                 make_control(lines, 0.0, C.SEED + 1))

    # I4 sensitivity: toggle each stroke rule off
    for rule in C.STROKE_RULES:
        rules = {k: v for k, v in C.STROKE_RULES.items() if k != rule}
        lines = C.token_lines(zl, lambda w: C.stroke_minimal(w, rules), allowed, True, 1)
        out["ZL_I4_no_%s" % rule] = run("ZL I4 without %s" % rule, lines)

    # decision rule
    base = out["ZL_I1"]["delta"]
    verdicts = {}
    for inv in ("I2", "I3", "I4"):
        key = "ZL_" + inv if inv != "I3" else "GC_I3"
        d = out[key]
        collapse = (d["delta"] < 0.5 * base) and (d["boot_ci99"][1] < 0.5 * base)
        verdicts[inv] = {"corpus": key, "delta": d["delta"], "collapses": bool(collapse)}
    ncollapse = sum(v["collapses"] for v in verdicts.values())
    out["_decision"] = {"baseline_ZL_I1": base, "per_inventory": verdicts,
                        "n_collapsed": ncollapse,
                        "verdict": "transcription-dependent" if ncollapse >= 2 else "robust"}
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=1)
    print("DECISION", json.dumps(out["_decision"], indent=1))


if __name__ == "__main__":
    main()
