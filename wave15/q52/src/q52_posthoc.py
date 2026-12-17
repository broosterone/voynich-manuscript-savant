#!/usr/bin/env python3
"""POST-HOC sensitivity for Q52 A3 (not pre-registered).

The pre-registered A3 joined doubles.csv slots to ZL tokens directly. The run
showed the register's word numbering follows the IT tokenization
(f106r.45: register w2=okain while ZL splits 'y,sheedal'). This script repeats
A3 with IT as the slot reference and ZL compared by alignment. Labelled
post-hoc in the report; no pre-registered conclusion is changed.
"""
import csv
import difflib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
Q52 = HERE.parent
CODEX = Q52 / "data" / "codex-src"
VOYNICH = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
sys.path.insert(0, str(HERE))
import ivtff


def flip(w):
    if w[:1] == "o":
        return "a" + w[1:]
    if w[:1] == "a":
        return "o" + w[1:]
    return None


zl = ivtff.parse_file(str(VOYNICH / "ZL3b-n.txt"), "ZL")
it = ivtff.parse_file(str(VOYNICH / "IT2a-n.txt"), "IT")
gc = ivtff.parse_file(str(VOYNICH / "GC2a-n.txt"), "GC")
rows = list(csv.DictReader(open(CODEX / "mesures" / "doubles.csv", newline="")))

out = []
it_ref_matches = 0
for r in rows:
    locus, slot, word = r["locus"], int(r["slot"]), r["word"]
    page, lineno = locus.rsplit(".", 1)
    lineno = int(lineno)
    it_rec = it["pages"].get(page, {}).get("lines", {}).get(lineno)
    zl_rec = zl["pages"].get(page, {}).get("lines", {}).get(lineno)
    gc_rec = gc["pages"].get(page, {}).get("lines", {}).get(lineno)
    cls, zl_tok, it_tok = "unalignable", "", ""
    if it_rec and slot - 1 < len(it_rec["tokens"]):
        it_tok = it_rec["tokens"][slot - 1]
        if it_tok == word:
            it_ref_matches += 1
        if zl_rec:
            sm = difflib.SequenceMatcher(None, it_rec["tokens"], zl_rec["tokens"], autojunk=False)
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if i1 <= slot - 1 < i2:
                    if tag == "equal":
                        zl_tok = zl_rec["tokens"][j1 + (slot - 1 - i1)]
                    elif tag == "replace" and (i2 - i1) == (j2 - j1):
                        zl_tok = zl_rec["tokens"][j1 + (slot - 1 - i1)]
                    if zl_tok:
                        cls = "same" if zl_tok == it_tok else ("flipped" if zl_tok == flip(it_tok) else "other")
                    break
    out.append({"locus": locus, "slot": slot, "word_register": word, "it": it_tok,
                "zl": zl_tok, "class": cls})

summary = {}
for r in out:
    summary[r["class"]] = summary.get(r["class"], 0) + 1
print(json.dumps({"it_reference_matches_word": it_ref_matches, "rows": len(rows), "summary": summary,
                  "focal": [r for r in out if r["locus"] == "f106r.45"]}, indent=2))
with open(Q52 / "data" / "a3_posthoc_it_reference.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)

# edition states of the locations discussed by the Codex report
locs = [("f106r", 45), ("f106r", 33), ("f79v", 27), ("f108v", 12), ("f115v", 43), ("f116r", 37)]
table = []
for page, lineno in locs:
    row = {"locus": page + "." + str(lineno)}
    for name, doc in (("zl", zl), ("it", it), ("gc", gc)):
        rec = doc["pages"].get(page, {}).get("lines", {}).get(lineno)
        row[name] = " ".join(rec["tokens"]) if rec else ""
    table.append(row)
print(json.dumps(table, indent=2, ensure_ascii=False))
