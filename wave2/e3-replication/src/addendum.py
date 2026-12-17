"""Addendum A checks for E3 (see PRE-REGISTRATION.md, Addendum A)."""
import json
import os

import numpy as np
from scipy.stats import fisher_exact

from analysis import load, p0_lines, p0_token_lines, _table, _or, _mi
from parse import currier_of

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
N_PERM = 10000
N_PERM_A2 = 1000
SEED = 20261216


def physical_lines(corpus):
    """P0 lines with '=' loci merged into the previous line (IVTFF Table 8)."""
    out = []
    for page in corpus["order"]:
        cur = None
        for lineno, meta, toks in p0_lines(corpus["pages"][page]):
            if meta[:1] == "=" and cur is not None:
                cur[2].extend(toks)
            else:
                cur = [lineno, meta, list(toks)]
                out.append(cur)
    return [(ln, m, t) for ln, m, t in out if t]


def a1(corpus, rng):
    lines = [t for _, _, t in physical_lines(corpus) if len(t) >= 2]
    a, b, c, d = _table("dy", lines)
    or_obs = _or(a, b, c, d)
    p = float(fisher_exact([[a, b], [c, d]])[1])
    ns = np.array([len(t) for t in lines]); ks = np.array([sum(x.endswith("dy") for x in t) for t in lines])
    pi = ks / ns; L = int(ns.sum()); K = int(ks.sum()); nf = L - len(lines)
    null = np.empty(N_PERM)
    for r in range(N_PERM):
        ap = int((rng.random(len(lines)) < pi).sum()); bp = len(lines) - ap
        cp = K - ap; dp = nf - cp
        null[r] = _or(ap, bp, cp, dp)
    null = np.where(np.isfinite(null), null, np.inf)
    return {"lines": len(lines), "tokens": L, "a": a, "b": b, "c": c, "d": d,
            "or": or_obs, "fisher_p": p, "null_median": float(np.median(null)),
            "null_q999": float(np.quantile(null, .999))}


def raw_pairs(corpus):
    """Raw token strings plus within/across pair indices and page slices."""
    tokens, slices, wi, wj, ai, aj = [], [], [], [], [], []
    for page in corpus["order"]:
        lines = list(p0_lines(corpus["pages"][page]))
        if not lines:
            continue
        start = len(tokens)
        for _, _, toks in lines:
            tokens.extend(toks)
        slices.append((start, len(tokens)))
        pos = start
        for k, (_, meta, toks) in enumerate(lines):
            n = len(toks)
            for i in range(n - 1):
                wi.append(pos + i); wj.append(pos + i + 1)
            if k + 1 < len(lines) and currier_of(lines[k + 1][1]):
                ai.append(pos + n - 1); aj.append(pos + n)
            pos += n
    return tokens, slices, np.array(wi), np.array(wj), np.array(ai), np.array(aj)


def _matches(tokens, ai, aj):
    m = 0
    for i, j in zip(ai, aj):
        x, y = tokens[i], tokens[j]
        if (x != y and len(x) >= 3 and len(y) >= 3 and "?" not in x + y and "@" not in x + y
                and x[-2:] == y[-2:]):
            m += 1
    return m


def a2(corpus, rng, only_currier=None, labels=None, null_mode="tokens"):
    if only_currier:
        tokens, slices, wi, wj, ai, aj = raw_pairs_filtered(corpus, only_currier, labels)
    else:
        tokens, slices, wi, wj, ai, aj = raw_pairs(corpus)
    obs = _matches(tokens, ai, aj)
    base = list(tokens)
    idx_by_slice = [np.array([k for k in range(len(ai)) if s <= ai[k] < e], dtype=int)
                    for s, e in slices]
    null = np.empty(N_PERM_A2)
    for r in range(N_PERM_A2):
        perm = base.copy()
        if null_mode == "tokens":
            for s, e in slices:
                perm[s:e] = rng.permutation(base[s:e])
        else:  # shuffle only the junction-final tokens within each page
            for idx in idx_by_slice:
                if len(idx) > 1:
                    vals = rng.permutation([base[ai[k]] for k in idx])
                    for k, v in zip(idx, vals):
                        perm[ai[k]] = v
        null[r] = _matches(perm, ai, aj)
    mean = float(null.mean())
    return {"junctions": int(len(ai)), "matches": obs, "null_mean": mean,
            "ratio": obs / mean if mean else None, "null_mode": null_mode,
            "p_perm": float((1 + (null >= obs).sum()) / (N_PERM_A2 + 1))}


