#!/usr/bin/env python3
"""Q52: f106r.45 initials, key-free sheet audit, exception surface.

Implements analyses A1-A4 pre-registered in ../PRE-REGISTRATION.md.
Text only: the shared IVTFF corpora and the Codex project's published tables.
"""
import csv
import difflib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
Q52 = HERE.parent
DATA = Q52 / "data"
CODEX = DATA / "codex-src"
VOYNICH = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")

sys.path.insert(0, str(HERE))
import ivtff

ALPHA = re.compile(r"^[a-z]+$")


def parse(name):
    return ivtff.parse_file(str(VOYNICH / name), name)


def all_lines(doc):
    out = []
    for page in doc["page_order"]:
        for lineno in sorted(doc["pages"][page]["lines"]):
            out.append((page, lineno, doc["pages"][page]["lines"][lineno]))
    return out


def tokens_flat(doc):
    out = []
    for page, lineno, rec in all_lines(doc):
        for i, tok in enumerate(rec["tokens"]):
            out.append((page, lineno, i, tok))
    return out


def flip(w):
    if not w:
        return None
    if w[0] == "o":
        return "a" + w[1:]
    if w[0] == "a":
        return "o" + w[1:]
    return None


def adjacent_pairs_from_lines(lines):
    pairs = []
    for page, lineno, toks in lines:
        for i in range(len(toks) - 1):
            if toks[i] == toks[i + 1]:
                pairs.append((page, lineno, i + 1, toks[i]))  # 1-based slot of first
    return pairs


def zl_lines(doc):
    return [(p, n, rec["tokens"]) for p, n, rec in all_lines(doc)]


# ---------------- A1: corpus consequence ----------------
def a1(zl):
    toks = tokens_flat(zl)
    count = lambda w: sum(1 for _, _, _, t in toks if t == w)
    pages = lambda w: sorted({p for p, _, _, t in toks if t == w})
    lines = zl_lines(zl)
    doublets = adjacent_pairs_from_lines(lines)
    # alternative: f106r.45 w3 (0-based index 2) = akain
    alt_lines = []
    changed = False
    for page, lineno, ts in lines:
        ts2 = list(ts)
        if page == "f106r" and lineno == 45:
            assert ts2[2] == "okain", ts2
            ts2[2] = "akain"
            changed = True
        alt_lines.append((page, lineno, ts2))
    assert changed
    alt_toks = [(p, n, i, t) for p, n, ts in alt_lines for i, t in enumerate(ts)]
    alt_count = lambda w: sum(1 for _, _, _, t in alt_toks if t == w)
    alt_doublets = adjacent_pairs_from_lines(alt_lines)
    return {
        "zl_tokens": len(toks),
        "okain": count("okain"), "akain": count("akain"),
        "okain_pages": pages("okain"), "akain_pages": pages("akain"),
        "adjacent_equal_pairs": len(doublets),
        "okain_doublets": [d for d in doublets if d[3] == "okain"],
        "after_w3_akain": {
            "okain": alt_count("okain"), "akain": alt_count("akain"),
            "okain_pages": sorted({p for p, _, _, t in alt_toks if t == "okain"}),
            "adjacent_equal_pairs": len(alt_doublets),
        },
        "codex_register_impact": json.loads((CODEX / "impact.json").read_text()),
    }


# ---------------- A2: twin attestation ----------------
def a2(zl):
    toks = tokens_flat(zl)
    types = {}
    for _, _, _, t in toks:
        if ALPHA.match(t):
            types[t] = types.get(t, 0) + 1
    oa = {w: c for w, c in types.items() if w[0] in "oa"}
    twin = {w: c for w, c in oa.items() if flip(w) in types}
    pairs = adjacent_pairs_from_lines(zl_lines(zl))
    pair_words = sorted({p[3] for p in pairs if ALPHA.match(p[3])})
    oa_pair_words = [w for w in pair_words if w[0] in "oa"]
    pair_twin = [w for w in oa_pair_words if flip(w) in types]
    return {
        "alpha_types": len(types),
        "oa_types": len(oa),
        "oa_types_with_twin": len(twin),
        "oa_type_share": round(len(twin) / len(oa), 4) if oa else None,
        "oa_token_weighted_share": round(sum(twin.values()) / sum(oa.values()), 4),
        "adjacent_pairs": len(pairs),
        "adjacent_pair_words_oa": len(oa_pair_words),
        "adjacent_pair_words_oa_with_twin": len(pair_twin),
        "adjacent_pair_share": round(len(pair_twin) / len(oa_pair_words), 4) if oa_pair_words else None,
        "twin_examples": {w: flip(w) for w in sorted(twin)[:15]},
    }


