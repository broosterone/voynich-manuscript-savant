import sys, re, statistics
from pathlib import Path
from collections import Counter
sys.path.insert(0, str(Path(__file__).parent))
from ivtff import parse_file

CORP = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
CLEAN = re.compile(r"^[a-z]+$")
GAL = set("ktpf")

def is_prose(meta):
    return len(meta) >= 2 and meta[0] in "@+*=~&" and meta[1] == "P"

def load(path, name):
    parsed = parse_file(str(path), name)
    lines = []
    for page in parsed["page_order"]:
        recs = parsed["pages"][page]["lines"]
        for lineno in sorted(recs):
            rec = recs[lineno]
            if not is_prose(rec["meta"]) or rec["meta"][1:] != "P0":
                continue
            toks = [t.lower() for t in rec["tokens"]]
            if not toks:
                continue
            raw = rec["raw"]
            lines.append({"page": page, "lineno": lineno, "tokens": toks,
                          "width": sum(len(t) for t in toks) + (len(toks) - 1),
                          "pstart": "<%>" in raw, "pend": "<$>" in raw})
    return lines

def sites_of(tokens):
    out = []
    off = 0
    for ti, tok in enumerate(tokens):
        if ti > 0 and CLEAN.match(tok):
            positions = []
            for ci, ch in enumerate(tok):
                if ch in GAL:
                    if ci > 0 and tok[ci-1] == "c" and ci + 1 < len(tok) and tok[ci+1] == "h":
                        continue
                    positions.append((ci, ch))
            if len(positions) == 1:
                ci, ch = positions[0]
                out.append((ti, ch, off + ci + 0.5))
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
    pairs = [(p, l) for p, l in pairs if p["page"].split(".")[0] != "f115r" and l["page"].split(".")[0] != "f115r"]
    sites = []
    for prev, l in pairs:
        for (ti, g, c) in sites_of(l["tokens"]):
            sites.append((g, c - prev["width"]))
    print(name, "pairs", len(pairs), "sites", len(sites), Counter(g for g, d in sites))
    for lo, hi in [(-10**9, -1), (-1, 1), (1, 10**9)]:
        sub = [(g, d) for g, d in sites if lo <= d < hi]
        c = Counter(g for g, d in sub)
        n = sum(c.values())
        print(f"  zone {lo:>3}..{hi:<3} n={n} pf={c['p']+c['f']} ({100*(c['p']+c['f'])/max(n,1):.1f}%) {dict(c)}")
    # overall p/f among ktpf in all P0 lines for comparison
    allc = Counter()
    for l in lines:
        for (ti, g, c) in sites_of(l["tokens"]):
            allc[g] += 1
    n = sum(allc.values())
    print("  all P0 lines sites", n, "pf share", round((allc['p']+allc['f'])/n, 3), dict(allc))
