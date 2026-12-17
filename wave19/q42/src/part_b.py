#!/usr/bin/env python3
"""Q42 part B: can the four published partial keys predict a passage
without choosing anagrams?  Pre-registered in ../PRE-REGISTRATION.md.

Data: data/voynich.now (Currier), data/keys.csv, data/wlc_lexicon.json.
Output: data/part_b_results.json
"""
import itertools
import json
import random
import re
from collections import Counter
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
DATA = HOME / "data"
FINAL = str.maketrans("ךםןףץ", "כמנפצ")

def parse_lines(path, folio, first=1, last=10**9):
    lines = {}
    for raw in path.read_text("latin1").splitlines():
        m = re.match(r"<%s\.(\d+)>\s+(.*)$" % re.escape(folio), raw)
        if not m:
            continue
        i = int(m[1])
        if not (first <= i <= last):
            continue
        text = re.sub(r"\{.*?\}", "", m[2]).strip()
        lines[i] = [w.rstrip("-#") for w in re.split(r"[.,]", text) if w]
    return [lines[i] for i in sorted(lines)]

def clean_word(w):
    """Return (signs, uncertain)."""
    w = w.rstrip("-#")
    if re.fullmatch(r"[A-Z0-9]+", w):
        return w, False
    return w, True

def load_keys():
    sol = {}
    for row in (DATA / "keys.csv").read_text().splitlines()[1:]:
        f = row.split(",")
        sol.setdefault(int(f[2]), {})[f[3]] = f[4]
    return [sol[i] for i in sorted(sol)]

def load_lexicon():
    books = json.loads((DATA / "wlc_lexicon.json").read_text())
    hold = {"Ps", "Isa", "Jer", "Ezek", "Job"}
    def words(filter_fn):
        for b, verses in books.items():
            if not filter_fn(b):
                continue
            for ws in verses.values():
                yield from ws
    def build(filter_fn):
        w27 = set(words(filter_fn))
        w22 = {w.translate(FINAL) for w in w27}
        def bagdex(ws):
            d = {}
            for w in ws:
                d.setdefault("".join(sorted(w)), set()).add(w)
            return d
        return (w27, w22), (bagdex(w27), bagdex(w22))
    return {"primary": build(lambda b: b not in hold), "all": build(lambda b: True)}

def groups_of(lines, key_signs, example_bags):
    seen = set(example_bags)
    out = []
    for line in lines:
        for raw in line:
            w, unc = clean_word(raw)
            if unc:
                continue
            bag = frozenset(Counter(w).items())
            if bag in seen:
                continue
            seen.add(bag)
            out.append({"word": w, "bag": bag})
    return out

def stats(groups, keys, lex27, lex22, bag27d, bag22d):
    determined = forced = exact27 = exact22 = bag27 = bag22 = 0
    hits = []
    for g in groups:
        if not all(c in keys[0] for c in g["word"]):
            continue
        strings = [ "".join(k[c] for c in g["word"]) for k in keys ]
        determined += 1
        same_exact = len(set(strings)) == 1
        same_bag = len({ "".join(sorted(s)) for s in strings }) == 1
        if same_bag:
            forced += 1
            bag = "".join(sorted(strings[0]))
            if bag in bag27d: bag27 += 1
            if bag in bag22d: bag22 += 1
        if same_exact:
            s = strings[0]
            if s in lex27:
                exact27 += 1
                hits.append({"word": g["word"], "string": s, "conv": 27})
            if s in lex22:
                exact22 += 1
                if s not in lex27:
                    hits.append({"word": g["word"], "string": s, "conv": 22})
    return {"determined": determined, "forced": forced, "E27": exact27, "E22": exact22, "B27": bag27, "B22": bag22, "hits": hits}

