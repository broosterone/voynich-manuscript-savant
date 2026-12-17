#!/usr/bin/env python3
"""Derive v101 (GC) -> EVA crosswalks, blind to every statistic of this workstream.

Two mappings are built from paired GC/ZL lines only:

1. EDGE mapping (primary for S_dep): pair words positionally on lines where GC
   and ZL have the same token count; count (first GC char, first EVA unit) and
   (last GC char, last EVA unit). Modal EVA unit kept if >= 60% share and
   >= 20 occurrences. This is what S_dep needs: A = last unit of w_i,
   B = first unit of w_{i+1}.
2. FULL 1:1 mapping (secondary, for a complete inventory): EM Needleman-Wunsch
   alignment of whole lines, 6 iterations. Reported but not used for the
   decision, because v101 merges some EVA sequences into one character
   (e.g. m = iin) and a 1:1 map cannot represent that.

Writes ../data/crosswalk.json. Read-only on all inputs.
"""
import json
import os

import numpy as np

import common as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "crosswalk.json")
GAP = -1.0
DEFAULT = -0.7  # better than two gaps, so unseeded pairs still align


def load_pairs():
    zl = {(r["page"], r["line"]): r for r in C.load_tokens("ZL")}
    gc = {(r["page"], r["line"]): r for r in C.load_tokens("GC")}
    pairs = []
    for key in sorted(set(zl) & set(gc)):
        z, g = zl[key], gc[key]
        if not C.is_paragraph(z):
            continue
        pairs.append((g["tokens"], z["tokens"]))
    return pairs


def edge_mapping(pairs, min_count=20, min_share=0.6):
    init = {}
    final = {}
    n_words = 0
    for gtoks, ztoks in pairs:
        if len(gtoks) != len(ztoks):
            continue
        for gw, zw in zip(gtoks, ztoks):
            gu = [c for c in gw]
            zu = C.eva_greedy(zw)
            if not gu or not zu or not C.valid_units(zu, C.eva_allowed()):
                continue
            n_words += 1
            init.setdefault(gu[0], {}).setdefault(zu[0], 0)
            init[gu[0]][zu[0]] += 1
            final.setdefault(gu[-1], {}).setdefault(zu[-1], 0)
            final[gu[-1]][zu[-1]] += 1

    def settle(counts):
        out = {}
        for ch, row in sorted(counts.items()):
            tot = sum(row.values())
            best = max(row.items(), key=lambda kv: kv[1])
            ok = tot >= min_count and best[1] / tot >= min_share
            out[ch] = {"count": tot, "eva": best[0] if ok else "gc:" + ch,
                       "share": best[1] / tot,
                       "top": sorted(row.items(), key=lambda kv: -kv[1])[:3]}
        return out

    return settle(init), settle(final), n_words


def align(gchars, eunits, score):
    m, n = len(gchars), len(eunits)
    S = np.full((m, n), DEFAULT)
    for i, gc in enumerate(gchars):
        row = score.get(gc, {})
        for j, e in enumerate(eunits):
            if e in row:
                S[i, j] = row[e]
    D = np.zeros((m + 1, n + 1))
    D[1:, 0] = GAP * np.arange(1, m + 1)
    D[0, 1:] = GAP * np.arange(1, n + 1)
    ptr = np.zeros((m + 1, n + 1), dtype=np.int8)
    ptr[1:, 0] = 1
    ptr[0, 1:] = 2
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            diag = D[i - 1, j - 1] + S[i - 1, j - 1]
            up = D[i - 1, j] + GAP
            left = D[i, j - 1] + GAP
            best, p = diag, 0
            if up > best:
                best, p = up, 1
            if left > best:
                best, p = left, 2
            D[i, j] = best
            ptr[i, j] = p
    out = []
    i, j = m, n
    while i > 0 or j > 0:
        p = ptr[i, j]
        if p == 0:
            out.append((gchars[i - 1], eunits[j - 1]))
            i -= 1
            j -= 1
        elif p == 1:
            out.append((gchars[i - 1], None))
            i -= 1
        else:
            out.append((None, eunits[j - 1]))
            j -= 1
    out.reverse()
    return out


def full_mapping(pairs, iters=6):
    seqs = []
    for gtoks, ztoks in pairs:
        gchars = "".join(gtoks)
        eunits = []
        for t in ztoks:
            u = C.eva_greedy(t)
            if C.valid_units(u, C.eva_allowed()):
                eunits.extend(u)
        if gchars and eunits:
            seqs.append((gchars, eunits))
    counts = {}
    seen_gc = set("".join(p[0] for p in seqs))
    seen_ev = set(e for p in seqs for e in p[1])
    for gc in seen_gc & seen_ev:
        counts[gc] = {gc: 10}
    for _ in range(iters):
        score = {}
        for gc, row in counts.items():
            tot = sum(row.values())
            score[gc] = {e: float(np.log((c + 0.1) / (tot + 4.0))) for e, c in row.items()}
        new = {}
        for gchars, eunits in seqs:
            for gc, ev in align(gchars, eunits, score):
                if gc is None or ev is None:
                    continue
                new.setdefault(gc, {}).setdefault(ev, 0)
                new[gc][ev] += 1
        counts = new
    out = {}
    for gc, row in sorted(counts.items()):
        tot = sum(row.values())
        best = max(row.items(), key=lambda kv: kv[1])
        ok = tot >= 20 and best[1] / tot >= 0.6
        out[gc] = {"count": tot, "eva": best[0] if ok else "gc:" + gc,
                   "share": best[1] / tot,
                   "top": sorted(row.items(), key=lambda kv: -kv[1])[:3]}
    return out


def main():
    pairs = load_pairs()
    print("paired paragraph lines:", len(pairs))
    init, final, n_words = edge_mapping(pairs)
    full = full_mapping(pairs)
    out = {"edge_initial": init, "edge_final": final,
           "n_paired_words": n_words, "full_1to1": full}
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=1)
    print("paired words:", n_words)
    print("--- edge initial ---")
    for ch, m in init.items():
        print(repr(ch), m["count"], "->", m["eva"], "%.2f" % m["share"], m["top"])
    print("--- edge final ---")
    for ch, m in final.items():
        print(repr(ch), m["count"], "->", m["eva"], "%.2f" % m["share"], m["top"])


if __name__ == "__main__":
    main()
