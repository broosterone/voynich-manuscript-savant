"""T1 controls, nulls and decoys for Q40 (pre-registered in ../PRE-REGISTRATION.md).

- positive control: Latin prose on ZL's exact segment/row structure, a
  reserved synthetic mark planted on every 8th word at presence p.
- ordinary-sign control: the same with an ordinary Latin letter.
- H4 null: permute the final-glyph sequence within each segment.
- decoys D1 (final glyphs permuted within rows) and D2 (glyphs permuted
  within words), glyph-level so that the multiset is preserved exactly.
"""
import json
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus
import t1

ROOT = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
DATA = os.path.join(HERE, "..", "data")
MARK = "\u00a7"   # section sign: reserved synthetic mark
NREP = 200
SEED = 20261216


def latin_stream():
    segs = corpus.load_latin(os.path.join(DATA, "latin_pg218.txt"))
    return [w for s in segs for w in s["tokens"]]


def control_segments(zl_segs, words):
    """Latin words on ZL's exact segment lengths and row structure."""
    out = []
    k = 0
    for s in zl_segs:
        n = len(s["tokens"])
        toks = [words[(k + i) % len(words)] for i in range(n)]
        k += n
        out.append({"page": s["page"], "hand": s["hand"], "lang": s["lang"],
                    "tokens": toks, "rows": s["rows"]})
    return out


def plant(segs, mark, p, rng):
    out = []
    for s in segs:
        toks = list(s["tokens"])
        for i in range(7, len(toks), 8):
            if rng.random() < p:
                toks[i] = toks[i] + mark
        out.append(dict(s, tokens=toks))
    return out


def final_dist(segs):
    c = Counter()
    for s in segs:
        for t in s["tokens"]:
            if t is not None:
                c[corpus.glyphs(t)[-1]] += 1
    return c


def permute_final_within_rows(segs, rng):
    """D1 at glyph level: exact per-row final-glyph multiset, word lengths."""
    out = []
    for s in segs:
        toks = list(s["tokens"])
        for a, b in s["rows"]:
            idx = [i for i in range(a, b) if toks[i] is not None]
            gl = [corpus.glyphs(toks[i]) for i in idx]
            fin = [g[-1] for g in gl]
            rng.shuffle(fin)
            for g, f in zip(gl, fin):
                g[-1] = f
            for i, g in zip(idx, gl):
                toks[i] = g          # keep as glyph list (no re-parsing)
        out.append(dict(s, tokens=toks))
    return out


def permute_glyphs_within_words(segs, rng):
    out = []
    for s in segs:
        toks = list(s["tokens"])
        for i, t in enumerate(toks):
            if t is None:
                continue
            g = corpus.glyphs(t)
            rng.shuffle(g)
            toks[i] = g
        out.append(dict(s, tokens=toks))
    return out


def scan(segs):
    vocab = {}
    enc = t1.encode_segments(segs, vocab)
    inv = {v: k for k, v in vocab.items()}
    res = t1.t1_scan_fast(enc, "ltr", True)
    b = t1.best_sign(res)
    return {"best": inv[b], "E": res[b]["E"], "cov": res[b]["cov"],
            "signs": {inv[c]: r for c, r in res.items()}}


