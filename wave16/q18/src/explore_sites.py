import sys, statistics
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ivtff import parse_file

CORP = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")

def is_prose(meta):
    return len(meta) >= 2 and meta[0] in "@+*=~&" and meta[1] == "P"

def load(path, name):
    parsed = parse_file(str(path), name)
    lines = []
    for page in parsed["page_order"]:
        recs = parsed["pages"][page]["lines"]
        for lineno in sorted(recs):
            rec = recs[lineno]
            if not is_prose(rec["meta"]):
                continue
            toks = [t.lower() for t in rec["tokens"]]
            if not toks:
                continue
            raw = rec["raw"]
            lines.append({"page": page, "lineno": lineno, "meta": rec["meta"], "tokens": toks,
                          "width": sum(len(t) for t in toks) + (len(toks) - 1),
                          "pstart": "<%>" in raw, "pend": "<$>" in raw})
    return lines

GAL = set("ktpf")

def gallows_sites(line):
    """Yield (token_index, char_index, glyph, offset_center) for standalone k t p f."""
    out = []
    off = 0
    for ti, tok in enumerate(line["tokens"]):
        for ci, ch in enumerate(tok):
            if ch in GAL:
                # exclude ckh cth cph cfh: preceded by c and followed by h
                if ci > 0 and tok[ci-1] == "c" and ci + 1 < len(tok) and tok[ci+1] == "h":
                    continue
                out.append((ti, ci, ch, off + ci + 0.5))
        off += len(tok) + 1
    return out

for fname, name in [("ZL3b-n.txt", "ZL"), ("IT2a-n.txt", "IT")]:
    lines = load(CORP / fname, name)
    pairs = []
    for i, l in enumerate(lines):
        if not l["pstart"] or i == 0:
            continue
        prev = lines[i-1]
        if prev["page"] == l["page"] and prev["lineno"] == l["lineno"] - 1 and prev["pend"]:
            pairs.append((prev, l))
    sites = []
    for prev, l in pairs:
        E = prev["width"]
        for (ti, ci, g, c) in gallows_sites(l):
            if ti == 0:
                continue
            sites.append({"page": l["page"], "E": E, "g": g, "c": c, "d": c - E, "ti": ti})
    from collections import Counter
    print(name, "pairs", len(pairs), "sites", len(sites), Counter(s["g"] for s in sites))
    for zone, lo, hi in [("under", -10**9, -2), ("mid", -2, 2), ("after", 2, 10**9)]:
        sub = [s for s in sites if lo <= s["d"] < hi]
        c = Counter(s["g"] for s in sub)
        n = sum(c.values())
        pf = c["p"] + c["f"]
        print(f"  {zone:6s} n={n:5d} p+f={pf:4d} ({100*pf/n if n else 0:5.1f}%) k={c['k']} t={c['t']} p={c['p']} f={c['f']}")
    ds = [s["d"] for s in sites]
    print("  d quantiles", [round(statistics.quantiles(ds, n=10)[i],1) for i in range(9)])
    # per-line gallows count
    from collections import defaultdict
    per = defaultdict(list)
    for s in sites:
        per[(s["page"], s["E"])].append(s)
    print("  lines with sites", len(per), "mean sites/line", round(len(sites)/max(1,len(per)),2))
