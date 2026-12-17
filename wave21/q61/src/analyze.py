#!/usr/bin/env python3
"""Q61 - registered analyses. See PRE-REGISTRATION.md.

A1 max-unit ring test (replication of the Codex study)
A2 aggregate sum of z^2
A3 length in signs and words
A4 layout diagnostic length vs angular gap
Power for A1/A2; cross-page negative control; part B power extrapolation.
"""
import collections, json, re, sys
import numpy as np
from scipy.stats import hypergeom

LABELS = "data/labels_rings.json"
OUT = "data/analysis_output.json"
SEED = 20261217
rng = np.random.default_rng(SEED)
MIN = 5
NPERM = 10000
NPERM_A1 = 5000


def unites(e):
    w = e["words"][0]
    return {("mot", w)} | {("debut", w[:k]) for k in (1, 2, 3) if len(w) >= k} | {("fin", w[-k:]) for k in (1, 2, 3) if len(w) >= k}


def build(E):
    voc = sorted({u for x in E for u in unites(x)})
    X = np.array([[u in unites(x) for u in voc] for x in E], float)
    g = X.sum(0) >= MIN
    return X[:, g], [u for u, k in zip(voc, g) if k]


def perm_y(y, pages, B, rng):
    Y = np.empty((B, len(y)))
    for s in np.unique(pages):
        i = np.where(pages == s)[0]
        for b in range(B):
            Y[b, i] = y[rng.permutation(i)]
    return Y


def stat_max(X, Y):
    n = X.shape[0]; m = X.sum(0); K = Y.sum(1)[:, None]
    k = Y @ X
    p = 2 * np.minimum(hypergeom.sf(k - 1, n, K, m), hypergeom.cdf(k, n, K, m))
    return (-np.log10(np.minimum(1, p))).max(1)


def stat_sum(X, Y):
    n = X.shape[0]; m = X.sum(0); K = Y.sum(1)[:, None]
    k = Y @ X
    z = (k - m * K / n) / np.sqrt(m * (K / n) * (1 - K / n) * (n - m) / (n - 1))
    return (z ** 2).sum(1)


def proba(stat, X, y, pages, B, rng):
    obs = stat(X, y[None, :])[0]
    nul = stat(X, perm_y(y, pages, B, rng))
    return float((1 + (nul >= obs - 1e-12).sum()) / (B + 1)), obs


def proba_many(stat, X, Y, pages, B, rng):
    """p for each row of Y (used by power): null permutations redrawn per row."""
    obs = stat(X, Y)
    out = np.empty(len(Y))
    for i in range(len(Y)):
        nul = stat(X, perm_y(Y[i], pages, B, rng))
        out[i] = (1 + (nul >= obs[i] - 1e-12).sum()) / (B + 1)
    return out


def power(stat, X, y, pages, levels, ntr=200, B=300, seuil=0.025, rng=rng):
    res = {}
    petit = 1.0 if y.sum() <= len(y) / 2 else 0.0
    for p1, p0 in levels:
        Y = np.empty((ntr, len(y)))
        Xa = []
        for t in range(ntr):
            col = (rng.random(len(y)) < np.where(y == petit, p1, p0)).astype(float)
            Xa.append(np.hstack([X, col[:, None]]))
            Y[t] = y
        det = 0
        for t in range(ntr):
            p, _ = proba(stat, Xa[t], Y[t], pages, B, rng)
            det += p < seuil
        res[f"{p1}/{p0}"] = det / ntr
    return res


