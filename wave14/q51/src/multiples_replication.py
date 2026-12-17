"""Q51 replication of MULTIPLES.md (alxbouchard/voynich-research).

Reimplements research/2026-12-12-unites-de-lecture/images/multiple.py on the
frozen local ZL3b/IT2a transcriptions, plus a post-hoc-stop inventory.
Read-only on the shared data. Outputs to wave14/q51/data/.
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff_lite import marker, parse, tokens

SHARED = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
OUT = Path(__file__).resolve().parents[1] / "data"

RULES = {
    "sheet": "sheet hand lang n shape first last",
    "hand": "hand lang n shape first last",
    "position": "n shape first last",
    "shape": "n shape",
    "total": "n length first last",
}
FOCUS = {"sor", "sokol", "sorchy"}
SHAPES = {"1+1+1", "1+2+2"}


def prose(zl, it, pages):
    """Aligned P0 lines ZL/IT (same group count and cut positions)."""
    for loc, first in zl.items():
        a = it.get(loc, {})
        if first.get("kind") != "P0" or a.get("kind") != "P0":
            continue
        pz = tokens(first["raw"])
        pa = tokens(a["raw"])
        if len(pz[0]) != len(pa[0]) or pz[1] != pa[1]:
            continue
        page = first["page"]
        p = pages[page]
        fields = [x if x == y else "" for x, y in zip(pz[0], pa[0])]
        sz = re_find_breaks(first["raw"])
        sa = re_find_breaks(a["raw"])
        assert len(sz) == len(sa) == len(pz[1])
        breaks = {i: u + b for i, u, b in zip(pz[1], sz, sa)}
        yield (dict(locus=loc, page=page, sheet=p["Q"] + p["B"], hand=p.get("H", "?"),
                    lang=p.get("L", "?"), section=p["I"]), fields, breaks)


def re_find_breaks(raw):
    import re
    return re.findall(r"<([~-])>", raw)


def runs(breaks):
    """Half-open ranges. A doubtful adjoining cut precludes maximality."""
    for k in breaks:
        if k - 1 in breaks:
            continue
        end = k + 1
        while end in breaks:
            end += 1
        if end - (k - 1) >= 3:
            yield k - 1, end


def join(fields):
    if not all(fields):
        return "unreadable", "", ""
    signs = [marker(w) for w in fields]
    joined = "".join(fields)
    if marker(joined) != tuple(s for group in signs for s in group):
        return "changed_sign", "", ""
    return "ok", joined, "+".join(str(len(g)) for g in signs)


def span(line, i, j, ext):
    info, fields, cuts = line
    parts = fields[i:j]
    status, word, shape = join(parts)
    internal = [cuts.get(k, ".") for k in range(i + 1, j)]
    if any("~" in b for b in internal):
        status = "uncertain_cut"
    refs = sorted(ext.get(word, ())) if status == "ok" else []
    return dict(**info, slot=i + 1, end=j, n=j - i, first=int(i == 0),
                last=int(j == len(fields)),
                whole=int(i not in cuts and j not in cuts),
                before=cuts.get(i, "."), after=cuts.get(j, "."),
                cuts=" ".join(internal), status=status,
                parts="+".join(w or "?" for w in parts), shape=shape,
                length=len(marker(word)) if word else "",
                joined=word, outside=len(refs) if status == "ok" else "",
                sheets=" ".join(refs))


def gap_windows(lines, ext):
    for line in lines:
        for start, end in runs(line[2]):
            for n in range(3, end - start + 1):
                for i in range(start, end - n + 1):
                    yield dict(**span(line, i, i + n, ext),
                               run_start=start + 1, run_end=end)


def spaces(lines, n, ext):
    for line in lines:
        _, fields, cuts = line
        for i in range(len(fields) - n + 1):
            if any(k in cuts for k in range(i, i + n + 1)):
                continue
            row = span(line, i, i + n, ext)
            if row["status"] == "ok":
                yield row


def key(row, rule):
    return tuple(row[k] for k in RULES[rule].split())


def compare(candidates, ordinary, n):
    trials = [r for r in candidates if r["n"] == n and r["status"] == "ok"]
    base = [r for r in ordinary if r["n"] == n]
    strata = {}
    for rule in RULES:
        bins = defaultdict(list)
        for r in base:
            bins[key(r, rule)].append(r)
        strata[rule] = bins
        for r in candidates:
            if r["n"] == n:
                r["controls_" + rule] = (len(bins.get(key(r, rule), ()))
                                        if r["status"] == "ok" else "")
    for name, group in (("all", trials),
                        ("whole", [r for r in trials if r["whole"]]),
                        ("partial", [r for r in trials if not r["whole"]]),
                        ("starts_s", [r for r in trials if r["parts"].startswith("s+")]),
                        ("without_s", [r for r in trials if "s" not in r["parts"].split("+")]),
                        ("all_short", [r for r in trials
                                       if max(map(int, r["shape"].split("+"))) <= 2])):
        if not group:
            continue
        for rule, bins in strata.items():
            matched = [r for r in group if r["controls_" + rule]]
            keys = {key(r, rule) for r in matched}
            peers = [u for k in keys for u in bins[k]]
            yield dict(n=n, subset=name, rule=rule, candidates=len(group),
                       any_before=sum(r["outside"] >= 1 for r in group),
                       two_before=sum(r["outside"] >= 2 for r in group),
                       matched=len(matched), strata=len(keys), controls=len(peers),
                       any_matched=sum(r["outside"] >= 1 for r in matched),
                       two_matched=sum(r["outside"] >= 2 for r in matched),
                       any_controls=sum(r["outside"] >= 1 for r in peers),
                       two_controls=sum(r["outside"] >= 2 for r in peers))


def s_rows(lines, ext):
    for line in lines:
        info, fields, cuts = line
        for i, w in enumerate(fields):
            if w != "s":
                continue
            if i + 1 == len(fields):
                kind = "end"
            elif i + 1 in cuts:
                kind = "gap" if cuts[i + 1] == "--" else "uncertain"
            elif i in cuts or i + 2 in cuts:
                kind = "touching"
            else:
                kind = "space"
            following = []
            for u in fields[i + 1:]:
                if not u:
                    break
                following.append(u)
                if sum(len(marker(v)) for v in following) >= 4:
                    break
            signs = [s for v in following for s in marker(v)]
            pair = span(line, i, i + 2, ext) if kind != "end" else {}
            yield dict(**info, slot=i + 1, previous_cut=cuts.get(i, ""), kind=kind,
                       following="+".join(following),
                       four="".join(signs[:4]) if len(signs) >= 4 else "",
                       pair=pair.get("joined", ""), pair_outside=pair.get("outside", ""))


def individual_controls(all_lines, ext):
    aligned = {info["locus"]: fields for info, fields, _ in all_lines}
    for view in ("both", "ZL", "IT"):
        lines = all_lines if view == "both" else prose_view(view)
        for info, fields, cuts in lines:
            for i in range(len(fields) - 2):
                parts = fields[i:i + 3]
                status, word, shape = join(parts)
                if status != "ok" or shape not in SHAPES:
                    continue
                if any(k in cuts for k in range(i + 1, i + 3)):
                    category = "interrupted"
                elif i in cuts or i + 3 in cuts:
                    category = "touching"
                else:
                    category = "ordinary"
                shared = aligned.get(info["locus"])
                reason = ("line_not_aligned" if shared is None else
                          "groups_differ" if shared[i:i + 3] != parts else "concordant")
                others = sorted(set(ext.get(word, ())) - {info["sheet"]})
                delim = " ".join(cuts.get(k, ".") for k in (i + 1, i + 2))
                yield dict(view=view, **info, slot=i + 1, first=int(i == 0),
                           last=int(i + 3 == len(fields)), category=category,
                           parts="+".join(parts), shape=shape, cuts=delim,
                           status=reason, joined=word, outside_other=len(others),
                           other_sheets=" ".join(others))


_cache = {}


def prose_view(view):
    """Single-source lines for the individual-control diagnostic."""
    files, pages = _cache["files"], _cache["pages"]
    for loc, row in files[view].items():
        if row.get("kind") != "P0":
            continue
        pz = tokens(row["raw"])
        signs = re_find_breaks(row["raw"])
        assert len(signs) == len(pz[1])
        breaks = {i: b for i, b in zip(pz[1], signs)}
        page = row["page"]
        p = pages[page]
        yield (dict(locus=loc, page=page, sheet=p["Q"] + p["B"], hand=p.get("H", "?"),
                    lang=p.get("L", "?"), section=p["I"]), pz[0], breaks)


def local_overlap(controls):
    views = defaultdict(set)

    def signature(r):
        return tuple(r[k] for k in ("locus", "first", "last", "category", "parts", "cuts"))

    for r in controls:
        if r["view"] != "both":
            views[signature(r)].add(r["view"])
    for r in controls:
        r["shared_local"] = int(r["view"] == "both" or len(views[signature(r)]) == 2)
    return {r["joined"] for r in controls if r["shared_local"] and r["status"] != "concordant"}


def traces(lines, targets):
    prefixes = {w[:i] for w in targets for i in range(1, len(w) + 1)}
    for info, fields, cuts in lines:
        for i in range(len(fields)):
            value = ""
            for k in range(i, len(fields)):
                if not fields[k]:
                    break
                prior = value
                value += fields[k]
                found = [value] if value in targets else []
                found.extend(t for t in ("sokol", "sorchy")
                             if len(prior) < len(t) < len(value) and value.startswith(t))
                if found and join(fields[i:k + 1])[0] == "ok":
                    for target in found:
                        if marker(value)[:len(marker(target))] != marker(target):
                            continue
                        yield dict(**info, slot=i + 1, end=k + 1, target=target,
                                   kind="complete" if value == target else "prefix",
                                   parts="+".join(fields[i:k + 1]),
                                   cuts=" ".join(cuts.get(b, ".") for b in range(i + 1, k + 1)),
                                   before=cuts.get(i, "."), after=cuts.get(k + 1, "."))
                if value not in prefixes:
                    break


def save(path, rows):
    with open(path, "w", encoding="utf8", newline="") as f:
        if not rows:
            f.write("")
            return
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    zl, pages = parse(SHARED / "ZL3b-n.txt")
    it, _ = parse(SHARED / "IT2a-n.txt")
    _cache["files"] = {"ZL": zl, "IT": it}
    _cache["pages"] = pages

    hsheets = {p["Q"] + p["B"] for p in pages.values() if p.get("I") == "H"}
    aligned = list(prose(zl, it, pages))
    hits = defaultdict(set)
    for info, fields, _ in aligned:
        for x in fields:
            if x:
                hits[x].add(info["sheet"])
    ext = {w: s - hsheets for w, s in hits.items() if s - hsheets}
    assert not hsheets & set().union(*ext.values())
    herb = [(info, fields, cuts) for info, fields, cuts in aligned if info["section"] == "H"]

    gaps = list(gap_windows(herb, ext))
    sizes = sorted({row["n"] for row in gaps})
    ordinary = [r for n in sizes for r in spaces(herb, n, ext)]
    tests = [r for n in sizes for r in compare(gaps, ordinary, n)]
    lengths = Counter(len(marker(w)) for w in ext)
    lengths2 = Counter(len(marker(w)) for w, refs in ext.items() if len(refs) >= 2)
    for r in gaps:
        for name, pool in (("types_once", lengths), ("types_twice", lengths2)):
            r[name] = pool[r["length"]] if r["status"] == "ok" else ""

    s = list(s_rows(aligned, ext))
    controls = list(individual_controls(aligned, ext))
    targets = {r["joined"] for r in gaps if r["status"] == "ok"}
    assert FOCUS <= targets
    more = local_overlap(controls)
    targets.update(more)
    matches = list(traces(aligned, targets))

    ok_gaps = [r for r in gaps if r["status"] == "ok"]
    base = ordinary

    checks = {}

    def check(name, observed, expected):
        checks[name] = dict(observed=observed, expected=expected,
                            pass_=observed == expected)

    check("A1_gap_windows_by_n", dict(Counter(r["n"] for r in ok_gaps)), {3: 29, 4: 8})
    check("A2_complete_series_by_n",
          dict(Counter(r["n"] for r in ok_gaps if r["whole"])), {3: 11, 4: 8})
    check("A3_ordinary_windows_by_n", dict(Counter(r["n"] for r in base)),
          {3: 2713, 4: 1779})
    check("A4_attested_gap_windows",
          sorted({(r["locus"], r["joined"], r["outside"]) for r in ok_gaps if r["outside"]}),
          [("f26r.8", "sokol", 1), ("f36r.5", "sor", 9)])
    check("A4b_attested_are_partial_and_unmatched",
          all(not r["whole"] and not r["controls_shape"] for r in ok_gaps if r["outside"]), True)
    check("A5_ordinary_attested", any(r["outside"] for r in base), False)
    check("A6_s_gap_H", len([x for x in s if x["kind"] == "gap" and x["section"] == "H"]), 14)
    check("A6b_s_gap_nonH",
          sorted({x["locus"] for x in s if x["kind"] == "gap" and x["section"] != "H"}),
          ["f88r.26", "f99v.10"])
    check("A12_no_ordinary_shape_triplet_in_aligned_P0",
          any(x["category"] == "ordinary" and x["view"] == "both" for x in controls), False)
    check("A7_local_overlaps",
          sorted({(x["locus"], x["joined"], x["outside_other"]) for x in controls
                  if x["shared_local"] and x["status"] != "concordant"}),
          [("f101r.2", "rorol", 1), ("f111v.18", "olr", 2), ("f26r.9", "sdydy", 0)])
    check("A8_main_sheet_matched_controls",
          [[x["matched"], x["controls"]] for x in tests
           if x["rule"] == "sheet" and x["subset"] == "all"], [[3, 6], [0, 0]])
    check("A9_sor_matches",
          sorted({x["locus"] for x in matches if x["parts"] == "s+or" and x["cuts"] == "."}),
          ["f51r.15", "f54r.3", "f96r.4"])
    check("A10_sokol_prefix",
          sorted({x["locus"] for x in matches if x["target"] == "sokol" and x["kind"] == "prefix"}),
          ["f88r.26", "f99v.10"])
    check("A11_herb_matches_prose_H",
          [({k: v for k, v in info.items() if k != "section"}, f, c) for info, f, c in aligned
           if info["section"] == "H"]
          == [({k: v for k, v in info.items() if k != "section"}, f, c) for info, f, c in herb],
          True)

    # --- C. post-hoc stop inventory and complete-series lengths ---
    complete = [r for r in ok_gaps if r["whole"]]
    check("C3_ext_max_signs_twice", max(lengths2), 9)
    over = [r for r in complete if r["length"] > 9]
    at9 = [r for r in complete if r["length"] == 9]
    check("C3_complete_over_cap", len(over), 15)
    check("C3_complete_at_9", len(at9), 3)
    check("C3_complete_any_external", any(r["outside"] for r in complete), False)
    complete_in_hits = [r["joined"] for r in complete if r["joined"] in hits]
    check("C3_complete_in_concordant_prose_groups", sorted(complete_in_hits), [])

    subwindows = []
    for locus in ("f26r.8", "f36r.5"):
        line = next(l for l in herb if l[0]["locus"] == locus)
        for start, end in runs(line[2]):
            for n in range(2, end - start + 1):
                for i in range(start, end - n + 1):
                    r = span(line, i, i + n, ext)
                    subwindows.append(dict(locus=locus, run_start=start + 1,
                                           run_end=end, slot=r["slot"], n=r["n"],
                                           whole=r["whole"], status=r["status"],
                                           parts=r["parts"], shape=r["shape"],
                                           joined=r["joined"], outside=r["outside"],
                                           sheets=r["sheets"]))
    attested_sub = [r for r in subwindows if r["status"] == "ok" and r["outside"]]
    check("C2_attested_subwindows_are_partial",
          all(not r["whole"] for r in attested_sub), True)

    OUT.mkdir(parents=True, exist_ok=True)
    save(OUT / "windows.csv", gaps)
    save(OUT / "spaces.csv", ordinary)
    save(OUT / "comparisons.csv", tests)
    save(OUT / "s.csv", s)
    save(OUT / "shapes.csv", controls)
    save(OUT / "traces.csv", matches)
    save(OUT / "subwindows_f26r8_f36r5.csv", subwindows)
    summary = dict(
        checks=checks,
        all_pass=all(v["pass_"] for v in checks.values()),
        aligned_P0=len(aligned), aligned_H=len(herb),
        excluded_sheets=sorted(hsheets),
        ext_types=len(ext),
        ext_types_two=sum(len(v) >= 2 for v in ext.values()),
        ext_max_signs=max(lengths) if lengths else 0,
        ext_max_signs_twice=max(lengths2) if lengths2 else 0,
        ordinary_H=dict(Counter(r["n"] for r in ordinary)),
        attested_subwindows=attested_sub,
        complete_series=[{k: r[k] for k in ("locus", "slot", "end", "parts", "shape",
                                           "joined", "length", "outside")}
                         for r in complete],
    )
    (OUT / "inventory.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2,
                                                   sort_keys=True) + "\n", encoding="utf8")
    failed = [k for k, v in checks.items() if not v["pass_"]]
    print(json.dumps(dict(checks=len(checks), failed=failed,
                          all_pass=summary["all_pass"]), ensure_ascii=False))
    for k, v in checks.items():
        print(("PASS" if v["pass_"] else "FAIL"), k, json.dumps(v["observed"])[:150])


if __name__ == "__main__":
    main()
