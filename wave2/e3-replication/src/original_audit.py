"""Independent reimplementation of the original audit diagnostics
(marceloadryao/voynich-research, corpora_and_transforms.py at commit
5b9e144456b4824b73abcdbbaae1c030723c4e9e), applied to the shared ZL/IT files.

Implements: pair construction, Suf2 suffix agreement, boundary sandhi MI
(last char -> first char) and top-150 word-bigram MI, with permutation-debiased
excess MI and matched-N intra baseline, as in the original.
"""
import collections
import json
import os

import numpy as np

from parse import parse, p0_records

DATA = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
N_PERM = 1000
SEED = 42


def load_pairs(path, group=None, labels=None):
    corpus = parse(path)
    if labels is None:
        labels = {p: corpus["pages"][p]["currier"] for p in corpus["order"]}
    intra, cross = [], []
    for page in corpus["order"]:
        if group and labels.get(page) != group:
            continue
        para = 0
        plines = []
        for lineno, meta, toks, ps, pe in p0_records(corpus["pages"][page]):
            if ps:
                para += 1
            plines.append((lineno, toks, para))
            if pe:
                para += 1
        for lineno, toks, pid in plines:
            for i in range(len(toks) - 1):
                if toks[i] != toks[i + 1]:
                    intra.append((toks[i], toks[i + 1]))
        for k in range(len(plines) - 1):
            l1, t1, p1 = plines[k]
            l2, t2, p2 = plines[k + 1]
            if p1 != p2 or l2 != l1 + 1:
                continue
            if t1 and t2 and t1[-1] != t2[0]:
                cross.append((t1[-1], t2[0]))
    return intra, cross


def _encode(pairs):
    xm, ym = {}, {}
    xs, ys = [], []
    for a, b in pairs:
        xs.append(xm.setdefault(a, len(xm)))
        ys.append(ym.setdefault(b, len(ym)))
    return np.array(xs, dtype=np.int64), np.array(ys, dtype=np.int64), len(xm), len(ym)


def _mi(x, y, nx, ny):
    n = len(x)
    if n == 0 or nx <= 1 or ny <= 1:
        return 0.0
    c = np.bincount(x * ny + y, minlength=nx * ny).reshape(nx, ny).astype(float) / n
    px = c.sum(1, keepdims=True); py = c.sum(0, keepdims=True)
    m = c > 0
    return float(np.sum(c[m] * np.log2(c[m] / (px * py)[m])))


def suf2(pairs, rng, n_perm=N_PERM):
    valid = [(a[-2:], b[-2:]) for a, b in pairs if len(a) >= 3 and len(b) >= 3]
    n = len(valid)
    if n < 20:
        return {"n": n, "ratio": None, "obs": None}
    smap = {}
    a_arr = np.array([smap.setdefault(a, len(smap)) for a, _ in valid])
    b_arr = np.array([smap.setdefault(b, len(smap)) for _, b in valid])
    obs = int((a_arr == b_arr).sum())
    null = np.array([(a_arr == b_arr[rng.permutation(n)]).sum() for _ in range(n_perm)], float)
    return {"n": n, "obs": obs, "exp": float(null.mean()), "ratio": obs / null.mean(),
            "z": float((obs - null.mean()) / max(1e-9, null.std(ddof=1)))}


def debiased(pairs, rng, n_perm=N_PERM):
    n = len(pairs)
    if n < 20:
        return {"n": n, "mi_raw": 0.0, "mi_excess": 0.0}
    xs, ys, nx, ny = _encode(pairs)
    raw = _mi(xs, ys, nx, ny)
    null = np.array([_mi(xs, ys[rng.permutation(n)], nx, ny) for _ in range(n_perm)])
    return {"n": n, "mi_raw": raw, "mi_null": float(null.mean()),
            "mi_excess": raw - float(null.mean())}


