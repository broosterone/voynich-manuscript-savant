#!/usr/bin/env python3
"""EXPLORATORY (not pre-registered): token-level super-unicity of Naibbe.

Each space-separated token is one atomic ciphertext symbol.  A token is either
a unigram glyph (one plaintext letter) or the concatenation of a prefix glyph
and a suffix glyph (two plaintext letters).  This is how the encoder writes
tokens and how the reference decoder reads them.
"""
from __future__ import annotations

import csv
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from super_unicity import Transducer, decodings, min_witness_length

DATA = "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave1/c1-naibbe/data"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "naibbe_token.json")


def readings(rows) -> dict[str, set[str]]:
    uni = {}
    pre, suf = {}, {}
    for code, glyphs in rows:
        state, _table, letter = code.split("_")
        if state == "unigram":
            uni.setdefault(glyphs, set()).add(letter)
        elif state == "prefix":
            pre[glyphs] = letter
        else:
            suf[glyphs] = letter
    out: dict[str, set[str]] = {g: set(ls) for g, ls in uni.items()}
    for pg, pl in pre.items():
        for sg, sl in suf.items():
            out.setdefault(pg + sg, set()).add(pl + sl)
    return out


def token_model(read: dict[str, set[str]]) -> Transducer:
    T = Transducer()
    q0 = T.state()
    q1 = T.state()
    T.start = q0
    T.add_final(q0)
    for tok, rs in read.items():
        for r in rs:
            T.add(q0, r[0], (tok,), q1 if len(r) == 2 else q0)
            if len(r) == 2:
                T.add(q1, r[1], (), q0)
    return T


def main():
    rows = [(r["code"], r["glyphs"]) for r in csv.DictReader(open(os.path.join(DATA, "naibbe_tables.csv"), encoding="utf-8-sig"))]
    ct = open(os.path.join(DATA, "naibbe_ciphertext.txt")).read().split()
    pt = open(os.path.join(DATA, "naibbe_plaintext_respaced.txt")).read().split()
    read = readings(rows)
    T = token_model(read)

    amb = Counter(len(read.get(t, ())) for t in ct)
    amb_tokens = [t for t in ct if len(read.get(t, ())) > 1]
    results = {
        "note": "EXPLORATORY, not pre-registered; token = one ciphertext symbol (unigram glyph or prefix+suffix concatenation)",
        "token_inventory": len(read),
        "readings_per_token_histogram": dict(sorted(amb.items())),
        "ambiguous_token_count": len(amb_tokens),
        "ambiguous_token_examples": [(t, sorted(read[t])) for t in amb_tokens[:10]],
        "model_level": {
            "note": "direct analysis, no product search: a token with readings of different lengths (or two readings) is itself a witness",
            "L_star": 1 if any(len({len(r) for r in rs}) == 1 and len(rs) > 1 and len(next(iter(rs))) == 1 for rs in read.values())
                     else (2 if any(len(rs) > 1 for rs in read.values()) else None),
            "witness_example": next(((t, sorted(rs)) for t, rs in read.items() if len(rs) > 1), None),
        },
    }
    wins = {}
    for w in (4, 6):
        stats = []
        for k in range(100):
            toks = ct[k * w:(k + 1) * w]
            if len(toks) < w:
                break
            truth = "".join(pt[k * w:(k + 1) * w])
            # Exact enumeration: readings are per token, so the window
            # plaintexts are the products of the per-token reading sets.
            plains = {""}
            for t in toks:
                rs = read.get(t, set())
                plains = {x + r for x in plains for r in rs}
                if len(plains) > 5000:
                    break
            stats.append({"n": len(plains), "truncated": len(plains) > 5000,
                          "truth_present": truth in plains})
        n = len(stats)
        wins[f"w{w}"] = {
            "tokens_per_window": w,
            "windows": n,
            "unique_fraction": sum(1 for s in stats if s["n"] == 1 and not s["truncated"]) / n,
            "truth_present_fraction": sum(1 for s in stats if s["truth_present"]) / n,
            "median_decodings": sorted(s["n"] for s in stats)[n // 2],
            "max_decodings": max(s["n"] for s in stats),
        }
    results["windows"] = wins
    with open(OUT, "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2, default=str)[:4000])


if __name__ == "__main__":
    main()
