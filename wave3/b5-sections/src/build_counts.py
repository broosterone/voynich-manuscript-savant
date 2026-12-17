"""Build per-page token counts for ZL and IT and the section map."""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
SRC = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"

sys.path.insert(0, HERE)
from ivtff import parse_file  # noqa: E402
import sections  # noqa: E402

FILES = [("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")]
TOKEN_RE = re.compile(r"^[a-z]+$")


def main():
    os.makedirs(DATA, exist_ok=True)
    maps = {"S1": sections.map_s1(), "S2": sections.map_s2()}
    with open(os.path.join(DATA, "section_map.csv"), "w", encoding="utf-8") as fh:
        fh.write("page,S1,S2\n")
        for page in sorted(maps["S1"], key=sections.folio_key):
            fh.write("%s,%s,%s\n" % (page, maps["S1"].get(page, ""), maps["S2"].get(page, "")))

    summary = {}
    for name, fn in FILES:
        parsed = parse_file(os.path.join(SRC, fn), name, lowercase=True)
        pages = parsed["pages"]
        records = []
        n_all = n_kept = 0
        for page in pages:
            counts = {}
            for lineno in sorted(pages[page]["lines"]):
                for tok in pages[page]["lines"][lineno]["tokens"]:
                    n_all += 1
                    if TOKEN_RE.match(tok):
                        counts[tok] = counts.get(tok, 0) + 1
                        n_kept += 1
            records.append({"page": page, "counts": counts})
        with open(os.path.join(DATA, "counts_%s.json" % name.lower()), "w", encoding="utf-8") as fh:
            json.dump(records, fh)
        summary[name] = {"tokens_all": n_all, "tokens_kept": n_kept,
                         "dropped": n_all - n_kept,
                         "dropped_frac": round((n_all - n_kept) / n_all, 4),
                         "pages": len(records)}
        print(name, summary[name])
    with open(os.path.join(DATA, "parse_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)


if __name__ == "__main__":
    main()