# ---------------- A3: edition contest at surveyed doublets ----------------
def a3(zl, it):
    rows = list(csv.DictReader(open(CODEX / "mesures" / "doubles.csv", newline="")))
    reg = {}
    for r in csv.DictReader(open(CODEX / "register.csv", newline="")):
        reg[r["id"]] = r
    out = []
    for r in rows:
        locus = r["locus"]
        slot = int(r["slot"])
        word = r["word"]
        page, lineno = locus.rsplit(".", 1)
        lineno = int(lineno)
        zl_rec = zl["pages"].get(page, {}).get("lines", {}).get(lineno)
        it_rec = it["pages"].get(page, {}).get("lines", {}).get(lineno)
        cls = "unalignable"
        it_tok = ""
        if zl_rec and it_rec and slot - 1 < len(zl_rec["tokens"]):
            zt = zl_rec["tokens"]
            wt = it_rec["tokens"]
            sm = difflib.SequenceMatcher(None, zt, wt, autojunk=False)
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if i1 <= slot - 1 < i2:
                    if tag == "equal":
                        it_tok = wt[j1 + (slot - 1 - i1)]
                        cls = "same" if it_tok == word else ("flipped" if it_tok == flip(word) else "other")
                    elif tag == "replace" and (i2 - i1) == (j2 - j1):
                        it_tok = wt[j1 + (slot - 1 - i1)]
                        cls = "same" if it_tok == word else ("flipped" if it_tok == flip(word) else "other")
                    break
        reg_row = reg.get(locus + ".w" + str(slot))
        out.append({
            "locus": locus, "slot": slot, "word": word, "it": it_tok, "class": cls,
            "gc": reg_row["gc"] if reg_row else "",
            "gc_initial": reg_row["gc_initial"] if reg_row else "",
        })
    summary = {}
    for r in out:
        summary[r["class"]] = summary.get(r["class"], 0) + 1
    gc_counts = {}
    for r in out:
        if r["gc_initial"]:
            gc_counts[r["gc_initial"]] = gc_counts.get(r["gc_initial"], 0) + 1
    alignable = summary.get("same", 0) + summary.get("flipped", 0) + summary.get("other", 0)
    return {
        "rows": len(rows), "summary": summary, "alignable": alignable,
        "flipped_share_of_alignable": round(summary.get("flipped", 0) / alignable, 4) if alignable else None,
        "gc_initial_counts": gc_counts,
        "focal": [r for r in out if r["locus"] == "f106r.45"],
    }, out


# ---------------- A4: key-free sheet audit ----------------
def a4():
    essai = (CODEX / "ESSAI.md").read_text()
    vcsv = list(csv.DictReader(open(CODEX / "cartes" / "V.csv", newline="")))
    answers = list(csv.DictReader(open(CODEX / "answers.csv", newline="")))
    atelier = (CODEX / "atelier.html").read_text()
    decisions = list(csv.DictReader(open(CODEX / "avis" / "decisions.csv", newline="")))
    cards = sorted(set(re.findall(r"V\d\d", essai)))
    groups = {}
    for r in vcsv:
        groups[r["group"]] = groups.get(r["group"], 0) + 1
    blanks = all(all((v or "").strip() == "" for k, v in r.items() if k != "code") for r in answers)
    needles = ["okain", "akain", "ahan", "ohan"]
    leaks = {n: atelier.count(n) for n in needles}
    checks = {
        "essai_34_cards": len(cards) == 34 and cards == ["V%02d" % i for i in range(1, 35)],
        "groups_16_6_12": groups == {"paired": 16, "local": 6, "probe": 12},
        "answers_34_blank": len(answers) == 34 and blanks,
        "atelier_no_answers": all(v == 0 for v in leaks.values()),
    }
    return {
        "pass": all(checks.values()),
        "checks": checks,
        "cards": len(cards), "groups": groups,
        "answers_rows": len(answers),
        "atelier_needle_counts": leaks,
        "public_key_caveat": {
            "V.csv_transcription_nonempty": sum(1 for r in vcsv if r["transcription"].strip()),
            "decisions_ref_nonempty": sum(1 for r in decisions if r["ref"].strip()),
            "note": "reference answers are public in the same repository the sheet links to",
        },
    }


def main():
    zl = parse("ZL3b-n.txt")
    it = parse("IT2a-n.txt")
    results = {"A1": a1(zl), "A2": a2(zl), "A4": a4()}
    a3_sum, a3_rows = a3(zl, it)
    results["A3"] = a3_sum
    (DATA / "a1_corpus_consequence.json").write_text(json.dumps(results["A1"], indent=2, ensure_ascii=False))
    (DATA / "a2_twin_attestation.json").write_text(json.dumps(results["A2"], indent=2, ensure_ascii=False))
    (DATA / "a3_edition_contest_summary.json").write_text(json.dumps(results["A3"], indent=2, ensure_ascii=False))
    with open(DATA / "a3_edition_contest.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(a3_rows[0].keys()))
        w.writeheader()
        w.writerows(a3_rows)
    (DATA / "a4_sheet_audit.json").write_text(json.dumps(results["A4"], indent=2, ensure_ascii=False))
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
