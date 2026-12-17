"""Q31 - why do ee and dy co-occur less than expected among the sixteen forms?

Pre-registration: ../PRE-REGISTRATION.md (written before any Q31 statistic).
Data: read-only shared corpus tmp/voynich-2026-12-16/.
"""
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "data"
OUT.mkdir(exist_ok=True)
DATA = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
sys.path.insert(0, str(HERE))
from ivtff import parse_file  # noqa: E402

FILES = {"IT": "IT2a-n.txt", "ZL": "ZL3b-n.txt"}
CLEAN = re.compile(r"^[a-z]+$")
MAIN_RE = re.compile(r"(o|qo)(k|t)(ee?)(d?y)")
TRIPLE_RE = re.compile(r"(o|qo)(k|t)(eee)(d?y)")
FAMILY_RE = re.compile(r"(o|qo)(k|t)(ee?)([a-z]+)")
SEED = 20261217

# ----------------------------------------------------------------- loading
def strict_fields(raw):
    """Study 132's strict IVTFF field policy on the raw text after the locus."""
    s = re.sub(r"<![^>]*>", "", raw).strip()
    if s.startswith("<%>"):
        s = s[3:]
    if s.endswith("<$>"):
        s = s[:-3]
    s = re.sub(r"\[[^\]]*\]|\{[^}]*\}", "?", s)
    pieces = re.split(r"(<->|<~>|\.)", s)
    return pieces[::2]


def load(edition, pattern, tag):
    parsed = parse_file(str(DATA / FILES[edition]), edition)
    rows = []
    for page in parsed["page_order"]:
        hdr = parsed["pages"][page]["header"]
        if hdr.get("L") not in ("A", "B"):
            continue
        for ln in sorted(parsed["pages"][page]["lines"]):
            rec = parsed["pages"][page]["lines"][ln]
            meta = rec["meta"]
            if len(meta) < 2 or meta[0] not in "@+*=~&" or meta[1:] != "P0":
                continue
            words = strict_fields(rec["raw"])
            nf = len(words)
            for j, w in enumerate(words, 1):
                if not CLEAN.match(w):
                    continue
                m = pattern.fullmatch(w)
                if not m:
                    continue
                rows.append(dict(
                    edition=edition, tag=tag, page=page, line=ln, field=j, nf=nf, word=w,
                    hand=hdr.get("H", "?"), lang=hdr.get("L", "?"),
                    sheet=hdr.get("Q", "?") + hdr.get("B", "?"),
                    start=m.group(1), tall=m.group(2), mid=m.group(3), end=m.group(4),
                    rem=sum(len(x) for x in words[j:]), rem_fields=nf - j,
                ))
    return rows


def same_rows(it, zl):
    key = lambda r: (r["page"], r["line"], r["field"], r["nf"], r["word"])
    zk = {key(r): r for r in zl}
    out = []
    for r in it:
        if key(r) in zk:
            q = dict(r)
            q["edition"] = "same"
            out.append(q)
    return out


# ------------------------------------------------------------ exact machinery
def stratum_law(n, k, d):
    """Noncentral-hypergeometric base law for X = cell(2,2): lo, weights."""
    lo = max(0, d - (n - k))
    hi = min(k, d)
    xs = np.arange(lo, hi + 1)
    lw = np.array([
        math.lgamma(k + 1) - math.lgamma(x + 1) - math.lgamma(k - x + 1)
        + math.lgamma(n - k + 1) - math.lgamma(d - x + 1) - math.lgamma(n - k - d + x + 1)
        for x in xs], float)
    w = np.exp(lw - lw.max())
    return lo, w / w.sum()


def strata_of(tabs):
    return [(sum(t), t[2] + t[3], t[1] + t[3]) for t in tabs]


def convolve(strata):
    dist = np.array([1.0])
    offset = 0
    for n, k, d in strata:
        lo, w = stratum_law(n, k, d)
        offset += lo
        dist = np.convolve(dist, w)
    return offset, dist


def tilt(dist, offset, theta):
    idx = np.arange(len(dist)) + offset
    logv = np.log(dist) + idx * math.log(theta)
    v = np.exp(logv - logv.max())
    return v / v.sum()


