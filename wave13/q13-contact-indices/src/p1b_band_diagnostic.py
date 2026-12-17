#!/usr/bin/env python3
"""POST-HOC diagnostic of P1 (not pre-registered; cannot change the S1 verdict).

The Codex documentation of the f33v/f40r bridge cites crops of the top 1050 px.
Recompute the colour-mask ranking restricted to that band, for information only.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p1_pigment_control as p1

H = p1.H
BAND = round(1050 * H / 3769)  # top 1050 original px -> rows at height 940

def main():
    A, B, dims = {}, {}, {}
    for lab in p1.VERSOS:
        rgb = p1.load(lab); dims[lab] = rgb.shape[:2]
        A[lab] = p1.dilate(p1.masks(rgb)[0])[:BAND]
    for lab in p1.RECTOS:
        rgb = p1.load(lab); dims[lab] = rgb.shape[:2]
        B[lab] = p1.dilate(p1.masks(rgb)[0])[:BAND]
    rows = []
    for v in p1.VERSOS:
        Av = A[v][:, ::-1]
        for r in p1.RECTOS:
            s, dy, dx = p1.best_score(Av, B[r])
            rows.append((s, v, r, dy, dx))
    rows.sort(reverse=True)
    rank = [i + 1 for i, t in enumerate(rows) if t[1] == "33v" and t[2] == "40r"][0]
    print("strip dims (h,w):", dims)
    print("band rows:", BAND)
    print("33v-40r rank in band:", rank, "of", len(rows), "score", round(rows[rank-1][0], 4), "dy,dx", rows[rank-1][3], rows[rank-1][4])
    print("top 5 in band:", [(t[1]+"-"+t[2], round(t[0], 4)) for t in rows[:5]])

if __name__ == "__main__":
    main()