def raw_pairs_filtered(corpus, group, labels=None):
    tokens, slices, wi, wj, ai, aj = [], [], [], [], [], []
    for page in corpus["order"]:
        lab = (labels or {}).get(page) or corpus["pages"][page]["currier"]
        if lab != group:
            continue
        lines = list(p0_lines(corpus["pages"][page]))
        if not lines:
            continue
        start = len(tokens)
        for _, _, toks in lines:
            tokens.extend(toks)
        slices.append((start, len(tokens)))
        pos = start
        for k, (_, meta, toks) in enumerate(lines):
            n = len(toks)
            for i in range(n - 1):
                wi.append(pos + i); wj.append(pos + i + 1)
            if k + 1 < len(lines) and currier_of(lines[k + 1][1]):
                ai.append(pos + n - 1); aj.append(pos + n)
            pos += n
    return tokens, slices, np.array(wi), np.array(wj), np.array(ai), np.array(aj)


def a3(corpus, rng):
    tokens, slices, wi, wj, ai, aj = raw_pairs(corpus)
    last = [t[-1] for t in tokens]
    first = [t[0] for t in tokens]
    lx = sorted(set(last)); fy = sorted(set(first))
    lmap = {c: i for i, c in enumerate(lx)}; fmap = {c: i for i, c in enumerate(fy)}
    lid = np.array([lmap[c] for c in last]); fid = np.array([fmap[c] for c in first])
    Vx, Vy = len(lx), len(fy)
    # joint MI for x in X, y in Y with different alphabets: use combined code
    def cmi2(larr, farr, ii, jj):
        x = larr[ii]; y = farr[jj]
        code = x * Vy + y
        cnt = np.bincount(code, minlength=Vx * Vy).reshape(Vx, Vy).astype(float)
        n = cnt.sum()
        px = cnt.sum(1) / n; py = cnt.sum(0) / n
        nz = cnt > 0
        pxy = cnt[nz] / n
        return float(np.sum(pxy * np.log2(pxy / np.outer(px, py)[nz])))
    mw = cmi2(lid, fid, wi, wj); ma = cmi2(lid, fid, ai, aj)
    d = mw - ma
    null_d = np.empty(N_PERM)
    base_l, base_f = lid.copy(), fid.copy()
    for r in range(N_PERM):
        pl = base_l.copy(); pf = base_f.copy()
        for s, e in slices:
            idx = rng.permutation(e - s)
            pl[s:e] = base_l[s:e][idx]; pf[s:e] = base_f[s:e][idx]
        null_d[r] = cmi2(pl, pf, wi, wj) - cmi2(pl, pf, ai, aj)
    return {"pairs_within": int(len(wi)), "pairs_across": int(len(ai)),
            "chars_last": Vx, "chars_first": Vy,
            "mi_within": mw, "mi_across": ma, "d": d,
            "null_d_median": float(np.median(null_d)), "null_d_q99": float(np.quantile(null_d, .99)),
            "p_perm": float((1 + (null_d >= d).sum()) / (N_PERM + 1))}


def a4(corpus):
    lines = [t for _, _, t in physical_lines(corpus) if len(t) >= 2]
    def or_of(side_tokens, other_tokens):
        k1 = sum(t.endswith("dy") for t in side_tokens); n1 = len(side_tokens)
        k0 = sum(t.endswith("dy") for t in other_tokens); n0 = len(other_tokens)
        return {"side": [k1, n1 - k1], "other": [k0, n0 - k0],
                "or": _or(k1, n1 - k1, k0, n0 - k0),
                "fisher_p": float(fisher_exact([[k1, n1 - k1], [k0, n0 - k0]])[1])}
    firsts = [t[0] for t in lines]; rest = [x for t in lines for x in t[1:]]
    lasts = [t[-1] for t in lines]
    penult = [t[-2] for t in lines if len(t) >= 3]
    others_nonfinal = [x for t in lines for x in t[:-1] if len(t) >= 3]
    return {"line_start_vs_rest": or_of(firsts, rest),
            "penultimate_vs_nonfinal": or_of(penult, others_nonfinal),
            "line_final_vs_nonfinal": or_of(lasts, [x for t in lines for x in t[:-1]])}


def main():
    corpora = load()
    rng = np.random.default_rng(SEED + 10)
    out = {}
    zl_labels = {p: corpora["ZL"]["pages"][p]["currier"] for p in corpora["ZL"]["order"]}
    for name in ("ZL", "IT"):
        c = corpora[name]
        extra = zl_labels if name == "IT" else None
        out[name] = {"A1_physical_lines": a1(c, np.random.default_rng(SEED + 11)),
                     "A2_junction_suffix": a2(c, np.random.default_rng(SEED + 12)),
                     "A2_junction_suffix_finals_null": a2(c, np.random.default_rng(SEED + 15), null_mode="finals"),
                     "A2_junction_suffix_currier_B": a2(c, np.random.default_rng(SEED + 13), "B", extra),
                     "A2_junction_suffix_currier_B_finals_null": a2(c, np.random.default_rng(SEED + 16), "B", extra, "finals"),
                     "A3_char_mi": a3(c, np.random.default_rng(SEED + 14)),
                     "A4_position_profile": a4(c)}
        print(name, "done", flush=True)
    with open(os.path.join(OUT, "addendum_results.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1)[:5000])


if __name__ == "__main__":
    main()
