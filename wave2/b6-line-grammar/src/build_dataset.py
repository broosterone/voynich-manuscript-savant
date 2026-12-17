"""Build per-line token datasets for B6 from the shared IVTFF files.

Reads ZL3b-n.txt and IT2a-n.txt (read-only) and writes JSONL line records:
page, line, locus, meta, marker, lang (Currier $P), tokens.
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
        for lineno in sorted(parsed["pages"][page]["lines"]):
            rec = parsed["pages"][page]["lines"][lineno]
            if not is_prose(rec["meta"]):
                continue
            recs.append({
                "page": page,
                "line": lineno,
                "locus": rec["locus"],
                "meta": rec["meta"],
                "marker": rec["meta"][0],
                "lang": lang,
                "tokens": rec["tokens"],
            })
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
        print(f"{name}: {len(recs)} P lines ({n_short} with n<5)")


if __name__ == "__main__":
    main()