def main():
    rng = np.random.default_rng(SEED)
    zl = corpus.load_zl(ROOT)
    words = latin_stream()
    ctrl = control_segments(zl, words)
    report = {}

    # --- positive control at several presence levels -----------------------
    levels = [1.0, 0.9, 0.75, 0.5]
    pos = {}
    for p in levels:
        succ = 0
        e0 = 0
        es = []
        uniq = 0
        for r in range(NREP):
            rr = np.random.default_rng(SEED + r + int(1000 * p))
            segs = plant(ctrl, MARK, p, rr)
            out = scan(segs)
            es.append(out["E"])
            if out["best"] == MARK:
                succ += 1
            if out["signs"].get(MARK, {}).get("E", 1) == 0:
                e0 += 1
            e0_signs = [c for c, v in out["signs"].items() if v["E"] == 0]
            if e0_signs == [MARK]:
                uniq += 1
        pos[str(p)] = {"success_best": succ / NREP, "E_zero": e0 / NREP,
                       "unique_E_zero": uniq / NREP,
                       "median_E": float(np.median(es))}
        print("positive p=%.2f success=%.3f E0=%.3f unique=%.3f medianE=%.1f"
              % (p, succ / NREP, e0 / NREP, uniq / NREP, np.median(es)), flush=True)
    report["positive"] = pos

    # --- ordinary-sign control (mark is a real letter) ---------------------
    succ = 0
    e0 = 0
    multi = 0
    counts = []
    for r in range(NREP):
        rr = np.random.default_rng(SEED + 7000 + r)
        segs = plant(ctrl, "a", 1.0, rr)
        out = scan(segs)
        if out["best"] == "a":
            succ += 1
        z = [c for c, v in out["signs"].items() if v["E"] == 0]
        counts.append(len(z))
        if "a" in z:
            e0 += 1
        if len(z) > 1:
            multi += 1
    report["ordinary"] = {"success_best": succ / NREP, "E_zero": e0 / NREP,
                          "multiple_E_zero": multi / NREP,
                          "mean_E_zero_signs": float(np.mean(counts))}
    print("ordinary-sign control: success=%.3f E0=%.3f multiple=%.3f"
          % (succ / NREP, e0 / NREP, multi / NREP), flush=True)

    # --- H4 null on ZL: permute final glyphs within segments ---------------
    vocab = {}
    enc = t1.encode_segments(zl, vocab)
    inv = {v: k for k, v in vocab.items()}
    base = t1.t1_scan_fast(enc, "ltr", True)
    b = t1.best_sign(base)
    obs_cov = base[b]["cov"]
    obs_E = base[b]["E"]
    flat, bounds, _valid = t1.flatten(enc, "last")
    null_cov = []
    null_minE = []
    for r in range(999):
        rr = np.random.default_rng(SEED + 100000 + r)
        flat2 = flat.copy()
        for lo, hi in zip(bounds[:-1], bounds[1:]):
            sl = flat2[lo:hi]
            nz = np.where(sl != t1.FREE)[0]
            vals = sl[nz]
            rr.shuffle(vals)
            sl[nz] = vals
            flat2[lo:hi] = sl
        enc2 = []
        for lo, hi in zip(bounds[:-1], bounds[1:]):
            enc2.append({"last": flat2[lo:hi]})
        if r < 199:
            res = t1.t1_scan_fast(enc2, "ltr", True)
            bb = t1.best_sign(res)
            null_minE.append(res[bb]["E"])
            null_cov.append(res[b]["cov"])
        else:
            res = t1.t1_scan_fast(enc2, "ltr", True, signs=[b])
            null_cov.append(res[b]["cov"])
    null_cov = np.array(null_cov)
    report["H4_null"] = {
        "sign": inv[b], "observed_cov": obs_cov, "observed_E": obs_E,
        "null_cov_mean": float(null_cov.mean()),
        "null_cov_p975": float(np.percentile(null_cov, 97.5)),
        "p_above": float((null_cov >= obs_cov).mean()),
        "null_minE_mean": float(np.mean(null_minE)),
        "null_minE_p025": float(np.percentile(null_minE, 2.5)),
        "p_minE": float((np.array(null_minE) <= obs_E).mean()),
    }
    print("H4:", report["H4_null"], flush=True)

    # --- decoys on the marked control and on ZL -----------------------------
    dec = {}
    rr = np.random.default_rng(SEED + 500)
    marked = plant(ctrl, MARK, 1.0, rr)
    base_marked = scan(marked)
    d1 = scan(permute_final_within_rows(marked, np.random.default_rng(SEED + 501)))
    d2 = scan(permute_glyphs_within_words(marked, np.random.default_rng(SEED + 502)))
    fd0 = final_dist(marked)
    fd1 = final_dist(permute_final_within_rows(marked, np.random.default_rng(SEED + 501)))
    dec["marked_latin"] = {
        "original": {"best": base_marked["best"], "E": base_marked["E"]},
        "D1": {"best": d1["best"], "E": d1["E"]},
        "D2": {"best": d2["best"], "E": d2["E"]},
        "final_dist_equal_D1": fd0 == fd1}
    zl_d1 = scan(permute_final_within_rows(zl, np.random.default_rng(SEED + 503)))
    zl_d2 = scan(permute_glyphs_within_words(zl, np.random.default_rng(SEED + 504)))
    dec["ZL"] = {"original": {"best": inv[b], "E": obs_E},
                 "D1": {"best": zl_d1["best"], "E": zl_d1["E"]},
                 "D2": {"best": zl_d2["best"], "E": zl_d2["E"]}}
    print("decoys:", json.dumps(dec, indent=1), flush=True)
    report["decoys"] = dec

    with open(os.path.join(DATA, "t1_controls.json"), "w") as fh:
        json.dump(report, fh, indent=1)


if __name__ == "__main__":
    main()
