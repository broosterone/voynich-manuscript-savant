"""E4b - Character determinism: which EVA characters are dependent components of larger units?

Calibration: in Latin, q is (almost) always followed by u; a well-powered method
must flag it. Applied to ZL and IT inside words.
"""
import json, math, sys
from collections import Counter

sys.path.insert(0, "src")
from ivtff import parse_file

SHARED = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
RAW = json.load(open("/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave3/c4-battery/data/corpora_full.json"))

def flatten(v):
    out = []
    for x in v:
        if isinstance(x, list):
            out.extend(flatten(x))
        else:
            out.append(x)
    return out

def entropy(counter):
    tot = sum(counter.values())
    return -sum((n / tot) * math.log2(n / tot) for n in counter.values()) if tot else 0.0

def char_determinism(token_lines, label):
    nxt = {}
    prv = {}
    for toks in token_lines:
        for w in toks:
            for a, b in zip(w, w[1:]):
                nxt.setdefault(a, Counter())[b] += 1
                prv.setdefault(b, Counter())[a] += 1
    chars = sorted(set(nxt) | set(prv))
    rows = []
    for c in chars:
        hn = entropy(nxt.get(c, Counter()))
        hp = entropy(prv.get(c, Counter()))
        rows.append({"char": c, "n": sum(nxt.get(c, Counter()).values()),
                     "H_next": round(hn, 3), "H_prev": round(hp, 3),
                     "next_top": nxt.get(c, Counter()).most_common(3),
                     "prev_top": prv.get(c, Counter()).most_common(3)})
    return {"label": label, "chars": len(chars),
            "deterministic_next": [r["char"] for r in rows if r["n"] >= 20 and r["H_next"] == 0],
            "deterministic_prev": [r["char"] for r in rows if r["n"] >= 20 and r["H_prev"] == 0],
            "low_entropy_next": sorted([(r["char"], r["H_next"], r["n"]) for r in rows if r["n"] >= 20], key=lambda t: t[1])[:8],
            "rows": rows}

zl = parse_file(SHARED + "/ZL3b-n.txt", "ZL")["pages"]
it = parse_file(SHARED + "/IT2a-n.txt", "IT")["pages"]
def to_lines(pages):
    return [rec["tokens"] for p in pages.values() for rec in p["lines"].values()]

res = {}
res["ZL"] = char_determinism(to_lines(zl), "ZL")
res["IT"] = char_determinism(to_lines(it), "IT")
# Latin control: split the flat token list into lines of 8 tokens (line structure irrelevant here)
lat = flatten(RAW["LATIN"])
res["LATIN"] = char_determinism([lat[i:i + 8] for i in range(0, len(lat), 8)], "LATIN")
ita = flatten(RAW["ITALIAN"])[:40000]
res["ITALIAN"] = char_determinism([ita[i:i + 8] for i in range(0, len(ita), 8)], "ITALIAN")

# separator inventory of the two witnesses
sep = {}
for name, pages in [("ZL", zl), ("IT", it)]:
    c = Counter()
    for p in pages.values():
        for rec in p["lines"].values():
            c.update(rec["seps"])
    sep[name] = dict(c)
res["separator_inventory"] = sep

for k in ["ZL", "IT", "LATIN", "ITALIAN"]:
    res[k].pop("rows")  # keep summary only in printout
print(json.dumps(res, indent=1))
json.dump(res, open("data/e4b_determinism.json", "w"), indent=1)
