#!/usr/bin/env python3
"""E2: super-unicity check applied to the Naibbe ciphertext.

Pre-registered part (PRE-REGISTRATION.md):
  E2a  model level, character-level Naibbe family, L_max = 4 -> predict L* = 2
  E2b  ciphertext level, windows of w in {4,6} tokens, spaces removed,
       L_max = window characters, plaintext cap 200
Exploratory part (labelled, not pre-registered): token-level model where each
space-separated glyph is one atomic ciphertext symbol (this is how the
reference decoder actually reads the file).
"""
from __future__ import annotations

import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from super_unicity import Transducer, decodings, min_witness_length, naibbe_model

DATA = "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave1/c1-naibbe/data"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "naibbe.json")

WINDOWS = 100
CAP = 200
NODE_CAP = 500_000
L_MAX = 4


def load_rows():
    with open(os.path.join(DATA, "naibbe_tables.csv"), encoding="utf-8-sig") as f:
        return [(r["code"], r["glyphs"]) for r in csv.DictReader(f)]


def token_model(rows) -> Transducer:
    """Atomic-token Naibbe model: each space-separated glyph is one symbol."""
    T = Transducer()
    q0 = T.state()
    qp = T.state()
    T.start = q0
    T.add_final(q0)
    for code, glyphs in rows:
        state, _table, letter = code.split("_")
        g = (glyphs,)
        if state == "unigram":
            T.add(q0, letter, g, q0)
        elif state == "prefix":
            T.add(q0, letter, g, qp)
        else:
            T.add(qp, letter, g, q0)
    return T


def window_stats(T, ct, pt, w, cap, node_cap):
    out = []
    for k in range(WINDOWS):
        toks = ct[k * w:(k + 1) * w]
        if len(toks) < w:
            break
        truth_toks = pt[k * w:(k + 1) * w]
        cipher = "".join(toks) if isinstance(toks[0], str) and len(toks[0]) > 1 and T is CHAR_T else tuple(toks)
        truth = "".join(truth_toks)
        dec, trunc = decodings(T, cipher, L_max=len(cipher), cap=cap, node_cap=node_cap)
        item = {
            "window": k,
            "n_decodings": len(dec),
            "truncated": trunc,
            "truth_present": truth in dec,
        }
        if not item["truth_present"] and not trunc:
            item["truth"] = truth
            item["sample"] = dec[:5]
        out.append(item)
    n = len(out)
    present = sum(1 for x in out if x["truth_present"])
    unique = sum(1 for x in out if x["n_decodings"] == 1 and not x["truncated"])
    truncated = sum(1 for x in out if x["truncated"])
    known_absent = sum(1 for x in out if not x["truth_present"] and not x["truncated"])
    return {
        "w": w,
        "windows": n,
        "unique_fraction": unique / n if n else None,
        "truth_present_fraction": present / n if n else None,
        "truncated_fraction": truncated / n if n else None,
        "truth_absent_untruncated": known_absent,
        "median_decodings": sorted(x["n_decodings"] for x in out)[n // 2] if n else None,
        "details": out if n <= 100 else None,
    }


CHAR_T = None


def main():
    global CHAR_T
    rows = load_rows()
    ct = open(os.path.join(DATA, "naibbe_ciphertext.txt")).read().split()
    pt = open(os.path.join(DATA, "naibbe_plaintext_respaced.txt")).read().split()
    assert len(ct) == len(pt)

    results = {}
    # ---- Pre-registered: character-level model ----
    T = naibbe_model(rows)
    CHAR_T = T
    print("[E2a] character-level model, L_max =", L_MAX, flush=True)
    e2a = min_witness_length(T, L_MAX)
    print("[E2a] done:", e2a.get("L_star") if isinstance(e2a, dict) else e2a, flush=True)
    results["E2a_character_model"] = {
        "L_max": L_MAX,
        "result": e2a,
        "predicted_L_star": 2,
        "match": isinstance(e2a, dict) and e2a.get("L_star") == 2,
    }
    char_windows = {}
    for w in (4, 6):
        # character-level ciphertext: the concatenated window characters
        stats = []
        print(f"[E2b] character windows w={w}", flush=True)
        for k in range(WINDOWS):
            toks = ct[k * w:(k + 1) * w]
            if len(toks) < w:
                break
            if k % 20 == 0:
                print(f"  window {k}", flush=True)
            chars = "".join(toks)
            truth = "".join(pt[k * w:(k + 1) * w])
            dec, trunc = decodings(T, tuple(chars), L_max=len(chars), cap=CAP, node_cap=NODE_CAP)
            stats.append({"window": k, "n": len(dec), "truncated": trunc,
                          "truth_present": truth in dec})
        n = len(stats)
        char_windows[f"w{w}"] = {
            "w": w, "windows": n,
            "unique_fraction": sum(1 for s in stats if s["n"] == 1 and not s["truncated"]) / n,
            "truth_present_fraction": sum(1 for s in stats if s["truth_present"]) / n,
            "truncated_fraction": sum(1 for s in stats if s["truncated"]) / n,
            "truth_absent_untruncated": sum(1 for s in stats if not s["truth_present"] and not s["truncated"]),
            "median_decodings": sorted(s["n"] for s in stats)[n // 2],
            "min_decodings": min(s["n"] for s in stats),
            "max_decodings": max(s["n"] for s in stats),
        }
    results["E2b_character_windows"] = char_windows

    # Token-level analysis is exploratory and lives in run_naibbe_token.py
    # (data/naibbe_token.json); it is not part of the pre-registered result.

    with open(OUT, "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2, default=str)[:6000])


if __name__ == "__main__":
    main()