def mle(dist, offset, x0):
    if x0 <= offset:
        return 0.0
    if x0 >= offset + len(dist) - 1:
        return float("inf")
    idx = np.arange(len(dist)) + offset
    lo, hi = -30.0, 30.0
    for _ in range(90):
        mid = (lo + hi) / 2
        if float(tilt(dist, offset, math.exp(mid)) @ idx) >= x0:
            hi = mid
        else:
            lo = mid
    return math.exp((lo + hi) / 2)


def p_two_sided(dist, offset, x0):
    left = float(dist[: x0 - offset + 1].sum())
    right = float(dist[x0 - offset:].sum())
    return min(1.0, 2 * min(left, right))


def ci99(dist, offset, x0):
    def tail_high(theta):
        return float(tilt(dist, offset, theta)[x0 - offset:].sum())

    def tail_low(theta):
        return float(tilt(dist, offset, theta)[: x0 - offset + 1].sum())

    last = offset + len(dist) - 1
    if x0 <= offset:
        low = 0.0
    else:
        lo, hi = -30.0, 30.0
        for _ in range(90):
            mid = (lo + hi) / 2
            if tail_high(math.exp(mid)) >= 0.005:
                hi = mid
            else:
                lo = mid
        low = math.exp((lo + hi) / 2)
    if x0 >= last:
        high = float("inf")
    else:
        lo, hi = -30.0, 30.0
        for _ in range(90):
            mid = (lo + hi) / 2
            if tail_low(math.exp(mid)) <= 0.005:
                hi = mid
            else:
                lo = mid
        high = math.exp((lo + hi) / 2)
    return low, high


def summarize(tabs):
    if not tabs:
        return None
    n = sum(sum(t) for t in tabs)
    cells = [sum(t[i] for t in tabs) for i in range(4)]
    informative = sum(
        all(v > 0 for v in (t[0] + t[1], t[2] + t[3], t[0] + t[2], t[1] + t[3])) for t in tabs)
    strata = strata_of(tabs)
    x0 = cells[3]
    off, dist = convolve(strata)
    theta = mle(dist, off, x0)
    low, high = ci99(dist, off, x0)
    return dict(groups=n, strata=len(tabs), informative=informative,
                e_y=cells[0], e_dy=cells[1], ee_y=cells[2], ee_dy=cells[3],
                expected=float(sum((t[1] + t[3]) * (t[2] + t[3]) / sum(t) for t in tabs if sum(t))),
                theta=theta, ci_low=low, ci_high=high, p=p_two_sided(dist, off, x0))


def two_by_two(rows, mid_map, end_map, extra=()):
    t = defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        if r["mid"] not in mid_map or r["end"] not in end_map:
            continue
        key = (r["page"], r["start"], r["tall"]) + tuple(r[x] for x in extra)
        t[key][2 * mid_map[r["mid"]] + end_map[r["end"]]] += 1
    return [v for v in t.values() if sum(v) > 0]


def log(x):
    return math.log(x) if 0 < x < float("inf") else float("-inf") if x == 0 else float("inf")


# ---------------------------------------------------------------- bootstrap
def tilted_strata(strata, theta):
    out = []
    for n, k, d in strata:
        lo, w = stratum_law(n, k, d)
        out.append((lo, tilt(w, lo, theta)))
    return out


def simulate_x0(laws, reps, rng):
    """Vectorised draws of X = sum of stratum cells under the tilted laws."""
    xs = np.zeros(reps, dtype=np.int64)
    for lo, w in laws:
        xs += lo + np.searchsorted(np.cumsum(w), rng.random(reps), side="right")
    return xs


def mle_lookup(dist, offset):
    """Interpolating inverse of E_theta[X] on a log-theta grid."""
    idx = np.arange(len(dist)) + offset
    logw = np.log(dist)
    grid = np.linspace(-8.0, 8.0, 321)
    logv = logw[None, :] + np.outer(grid, idx)
    logv -= logv.max(axis=1, keepdims=True)
    w = np.exp(logv)
    expect = (w * idx).sum(axis=1) / w.sum(axis=1)
    lo_e, hi_e = expect[0], expect[-1]
    def lookup(x):
        x = np.asarray(x, float)
        return np.where(x <= lo_e, np.exp(grid[0]),
                        np.where(x >= hi_e, np.exp(grid[-1]), np.exp(np.interp(x, expect, grid))))
    return lookup


def p_values(dist, offset, xs):
    cdf = np.cumsum(dist)
    j = np.asarray(xs) - offset
    left = cdf[j]
    right = 1.0 - np.concatenate(([0.0], cdf))[j]
    return np.minimum(1.0, 2 * np.minimum(left, right))


