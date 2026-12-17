"""E3 replication: three pre-registered tests.

Reads the shared ZL/IT IVTFF files read-only, writes results under data/.
Statistics are exactly those fixed in PRE-REGISTRATION.md.
"""
import json
import os
import sys

import numpy as np
from scipy.stats import fisher_exact

from parse import parse, p0_lines, currier_of

DATA = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
N_PERM = 10000
SEED = 20261216

SUFFIXES = ["dy", "edy", "aiin", "dain", "ar", "or", "ol", "al", "am", "y",
            "ey", "eey", "kedy", "chedy", "shey"]


def load():
    return {name: parse(os.path.join(DATA, fn)) for name, fn in FILES.items()}


def p0_token_lines(corpus):
    """[(page, lineno, meta, tokens)] for all P0 lines, in file order."""
    out = []
    for page in corpus["order"]:
        for lineno, meta, toks in p0_lines(corpus["pages"][page]):
            out.append((page, lineno, meta, toks))
    return out


# ---------------------------------------------------------------- test 1
def _table(suffix, lines):
    a = b = c = d = 0
    for toks in lines:
        fin = toks[-1].endswith(suffix)
        k = sum(t.endswith(suffix) for t in toks)
        if fin:
            a += 1
            c += k - 1
        else:
            b += 1
            c += k
        d += (len(toks) - 1) - (k - (1 if fin else 0))
    return a, b, c, d


def _or(a, b, c, d):
    if b * c == 0:
        return float("inf") if a * d > 0 else float("nan")
    return (a * d) / (b * c)


def test1(corpus, rng):
    lines = [t for _, _, _, t in p0_token_lines(corpus) if len(t) >= 2]
    a, b, c, d = _table("dy", lines)
    or_obs = _or(a, b, c, d)
    or_fisher, p = fisher_exact([[a, b], [c, d]])
    # permutation: reassign which token of each line is final
    ns = np.array([len(t) for t in lines])
    ks = np.array([sum(x.endswith("dy") for x in t) for t in lines])
    pi = ks / ns
    L, K = int(ns.sum()), int(ks.sum())
    nf = L - len(lines)
    null = np.empty(N_PERM)
    for r in range(N_PERM):
        ap = int((rng.random(len(lines)) < pi).sum())
        bp = len(lines) - ap
        cp = K - ap
        dp = nf - cp
        null[r] = _or(ap, bp, cp, dp)
    null = np.where(np.isfinite(null), null, np.inf)
    pct = float((null < or_obs).mean())
    p_perm = float((1 + (null >= or_obs).sum()) / (N_PERM + 1))
    suffixes = {}
    for s in SUFFIXES:
        aa, bb, cc, dd = _table(s, lines)
        o, pp = fisher_exact([[aa, bb], [cc, dd]])
        suffixes[s] = {"a_final": aa, "b_final_not": bb, "c_nonfinal": cc, "d_nonfinal_not": dd,
                       "or": _or(aa, bb, cc, dd), "fisher_p": float(pp)}
    by_currier = {}
    for g in ("A", "B"):
        gl = [t for page, _, _, t in p0_token_lines(corpus)
              if len(t) >= 2 and corpus["pages"][page]["currier"] == g]
        aa, bb, cc, dd = _table("dy", gl)
        by_currier[g] = {"lines": len(gl), "a_final": aa, "b_final_not": bb, "c_nonfinal": cc,
                         "d_nonfinal_not": dd, "or": _or(aa, bb, cc, dd),
                         "fisher_p": float(fisher_exact([[aa, bb], [cc, dd]])[1])}
    return {"lines_used": len(lines), "tokens_used": L, "dy_tokens": K,
            "table": {"a_final_dy": a, "b_final_notdy": b, "c_nonfinal_dy": c, "d_nonfinal_notdy": d},
            "or": or_obs, "fisher_p": float(p),
            "perm_null": {"median_or": float(np.median(null)), "q999_or": float(np.quantile(null, 0.999)),
                           "percentile": pct, "p_perm": p_perm},
            "suffix_control": suffixes, "by_currier": by_currier}


# ---------------------------------------------------------------- test 2
def _mi(x, y, V):
    if len(x) == 0:
        return 0.0
    code = x.astype(np.int64) * V + y
    cnt = np.bincount(code, minlength=V * V).reshape(V, V).astype(np.float64)
    n = cnt.sum()
    px = cnt.sum(1) / n
    py = cnt.sum(0) / n
    nz = cnt > 0
    pxy = cnt[nz] / n
    den = np.outer(px, py)[nz]
    return float(np.sum(pxy * np.log2(pxy / den)))


