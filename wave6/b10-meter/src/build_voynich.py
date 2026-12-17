"""Extract countable Voynich lines (paragraph text) from the IVTFF transcriptions.

B10 meter workstream. Uses src/ivtff.py (adapted from wave2/b6-line-grammar).
A token is countable if it matches ^[a-z]+$ after lowercasing. A line is kept
if it has >= 2 countable tokens and countable tokens are >= 80% of all tokens.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import ivtff  # noqa: E402

SHARED = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
OUT = os.path.join(os.path.dirname(__file__), "..", "data")
CLEAN = re.compile(r"^[a-z]+$")


def extract(path, name):
    parsed = ivtff.parse_file(path, name)
    lines = []
    dropped = {"nonP": 0, "empty": 0, "few": 0, "dirty": 0}
    for page in parsed["page_order"]:
        header = parsed["pages"][page]["header"]
        for lineno, rec in sorted(parsed["pages"][page]["lines"].items()):
            meta = rec["meta"]
            if len(meta) < 2 or meta[1] != "P":
                dropped["nonP"] += 1
                continue
            toks = rec["tokens"]
            clean = [t for t in toks if CLEAN.match(t)]
            if not toks:
                dropped["empty"] += 1
                continue
            if len(clean) < 2:
                dropped["few"] += 1
                continue
            if len(clean) / len(toks) < 0.80:
                dropped["dirty"] += 1
                continue
            lines.append({
                "page": page,
                "line": lineno,
                "locus": rec["locus"],
                "par_start": "<%>" in rec["raw"],
                "par_end": "<$>" in rec["raw"],
                "currier": header.get("L", "?"),
                "section": header.get("P", "?"),
                "tokens": clean,
                "n_tokens_all": len(toks),
                "n_clean": len(clean),
            })
    return {"name": name, "lines": lines, "dropped": dropped}


def main():
    out = {}
    for fname, name in [("ZL3b-n.txt", "ZL"), ("IT2a-n.txt", "IT"), ("GC2a-n.txt", "GC")]:
        d = extract(os.path.join(SHARED, fname), name)
        out[name] = d
        n = len(d["lines"])
        nt = sum(len(l["tokens"]) for l in d["lines"])
        print(f"{name}: {n} lines, {nt} tokens, dropped {d['dropped']}")
    with open(os.path.join(OUT, "voynich_lines.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False)
    print("wrote data/voynich_lines.json")


if __name__ == "__main__":
    main()