def main():
    E = [e for e in json.load(open(LABELS)) if e["readable"] and e["ring"] != "centre"]
    pages = np.array([e["page"] for e in E])
    y = np.array([e["ring"] == "interieur" for e in E], float)
    X, voc = build(E)
    res = dict(n=len(E), pages=int(len(set(pages))), inner=int(y.sum()), units=len(voc))

    # A1
    p1, obs1 = proba(stat_max, X, y, pages, NPERM_A1, rng)
    pv = stat_max(X, y[None, :])
    k = X.T @ y; m = X.sum(0); K = y.sum(); n = len(y)
    praw = 2 * np.minimum(hypergeom.sf(k - 1, n, K, m), hypergeom.cdf(k, n, K, m))
    i = int(np.argmin(praw))
    res["A1"] = dict(p=p1, top_unit=" ".join(voc[i]), carriers_inner=int(k[i]), carriers_rest=int(m[i] - k[i]),
                    top_raw_p=float(praw[i]), five_first=sorted([(" ".join(voc[j]), int(k[j]), int(m[j] - k[j]), round(float(praw[j]), 5)) for j in np.argsort(praw)[:5]], key=lambda t: t[3]))

    # A2
    p2, obs2 = proba(stat_sum, X, y, pages, NPERM, rng)
    res["A2"] = dict(p=p2, obs=float(obs2))

    # A3
    v = np.array([sum(map(len, e["words"])) for e in E], float)
    w = np.array([len(e["words"]) for e in E], float)
    for name, vec in (("signs", v), ("words", w)):
        d = vec[y == 1].mean() - vec[y == 0].mean()
        nul = np.array([(lambda z: vec[z == 1].mean() - vec[z == 0].mean())(perm_y(y, pages, 1, rng)[0]) for _ in range(NPERM)])
        p = float((1 + (np.abs(nul) >= abs(d) - 1e-12).sum()) / (NPERM + 1))
        per = []
        for s in sorted(set(pages)):
            i2 = pages == s
            if len(set(y[i2])) < 2: continue
            per.append(float(vec[i2 & (y == 1)].mean() - vec[i2 & (y == 0)].mean()))
        per = np.array(per)
        # exact two-sided sign test
        from scipy.stats import binomtest
        pos, neg = int((per > 0).sum()), int((per < 0).sum())
        st = binomtest(pos, pos + neg) if pos + neg else None
        res["A3_" + name] = dict(inner=round(float(vec[y == 1].mean()), 2), rest=round(float(vec[y == 0].mean()), 2),
                                diff=round(float(d), 3), p=p, pages_inner_shorter=int((per < 0).sum()),
                                pages_longer=int((per > 0).sum()), sign_p=(st.pvalue if st else None),
                                per_page=[round(float(x), 2) for x in per])

    # A4 layout diagnostic: length vs nearest-neighbour angular gap on the same ring
    lab = []
    for s in sorted(set(pages)):
        i2 = np.where(pages == s)[0]
        for ring in set(E[i]["ring"] for i in i2):
            j = [i for i in i2 if E[i]["ring"] == ring and E[i]["clock"]]
            if len(j) < 4: continue
            mins = sorted((int(E[i]["clock"][:2]) * 60 + int(E[i]["clock"][3:])) % 720 for i in j)
            for t, i in enumerate(j):
                a = mins[t]; nxt = mins[(t + 1) % len(mins)]; prv = mins[t - 1]
                gap = min((nxt - a) % 720, (a - prv) % 720)
                lab.append((s, ring, gap, sum(map(len, E[i]["words"]))))
    gaps = np.array([x[2] for x in lab], float); lens = np.array([x[3] for x in lab], float)
    ringv = np.array([x[1] for x in lab]); pagev = np.array([x[0] for x in lab])
    def rho(a, b):
        return float(np.corrcoef(np.argsort(np.argsort(a)), np.argsort(np.argsort(b)))[0, 1])
    obs = rho(gaps, lens)
    nul = []
    for _ in range(5000):
        z = lens.copy()
        for s in set(pagev):
            for ring in set(ringv):
                i2 = np.where((pagev == s) & (ringv == ring))[0]
                z[i2] = lens[rng.permutation(i2)]
        nul.append(rho(gaps, z))
    nul = np.array(nul)
    res["A4"] = dict(n=len(lab), rho=round(obs, 3), p=float((1 + (np.abs(nul) >= abs(obs)).sum()) / 5001),
                    mean_gap_by_ring={r: round(float(gaps[ringv == r].mean()), 1) for r in sorted(set(ringv))},
                    mean_len_by_ring={r: round(float(lens[ringv == r].mean()), 2) for r in sorted(set(ringv))})

    # negative control: ring permuted across pages (stratification destroyed)
    idx = rng.permutation(len(y))
    p_across, _ = proba(stat_max, X, y[idx], np.zeros(len(y), int), 2000, rng)
    res["neg_control_across_pages_A1"] = dict(p=p_across)

    # power
    levels = ((0.40, 0.05), (0.25, 0.05), (0.15, 0.03))
    res["power_A1"] = power(stat_max, X, y, pages, levels, rng=rng)
    res["power_A2"] = power(stat_sum, X, y, pages, levels, rng=rng)

    # part B: stance power extrapolation at n labels (minority share 0.3)
    res["B_power"] = {}
    for n in (27, 54, 130, 290):
        pick = rng.choice(len(y), size=min(n, len(y)), replace=False)
        Xb = X[pick]; pg = pages[pick]
        yy = (rng.random(len(pick)) < 0.3).astype(float)
        # ensure both classes
        yy[0], yy[1] = 1, 0
        res["B_power"][str(len(pick))] = power(stat_max, Xb, yy, pg, ((0.40, 0.05),), ntr=100, B=300, rng=rng)
    json.dump(res, open(OUT, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
