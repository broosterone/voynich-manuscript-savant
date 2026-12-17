"""Pre-registered sensitivity checks for B5."""

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
sys.path.insert(0, HERE)
import analyze  # noqa: E402

SEC = analyze.SECTIONS


def top10(res, g):
    js = np.where(res["tested"][g])[0]
    js = js[np.argsort(-res["delta"][g, js])][:10]
    return {res["vocab"][j] for j in js}


def sigset(res, g):
    return {res["vocab"][j] for j in np.where(res["sig"][g])[0]}


def main():
    out = {}
    base = {tr: analyze.analyse(tr, "S1", analyze.A0, True) for tr in ("ZL", "IT")}

    # 1. prior strength
    out["prior"] = {}
    for tr in ("ZL", "IT"):
        out["prior"][tr] = {}
        for a0 in (100, 10000):
            res = analyze.analyse(tr, "S1", a0, False)
            out["prior"][tr][a0] = {sec: len(top10(res, g) & top10(base[tr], g))
                                   for g, sec in enumerate(SEC)}

    # 2. section map S2
    out["map_S2"] = {}
    for tr in ("ZL", "IT"):
        res = analyze.analyse(tr, "S2", analyze.A0, True)
        out["map_S2"][tr] = {}
        for g, sec in enumerate(SEC):
            a, b = sigset(base[tr], g), sigset(res, g)
            out["map_S2"][tr][sec] = {
                "sig_S1": len(a), "sig_S2": len(b),
                "overlap": len(a & b),
                "jaccard": round(len(a & b) / len(a | b), 3) if a | b else None,
                "top10_overlap": len(top10(base[tr], g) & top10(res, g)),
            }

    # 3. fRos (ZL only) influence on the cosmological section
    pages, sec_idx, M, vocab = analyze.load_matrix("ZL")
    wi = {w: j for j, w in enumerate(vocab)}
    fro_tokens = int(M[pages.index("fRos")].sum()) if "fRos" in pages else 0
    res = analyze.analyse("ZL", "S1", analyze.A0, True, drop_pages=("fRos",))
    g = SEC.index("cosmological")
    out["fRos"] = {"fRos_tokens": fro_tokens,
                  "sig_with": len(sigset(base["ZL"], g)),
                  "sig_without": len(sigset(res, g)),
                  "overlap": len(sigset(base["ZL"], g) & sigset(res, g)),
                  "without_words": sorted(sigset(res, g))}

    # 4. section token totals ZL vs IT (same map)
    out["tokens_by_section"] = {}
    for g, sec in enumerate(SEC):
        out["tokens_by_section"][sec] = {
            "ZL": int(base["ZL"]["n"][g, 0]), "IT": int(base["IT"]["n"][g, 0])}

    with open(os.path.join(DATA, "sensitivity.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
