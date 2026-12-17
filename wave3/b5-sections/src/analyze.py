"""B5: section vocabulary profiles with informative Dirichlet prior log-odds
and a page-level permutation null. See PRE-REGISTRATION.md."""

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
SECTIONS = ["herbal", "astronomical", "cosmological", "biological",
            "pharmaceutical", "recipes"]
A0 = 1000.0
B = 1000
SEED = 20261216
MIN_TOTAL = 25
MIN_SECTION = 5


# ---------------------------------------------------------------- loading

def load_matrix(transcription, secmap_name="S1", drop_pages=()):
    secmap = {}
    with open(os.path.join(DATA, "section_map.csv"), encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            page, s1, s2 = line.rstrip("\n").split(",")
            secmap[page] = s1 if secmap_name == "S1" else s2
    records = json.load(open(os.path.join(DATA, "counts_%s.json" % transcription.lower())))
    records = [r for r in records if secmap.get(r["page"]) in SECTIONS and r["page"] not in drop_pages]
    vocab = sorted({w for r in records for w in r["counts"]})
    widx = {w: i for i, w in enumerate(vocab)}
    pages = [r["page"] for r in records]
    sec_idx = np.array([SECTIONS.index(secmap[p]) for p in pages])
    M = np.zeros((len(pages), len(vocab)), dtype=np.float64)
    for i, r in enumerate(records):
        for w, n in r["counts"].items():
            M[i, widx[w]] = n
    return pages, sec_idx, M, vocab


# ------------------------------------------------------------- statistic

def logodds(M, sec_idx, a0=A0):
    G = len(SECTIONS)
    c = M.sum(axis=0)
    N = c.sum()
    V = len(c)
    alpha = a0 * (c + 0.5) / (N + 0.5 * V)
    Y = np.zeros((G, V))
    for g in range(G):
        Y[g] = M[sec_idx == g].sum(axis=0)
    n = Y.sum(axis=1, keepdims=True)
    delta = (np.log((Y + alpha) / (n - Y + a0 - alpha))
             - np.log((c - Y + alpha) / (N - n - (c - Y) + a0 - alpha)))
    var = 1.0 / (Y + alpha) + 1.0 / (c - Y + alpha)
    z = delta / np.sqrt(var)
    return delta, z, Y, n, c, alpha


# ------------------------------------------------------------- inference

def bh(pvals):
    p = np.asarray(pvals, dtype=float)
    m = len(p)
    order = np.argsort(p)
    ranked = p[order]
    q = ranked * m / np.arange(1, m + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty(m)
    out[order] = np.clip(q, 0, 1)
    return out


def permutation_null(M, sec_idx, z_obs, b=B, seed=SEED, a0=A0):
    G = len(SECTIONS)
    P = len(sec_idx)
    accum = np.zeros(z_obs.shape, dtype=np.int32)
    rng = np.random.default_rng(seed)
    abs_obs = np.abs(z_obs)
    for _ in range(b):
        perm = rng.permutation(sec_idx)
        ind = np.zeros((G, P))
        ind[perm, np.arange(P)] = 1.0
        Yp = ind @ M
        n = Yp.sum(axis=1, keepdims=True)
        c = M.sum(axis=0)
        N = c.sum()
        V = len(c)
        alpha = a0 * (c + 0.5) / (N + 0.5 * V)
        delta = (np.log((Yp + alpha) / (n - Yp + a0 - alpha))
                 - np.log((c - Yp + alpha) / (N - n - (c - Yp) + a0 - alpha)))
        var = 1.0 / (Yp + alpha) + 1.0 / (c - Yp + alpha)
        zp = delta / np.sqrt(var)
        accum += (np.abs(zp) >= abs_obs)
    return (1.0 + accum) / (1.0 + b)


def analyse(transcription, secmap_name="S1", a0=A0, do_perm=True, drop_pages=()):
    pages, sec_idx, M, vocab = load_matrix(transcription, secmap_name, drop_pages)
    delta, z, Y, n, c, alpha = logodds(M, sec_idx, a0)
    tested = (c[None, :] >= MIN_TOTAL) & (Y >= MIN_SECTION)
    p = permutation_null(M, sec_idx, z, a0=a0) if do_perm else np.full(z.shape, np.nan)
    q = np.full(z.shape, np.nan)
    for g in range(len(SECTIONS)):
        mask = tested[g]
        if mask.any() and do_perm:
            q[g, mask] = bh(p[g, mask])
    sig = tested & (p < 0.01) & (np.abs(z) >= 3) & (q < 0.05)
    return {"pages": pages, "sec_idx": sec_idx, "M": M, "vocab": vocab,
            "delta": delta, "z": z, "Y": Y, "n": n, "c": c,
            "tested": tested, "p": p, "q": q, "sig": sig}


def write_profiles(res, transcription, path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("section,word,count_section,count_total,delta,z,p_perm,q_bh,significant\n")
        for g, sec in enumerate(SECTIONS):
            for j in np.where(res["tested"][g])[0]:
                fh.write("%s,%s,%d,%d,%.6f,%.6f,%.6g,%.6g,%d\n" % (
                    sec, res["vocab"][j], res["Y"][g, j], res["c"][j],
                    res["delta"][g, j], res["z"][g, j], res["p"][g, j],
                    res["q"][g, j], int(res["sig"][g, j])))


def top_words(res, k=20):
    rows = []
    for g, sec in enumerate(SECTIONS):
        js = np.where(res["tested"][g])[0]
        js = js[np.argsort(-res["delta"][g, js])][:k]
        for rank, j in enumerate(js, 1):
            rows.append({"section": sec, "rank": rank, "word": res["vocab"][j],
                         "count_section": int(res["Y"][g, j]),
                         "count_total": int(res["c"][j]),
                         "delta": float(res["delta"][g, j]),
                         "z": float(res["z"][g, j]),
                         "p_perm": float(res["p"][g, j]),
                         "q_bh": float(res["q"][g, j]),
                         "significant": bool(res["sig"][g, j])})
    return rows


def main():
    summary = {}
    results = {}
    for tr in ("ZL", "IT"):
        res = analyse(tr, "S1", A0, do_perm=True)
        results[tr] = res
        write_profiles(res, tr, os.path.join(DATA, "profiles_%s_S1.csv" % tr))

    # top words table (ZL and IT)
    import csv
    for tr in ("ZL", "IT"):
        rows = top_words(results[tr])
        with open(os.path.join(DATA, "top_words_%s_S1.csv" % tr), "w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
            wr.writeheader()
            wr.writerows(rows)

    # section sizes
    with open(os.path.join(DATA, "section_sizes.csv"), "w", encoding="utf-8") as fh:
        fh.write("transcription,section,pages,tokens,types\n")
        for tr in ("ZL", "IT"):
            res = results[tr]
            for g, sec in enumerate(SECTIONS):
                mask = res["sec_idx"] == g
                toks = int(res["M"][mask].sum())
                types = int((res["M"][mask].sum(axis=0) > 0).sum())
                fh.write("%s,%s,%d,%d,%d\n" % (tr, sec, int(mask.sum()), toks, types))

    # summary counts
    for tr in ("ZL", "IT"):
        res = results[tr]
        summary[tr] = {}
        for g, sec in enumerate(SECTIONS):
            summary[tr][sec] = {
                "pages": int((res["sec_idx"] == g).sum()),
                "tokens": int(res["n"][g, 0]),
                "tested": int(res["tested"][g].sum()),
                "significant": int(res["sig"][g].sum()),
            }

    # IT replication of ZL-significant words
    zl, it = results["ZL"], results["IT"]
    it_index = {w: j for j, w in enumerate(it["vocab"])}
    rep_rows = []
    rep_stats = {}
    for g, sec in enumerate(SECTIONS):
        words = [zl["vocab"][j] for j in np.where(zl["sig"][g])[0]]
        found = same_sign = replicated = tested_it = 0
        for w in words:
            j = it_index.get(w)
            if j is None:
                continue
            found += 1
            if it["tested"][g, j]:
                tested_it += 1
                same = np.sign(it["delta"][g, j]) == np.sign(zl["delta"][g, zl["vocab"].index(w)])
                same_sign += int(same)
                isrep = bool(same and it["q"][g, j] < 0.05 and it["p"][g, j] < 0.01)
                replicated += int(isrep)
                rep_rows.append({"section": sec, "word": w,
                                 "zl_delta": zl["delta"][g, zl["vocab"].index(w)],
                                 "zl_q": zl["q"][g, zl["vocab"].index(w)],
                                 "it_delta": it["delta"][g, j], "it_z": it["z"][g, j],
                                 "it_p": it["p"][g, j], "it_q": it["q"][g, j],
                                 "same_sign": bool(same), "replicated": isrep})
            else:
                rep_rows.append({"section": sec, "word": w,
                                 "zl_delta": zl["delta"][g, zl["vocab"].index(w)],
                                 "zl_q": zl["q"][g, zl["vocab"].index(w)],
                                 "it_delta": it["delta"][g, j], "it_z": it["z"][g, j],
                                 "it_p": it["p"][g, j], "it_q": it["q"][g, j],
                                 "same_sign": "", "replicated": ""})
        rep_stats[sec] = {"zl_significant": len(words), "found_in_it": found,
                          "tested_in_it": tested_it, "same_sign": same_sign,
                          "replicated": replicated}
    with open(os.path.join(DATA, "it_replication.csv"), "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rep_rows[0]) if rep_rows else ["section"])
        wr.writeheader()
        wr.writerows(rep_rows)

    # Spearman correlation of delta across shared tested words per section
    from scipy.stats import spearmanr
    rho = {}
    for g, sec in enumerate(SECTIONS):
        xs, ys = [], []
        for j, w in enumerate(zl["vocab"]):
            if not zl["tested"][g, j]:
                continue
            k = it_index.get(w)
            if k is None or not it["tested"][g, k]:
                continue
            xs.append(zl["delta"][g, j])
            ys.append(it["delta"][g, k])
        r, pv = spearmanr(xs, ys) if len(xs) > 2 else (float("nan"), float("nan"))
        rho[sec] = {"n_words": len(xs), "rho": float(r), "p": float(pv)}

    summary["it_replication"] = rep_stats
    summary["spearman_delta_ZL_vs_IT"] = rho
    with open(os.path.join(DATA, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
