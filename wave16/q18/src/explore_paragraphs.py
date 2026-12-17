import sys, json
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
            lines.append({
                "page": page, "lineno": lineno, "meta": rec["meta"],
                "tokens": toks,
                "width": sum(len(t) for t in toks) + (len(toks) - 1),
                "pstart": "<%>" in raw, "pend": "<$>" in raw,
                "ptype": rec["meta"][1:],
            })
    return lines

for fname, name in [("ZL3b-n.txt", "ZL"), ("IT2a-n.txt", "IT")]:
    lines = load(CORP / fname, name)
    n = len(lines)
    n_start = sum(1 for l in lines if l["pstart"])
    n_end = sum(1 for l in lines if l["pend"])
    both = sum(1 for l in lines if l["pstart"] and l["pend"])
    p0 = sum(1 for l in lines if l["ptype"] == "P0")
    # starts preceded on same page by an immediately previous prose line with pend
    followed = 0
    for i, l in enumerate(lines):
        if not l["pstart"]:
            continue
        if i == 0:
            continue
        prev = lines[i-1]
        if prev["page"] == l["page"] and prev["lineno"] == l["lineno"] - 1 and prev["pend"]:
            followed += 1
    # page count
    pages = sorted({l["page"] for l in lines})
    print(name, "prose lines", n, "P0", p0, "pstart", n_start, "pend", n_end, "both", both,
          "starts with same-page prev-end", followed, "pages", len(pages))
    # width stats
    import statistics
    ws = [l["width"] for l in lines]
    print("  width mean/median/min/max", round(statistics.mean(ws),2), statistics.median(ws), min(ws), max(ws))
    # check any line with pstart and pend and tokens after end mark
    print("  example start lines with prev end:")
    c = 0
    for i, l in enumerate(lines):
        if l["pstart"] and i>0 and lines[i-1]["page"]==l["page"] and lines[i-1]["lineno"]==l["lineno"]-1 and lines[i-1]["pend"]:
            print("   ", lines[i-1]["page"], lines[i-1]["lineno"], "w=", lines[i-1]["width"], "->", l["page"], l["lineno"], " ".join(l["tokens"])[:60])
            c += 1
            if c >= 5:
                break