def main():
    random.seed(42017)
    res = {}
    lines = parse_lines(DATA / "voynich.now", "f1r", 1, 28)
    vms_line = lines[0]
    res["f1r1_vms"] = vms_line
    res["f1r1_matches_paper"] = vms_line == "VAS92 9FAE AR APAM ZOE ZOR9 QOR92 9 FOR ZOE89".split()
    keys = load_keys()
    res["keys"] = keys
    lex = load_lexicon()
    example_bags = [frozenset(Counter(w).items()) for w in vms_line]
    groups = groups_of(lines[1:], set(keys[0]), example_bags)
    res["n_first_occurrence_groups"] = len(groups)
    res["n_unknown_sign_groups"] = sum(1 for g in groups if not all(c in keys[0] for c in g["word"]))

    obs = stats(groups, keys, lex["primary"][0][0], lex["primary"][0][1], lex["primary"][1][0], lex["primary"][1][1])
    res["observed_primary"] = {k: v for k, v in obs.items() if k != "hits"}
    res["observed_hits"] = obs["hits"]

    # permutation null: one permutation of the 14 values applied to all four keys
    values = list(keys[0].values())
    perm_stats = []
    for _ in range(999):
        pi = values[:]
        random.shuffle(pi)
        mp = dict(zip(values, pi))
        pkeys = [{c: mp[v] for c, v in k.items()} for k in keys]
        s = stats(groups, pkeys, lex["primary"][0][0], lex["primary"][0][1], lex["primary"][1][0], lex["primary"][1][1])
        perm_stats.append((s["E27"], s["E22"], s["B27"], s["B22"]))
    for name, idx, o in (("E27", 0, obs["E27"]), ("E22", 1, obs["E22"]), ("B27", 2, obs["B27"]), ("B22", 3, obs["B22"])):
        ge = sum(1 for p in perm_stats if p[idx] >= o)
        res[f"perm_{name}"] = {"observed": o, "p_one_sided": (1 + ge) / 1000,
                               "null_median": sorted(p[idx] for p in perm_stats)[499],
                               "null_max": max(p[idx] for p in perm_stats)}

    # sensitivity: each solution alone
    per = []
    for si, k in enumerate(keys, 1):
        s = stats(groups, [k], lex["primary"][0][0], lex["primary"][0][1], lex["primary"][1][0], lex["primary"][1][1])
        per.append({"solution": si, **{x: s[x] for x in ("forced", "E27", "E22", "B27", "B22")}})
    res["per_solution_primary"] = per
    # all-39-books sensitivity for the observed key set
    s = stats(groups, keys, lex["all"][0][0], lex["all"][0][1], lex["all"][1][0], lex["all"][1][1])
    res["observed_all_books"] = {k: s[k] for k in ("forced", "E27", "E22", "B27", "B22")}

    # C1 positive control: WLC words over the 14 key letters, encrypted with the inverse key
    letters = sorted(set(keys[0].values()))
    inv = {v: c for c, v in keys[0].items()}
    sample = []
    for verses in json.loads((DATA / "wlc_lexicon.json").read_text()).values():
        for ws in verses.values():
            for w in ws:
                if len(w) >= 2 and set(w) <= set(letters):
                    sample.append(w)
    random.shuffle(sample)
    sample = sample[:500]
    ok = tot = 0
    for w in sample:
        enc = "".join(inv[ch] for ch in w)
        dec = "".join(keys[0][c] for c in enc)
        tot += 1
        ok += dec == w
    res["C1_positive_control"] = {"words": tot, "exact_recovered": ok, "rate": ok / tot}

    # C2 first line exact vs published words
    seq2018 = "המצות ועשה לה הכהן איש אליו לביתו ו עלי אנשיו".split()
    seq2016_het = "המצות ועשה לה הכהן איש אליו לביחו ו עלי אנשיו".split()
    def line_test(seq):
        out = []
        for k in keys:
            ex = bg = det = 0
            for vw, he in zip(vms_line, seq):
                vw = vw.rstrip("-#")
                if all(c in k for c in vw):
                    det += 1
                    s = "".join(k[c] for c in vw)
                    if s == he: ex += 1
                    if sorted(s) == sorted(he): bg += 1
            out.append({"exact": ex, "bag": bg, "determined": det})
        return out
    res["C2_alignment_A_2018"] = line_test(seq2018)
    res["C2_alignment_B_2016het"] = line_test(seq2016_het)
    res["C3_alignment_reverse_2018"] = line_test(list(reversed(seq2018)))

    # anagram multiplicity of the published words under the 34-book lexicon
    lex27 = lex["primary"][0][0]
    mult = []
    for he in seq2018:
        perms = {"".join(p) for p in itertools.permutations(he)}
        mult.append({"word": he, "lexicon_anagrams": sorted(perms & lex27)})
    res["published_word_anagram_multiplicity"] = mult

    # C4 transport pages (diagnostic)
    transport = {}
    for folio, last in (("f1v", 10), ("f75r", 10**9)):
        ls = parse_lines(DATA / "voynich.now", folio, 1, last)
        gs = groups_of(ls, set(keys[0]), example_bags)
        transport[folio] = {"groups": len(gs)}
        for si, k in enumerate(keys, 1):
            s = stats(gs, [k], lex["primary"][0][0], lex["primary"][0][1], lex["primary"][1][0], lex["primary"][1][1])
            transport[folio][f"sol{si}"] = {x: s[x] for x in ("forced", "E27", "B27")}
    res["C4_transport"] = transport

    (DATA / "part_b_results.json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(json.dumps(res, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
