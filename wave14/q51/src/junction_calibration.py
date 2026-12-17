"""Q51 replication of the junction-test sensitivity calibration.

Reimplements research/2026-12-12-unites-de-lecture/images/across.py
(pairs, strata, tail, evaluate, calibrate) on the frozen ZL3b/IT2a files.
500 replicates, seed 4821189, rates 0, .1, .25, .5, 1 as in the source.
"""
import csv
import json
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from math import lcm
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff_lite import marker, parse, tokens

SHARED = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
OUT = Path(__file__).resolve().parents[1] / "data"
SEED = 4821189
RATES = (0, .1, .25, .5, 1)


def build_rows(zl, it, pages):
    hsheets = {p["Q"] + p["B"] for p in pages.values() if p.get("I") == "H"}
    hits = defaultdict(set)
    lines = []
    for loc, z in zl.items():
        a = it.get(loc, {})
        if z.get("kind") != "P0" or a.get("kind") != "P0":
            continue
        w, cut = tokens(z["raw"])
        v, t = tokens(a["raw"])
        if len(w) != len(v) or cut != t:
            continue
        page = z["page"]
        p = pages[page]
        sheet = p["Q"] + p["B"]
        fields = [u if u == b else "" for u, b in zip(w, v)]
        for x in fields:
            if x:
                hits[x].add(sheet)
        if p.get("I") != "H":
            continue
        import re
        sz = re.findall(r"<([~-])>", z["raw"])
        sa = re.findall(r"<([~-])>", a["raw"])
        assert len(sz) == len(sa) == len(cut)
        breaks = {i: u + b for i, u, b in zip(cut, sz, sa)}
        lines.append(dict(locus=loc, page=page, sheet=sheet, hand=p.get("H", "?"),
                          lang=p.get("L", "?"), fields=fields, cuts=breaks))
    ext = {w: s - hsheets for w, s in hits.items() if s - hsheets}
    assert not hsheets & set().union(*ext.values())

    rows = []
    counts = Counter()
    for line in lines:
        info, fields, cuts = line["locus"], line["fields"], line["cuts"]
        page, sheet, hand, lang = line["page"], line["sheet"], line["hand"], line["lang"]
        for i, (a, b) in enumerate(zip(fields, fields[1:]), 1):
            treated = i in cuts
            kind = "gap" if treated else "space"
            counts[kind + "_all"] += 1
            if treated and cuts[i] != "--":
                counts[kind + "_uncertain"] += 1
                continue
            if not treated and (i + 1 in cuts or i - 1 in cuts):
                counts[kind + "_touching_other_break"] += 1
                continue
            if not a or not b:
                counts[kind + "_unreadable"] += 1
                continue
            u, v = marker(a), marker(b)
            if marker(a + b) != u + v:
                counts[kind + "_changed_boundary"] += 1
                continue
            counts[kind + "_kept"] += 1
            src = ext.get(a + b, set())
            ids = hits.get(a + b, set()) - {sheet}
            rows.append(dict(locus=info, page=page, sheet=sheet, hand=hand, lang=lang,
                             key=info + "#" + str(i), gap=int(treated),
                             first=int(i == 1), last=int(i + 1 == len(fields)),
                             slot=i, left=a, right=b, left_n=len(u), right_n=len(v),
                             left_last=u[-1], right_first=v[0], joined=a + b,
                             outside=len(src), exact=int(len(src) >= 2),
                             any_ext=int(bool(src)), elsewhere=int(len(ids) >= 2),
                             external_sheets=" ".join(sorted(src))))
    stats = dict(counts=counts, lines=len(lines), sheets_H=len(hsheets),
                 ref_sheets=len(set().union(*ext.values())), ref_types=len(ext),
                 ref_two=sum(len(s) >= 2 for s in ext.values()))
    return rows, ext, stats


def strata(rows):
    base = "sheet hand lang left_n right_n first last".split()
    groups = defaultdict(lambda: [[], []])
    for i, r in enumerate(rows):
        groups[tuple(r[k] for k in base)][r["gap"]].append(i)
    return sorted((k[0], a, b) for k, (a, b) in groups.items() if a and b)


