#!/usr/bin/env python3
"""Q12 primary and secondary analyses, as fixed in PRE-REGISTRATION.md.

Run:  python3 src/analyze.py
Writes data/results.json and prints a summary.
"""
import collections, json, math, random, sys
sys.path.insert(0, "src")
import q12lib as Q

R = 9999
SEED = 20261216

def build_sites(lines, tall, mode="tall"):
    sites = []
    if mode == "tall":
        for tl in tall:
            L = lines.get((tl["page"], tl["line"]))
            if not Q.is_prose(L) or L.marker != "+":
                continue
            up = Q.paragraph_neighbour(lines, L, -1)
            dn = Q.paragraph_neighbour(lines, L, +1)
            if not (Q.is_prose(up) and Q.is_prose(dn)):
                continue
            x = 0.5 * (tl["x0"] + tl["x1"])
            pa = Q.precision(up, x, image=tl["image"])
            if pa is None:
                continue
            pb = Q.precision(dn, x, image=tl["image"])
            if pb is None:
                continue
            sites.append({"page": tl["page"], "line": tl["line"], "x": x,
                          "letter": tl["eva"], "word_id": tl["word_id"],
                          "trust": tl["trust"], "D": pa - pb, "pa": pa, "pb": pb})
    else:  # all word starts
        for (page, ln), L in lines.items():
            if not Q.is_prose(L) or L.marker != "+":
                continue
            up = Q.paragraph_neighbour(lines, L, -1)
            dn = Q.paragraph_neighbour(lines, L, +1)
            if not (Q.is_prose(up) and Q.is_prose(dn)):
                continue
            for w in L.words:
                x = w["ink"][0]
                pa = Q.precision(up, x, image=L.image if L.image else None)
                if pa is None:
                    continue
                pb = Q.precision(dn, x, image=L.image if L.image else None)
                if pb is None:
                    continue
                sites.append({"page": page, "line": ln, "x": x, "letter": "word",
                              "word_id": w["id"], "trust": w["trust"],
                              "D": pa - pb, "pa": pa, "pb": pb})
    return sites

def page_sums(sites):
    s = collections.defaultdict(float)
    n = collections.Counter()
    for x in sites:
        s[x["page"]] += x["D"]
        n[x["page"]] += 1
    return dict(s), dict(n)

def signflip(S, r=R, seed=SEED):
    pages = sorted(S)
    vals = [S[p] for p in pages]
    T = sum(vals)
    denom = math.sqrt(sum(v * v for v in vals))
    Z = T / denom if denom else 0.0
    rng = random.Random(seed)
    ge2 = ge1 = 0
    for _ in range(r):
        tb = 0.0
        for v in vals:
            if rng.random() < 0.5:
                tb -= v
            else:
                tb += v
        zb = tb / denom if denom else 0.0
        if abs(zb) >= abs(Z) - 1e-12:
            ge2 += 1
        if zb >= Z - 1e-12:
            ge1 += 1
    return {"T": T, "Z": Z, "p_two": (1 + ge2) / (r + 1), "p_one": (1 + ge1) / (r + 1),
            "R": r, "seed": seed, "pages": len(pages)}

def lopo(S):
    pages = sorted(S)
    total = sum(S.values())
    den = sum(v * v for v in S.values())
    out = []
    for p in pages:
        t = total - S[p]
        d = math.sqrt(max(den - S[p] ** 2, 0.0))
        out.append((p, t / d if d else 0.0))
    return out

def group_zs(S, groups):
    out = {}
    for g, pages in groups.items():
        vals = [S[p] for p in pages if p in S]
        if not vals:
            out[g] = {"n_pages": 0, "Z": None}
            continue
        t = sum(vals); d = math.sqrt(sum(v * v for v in vals))
        out[g] = {"n_pages": len(vals), "Z": t / d if d else 0.0, "sum": t}
    return out

