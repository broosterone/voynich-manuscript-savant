#!/usr/bin/env python3
"""Design inputs for Q12: sample sizes only, no alignment statistic."""
import collections, json, sys
sys.path.insert(0, "src")
import q12lib as Q

lines = Q.load_lines()
tall = Q.load_tall_letters()

pages_zl_lang = {}
for raw in open(Q.ZL, encoding="utf-8"):
    if raw.startswith("<f") and ">" in raw and "$L=" in raw:
        page = raw[1:raw.index(">")].split(".")[0].split(",")[0]
        for tok in raw.split():
            if tok.startswith("$L="):
                pages_zl_lang[page] = tok[3:]

stats = collections.Counter()
sites = []
for tl in tall:
    L = lines.get((tl["page"], tl["line"]))
    if not Q.is_prose(L) or L.marker != "+":
        continue
    stats["tall_on_prose_continuation"] += 1
    up = Q.paragraph_neighbour(lines, L, -1)
    dn = Q.paragraph_neighbour(lines, L, +1)
    if not (Q.is_prose(up) and Q.is_prose(dn)):
        continue
    stats["tall_with_prose_neighbours"] += 1
    x = 0.5 * (tl["x0"] + tl["x1"])
    if Q.documented_run(up, x, image=tl["image"]) is None:
        continue
    if Q.documented_run(dn, x, image=tl["image"]) is None:
        continue
    stats["tall_both_documented"] += 1
    sites.append(tl)

print(json.dumps(stats, indent=1))
print("pages represented:", len({(s["page"]) for s in sites}))
print("trust:", collections.Counter(s["trust"] for s in sites))
print("letters:", collections.Counter(s["eva"] for s in sites))
print("language:", collections.Counter(pages_zl_lang.get(s["page"], "?") for s in sites))

# sanity: the motivating 78v case
L25 = lines.get(("f78v", 25)); L26 = lines.get(("f78v", 26)); L27 = lines.get(("f78v", 27))
x = 2263.0
for name, ln in (("f78v.25", L25), ("f78v.26", L26), ("f78v.27", L27)):
    run = Q.documented_run(ln, x, image="f78v")
    print(name, "documented" if run else "NOT documented", "blank=", None if run is None else round(Q.blank_presence(run, x), 3))
print("precision above 78v.26:", Q.precision(L25, x, image="f78v"), "below:", Q.precision(L27, x, image="f78v"))