def build_pairs(corpus):
    freq = {}
    page_lines = []
    for page in corpus["order"]:
        lines = [(lineno, meta, toks) for lineno, meta, toks in p0_lines(corpus["pages"][page])]
        if not lines:
            continue
        page_lines.append((page, lines))
        for _, _, toks in lines:
            for t in toks:
                freq[t] = freq.get(t, 0) + 1
    kept = sorted([t for t, f in freq.items() if f >= 20])
    vocab = {t: i for i, t in enumerate(kept)}
    RARE = len(kept)
    V = len(kept) + 1
    tokens, slices = [], []
    wi, wj, ai, aj, d2i, d2j = [], [], [], [], [], []
    for page, lines in page_lines:
        start = len(tokens)
        for _, _, toks in lines:
            tokens.extend(vocab.get(t, RARE) for t in toks)
        slices.append((start, len(tokens)))
        pos = start
        for k, (_, meta, toks) in enumerate(lines):
            n = len(toks)
            for i in range(n - 1):
                wi.append(pos + i); wj.append(pos + i + 1)
            for i in range(n - 2):
                d2i.append(pos + i); d2j.append(pos + i + 2)
            if k + 1 < len(lines) and currier_of(lines[k + 1][1]):
                ai.append(pos + n - 1); aj.append(pos + n)
            pos += n
    return (np.array(tokens, dtype=np.int64), slices, V,
            np.array(wi), np.array(wj), np.array(ai), np.array(aj),
            np.array(d2i), np.array(d2j),
            len(kept), RARE, sum(f for t, f in freq.items() if f < 20))


def test2(corpus, rng):
    tokens, slices, V, wi, wj, ai, aj, d2i, d2j, n_kept, rare, rare_tokens = build_pairs(corpus)
    base = tokens.copy()

    def stats(tok):
        return (_mi(tok[wi], tok[wj], V), _mi(tok[ai], tok[aj], V))

    mw, ma = stats(base)
    d_obs = mw - ma
    null_d = np.empty(N_PERM)
    null_w = np.empty(N_PERM)
    null_a = np.empty(N_PERM)
    for r in range(N_PERM):
        perm = base.copy()
        for s, e in slices:
            perm[s:e] = rng.permutation(base[s:e])
        w, a = stats(perm)
        null_w[r], null_a[r], null_d[r] = w, a, w - a
    mi_dist2 = _mi(base[d2i], base[d2j], V)
    return {"pairs_within": int(len(wi)), "pairs_across": int(len(ai)),
            "pairs_dist2": int(len(d2i)), "mi_dist2_bits": mi_dist2,
            "vocab_kept": n_kept, "rare_types_tokens": int(rare_tokens),
            "mi_within_bits": mw, "mi_across_bits": ma, "d_obs": d_obs,
            "null_within": {"median": float(np.median(null_w)), "q99": float(np.quantile(null_w, .99))},
            "null_across": {"median": float(np.median(null_a)), "q01": float(np.quantile(null_a, .01)),
                             "q99": float(np.quantile(null_a, .99)),
                             "percentile_of_obs": float((null_a < ma).mean())},
            "null_d": {"median": float(np.median(null_d)), "q99": float(np.quantile(null_d, .99)),
                        "p_perm": float((1 + (null_d >= d_obs).sum()) / (N_PERM + 1))}}