def bootstrap_delta(tabs_a, tabs_b, reps=999, seed=SEED):
    sA, sB = strata_of(tabs_a), strata_of(tabs_b)
    oA, dA = convolve(sA)
    oB, dB = convolve(sB)
    lookupA, lookupB = mle_lookup(dA, oA), mle_lookup(dB, oB)
    xA = sum(t[3] for t in tabs_a)
    xB = sum(t[3] for t in tabs_b)
    delta = math.log(float(lookupA(xA))) - math.log(float(lookupB(xB)))
    oP, dP = convolve(sA + sB)
    pooled = float(mle_lookup(dP, oP)(sum(t[3] for t in tabs_a + tabs_b)))
    if not (0 < pooled < float("inf")):
        pooled = 1.0
    lA, lB = tilted_strata(sA, pooled), tilted_strata(sB, pooled)
    rng = np.random.default_rng(seed)
    a = simulate_x0(lA, reps, rng)
    b = simulate_x0(lB, reps, rng)
    ds = np.log(lookupA(a)) - np.log(lookupB(b))
    p = (1 + int(np.sum(np.abs(ds) >= abs(delta)))) / (reps + 1)
    return dict(delta=delta, p=p, theta_a=float(lookupA(xA)), theta_b=float(lookupB(xB)),
                pooled=pooled, reps=reps)


def power_sim(tabs, theta_true, reps=500, seed=SEED):
    s = strata_of(tabs)
    o, d = convolve(s)
    laws = tilted_strata(s, theta_true)
    rng = np.random.default_rng(seed)
    xs = simulate_x0(laws, reps, rng)
    return float(np.mean(p_values(d, o, xs) <= 0.01))


