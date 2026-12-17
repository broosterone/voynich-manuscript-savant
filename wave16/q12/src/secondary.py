#!/usr/bin/env python3
"""Q12 descriptive secondary analyses 5 (descenders) and 6 (gap-to-gap)."""
import collections, csv, json, sys
sys.path.insert(0, "src")
import q12lib as Q

lines = Q.load_lines()
tall = Q.load_tall_letters()

# descender letters (EVA y, p, q) with boxes, by line
desc = collections.defaultdict(list)
with open(Q.MAPDIR + "/letters.tsv", encoding="utf-8") as fh:
    for row in csv.DictReader(fh, delimiter="\t"):
        if row["eva"] in ("y", "p", "q"):
            parts = row["word_id"].split(".")
            desc[(parts[0], int(parts[-2]))].append((int(row["x0"]), int(row["x1"])))

def desc_at(line, x, band=10):
    if line is None:
        return None
    boxes = desc.get((line.page, line.num), [])
    return any(not (b < x - band or a > x + band) for a, b in boxes)

sites = []
for tl in tall:
    L = lines.get((tl["page"], tl["line"]))
    if not Q.is_prose(L) or L.marker != "+":
        continue
    up = Q.paragraph_neighbour(lines, L, -1)
    dn = Q.paragraph_neighbour(lines, L, +1)
    if not (Q.is_prose(up) and Q.is_prose(dn)):
        continue
    x = 0.5 * (tl["x0"] + tl["x1"])
    ru = Q.documented_run(up, x, image=tl["image"])
    if ru is None: continue
    rd = Q.documented_run(dn, x, image=tl["image"])
    if rd is None: continue
    pa = Q.precision(up, x, image=tl["image"]); pb = Q.precision(dn, x, image=tl["image"])
    sites.append({"page": tl["page"], "x": x, "D": pa - pb,
                  "b_up": Q.blank_presence(ru, x), "b_dn": Q.blank_presence(rd, x),
                  "base_up": 0.5 * (Q.blank_presence(ru, x - 45) + Q.blank_presence(ru, x + 45)),
                  "base_dn": 0.5 * (Q.blank_presence(rd, x - 45) + Q.blank_presence(rd, x + 45)),
                  "desc_up": desc_at(up, x), "desc_dn": desc_at(dn, x)})

out = {}
for key in ("desc_up", "desc_dn"):
    for val in (True, False):
        ss = [s["D"] for s in sites if s[key] == val]
        out["%s=%s" % (key, val)] = {"n": len(ss), "mean_D": sum(ss) / len(ss) if ss else None}

# gap-to-gap: blank centres of L vs nearest blank centre above/below
gg = []
for (page, ln), L in lines.items():
    runs = Q.runs_of(L.words)
    run = max(runs, key=len) if runs else None
    if run is None or len(run) < 3:
        continue
    up = lines.get((page, ln - 1)); dn = lines.get((page, ln + 1))
    if not (Q.is_prose(up) and Q.is_prose(dn)):
        continue
    up_runs = Q.runs_of(up.words); dn_runs = Q.runs_of(dn.words)
    up_run = max(up_runs, key=len) if up_runs else None
    dn_run = max(dn_runs, key=len) if dn_runs else None
    if not up_run or not dn_run:
        continue
    def centres(r):
        return [0.5 * (a["ink"][2] + b["ink"][0]) for a, b in zip(r, r[1:]) if b["ink"][0] > a["ink"][2] + 1]
    cu, cd, cl = centres(up_run), centres(dn_run), centres(run)
    if not cu or not cd or not cl:
        continue
    for g in cl:
        da = min(abs(g - c) for c in cu)
        db = min(abs(g - c) for c in cd)
        gg.append({"page": page, "d_above": da, "d_below": db})

out["gap_to_gap"] = {
    "n": len(gg),
    "mean_d_above": sum(g["d_above"] for g in gg) / len(gg),
    "mean_d_below": sum(g["d_below"] for g in gg) / len(gg),
    "mean_diff_above_minus_below": sum(g["d_above"] - g["d_below"] for g in gg) / len(gg),
}

# distance control for the gap-to-gap descriptive: same computation at d = 2, 3
def gapgap_at(d):
    rows = []
    for (page, ln), L in lines.items():
        runs = Q.runs_of(L.words); run = max(runs, key=len) if runs else None
        if run is None or len(run) < 3: continue
        up = lines.get((page, ln - d)); dn = lines.get((page, ln + d))
        if not (Q.is_prose(up) and Q.is_prose(dn)): continue
        ur = max(Q.runs_of(up.words), key=len); dr = max(Q.runs_of(dn.words), key=len)
        def centres(r):
            return [0.5 * (a["ink"][2] + b["ink"][0]) for a, b in zip(r, r[1:]) if b["ink"][0] > a["ink"][2] + 1]
        cu, cd, cl = centres(ur), centres(dr), centres(run)
        if not cu or not cd or not cl: continue
        for g in cl:
            rows.append(min(abs(g - c) for c in cu) - min(abs(g - c) for c in cd))
    return {"d": d, "n": len(rows), "mean_diff": sum(rows) / len(rows) if rows else None}
out["gap_to_gap_distance_control"] = [gapgap_at(d) for d in (1, 2, 3)]
# descriptive: tall letters over a clear blank above vs below
# the motivating 78v.26 site: D and its rank among all sites
mot = [s for s in sites if s["page"] == "f78v" and abs(s["x"] - 2263.0) < 0.01]
if mot:
    m = mot[0]
    out["motivating_78v26"] = {
        "n_sites": len(sites), "D": m["D"], "b_up": m["b_up"], "b_dn": m["b_dn"],
        "rank_abs_D_desc": sum(1 for s in sites if abs(s["D"]) >= abs(m["D"])),
        "percentile": sum(1 for s in sites if abs(s["D"]) < abs(m["D"])) / len(sites),
    }
out["means"] = {
    "b_up": sum(s["b_up"] for s in sites) / len(sites),
    "base_up": sum(s["base_up"] for s in sites) / len(sites),
    "b_dn": sum(s["b_dn"] for s in sites) / len(sites),
    "base_dn": sum(s["base_dn"] for s in sites) / len(sites),
}
out["clear_blank"] = {
    "n": len(sites),
    "frac_above_ge_0.8": sum(1 for s in sites if s["b_up"] >= 0.8) / len(sites),
    "frac_below_ge_0.8": sum(1 for s in sites if s["b_dn"] >= 0.8) / len(sites),
    "frac_above_gt_below": sum(1 for s in sites if s["b_up"] > s["b_dn"]) / len(sites),
}
json.dump(out, open("data/secondary.json", "w"), indent=1)
print(json.dumps(out, indent=1))