# ---------------------------------------------------------------- test 3
def _auc(scores, labels):
    scores = np.asarray(scores, float)
    labels = np.asarray(labels, int)
    pos = scores[labels == 1]
    neg = scores[labels == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    order = np.argsort(scores, kind="mergesort")
    ranks = np.empty(len(scores), float)
    ranks[order] = np.arange(1, len(scores) + 1)
    # average ranks for ties
    s_sorted = scores[order]
    i = 0
    while i < len(s_sorted):
        j = i
        while j + 1 < len(s_sorted) and s_sorted[j + 1] == s_sorted[i]:
            j += 1
        if j > i:
            avg = (i + j + 2) / 2.0
            ranks[order[i:j + 1]] = avg
        i = j + 1
    r_pos = ranks[labels == 1].sum()
    return float((r_pos - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def _page_features(lines, page):
    edy = aiin = qo = tot = 0
    for p, _, _, toks in lines:
        if p != page:
            continue
        for t in toks:
            tot += 1
            if t.endswith("edy"):
                edy += 1
            if t.endswith("aiin"):
                aiin += 1
            if t.startswith("qo"):
                qo += 1
    return edy, aiin, qo, tot


def test3(corpora, rng):
    zl = corpora["ZL"]
    all_lines = p0_token_lines(zl)
    pages = [p for p in zl["order"] if zl["pages"][p]["currier"] in ("A", "B")]
    rows = []
    for p in pages:
        edy, aiin, qo, tot = _page_features(all_lines, p)
        rows.append({"page": p, "currier": zl["pages"][p]["currier"],
                     "edy": edy, "aiin": aiin, "qo": qo, "tokens": tot})
    def evaluate(rows, min_suffix=0, use_qo=False):
        rr = [r for r in rows if r["edy"] + r["aiin"] >= min_suffix]
        if use_qo:
            sc = [(r["qo"] / r["tokens"]) if r["tokens"] else 0 for r in rr]
        else:
            sc = [(r["edy"] - r["aiin"]) / (r["edy"] + r["aiin"] + 1) for r in rr]
        lab = [1 if r["currier"] == "B" else 0 for r in rr]
        pred = [1 if x > 0 else 0 for x in sc]
        acc = float(np.mean([p == l for p, l in zip(pred, lab)])) if rr else float("nan")
        auc = _auc(sc, lab)
        null = np.empty(N_PERM)
        lab_arr = np.array(lab)
        for i in range(N_PERM):
            null[i] = _auc(sc, rng.permutation(lab_arr))
        p_perm = float((1 + (np.abs(null - 0.5) >= abs(auc - 0.5)).sum()) / (N_PERM + 1))
        return {"pages": len(rr), "accuracy": acc, "auc": auc, "p_perm": p_perm,
                "n_A": int(sum(1 for l in lab if l == 0)), "n_B": int(sum(1 for l in lab if l == 1)),
                "mean_edy_A": float(np.mean([r["edy"] for r in rr if r["currier"] == "A"])) if any(r["currier"] == "A" for r in rr) else None,
                "mean_aiin_A": float(np.mean([r["aiin"] for r in rr if r["currier"] == "A"])) if any(r["currier"] == "A" for r in rr) else None,
                "mean_edy_B": float(np.mean([r["edy"] for r in rr if r["currier"] == "B"])) if any(r["currier"] == "B" for r in rr) else None,
                "mean_aiin_B": float(np.mean([r["aiin"] for r in rr if r["currier"] == "B"])) if any(r["currier"] == "B" for r in rr) else None}
    main = evaluate(rows)
    strong = evaluate(rows, min_suffix=20)
    qoc = evaluate(rows, use_qo=True)
    # IT sensitivity: same discriminant on IT tokens, ZL page labels
    it_rows = []
    it_lines = p0_token_lines(corpora["IT"])
    for r in rows:
        edy, aiin, qo, tot = _page_features(it_lines, r["page"])
        if tot:
            it_rows.append({"page": r["page"], "currier": r["currier"], "edy": edy,
                            "aiin": aiin, "qo": qo, "tokens": tot})
    it = evaluate(it_rows)
    return {"rows": rows, "main": main, "min20": strong, "qo_control": qoc, "IT": it}


def main():
    os.makedirs(OUT, exist_ok=True)
    corpora = load()
    rng = np.random.default_rng(SEED)
    results = {"seed": SEED, "n_perm": N_PERM, "tests": {}}
    for name in ("ZL", "IT"):
        c = corpora[name]
        lines = p0_token_lines(c)
        results.setdefault("corpus", {})[name] = {
            "pages": len(c["order"]),
            "pages_with_currier": sum(1 for p in c["pages"].values() if p["currier"]),
            "p0_lines": len(lines),
            "p0_tokens": sum(len(t) for _, _, _, t in lines),
        }
    print("corpus summary:", json.dumps(results["corpus"]))
    for name in ("ZL", "IT"):
        print("running test 1", name, flush=True)
        results["tests"].setdefault("test1_line_final_dy", {})[name] = test1(corpora[name], np.random.default_rng(SEED + 1))
    for name in ("ZL", "IT"):
        print("running test 2", name, flush=True)
        results["tests"].setdefault("test2_neighbour_mi", {})[name] = test2(corpora[name], np.random.default_rng(SEED + 2))
    print("running test 3", flush=True)
    results["tests"]["test3_currier_discriminant"] = test3(corpora, np.random.default_rng(SEED + 3))
    with open(os.path.join(OUT, "results.json"), "w") as fh:
        json.dump(results, fh, indent=1)
    print(json.dumps(results, indent=1)[:6000])


if __name__ == "__main__":
    main()
