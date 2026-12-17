"""Independent check: reversed traversal and a character scanner instead of regex split."""
from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

SHARED = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
REF = Path(__file__).resolve().parent.parent / "data" / "reference"
FILES = {"IT": "IT2a-n.txt", "ZL": "ZL3b-n.txt"}
TARGET = re.compile(r"(o|qo)(k|t)(ee?)(d?y)")


def fields(s):
    s = re.sub(r"<@H=.>", "", s)
    s = re.sub(r"<![^>]*>", "", s).strip()
    s = s.removeprefix("<%>").removesuffix("<$>")
    s = re.sub(r"\[[^\]]*\]|\{[^}]*\}", "?", s)
    words, breaks, cur, i = [], [], [], 0
    while i < len(s):
        if s.startswith("<->", i) or s.startswith("<~>", i):
            words.append("".join(cur)); cur = []; breaks.append(len(words)); i += 3
        elif s[i] == ".":
            words.append("".join(cur)); cur = []; i += 1
        else:
            cur.append(s[i]); i += 1
    words.append("".join(cur))
    return [w if re.fullmatch(r"[a-z]+", w) else None for w in words], breaks


def edge(words, breaks, i):
    for j in range(i + 1, len(words) + 1):
        if j == len(words):
            return j - i, "line"
        if j in breaks:
            return j - i, "drawing"
        if words[j] is None:
            return j - i, "unknown"
    raise AssertionError


def scan(tr):
    lines = (SHARED / FILES[tr]).read_text(encoding="latin-1").splitlines()
    meta = {m[1]: dict(re.findall(r"\$(.)=(.)", m[2]))
            for raw in lines if (m := re.match(r"^<(f\w+)>\s+<!(.*?)>", raw))}
    out, seen = {}, set()
    for raw in reversed(lines):
        m = re.match(r"^<(f\w+)\.(\w+),(.)(\w\w)>\s*(.*)", raw)
        if not m or m[4] != "P0":
            continue
        page, pos, body = m[1], m[2], m[5]
        v = meta[page]
        if v.get("L") not in ("A", "B"):
            continue
        loc = (page, pos)
        assert loc not in seen
        seen.add(loc)
        words, breaks = fields(body)
        for i, w in enumerate(words):
            if not w:
                continue
            match = TARGET.fullmatch(w)
            if not match:
                continue
            key = (page, v["L"], v["Q"] + v["B"], match[1], match[2])
            out[loc + (i,)] = (key, match[3] + "_" + match[4], len(words), edge(words, breaks, i))
    return out


def main():
    data = {tr: scan(tr) for tr in FILES}
    counts = defaultdict(Counter)
    for tr, ds in data.items():
        for (key, label, nfields, site) in ds.values():
            edition, page, lang, sheet, start, tall = tr, *key
            row = counts[(edition, page, lang, sheet, start, tall)]
            row[label] += 1
    ref = [r for r in csv.DictReader((REF / "middle_strata.csv").open())
           if r["edition"] in FILES]
    assert len(ref) == len(counts), (len(ref), len(counts))
    for r in ref:
        key = tuple(r[k] for k in ("edition", "page", "lang", "sheet", "start", "tall"))
        row = counts[key]
        assert all(row[c] == int(r[c]) for c in ("e_y", "e_dy", "ee_y", "ee_dy")), key
    same = {loc for loc in data["IT"] if loc in data["ZL"]
            and data["IT"][loc][0] == data["ZL"][loc][0]
            and data["IT"][loc][1] == data["ZL"][loc][1]
            and data["IT"][loc][2] == data["ZL"][loc][2]}
    disagreements = sum(
        (min(data["IT"][loc][3][0], 3), data["IT"][loc][3][1] if data["IT"][loc][3][0] <= 2 else "farther")
        != (min(data["ZL"][loc][3][0], 3), data["ZL"][loc][3][1] if data["ZL"][loc][3][0] <= 2 else "farther")
        for loc in same)
    print(dict(strata=len(ref), same=len(same), boundary_disagreements=disagreements))
    assert len(same) == 1126 and disagreements == 89


if __name__ == "__main__":
    main()
