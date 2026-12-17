import sys, statistics
from pathlib import Path
from collections import Counter, defaultdict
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

for fname, name in [("ZL3b-n.txt", "ZL"), ("IT2a-n.txt", "IT")]:
    lines = load(CORP / fname, name)
    print(name, Counter(l["meta"][1:] for l in lines).most_common(10))
    p0 = [l for l in lines if l["meta"][1:] == "P0"]
    print(" P0 lines", len(p0), "pstart", sum(l["pstart"] for l in p0), "pend", sum(l["pend"] for l in p0))
    pairs = []
    for i, l in enumerate(p0):
        if not l["pstart"] or i == 0:
            continue
        prev = p0[i-1]
        if prev["page"] == l["page"] and prev["lineno"] == l["lineno"] - 1 and prev["pend"]:
            pairs.append((prev, l))
    print(" P0 pairs", len(pairs))
    # quire 20 folios 103-116: parse page number
    import re
    def folio(page):
        m = re.match(r"f(\d+)", page)
        return int(m.group(1)) if m else None
    q20 = [(p, l) for p, l in pairs if folio(p["page"]) and 103 <= folio(p["page"]) <= 116]
    print(" quire-20 pairs", len(q20), "pages", sorted({p["page"] for p, l in q20}))
    # lines with both marks
    both = [l for l in p0 if l["pstart"] and l["pend"]]
    print(" P0 both marks", len(both), [(l["page"], l["lineno"]) for l in both[:8]])
    # previous line with tokens after end mark?
    after_end = 0
    for prev, l in pairs:
        # count tokens after <$>: approximate by checking raw
        raw = ""
    # widths of prev lines in pairs
    ws = [p["width"] for p, l in pairs]
    print(" prev width mean/median/min/max", round(statistics.mean(ws),1), statistics.median(ws), min(ws), max(ws))