def matched(pairs, target, rng, n_perm=N_PERM):
    n = len(pairs)
    if target < 20 or n < 20:
        return {"n": min(n, target), "mi_excess": 0.0}
    if n <= target:
        return debiased(pairs, rng, n_perm)
    xs, ys, nx, ny = _encode(pairs)
    raws, nulls = [], []
    for _ in range(n_perm):
        idx = rng.choice(n, size=target, replace=False)
        sx, sy = xs[idx], ys[idx]
        raws.append(_mi(sx, sy, nx, ny))
        nulls.append(_mi(sx, sy[rng.permutation(target)], nx, ny))
    return {"n": target, "mi_raw": float(np.mean(raws)),
            "mi_excess": float(np.mean(raws) - np.mean(nulls))}


def diagnostics(intra, cross, rng):
    out = {"n_intra": len(intra), "n_cross": len(cross)}
    si, sc = suf2(intra, rng), suf2(cross, rng)
    out["suf2_intra"] = si; out["suf2_cross"] = sc
    spi = [(a[-1], b[0]) for a, b in intra if a and b]
    spc = [(a[-1], b[0]) for a, b in cross if a and b]
    out["sandhi_intra"] = debiased(spi, rng)
    out["sandhi_cross"] = debiased(spc, rng)
    out["sandhi_intra_matched"] = matched(spi, len(spc), rng)
    out["sandhi_drop_ratio"] = (out["sandhi_cross"]["mi_excess"] /
                                out["sandhi_intra_matched"]["mi_excess"]
                                if out["sandhi_intra_matched"]["mi_excess"] > 1e-4 else None)
    wc = collections.Counter(w for pair in intra + cross for w in pair)
    top = {w for w, _ in wc.most_common(150)}
    wi = [(a, b) for a, b in intra if a in top and b in top]
    wc2 = [(a, b) for a, b in cross if a in top and b in top]
    out["word_intra"] = debiased(wi, rng)
    out["word_cross"] = debiased(wc2, rng)
    out["word_intra_matched"] = matched(wi, len(wc2), rng)
    out["word_drop_ratio"] = (out["word_cross"]["mi_excess"] /
                              out["word_intra_matched"]["mi_excess"]
                              if out["word_intra_matched"]["mi_excess"] > 1e-4 else None)
    return out


def main():
    zl = parse(os.path.join(DATA, "ZL3b-n.txt"))
    labels = {p: zl["pages"][p]["currier"] for p in zl["order"]}
    out = {}
    for name, path, group, lab in [
        ("ZL_B", "ZL3b-n.txt", "B", None),
        ("ZL_A", "ZL3b-n.txt", "A", None),
        ("IT_B", "IT2a-n.txt", "B", labels),
        ("IT_A", "IT2a-n.txt", "A", labels),
    ]:
        intra, cross = load_pairs(os.path.join(DATA, path), group, labels if lab else None)
        rng = np.random.default_rng(SEED)
        out[name] = diagnostics(intra, cross, rng)
        print(name, "done", flush=True)
    with open(os.path.join(OUT, "original_audit_results.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    for k, v in out.items():
        print("==", k, "n_intra", v["n_intra"], "n_cross", v["n_cross"])
        print("  suf2 intra ratio", round(v["suf2_intra"]["ratio"], 4) if v["suf2_intra"]["ratio"] else None,
              "cross ratio", round(v["suf2_cross"]["ratio"], 4) if v["suf2_cross"]["ratio"] else None,
              "cross n", v["suf2_cross"]["n"])
        print("  sandhi intra matched", round(v["sandhi_intra_matched"]["mi_excess"], 4),
              "cross", round(v["sandhi_cross"]["mi_excess"], 4),
              "drop", v["sandhi_drop_ratio"])
        print("  word intra matched", round(v["word_intra_matched"]["mi_excess"], 4),
              "cross", round(v["word_cross"]["mi_excess"], 4),
              "drop", v["word_drop_ratio"])


if __name__ == "__main__":
    main()
