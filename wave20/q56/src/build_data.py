"""Build Q56 line data from the shared IVTFF files (read-only copies in data/).

Writes data/lines.jsonl with one record per paragraph-type line:
  corpus, page, line, marker, quire, units (clean EVA string), tokens_clean
Page order is recorded in data/pages.json.
"""
import json
import re
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff import parse_file

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
CLEAN = re.compile(r"^[a-z]{1,20}$")


def build(fn, corpus):
    parsed = parse_file(DATA / fn, corpus)
    recs = []
    pages = []
    for page in parsed["page_order"]:
        info = parsed["pages"][page]
        quire = info["header"].get("Q", "?")
        page_recs = []
        for lineno in sorted(info["lines"]):
            rec = info["lines"][lineno]
            meta = rec["meta"]
            if not (len(meta) >= 2 and meta[0] in "@+*=~&" and meta[1] == "P"):
                continue
            toks = [t for t in rec["tokens"] if CLEAN.match(t)]
            if len(toks) < 2:
                continue
            page_recs.append({
                "corpus": corpus, "page": page, "line": lineno,
                "marker": meta[0], "quire": quire,
                "units": "".join(toks), "ntok": len(toks),
            })
        if page_recs:
            pages.append(page)
            recs.extend(page_recs)
    return recs, pages


def main():
    out = []
    page_map = {}
    for fn, corpus in [("ZL3b-n.txt", "ZL"), ("IT2a-n.txt", "IT")]:
        recs, pages = build(fn, corpus)
        out.extend(recs)
        page_map[corpus] = pages
    with open(DATA / "lines.jsonl", "w", encoding="utf-8") as fh:
        for r in out:
            fh.write(json.dumps(r) + "\n")
    with open(DATA / "pages.json", "w", encoding="utf-8") as fh:
        json.dump(page_map, fh, indent=1)
    for corpus in ("ZL", "IT"):
        rs = [r for r in out if r["corpus"] == corpus]
        print(corpus, len(rs), "lines,", len(page_map[corpus]), "pages,",
              sum(len(r["units"]) for r in rs), "units")


if __name__ == "__main__":
    main()