def main():
    lines = Q.load_lines()
    tall = Q.load_tall_letters()
    lang = Q.parse_zl_language()
    res = {"n_lines": len(lines), "n_tall_letters": len(tall)}

    # ---------------- primary ----------------
    sites = build_sites(lines, tall, "tall")
    S, N = page_sums(sites)
    sf = signflip(S)
    groups = collections.defaultdict(list)
    for p in S:
        groups[lang.get(p, "?")].append(p)
    gz = group_zs(S, groups)
    lp = lopo(S)
    Zs = [z for _, z in lp]
    res["primary"] = {
        "n_sites": len(sites), "n_pages": len(S), **sf,
        "mean_D": sum(x["D"] for x in sites) / len(sites),
        "lopo_min_Z": min(Zs), "lopo_max_Z": max(Zs),
        "groups": gz,
        "by_trust": {t: {"n": sum(1 for x in sites if x["trust"] == t),
                         "mean_D": sum(x["D"] for x in sites if x["trust"] == t) / max(1, sum(1 for x in sites if x["trust"] == t))}
                     for t in sorted({x["trust"] for x in sites})},
        "by_letter": {l: {"n": sum(1 for x in sites if x["letter"] == l),
                          "mean_D": sum(x["D"] for x in sites if x["letter"] == l) / max(1, sum(1 for x in sites if x["letter"] == l))}
                      for l in sorted({x["letter"] for x in sites})},
        "page_sums": S, "page_n": N,
    }

    # ---------------- secondary 2: all word starts ----------------
    sites_w = build_sites(lines, tall, "word")
    Sw, Nw = page_sums(sites_w)
    res["all_words"] = {"n_sites": len(sites_w), "n_pages": len(Sw), **signflip(Sw, r=1999),
                        "mean_D": sum(x["D"] for x in sites_w) / len(sites_w)}

    # ---------------- secondary 3: robustness subsets ----------------
    # repeated words: reading of the site word appears in either neighbour line
    updown = {}
    for (page, ln), L in lines.items():
        updown[(page, ln)] = (" ".join(w["reading"] for w in L.words))
    def repeated(s):
        word = next((w["reading"] for w in lines[(s["page"], s["line"])].words if w["id"] == s["word_id"]), "")
        if not word:
            return False
        up = updown.get((s["page"], s["line"] - 1), "")
        dn = updown.get((s["page"], s["line"] + 1), "")
        return word in up.split() or word in dn.split()
    subsets = {
        "exclude_repeated": [s for s in sites if not repeated(s)],
        "exclude_auto": [s for s in sites if s["trust"] != "auto"],
        "owner_only": [s for s in sites if s["trust"] in ("owner-traced", "owner-answered")],
    }
    res["robustness"] = {}
    for name, ss in subsets.items():
        if len(ss) < 20:
            res["robustness"][name] = {"n_sites": len(ss), "skipped": True}
            continue
        Sx, _ = page_sums(ss)
        res["robustness"][name] = {"n_sites": len(ss), "n_pages": len(Sx), **signflip(Sx, r=1999),
                                   "mean_D": sum(x["D"] for x in ss) / len(ss)}

    # ---------------- secondary 4: adjacency decay ----------------
    decay = {}
    for d in (1, 2, 3):
        Ds = []
        for s in sites:
            L = lines.get((s["page"], s["line"]))
            if L is None:
                continue
            a = lines.get((s["page"], s["line"] - d))
            b = lines.get((s["page"], s["line"] + d))
            if not (Q.is_prose(a) and Q.is_prose(b)):
                continue
            pa = Q.precision(a, s["x"], image=L.image if L.image else None)
            if pa is None: continue
            pb = Q.precision(b, s["x"], image=L.image if L.image else None)
            if pb is None: continue
            Ds.append({"page": s["page"], "D": pa - pb})
        Sd, _ = page_sums(Ds)
        decay[d] = {"n_sites": len(Ds), "n_pages": len(Sd), **signflip(Sd, r=1999),
                    "mean_D": sum(x["D"] for x in Ds) / max(1, len(Ds))}
    res["decay"] = decay

    json.dump(res, open("data/results.json", "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("primary", "all_words")}, indent=1)[:3500])
    print("decay", json.dumps(decay, indent=1)[:1500])
    print("robustness", json.dumps(res["robustness"], indent=1)[:1500])

if __name__ == "__main__":
    main()