def subsets(seq):
    z = [0]
    for a in seq:
        z.extend(x + a for x in z[:])
    return z


def tail(seq):
    seq = [Fraction(v) for v in seq if v]
    d = lcm(*[v.denominator for v in seq])
    vals = [int(v * d) for v in seq]
    threshold = -sum(v for v in vals if v < 0)
    absolute = sorted(map(abs, vals))
    m = len(seq) // 2
    a = subsets(absolute[:m])
    b = sorted(subsets(absolute[m:]))
    n = sum(bisect_right(b, threshold - s) for s in a if s <= threshold)
    return Fraction(n, 2 ** len(seq))


def evaluate(groups, values):
    by = defaultdict(lambda: Fraction(0))
    obs = treated = controls = 0
    for sheet, cases, gaps in groups:
        a = sum(values[i] for i in gaps)
        b = sum(values[i] for i in cases)
        expected = Fraction((a + b) * len(gaps), len(cases) + len(gaps))
        by[sheet] += a - expected
        obs += a
        treated += len(gaps)
        controls += len(cases)
    total = sum(by.values())
    v = [x for x in by.values() if x]
    p = tail(v)
    table = dict(groups=len(groups), n=treated, controls=controls, actual=obs,
                 expected=float(obs - total), surplus=float(total), sheets=len(by),
                 active=len(v), positive=sum(x > 0 for x in v), p=float(p),
                 ratio=str(p), loo_min=float(total - max(by.values(), default=0)),
                 support=int(len(v) >= 8),
                 passes=int(len(v) >= 8 and p <= Fraction(1, 100)))
    return table, by


def calibrate(rows, ext):
    groups = strata(rows)
    keys = defaultdict(list)
    for word, refs in sorted(ext.items()):
        u = marker(word)
        for i in range(1, len(u)):
            keys[i, len(u) - i].append((word, int(len(refs) >= 2)))
    summary, replicates = [], []
    rng = Random(SEED)
    for rate in RATES:
        passes = elegible = 0
        injected = detected = unavailable = attempt = trial = 0
        for j in range(500):
            values = {}
            for sheet, c, g in groups:
                d = c + g
                background = sum(rows[i]["exact"] for i in d)
                for i in d:
                    values[i] = int(rng.randrange(len(d)) < background)
                for i in g:
                    trial += 1
                    if rng.random() >= rate:
                        continue
                    attempt += 1
                    choice = keys.get((rows[i]["left_n"], rows[i]["right_n"]), [])
                    if not choice:
                        unavailable += 1
                        continue
                    word, found = rng.choice(choice)
                    n = rows[i]["left_n"]
                    left = "".join(marker(word)[:n])
                    right = "".join(marker(word)[n:])
                    assert left + right == word
                    assert marker(left) + marker(right) == marker(word)
                    values[i] = found
                    injected += 1
                    detected += found
            table, _ = evaluate(groups, values)
            passes += table["passes"]
            elegible += table["support"]
            replicates.append(dict(rate=rate, trial=j + 1, **table))
        summary.append(dict(requested=rate, tests=500, passed=passes,
                            evaluable=elegible, positions=trial, attempts=attempt,
                            injected=injected, found=detected, lack=unavailable))
    return summary, replicates


def save(path, rows):
    with open(path, "w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    zl, pages = parse(SHARED / "ZL3b-n.txt")
    it, _ = parse(SHARED / "IT2a-n.txt")
    rows, ext, stats = build_rows(zl, it, pages)
    summary, detail = calibrate(rows, ext)
    OUT.mkdir(parents=True, exist_ok=True)
    save(OUT / "calibration_training.csv", summary)
    save(OUT / "calibration_simulations.csv", detail)
    save(OUT / "junction_positions.csv", rows)
    (OUT / "calibration_inventory.json").write_text(
        json.dumps(dict(stats={k: dict(v) if isinstance(v, Counter) else v
                               for k, v in stats.items()},
                        published_notes={"rate_0": "never 8 informative bifolia",
                                         "rate_0.1": 16, "rate_0.5": 441}),
                   ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