# -------------------------------------------------------------------- report
def main():
    res = {}
    main_rows = {e: load(e, MAIN_RE, "main") for e in ("IT", "ZL")}
    triple_rows = {e: load(e, TRIPLE_RE, "triple") for e in ("IT", "ZL")}
    main_rows["same"] = same_rows(main_rows["IT"], main_rows["ZL"])
    triple_rows["same"] = same_rows(triple_rows["IT"], triple_rows["ZL"])

    # ---- C1: estimator against upstream strata
    c1 = {}
    ups = {}
    import csv
    with (OUT / "upstream" / "middle_strata.csv").open() as fh:
        for r in csv.DictReader(fh):
            ups.setdefault(r["edition"], []).append(
                [int(r[k]) for k in ("e_y", "e_dy", "ee_y", "ee_dy")])
    with (OUT / "upstream" / "middle.csv").open() as fh:
        pub = {(r["tr"], r["subset"]): r for r in csv.DictReader(fh)}
    for e in ("IT", "ZL", "same"):
        s = summarize(ups[e])
        q = pub[(e, "all")]
        c1[e] = dict(ours=s, upstream={k: q[k] for k in ("odds", "low", "high", "p", "groups", "strata", "informative")})
    res["c1"] = c1

    # ---- main replication
    main_res = {}
    for e in ("IT", "ZL", "same"):
        rows = main_rows[e]
        main_res[e] = dict(all=summarize(two_by_two(rows, {"e": 0, "ee": 1}, {"y": 0, "dy": 1})))
        for st in ("o", "qo"):
            for ta in ("k", "t"):
                sub = [r for r in rows if r["start"] == st and r["tall"] == ta]
                main_res[e][st + ta] = summarize(two_by_two(sub, {"e": 0, "ee": 1}, {"y": 0, "dy": 1}))
        for lang in ("A", "B"):
            sub = [r for r in rows if r["lang"] == lang]
            main_res[e]["lang_" + lang] = summarize(two_by_two(sub, {"e": 0, "ee": 1}, {"y": 0, "dy": 1}))
    res["main"] = main_res

    # ---- H: hands
    hand_res = {}
    for e in ("IT", "ZL", "same"):
        rows = main_rows[e]
        hand_res[e] = {}
        for h in ("1", "2", "3", "4", "5", "@"):
            sub = [r for r in rows if r["hand"] == h]
            hand_res[e][h] = summarize(two_by_two(sub, {"e": 0, "ee": 1}, {"y": 0, "dy": 1}))
        t2 = two_by_two([r for r in rows if r["hand"] == "2"], {"e": 0, "ee": 1}, {"y": 0, "dy": 1})
        t3 = two_by_two([r for r in rows if r["hand"] == "3"], {"e": 0, "ee": 1}, {"y": 0, "dy": 1})
        hand_res[e]["homogeneity_2_vs_3"] = bootstrap_delta(t2, t3)
    res["hands"] = hand_res

    # ---- S: available space
    space_res = {}
    bins = [("N1", lambda r: r["rem"] <= 10), ("N2", lambda r: 11 <= r["rem"] <= 24),
            ("N3", lambda r: r["rem"] >= 25)]
    for e in ("IT", "ZL", "same"):
        rows = main_rows[e]
        space_res[e] = {}
        for name, pred in bins:
            sub = [r for r in rows if pred(r)]
            space_res[e][name] = summarize(two_by_two(sub, {"e": 0, "ee": 1}, {"y": 0, "dy": 1}))
        tN1 = two_by_two([r for r in rows if r["rem"] <= 10], {"e": 0, "ee": 1}, {"y": 0, "dy": 1})
        tN3 = two_by_two([r for r in rows if r["rem"] >= 25], {"e": 0, "ee": 1}, {"y": 0, "dy": 1})
        space_res[e]["heterogeneity_N1_vs_N3"] = bootstrap_delta(tN1, tN3)
        # length-space coupling among targets
        lens = [len(r["word"]) - (1 if r["start"] == "qo" else 0) for r in rows]
        rems = [r["rem"] for r in rows]
        pages = [r["page"] for r in rows]
        rho = spearman(lens, rems)
        rng = np.random.default_rng(SEED)
        hits = 0
        a = np.array(lens)
        b = np.array(rems)
        pg = np.array(pages)
        groups = [np.flatnonzero(pg == g) for g in set(pages)]
        for _ in range(999):
            perm = b.copy()
            for g in groups:
                perm[g] = rng.permutation(perm[g])
            hits += abs(spearman(a, perm)) >= abs(rho)
        space_res[e]["length_vs_rem"] = dict(rho=rho, p=(1 + hits) / 1000)
    res["space"] = space_res

    # ---- L1: curvature ladder
    ladder = {}
    for e in ("IT", "ZL", "same"):
        rows = main_rows[e]
        o = [r for r in rows if r["start"] == "o"]
        qo = [r for r in rows if r["start"] == "qo"]
        k5 = summarize(two_by_two(o, {"e": 0, "ee": 1}, {"y": 0, "dy": 1}))
        k6 = summarize(two_by_two(qo, {"e": 0, "ee": 1}, {"y": 0, "dy": 1}))
        trip = triple_rows[e]
        comb = [r for r in qo] + [r for r in trip if r["start"] == "qo"]
        k7 = summarize(two_by_two(comb, {"ee": 0, "eee": 1}, {"y": 0, "dy": 1}))
        ladder[e] = dict(kappa5=log(k5["theta"]) if k5 else None, ci5=[log(k5["ci_low"]), log(k5["ci_high"])] if k5 else None,
                         kappa6=log(k6["theta"]) if k6 else None, ci6=[log(k6["ci_low"]), log(k6["ci_high"])] if k6 else None,
                         kappa7=log(k7["theta"]) if k7 and 0 < k7["theta"] < float("inf") else None,
                         ci7=[log(k7["ci_low"]), log(k7["ci_high"])] if k7 and 0 < k7["ci_low"] else None,
                         detail7=k7)
    res["ladder"] = ladder

    # ---- L2: external length curvature
    ext = {}
    for e in ("IT", "ZL"):
        parsed = parse_file(str(DATA / FILES[e]), e)
        hist = defaultdict(lambda: np.zeros(16))
        for page in parsed["page_order"]:
            hdr = parsed["pages"][page]["header"]
            if hdr.get("L") not in ("A", "B"):
                continue
            for ln in parsed["pages"][page]["lines"]:
                rec = parsed["pages"][page]["lines"][ln]
                if len(rec["meta"]) < 2 or rec["meta"][0] not in "@+*=~&" or rec["meta"][1:] != "P0":
                    continue
                for w in strict_fields(rec["raw"]):
                    if CLEAN.match(w) and len(w) < 16:
                        hist[page][len(w)] += 1
        f = np.mean([h / max(1, h.sum()) for h in hist.values()], axis=0)
        kappa_ext = math.log(f[5]) + math.log(f[7]) - 2 * math.log(f[6])
        # family (k/t + y/dy) minus sixteen forms
        fam = np.zeros(16)
        for page in parsed["page_order"]:
            hdr = parsed["pages"][page]["header"]
            if hdr.get("L") not in ("A", "B"):
                continue
            for ln in parsed["pages"][page]["lines"]:
                rec = parsed["pages"][page]["lines"][ln]
                if len(rec["meta"]) < 2 or rec["meta"][0] not in "@+*=~&" or rec["meta"][1:] != "P0":
                    continue
                for w in strict_fields(rec["raw"]):
                    if not CLEAN.match(w) or len(w) >= 16:
                        continue
                    if re.match(r"(o|qo)(k|t)", w) and w.endswith("y") and not MAIN_RE.fullmatch(w):
                        fam[len(w)] += 1
        kappa_fam = math.log(fam[5]) + math.log(fam[7]) - 2 * math.log(fam[6]) if min(fam[5], fam[6], fam[7]) > 0 else None
        ext[e] = dict(f=[float(x) for x in f[:10]], kappa_ext=kappa_ext, family=[int(x) for x in fam[:10]], kappa_family=kappa_fam)
    res["external_length"] = ext

    # ---- G: e/ee ratio by remainder (descriptive), on the whole k/t family
    g = {}
    for e in ("IT", "ZL"):
        parsed = parse_file(str(DATA / FILES[e]), e)
        tab = defaultdict(lambda: [0, 0])
        for page in parsed["page_order"]:
            hdr = parsed["pages"][page]["header"]
            if hdr.get("L") not in ("A", "B"):
                continue
            for ln in parsed["pages"][page]["lines"]:
                rec = parsed["pages"][page]["lines"][ln]
                if len(rec["meta"]) < 2 or rec["meta"][0] not in "@+*=~&" or rec["meta"][1:] != "P0":
                    continue
                for w in strict_fields(rec["raw"]):
                    if not CLEAN.match(w):
                        continue
                    m = FAMILY_RE.fullmatch(w)
                    if m:
                        tab[m.group(4)][0 if m.group(3) == "e" else 1] += 1
        g[e] = {k: v for k, v in sorted(tab.items(), key=lambda kv: -sum(kv[1])) if sum(v) >= 30}
    res["graphic"] = g

    # ---- C2: power
    pw = {}
    for e in ("IT", "ZL", "same"):
        tabs = two_by_two(main_rows[e], {"e": 0, "ee": 1}, {"y": 0, "dy": 1})
        pw[e] = dict(fp=power_sim(tabs, 1.0), power_045=power_sim(tabs, 0.45))
        for h in ("2", "3"):
            t = two_by_two([r for r in main_rows[e] if r["hand"] == h], {"e": 0, "ee": 1}, {"y": 0, "dy": 1})
            pw[e]["hand" + h + "_power_045"] = power_sim(t, 0.45)
            pw[e]["hand" + h + "_fp"] = power_sim(t, 1.0)
        for name, pred in bins:
            t = two_by_two([r for r in main_rows[e] if pred(r)], {"e": 0, "ee": 1}, {"y": 0, "dy": 1})
            pw[e][name + "_power_045"] = power_sim(t, 0.45)
    res["power"] = pw

    # ---- write
    (OUT / "summary.json").write_text(json.dumps(res, indent=1, default=str))
    write_csv(OUT / "main.csv", [
        dict(reading=e, subset=s, **(v or {})) for e, d in main_res.items() for s, v in d.items()])
    write_csv(OUT / "hands.csv", [
        dict(reading=e, hand=h, **{k: (round(vv, 6) if isinstance(vv, float) else vv) for k, vv in (v or {}).items()})
        for e, d in hand_res.items() for h, v in d.items() if h != "homogeneity_2_vs_3"])
    write_csv(OUT / "space.csv", [
        dict(reading=e, subset=s, **{k: (round(vv, 6) if isinstance(vv, float) else vv) for k, vv in (v or {}).items()})
        for e, d in space_res.items() for s, v in d.items() if s.startswith("N")])
    print(json.dumps({k: res[k] for k in ("main",)}, indent=1, default=str)[:3000])


def spearman(a, b):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    ra = np.argsort(np.argsort(a))
    rb = np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


def write_csv(path, rows):
    import csv
    if not rows:
        return
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()

