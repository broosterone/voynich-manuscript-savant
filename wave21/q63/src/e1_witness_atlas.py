"""E1 - Witness segmentation atlas: ZL vs IT space placement on aligned characters."""
import json, statistics, sys
from collections import Counter
from difflib import SequenceMatcher

sys.path.insert(0, "src")
from ivtff import parse_file

SHARED = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"

def lines_with_boundaries(path, name):
    parsed = parse_file(path, name, lowercase=True)
    out = {}
    for page, pdata in parsed["pages"].items():
        for lineno, rec in pdata["lines"].items():
            toks = rec["tokens"]
            chars = "".join(toks)
            bounds = {}
            pos = 0
            for i, t in enumerate(toks[:-1]):
                pos += len(t)
                sep = rec["seps"][i]
                bounds[pos] = sep
            out[(page, lineno)] = {"chars": chars, "bounds": bounds, "tokens": toks}
    return out

def align_maps(a, b):
    """Return dict a_pos -> b_pos for aligned characters (0-based), '?' run rule."""
    sm = SequenceMatcher(None, a, b, autojunk=False)
    amap = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                amap[i1 + k] = j1 + k
        elif tag == "replace":
            sa, sb = a[i1:i2], b[j1:j2]
            # '?' run rule: run of >=2 '?' matches any run; single '?' matches one char
            if set(sa) == {"?"} and set(sb) == {"?"}:
                if len(sa) >= 2 or len(sb) >= 2:
                    n = min(len(sa), len(sb))
                    for k in range(n):
                        amap[i1 + k] = j1 + k
                elif len(sa) == 1 and len(sb) == 1:
                    amap[i1] = j1
            elif set(sa) == {"?"}:
                if len(sa) >= 2:
                    for k in range(min(len(sa), len(sb))):
                        amap[i1 + k] = j1 + k
                elif len(sa) == 1 and len(sb) == 1:
                    amap[i1] = j1
            elif set(sb) == {"?"}:
                if len(sb) >= 2:
                    for k in range(min(len(sa), len(sb))):
                        amap[i1 + k] = j1 + k
                elif len(sb) == 1 and len(sa) == 1:
                    amap[i1] = j1
    return amap

def strength_class(sep):
    if sep == ".":
        return "confident"
    if sep == ",":
        return "uncertain"
    return "intrusive"  # <-> <~>

zl = lines_with_boundaries(SHARED + "/ZL3b-n.txt", "ZL")
it = lines_with_boundaries(SHARED + "/IT2a-n.txt", "IT")
shared = sorted(set(zl) & set(it))

cnt = Counter()
strength_x = Counter()  # (zl_class, it_class)
per_page = {}
identical_chars_diff_bounds = 0
identical_chars = 0
for key in shared:
    a, b = zl[key], it[key]
    amap = align_maps(a["chars"], b["chars"])
    # map ZL boundary gap g -> IT gap
    page = key[0]
    pp = per_page.setdefault(page, Counter())
    for g, zsep in a["bounds"].items():
        if g == 0:
            j = 0
        elif g >= len(a["chars"]):
            j = len(b["chars"])
        elif (g - 1) in amap and g in amap and amap[g - 1] + 1 == amap[g]:
            j = amap[g]
        else:
            cnt["unmappable_zl"] += 1
            pp["unmappable"] += 1
            continue
        zc = strength_class(zsep)
        if j in b["bounds"]:
            cnt["confirmed"] += 1
            pp["confirmed"] += 1
            strength_x[(zc, strength_class(b["bounds"][j]))] += 1
        else:
            cnt["contested"] += 1
            pp["contested"] += 1
    # IT-only boundaries
    inv = {}
    for g in a["bounds"]:
        if g in amap and (g - 1) in amap and amap[g - 1] + 1 == amap[g]:
            inv[amap[g]] = g
        elif g == 0:
            inv[0] = 0
        elif g >= len(a["chars"]):
            inv[len(b["chars"])] = g
    for j in b["bounds"]:
        if j in inv:
            continue
        cnt["it_only"] += 1
        pp["it_only"] += 1
    if a["chars"] == b["chars"]:
        identical_chars += 1
        if set(a["bounds"]) != set(b["bounds"]):
            identical_chars_diff_bounds += 1

zl_total = sum(len(zl[k]["bounds"]) for k in shared)
it_total = sum(len(it[k]["bounds"]) for k in shared)
page_rates = {p: (c["contested"] / max(1, c["confirmed"] + c["contested"])) for p, c in per_page.items()}

out = {
    "paired_lines": len(shared),
    "zl_boundaries": zl_total,
    "it_boundaries": it_total,
    "counts": dict(cnt),
    "confirmed_rate_of_zl": cnt["confirmed"] / max(1, zl_total),
    "contested_rate_of_zl": cnt["contested"] / max(1, zl_total),
    "it_only_rate_of_it": cnt["it_only"] / max(1, it_total),
    "strength_crosstab": {f"{a}|{b}": n for (a, b), n in sorted(strength_x.items())},
    "page_contested_rate": {
        "n_pages": len(page_rates),
        "min": min(page_rates.values()),
        "median": statistics.median(page_rates.values()),
        "mean": statistics.mean(page_rates.values()),
        "max": max(page_rates.values()),
    },
    "lines_identical_chars": identical_chars,
    "lines_identical_chars_different_bounds": identical_chars_diff_bounds,
    "strength_mismatch_of_confirmed": sum(n for (a, b), n in strength_x.items() if a != b),
}
print(json.dumps(out, indent=1))
json.dump(out, open("data/e1_witness_atlas.json", "w"), indent=1)
