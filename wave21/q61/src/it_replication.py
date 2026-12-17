#!/usr/bin/env python3
"""Q61 addendum - replicate A1/A2/A3 on IT2a with rings transferred from ZL by locus."""
import json, re, sys
import numpy as np
import analyze as A

IT = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt"
RNG = np.random.default_rng(20261218)


def clean_text(t):
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    return t.replace("{", "").replace("}", "").replace(",", ".").replace("!", "").replace("%", "")


def lire_it():
    out = []
    for line in open(IT, encoding="latin-1"):
        m = re.match(r"<(f\w+)\.(\d+\w*),.Lz>\s*(.*)", line)
        if not m:
            continue
        words = [w for w in re.split(r"[.\s]+", clean_text(m.group(3))) if w]
        # EVA-T sign set as written in IT2a: letters and digits (addendum 2)
        out.append(dict(page=m.group(1), locus=m.group(2), words=words,
                        readable=bool(words) and all(re.fullmatch(r"[a-zA-Z0-9]+", w) for w in words)))
    return out


def main():
    rings = {(e["page"], e["locus"]): e["ring"] for e in json.load(open("data/labels_rings.json"))}
    E = []
    for e in lire_it():
        r = rings.get((e["page"], e["locus"]))
        assert r is not None, (e["page"], e["locus"])
        E.append(dict(e, ring=r))
    E = [e for e in E if e["readable"] and e["ring"] != "centre"]
    pages = np.array([e["page"] for e in E])
    y = np.array([e["ring"] == "interieur" for e in E], float)
    X, voc = A.build(E)
    res = dict(n=len(E), pages=int(len(set(pages))), inner=int(y.sum()), units=len(voc))

    p1, _ = A.proba(A.stat_max, X, y, pages, 5000, RNG)
    k = X.T @ y; m = X.sum(0); K = y.sum(); n = len(y)
    from scipy.stats import hypergeom
    praw = 2 * np.minimum(hypergeom.sf(k - 1, n, K, m), hypergeom.cdf(k, n, K, m))
    i = int(np.argmin(praw))
    res["A1"] = dict(p=p1, top_unit=" ".join(voc[i]), carriers_inner=int(k[i]), carriers_rest=int(m[i] - k[i]), top_raw_p=float(praw[i]))

    p2, obs2 = A.proba(A.stat_sum, X, y, pages, 10000, RNG)
    res["A2"] = dict(p=p2, obs=float(obs2))

    v = np.array([sum(map(len, e["words"])) for e in E], float)
    d = v[y == 1].mean() - v[y == 0].mean()
    nul = np.array([(lambda z: v[z == 1].mean() - v[z == 0].mean())(A.perm_y(y, pages, 1, RNG)[0]) for _ in range(10000)])
    p3 = float((1 + (np.abs(nul) >= abs(d) - 1e-12).sum()) / 10001)
    res["A3_signs"] = dict(inner=round(float(v[y == 1].mean()), 2), rest=round(float(v[y == 0].mean()), 2),
                          diff=round(float(d), 3), p=p3)
    json.dump(res, open("data/it_replication.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
