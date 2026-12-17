"""Build normalized per-page/per-line token datasets from the three IVTFF files.

Outputs (in ../data relative to this file's parent):
  tokens_zl.jsonl, tokens_it.jsonl, tokens_gc.jsonl
  parse_summary.json
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
SRC = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"

FILES = [
    ("ZL", "ZL3b-n.txt", True),
    ("IT", "IT2a-n.txt", True),
    ("GC", "GC2a-n.txt", False),  # v101 alphabet is case-sensitive
]


def main():
    sys.path.insert(0, HERE)
    from ivtff import parse_file

    os.makedirs(DATA, exist_ok=True)
    summary = {}
    for name, fn, lower in FILES:
        parsed = parse_file(os.path.join(SRC, fn), name, lowercase=lower)
        pages = parsed["pages"]
        n_lines = sum(len(p["lines"]) for p in pages.values())
        n_text = sum(1 for p in pages.values() for r in p["lines"].values() if r["tokens"])
        n_tokens = sum(len(r["tokens"]) for p in pages.values() for r in p["lines"].values())
        n_pages_with_text = sum(1 for p in pages.values() if p["lines"])
        # count numbered locus lines in the source for a duplicate check
        raw_loci = 0
        with open(os.path.join(SRC, fn), encoding="utf-8") as fh:
            for ln in fh:
                m = re.match(r"^<([^>]+)>", ln.rstrip("\n"))
                if m and not m.group(1).startswith("!") and "." in m.group(1):
                    raw_loci += 1
        out = os.path.join(DATA, "tokens_%s.jsonl" % name.lower())
        with open(out, "w", encoding="utf-8") as fh:
            for page, pdata in pages.items():
                for lineno in sorted(pdata["lines"]):
                    rec = pdata["lines"][lineno]
                    row = {
                        "file": name,
                        "page": page,
                        "line": lineno,
                        "locus": rec["locus"],
                        "meta": rec["meta"],
                        "tokens": rec["tokens"],
                        "flags": rec["flags"],
                        "seps": rec["seps"],
                        "raw": rec["raw"],
                    }
                    if rec["alts"]:
                        row["alts"] = rec["alts"]
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        summary[name] = {
            "source_file": fn,
            "pages": len(pages),
            "pages_with_text": n_pages_with_text,
            "numbered_loci": n_lines,
            "source_numbered_loci": raw_loci,
            "duplicate_loci": raw_loci - n_lines,
            "text_lines": n_text,
            "tokens": n_tokens,
            "mean_tokens_per_text_line": round(n_tokens / n_text, 3) if n_text else 0,
        }
        print(name, summary[name])

    with open(os.path.join(DATA, "parse_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)


if __name__ == "__main__":
    main()
