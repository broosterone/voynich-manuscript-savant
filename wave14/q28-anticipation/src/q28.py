"""Q28: earlier anticipation than final position, and the reading value.

Extends study 135 (place-restante) along the open question Q28.
All inputs are pinned; the base analysis reproduces study 135 exactly.
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "data"
SHARED = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")

PINS = {
    "ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
}
PATTERN = re.compile(r"(o|qo)(k|t)(ee?)(d?y)")
PAGE = re.compile(r"^<(f\w+)>\s+<!(.*?)>")
LINE = re.compile(r"^<(f\w+)\.(\w+),(.)(\w\w)>\s*(.*)")
META = re.compile(r"\$(.)=(.)")
HAND = re.compile(r"<@H=(.)>")

EDITIONS = ("IT", "ZL", "same")
CELLS = ("e_y", "e_dy", "ee_y", "ee_dy")
CUTOFF = Fraction(1, 100)
KS = (0, 1, 2, 3, 4, 5, 6, 7, 8, None)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source(tr):
    path = SHARED / {"IT": "IT2a-n.txt", "ZL": "ZL3b-n.txt"}[tr]
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PINS[path.name], path.name
    return raw.decode("latin-1").splitlines()


def to_units(w):
    if not w or not re.fullmatch(r"[a-z]+", w):
        return None
    return w


def split_fields(s):
    """Strict IVTFF: never join the two sides of an invalid slot."""
    s = HAND.sub("", re.sub(r"<![^>]*>", "", s)).strip()
    s = s.removeprefix("<%>").removesuffix("<$>")
    if s.endswith("/"):
        raise ValueError("wrapped line unsupported")
    s = re.sub(r"\[[^\]]*\]|\{[^}]*\}", "?", s)
    pieces = re.split(r"(<->|<~>|\.)", s)
    words = tuple(to_units(w) for w in pieces[::2])
    breaks = tuple(i for i, sep in enumerate(pieces[1::2], 1) if sep != ".")
    return words, breaks


def edge(words, breaks, i):
    """Exact distance to the nearest boundary; S135 tie order at fixed distance."""
    if not 0 <= i < len(words) or not words[i]:
        raise ValueError("target must be readable")
    for j in range(i + 1, len(words) + 1):
        if j == len(words):
            return j - i, "line"
        if j in breaks:
            return j - i, "drawing"
        if not words[j]:
            return j - i, "unknown"
    raise AssertionError


def union_edge(a, b):
    return min((a, b), key=lambda item: (item[0], item[1] == "unknown", item[1]))


def site135(site):
    """Study 135 convention: ranks beyond two are pooled as 'farther'."""
    dist, kind = site
    return (min(dist, 3), kind if dist <= 2 else "farther")


@dataclass(frozen=True, slots=True)
class Entry:
    key: tuple
    word: str
    nfields: int
    label: str
    start: int
    site: tuple


def extract(tr, metadata):
    out, counts, seen = {}, Counter(), set()
    for line in source(tr):
        m = LINE.match(line)
        if not m or m[4] != "P0":
            continue
        page = m[1]
        v = metadata[page]
        if v.get("L") not in ("A", "B"):
            continue
        loc = (page, m[2])
        assert loc not in seen
        seen.add(loc)
        words, cuts = split_fields(m[5])
        counts["p0_lines"] += 1
        counts["fields"] += len(words)
        for i, word in enumerate(words):
            if not word:
                counts["unresolved"] += 1
                continue
            match = PATTERN.fullmatch(word)
            if not match:
                counts["other_clear"] += 1
                continue
            start, tall, run, end = match.groups()
            key = (page, v["L"], v["Q"] + v["B"], start, tall)
            out[loc + (i,)] = Entry(key, word, len(words), run + "_" + end,
                                   i + 1, edge(words, cuts, i))
    counts["targets"] = len(out)
    assert counts["fields"] == counts["unresolved"] + counts["other_clear"] + len(out)
    return out, counts


def datasets():
    metadata = {p[1]: dict(META.findall(p[2]))
                for line in source("ZL") if (p := PAGE.match(line))}
    data, coverage = {}, {}
    for tr in ("IT", "ZL"):
        data[tr], coverage[tr] = extract(tr, metadata)
    same = {}
    for loc, entry in data["IT"].items():
        match = data["ZL"].get(loc)
        if match and match.word == entry.word and match.nfields == entry.nfields:
            assert entry.key == match.key and entry.label == match.label
            same[loc] = Entry(entry.key, entry.word, entry.nfields, entry.label,
                              entry.start, union_edge(entry.site, match.site))
    for tr in ("IT", "ZL"):
        coverage[tr]["targets_not_in_same"] = len(data[tr]) - len(same)
    data["same"] = same
    coverage["same"] = dict(targets=len(same), boundary_disagreements=sum(
        site135(data["IT"][loc].site) != site135(data["ZL"][loc].site)
        for loc in same))
    return data, coverage


@dataclass(frozen=True, slots=True)
class Table:
    n: int
    d: int
    k: int
    x: int

    def __post_init__(self):
        if self.n <= 0 or min(self.cells()) < 0:
            raise ValueError(f"inconsistent margins {self}")

    def cells(self):
        return (self.n - self.d - self.k + self.x,
                self.d - self.x, self.k - self.x, self.x)

    def restore(self, dy=0):
        _, b, _, _ = self.cells()
        if not 0 <= dy <= b:
            raise ValueError("restorations exceed short dy")
        return Table(self.n, self.d, self.k + dy, self.x + dy)

    def score(self):
        return self.x - Fraction(self.d * self.k, self.n)

    def weight(self):
        return Fraction(self.d * (self.n - self.d), self.n)

    def one_gain(self):
        return Fraction(self.n - self.d, self.n)


def statistic(tables):
    return sum((t.score() for t in tables), Fraction())


def minimum_restorations(tables):
    score = statistic(tables)
    if score >= 0:
        return 0
    gains = sorted((t.one_gain() for t in tables for _ in range(t.d - t.x)),
                   reverse=True)
    for count, gain in enumerate(gains, 1):
        score += gain
        if score >= 0:
            return count
    raise AssertionError("restoring every short dy must give nonnegative S")


def worst(tables, slots):
    return [t.restore(dy=c) for t, c in zip(tables, slots, strict=True)]


@lru_cache(maxsize=None)
def pmf(n, d, k):
    lo = max(0, d + k - n)
    weights = tuple(comb(d, j) * comb(n - d, k - j)
                    for j in range(lo, min(d, k) + 1))
    assert sum(weights) == comb(n, k)
    return lo, weights


@lru_cache(maxsize=None)
def product(margins):
    if not margins:
        return 0, (1,)
    if len(margins) == 1:
        return pmf(*margins[0])
    middle = len(margins) // 2
    left, a = product(margins[:middle])
    right, b = product(margins[middle:])
    z = [0] * (len(a) + len(b) - 1)
    for i, v in enumerate(a):
        for j, u in enumerate(b):
            z[i + j] += v * u
    return left + right, tuple(z)


def lower_tail(tables):
    support = tuple(sorted((t.n, t.d, t.k) for t in tables))
    origin, weights = product(support)
    tick = sum(t.x for t in tables) - origin
    assert 0 <= tick < len(weights)
    return Fraction(sum(weights[:tick + 1]), sum(weights))


def table_of(labels):
    return Table(len(labels), sum(1 for t in labels if t[0]),
                 sum(1 for t in labels if t[1]),
                 sum(1 for t in labels if t[0] and t[1]))


def decimal(q):
    return format(float(q), ".12g")


def inventory(data):
    grouped = defaultdict(Counter)
    by_site = defaultdict(Counter)
    by_distance = defaultdict(Counter)
    for edition, ds in data.items():
        for entry in ds.values():
            dist, kind = entry.site
            row = grouped[(edition,) + entry.key]
            row[entry.label] += 1
            rank, pooled = site135(entry.site)
            by_site[edition, rank, pooled][entry.label] += 1
            by_distance[edition, min(dist, 9), kind][entry.label] += 1
    rows = {}
    for key, row in sorted(grouped.items()):
        record = dict(zip(("edition", "page", "lang", "sheet", "start", "tall"), key))
        record.update({name: row[name] for name in CELLS})
        rows[key] = record
    sites = [dict(edition=tr, rank=rank, boundary=kind, n=sum(c.values()),
                  **{k: c[k] for k in CELLS})
             for (tr, rank, kind), c in sorted(by_site.items())]
    dists = [dict(edition=tr, distance=dist, boundary=kind, n=sum(c.values()),
                  **{k: c[k] for k in CELLS})
             for (tr, dist, kind), c in sorted(by_distance.items())]
    return list(rows.values()), sites, dists


def verify_base(strata, sites):
    """Exact reproduction of study 132 strata and study 135 positions."""
    ref_strata = list(csv.DictReader(
        (OUT / "reference" / "middle_strata.csv").open(encoding="utf-8")))
    keys = ("edition", "page", "lang", "sheet", "start", "tall")
    mine = {tuple(r[k] for k in keys): r for r in strata}
    assert len(ref_strata) == len(strata) == len(mine)
    for ref in ref_strata:
        row = mine[tuple(ref[k] for k in keys)]
        assert all(row[c] == int(ref[c]) for c in CELLS), ref
    ref_sites = list(csv.DictReader(
        (OUT / "reference" / "positions.csv").open(encoding="utf-8")))
    key2 = ("edition", "rank", "boundary") + CELLS
    theirs = {tuple(r[k] for k in key2): r for r in ref_sites}
    ours = {tuple(str(r[k]) for k in key2): r for r in sites}
    assert set(ours) == set(theirs), (set(ours) ^ set(theirs))
    for k in theirs:
        assert all(theirs[k][c] == str(ours[k][c]) for c in key2[3:]), (theirs[k], ours[k])
    return len(ref_strata), len(ref_sites)


def grouped_entries(data, edition):
    grouped = defaultdict(list)
    for entry in data[edition].values():
        grouped[entry.key].append(entry)
    return [grouped[k] for k in sorted(grouped)]


def window_curve(data):
    """Analysis A: exact bound when shortening may occur within distance k."""
    rows = []
    for edition in EDITIONS:
        groups = grouped_entries(data, edition)
        labels = [[(e.label.endswith("dy"), e.label.startswith("ee"), e.site[0])
                   for e in es] for es in groups]
        base = [table_of(lab) for lab in labels]
        initial = statistic(base)
        weight = sum(t.weight() for t in base)
        for k in KS:
            slots = [sum(1 for isy, ise, r in lab if isy and not ise and (k is None or r <= k))
                     for lab in labels]
            corrected = worst(base, slots)
            bound = statistic(corrected)
            gain = bound - initial
            assert gain == sum(s * t.one_gain() for t, s in zip(base, slots, strict=True))
            p = lower_tail(corrected)
            pct = min(Fraction(1), gain / -initial) if initial < 0 else None
            rows.append(dict(
                edition=edition, k=("all" if k is None else k),
                eligible_short_dy=sum(slots),
                minimum_unrestricted=minimum_restorations(base),
                original_score=decimal(initial), possible_gain=decimal(gain),
                max_score=decimal(bound), effect_points=decimal(100 * bound / weight),
                closure_percent=decimal(100 * pct) if pct is not None else "",
                p_max_left=decimal(p), p_le_cutoff=p <= CUTOFF))
    return rows


def holm(pvals):
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m, adjusted, running = len(items), {}, Fraction(0)
    for i, (name, p) in enumerate(items, 1):
        running = max(running, min(Fraction(1), (m - i + 1) * p))
        adjusted[name] = running
    return adjusted


def class_analysis(data):
    """Analysis B (end distance) and C (start-distance placebo)."""
    families = {
        "end": {
            "C1_d1": lambda t: t[2] == 1,
            "C2_d2": lambda t: t[2] == 2,
            "C3_d3plus": lambda t: t[2] >= 3,
        },
        "fine": {
            "d3-4": lambda t: 3 <= t[2] <= 4,
            "d5-8": lambda t: 5 <= t[2] <= 8,
            "d9plus": lambda t: t[2] >= 9,
        },
        "start": {
            "S_le2": lambda t: t[3] <= 2,
            "S_3-4": lambda t: 3 <= t[3] <= 4,
            "S_5plus": lambda t: t[3] >= 5,
        },
    }
    rows = []
    for edition in EDITIONS:
        groups = grouped_entries(data, edition)
        labels = [[(e.label.endswith("dy"), e.label.startswith("ee"),
                    e.site[0], e.start) for e in es] for es in groups]
        for family, classes in families.items():
            raw = {}
            for name, inside in classes.items():
                ts = []
                for lab in labels:
                    sub = [t for t in lab if inside(t)]
                    if sub:
                        ts.append(table_of(sub))
                score = statistic(ts)
                weight = sum(t.weight() for t in ts)
                raw[name] = (ts, score, weight, lower_tail(ts))
            adjusted = (holm({name: v[3] for name, v in raw.items()})
                        if family != "fine" else
                        {name: Fraction(1) for name in raw})
            for name, (ts, score, weight, p) in raw.items():
                gain = sum((t.d - t.x) * t.one_gain() for t in ts)
                closure = min(Fraction(1), gain / -score) if score < 0 else None
                rows.append(dict(
                    edition=edition, family=family, klass=name,
                    groups=sum(t.n for t in ts), dy=sum(t.d for t in ts),
                    ee=sum(t.k for t in ts), both=sum(t.x for t in ts),
                    score=decimal(score), weight=decimal(weight),
                    effect_points=decimal(100 * score / weight),
                    closure_percent=decimal(100 * closure) if closure is not None else "",
                    p_left=decimal(p), p_holm=decimal(adjusted[name]),
                    significant=adjusted[name] <= CUTOFF and score < 0))
    return rows


def permutation_control(data, perms=1000,
                        seeds=(2026121601, 2026121602, 2026121603)):
    """Analysis D: are short forms concentrated at boundaries beyond chance?"""
    rows = []
    for edition, seed in zip(EDITIONS, seeds, strict=True):
        groups = grouped_entries(data, edition)
        base = [[(e.label.endswith("dy"), e.label.startswith("ee"), e.site[0])
                 for e in es] for es in groups]

        def stats(labels):
            short1 = short2 = 0
            gain1 = gain2 = Fraction(0)
            for lab in labels:
                n = len(lab)
                d = sum(1 for t in lab if t[0])
                c1 = sum(1 for t in lab if t[0] and not t[1] and t[2] <= 1)
                c2 = sum(1 for t in lab if t[0] and not t[1] and t[2] <= 2)
                short1 += c1
                short2 += c2
                gain1 += c1 * Fraction(n - d, n)
                gain2 += c2 * Fraction(n - d, n)
            return {"short_dy_d1": short1, "short_dy_d2": short2,
                    "gain_d1": gain1, "gain_d2": gain2}

        observed = stats(base)
        rng = random.Random(seed)
        null = {name: [] for name in observed}
        for _ in range(perms):
            shuffled = []
            for lab in base:
                ends = [t[0] for t in lab]
                rng.shuffle(ends)
                shuffled.append([(end, t[1], t[2]) for end, t in zip(ends, lab, strict=True)])
            value = stats(shuffled)
            for name in null:
                null[name].append(value[name])
        for name in observed:
            series = sorted(null[name])
            obs = observed[name]
            p = Fraction(sum(v >= obs for v in series), perms)
            rows.append(dict(
                edition=edition, statistic=name, observed=str(obs),
                null_mean=decimal(Fraction(sum(series), perms)),
                null_q95=str(series[int(0.95 * perms) - 1]),
                permutation_p=decimal(p), perms=perms, seed=seed))
    return rows


def exhaustive_control():
    """Brute force over every small table and every window size."""
    checked = 0
    for n in range(1, 7):
        for d in range(n + 1):
            for k in range(n + 1):
                for x in range(max(0, d + k - n), min(d, k) + 1):
                    t = Table(n, d, k, x)
                    b = d - x
                    for slots in range(b + 1):
                        brute = max(statistic([t.restore(dy=len(sub))])
                                    for r in range(slots + 1)
                                    for sub in combinations(range(b), r))
                        assert brute == statistic(worst([t], [slots])), (n, d, k, x, slots)
                        checked += 1
                    m = minimum_restorations([t])
                    score = t.score()
                    count = 0
                    while score < 0:
                        score += t.one_gain()
                        count += 1
                    assert m == count
    # exact tails against direct enumeration for pairs of small strata
    tails = 0
    for t1 in (Table(n, d, k, x) for n in (2, 3) for d in range(n + 1)
               for k in range(n + 1) for x in range(max(0, d + k - n), min(d, k) + 1)):
        for t2 in (Table(n, d, k, x) for n in (3, 4) for d in range(n + 1)
                   for k in range(n + 1) for x in range(max(0, d + k - n), min(d, k) + 1)):
            tables = [t1, t2]
            support = sorted({t.x for t in tables})
            total = Fraction(0)
            for x1, w1 in ((x1, comb(t1.d, x1) * comb(t1.n - t1.d, t1.k - x1))
                           for x1 in range(max(0, t1.d + t1.k - t1.n), min(t1.d, t1.k) + 1)):
                for x2, w2 in ((x2, comb(t2.d, x2) * comb(t2.n - t2.d, t2.k - x2))
                               for x2 in range(max(0, t2.d + t2.k - t2.n), min(t2.d, t2.k) + 1)):
                    if x1 + x2 <= t1.x + t2.x:
                        total += w1 * w2
            denom = comb(t1.n, t1.k) * comb(t2.n, t2.k)
            assert lower_tail(tables) == total / denom
            tails += 1
    return dict(tables_checked=checked, tails_checked=tails, passed=True)


def synthetic_control(runs=1000):
    """Known-answer scenarios with the S135 design (32 strata of size 20)."""
    specs = {"E": (2026121604, "edge"), "P": (2026121605, "persistent"),
             "M": (2026121606, "mixed"), "N": (2026121607, "null")}
    out = {}
    n, d, k, strata = 20, 10, 10, 32
    support = list(range(max(0, d + k - n), min(d, k) + 1))
    for name, (seed, mode) in specs.items():
        rng = random.Random(seed)
        closures, sfars, s0s = [], [], []
        for _ in range(runs):
            labels = []
            for _s in range(strata):
                persistent = mode == "persistent" or (mode == "mixed" and rng.random() < 0.5)
                if persistent:
                    weights = [comb(d, x) * comb(n - d, k - x) * Fraction(1, 4) ** x
                               for x in support]
                else:
                    weights = [comb(d, x) * comb(n - d, k - x) for x in support]
                x = rng.choices(support, weights=weights)[0]
                ranks = list(range(1, n + 1))
                rng.shuffle(ranks)
                dy = set(rng.sample(range(n), d))
                inter = set(rng.sample(sorted(dy), x))
                ee = inter | set(rng.sample(sorted(set(range(n)) - dy), k - x))
                labels.append([(i in dy, i in ee, ranks[i]) for i in range(n)])
            if mode != "null":
                for lab in labels:
                    cand = [i for i, t in enumerate(lab) if t[0] and t[1] and t[2] <= 2]
                    rng.shuffle(cand)
                    for i in cand[:2]:
                        isy, _ise, r = lab[i]
                        lab[i] = (isy, False, r)
            base = [table_of(lab) for lab in labels]
            slots = [sum(1 for t in lab if t[0] and not t[1] and t[2] <= 2)
                     for lab in labels]
            s0 = statistic(base)
            s2 = statistic(worst(base, slots))
            closure = min(Fraction(1), (s2 - s0) / -s0) if s0 < 0 else Fraction(1)
            far = [table_of([t for t in lab if t[2] >= 3]) for lab in labels]
            closures.append(float(closure))
            sfars.append(float(statistic(far)))
            s0s.append(float(s0))
        out[name] = dict(
            runs=runs, seed=seed, mode=mode,
            mean_closure=round(sum(closures) / runs, 6),
            share_closure_ge_095=round(sum(c >= 0.95 for c in closures) / runs, 4),
            mean_s_far=round(sum(sfars) / runs, 6),
            share_s_far_negative=round(sum(v < 0 for v in sfars) / runs, 4),
            share_s0_negative=round(sum(v < 0 for v in s0s) / runs, 4))
    out["passed"] = (
        out["E"]["mean_closure"] >= 0.80
        and out["E"]["mean_closure"] - out["P"]["mean_closure"] >= 0.40
        and out["P"]["mean_closure"] <= 0.50
        and out["P"]["mean_s_far"] < 0
        and 0.20 <= out["M"]["mean_closure"] <= 0.80
        and 0.40 <= out["N"]["share_s0_negative"] <= 0.60)
    return out


def write_csv(name, rows):
    OUT.mkdir(exist_ok=True)
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_json(name, obj):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2,
                                      sort_keys=True, allow_nan=False) + "\n",
                           encoding="utf-8")


def decisions(windows, classes, perms):
    by = defaultdict(dict)
    for r in windows:
        by[r["edition"]][r["k"]] = r
    dec = {}
    for edition, rows in by.items():
        k100 = next((r for r in rows if r not in ("all", 0)
                     and rows[r]["closure_percent"] != ""
                     and Fraction(rows[r]["closure_percent"]) >= 100), None)
        dec[edition] = dict(
            k100=k100,
            anticipation_sufficient=bool(k100 is not None and k100 <= 4),
            first_k_p_above_cutoff=next((r for r in rows if r != "all"
                                        and not rows[r]["p_le_cutoff"]), None),
            k50=next((r for r in rows if r != "all"
                      and rows[r]["closure_percent"] != ""
                      and Fraction(rows[r]["closure_percent"]) >= 50), None),
            k90=next((r for r in rows if r != "all"
                      and rows[r]["closure_percent"] != ""
                      and Fraction(rows[r]["closure_percent"]) >= 90), None))
    loc = {}
    for edition in EDITIONS:
        rows = {r["klass"]: r for r in classes
                if r["edition"] == edition and r["family"] == "end"}
        c1, c3 = rows["C1_d1"], rows["C3_d3plus"]
        if c3["significant"]:
            verdict = "refuted_as_sufficient"
        elif c1["significant"]:
            verdict = "supported_near_boundary"
        else:
            verdict = "indeterminate"
        start = {r["klass"]: r for r in classes
                 if r["edition"] == edition and r["family"] == "start"}
        loc[edition] = dict(
            verdict=verdict,
            positional_placebo=bool(start["S_le2"]["significant"] and not c1["significant"]),
            c1_effect=c1["effect_points"], c3_effect=c3["effect_points"],
            c3_p_holm=c3["p_holm"], c3_closure=c3["closure_percent"])
    edge = {}
    for edition in EDITIONS:
        rows = {r["statistic"]: r for r in perms if r["edition"] == edition}
        edge[edition] = {name: dict(observed=rows[name]["observed"],
                                   q95=rows[name]["null_q95"],
                                   above95=Fraction(rows[name]["observed"]) >
                                           Fraction(rows[name]["null_q95"]))
                         for name in ("short_dy_d2", "gain_d2")}
    present = sum(edge[e]["short_dy_d2"]["above95"] for e in EDITIONS) >= 2
    return dict(anticipation=dec, localization=loc,
                edge_concentration_present=present, edge_detail=edge)


def main():
    if not __debug__:
        raise RuntimeError("run without -O")
    OUT.mkdir(exist_ok=True)
    checks = dict(exhaustive=exhaustive_control())
    synth = synthetic_control()
    checks["synthetic"] = synth
    if not synth["passed"]:
        raise RuntimeError("synthetic controls failed, no manuscript test")
    data, coverage = datasets()
    strata, sites, dists = inventory(data)
    verified = verify_base(strata, sites)
    windows = window_curve(data)
    classes = class_analysis(data)
    perms = permutation_control(data)
    dec = decisions(windows, classes, perms)
    write_json("coverage.json", coverage)
    write_csv("positions_exact.csv", dists)
    write_csv("window.csv", windows)
    write_csv("classes.csv", classes)
    write_csv("permutation.csv", perms)
    write_json("controls.json", checks)
    write_json("decisions.json", dec)
    print(json.dumps(dict(verified_strata=verified[0], verified_positions=verified[1],
                         controls=checks["exhaustive"], decisions=dec), indent=1))


if __name__ == "__main__":
    main()
