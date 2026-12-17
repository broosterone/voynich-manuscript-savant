"""Build per-line token datasets for Q33 from the shared IVTFF files.

Reads ZL3b-n.txt and IT2a-n.txt read-only and writes JSONL line records:
page, line, locus, meta, marker, tokens, has_start, has_end, in_span, para_id,
para_final. Paragraph spans follow the <%> ... <$> pairs (B7 rule).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff import parse_file

SHARED = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
OUT = Path(__file__).resolve().parents[1] / "data"


def is_prose(meta):
    """Paragraph-type line: marker @ + = * & followed by P (paragraph)."""
    return len(meta) >= 2 and meta[0] in "@+*=~&" and meta[1] == "P"


def build(path, name):
    parsed = parse_file(path, name)
    recs = []
    for page in parsed["page_order"]:
        lang = parsed["pages"][page]["header"].get("L", "?")
        open_para = False
        para_id = 0
        for lineno in sorted(parsed["pages"][page]["lines"]):
            rec = parsed["pages"][page]["lines"][lineno]
            if not is_prose(rec["meta"]):
                continue
            marks = rec.get("paragraphs", [])
            has_start = any(k == "start" for k, _ in marks)
            has_end = any(k == "end" for k, _ in marks)
            if has_start:
                open_para = True
                para_id += 1
            in_span = open_para or has_start
            recs.append({
                "page": page,
                "line": lineno,
                "locus": rec["locus"],
                "meta": rec["meta"],
                "marker": rec["meta"][0],
                "lang": lang,
                "tokens": rec["tokens"],
                "has_start": has_start,
                "has_end": has_end,
                "in_span": bool(in_span),
                "para_id": para_id if in_span else None,
                "para_final": bool(has_end),
            })
            if has_end:
                open_para = False
    # mark the last P line of each span as paragraph-final if <$> fell on a
    # non-P line: walk each page backwards
    by_page = {}
    for r in recs:
        by_page.setdefault(r["page"], []).append(r)
    for page, rs in by_page.items():
        pending_end = False
        for r in reversed(rs):
            if r["has_end"]:
                pending_end = True
            if pending_end:
                r["para_final"] = True
                pending_end = False
    return recs


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for fn, name, out in [("ZL3b-n.txt", "ZL", "lines_zl.jsonl"),
                          ("IT2a-n.txt", "IT", "lines_it.jsonl")]:
        recs = build(SHARED / fn, name)
        with open(OUT / out, "w", encoding="utf-8") as fh:
            for r in recs:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        n_short = sum(1 for r in recs if len(r["tokens"]) < 5)
        n_span = sum(1 for r in recs if r["in_span"])
        n_pf = sum(1 for r in recs if r["para_final"])
        print(f"{name}: {len(recs)} P lines ({n_short} with n<5), "
              f"{n_span} in spans, {n_pf} paragraph-final")


if __name__ == "__main__":
    main()
