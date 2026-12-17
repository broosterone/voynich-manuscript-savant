#!/usr/bin/env python3
"""Q58 Experiment A: order-free invariance audit.

For 10 corpora and three regimes (original, within-line shuffle, global shuffle)
compute the ten C4 features and check the pre-registered predictions P1-P3'.
Writes data/audit_results.json incrementally (one entry per corpus x regime).
"""
import argparse
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import metrics

BASE = HERE.parent
DATA = BASE / "data"
WS = Path("/home/one/.openclaw/workspace")
SHARED = WS / "tmp" / "voynich-2026-12-16"
C7 = metrics.PROJ / "wave5" / "c7-ciphers" / "data" / "corpora"

CORPORA = [
    ("ZL", None, "eva"), ("IT", None, "eva"),
    ("LATIN", C7 / "LATIN.txt", "letters"), ("HOM", C7 / "HOM.txt", "letters"),
    ("NOM", C7 / "NOM.txt", "letters"), ("VIG", C7 / "VIG.txt", "letters"),
    ("TRANS", C7 / "TRANS.txt", "letters"), ("NAIBBE", C7 / "NAIBBE.txt", "eva"),
    ("TIMM", C7 / "TIMM.txt", "eva"), ("RUGG", C7 / "RUGG.txt", "eva"),
]


def load(cid, path, kind):
    if cid == "ZL":
        return metrics.load_ivtff_lines(SHARED / "ZL3b-n.txt")
    if cid == "IT":
        return metrics.load_ivtff_lines(SHARED / "IT2a-n.txt")
    return metrics.load_flat(path)


def shuffle_within_line(lines, rng):
    out = []
    for ln in lines:
        ws = list(ln)
        rng.shuffle(ws)
        out.append(ws)
    return out


def shuffle_global(lines, rng):
    lengths = [len(ln) for ln in lines]
    flat = [w for ln in lines for w in ln]
    rng.shuffle(flat)
    out, i = [], 0
    for L in lengths:
        out.append(flat[i:i + L])
        i += L
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nperm", type=int, default=metrics.NPERM)
    ap.add_argument("--only", default=None)
    ap.add_argument("--out", default=str(DATA / "audit_results.json"))
    args = ap.parse_args()
    only = set(args.only.split(",")) if args.only else None

    outpath = Path(args.out)
    results = {}
    if outpath.exists():
        results = json.loads(outpath.read_text())

    rng = random.Random(metrics.SEED)
    for cid, path, kind in CORPORA:
        if only and cid not in only:
            continue
        lines = load(cid, path, kind)
        regimes = {"R0": lines,
                   "R1": shuffle_within_line(lines, rng),
                   "R2": shuffle_global(lines, rng)}
        for rid, reg in regimes.items():
            key = f"{cid}|{rid}"
            if key in results:
                continue
            r = metrics.compute(reg, kind, nperm=args.nperm, seed=metrics.SEED)
            results[key] = metrics.row10(r)
            results[key]["_detail"] = {"N": r["N"], "V": r["V"], "h1": r["h1"], "h2": r["h2"],
                                       "F4_p": r["mi_within"]["p"], "F5_p": r["mi_break"].get("p"),
                                       "F6_p": r["edge"].get("p"),
                                       "F7_MI": r["pos"]["MI"], "F7_Hs": r["pos"]["H_s"],
                                       "F7_Hp": r["pos"]["H_p"]}
            outpath.write_text(json.dumps(results, indent=1))
            print(key, flush=True)


if __name__ == "__main__":
    main()
