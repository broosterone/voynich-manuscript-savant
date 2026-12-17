"""Align ZL and IT line-by-line and quantify disagreements.

PRE-REGISTERED ANALYSIS PLAN (fixed before computing any result)
----------------------------------------------------------------
Unit: numbered locus (page, line number). ZL and IT are aligned on the exact
(page, line) key. Lines present in only one file are reported separately and
excluded from disagreement rates.

Token: maximal run of transliterated text between IVTFF word-space markers
(".", ",", "<->", "<~>"). Uncertain readings "[a:b]" use the first (most
likely) option; ligatures "{...}" are expanded inline; "@NNN;" is kept as a
glyph reference; "?" is kept as an unreadable-character placeholder.

Wildcard rule for "?": a single "?" matches exactly one character; a run of
two or more "?" matches any run of characters (IVTFF spec: "???" = unknown
number of unreadable characters).

Page disagreement rate = (# paired lines whose token lists differ) /
(# paired lines with at least one token on either side).
Top-10 ranking: eligible pages have >= 10 paired text lines; ranked by line
disagreement rate descending, tie-broken by token-level disagreement
(1 - 2*matches/(len_zl+len_it)) descending, then page id.
"High-disagreement page" label threshold: rate >= 0.50 (descriptive only).

Token-pair labels, in priority order: equal; qmark (wildcard-compatible);
alt_match (IT equals a recorded alternative of the ZL token);
zl_high_ascii (ZL token contains @NNN); zl_ligature; zl_apostrophe;
it_qmark; substitution.

Line status, in priority order: missing_in_zl / missing_in_it;
token_count_diff; substitution (same count, at least one unexplained pair);
markup_only (same count, all pairs explained by markup); qmark_only (same
count, all pairs equal or ?-compatible); separator_variant (tokens equal,
separators differ); identical.

Control: within each page, IT line texts are permuted across the paired line
numbers (20 permutations, seed 20261216) and the exact-agreement rate is
recomputed; the observed rate is compared with the permutation distribution.
"""

import csv
import json
import os
import random
import re
import sys
from difflib import SequenceMatcher

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")


def load(name):
    recs = {}
    with open(os.path.join(DATA, "tokens_%s.jsonl" % name), encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            recs[(r["page"], r["line"])] = r
    return recs


def qmark_regex(tok):
    parts = []
    i = 0
    while i < len(tok):
        if tok[i] == "?":
            j = i
            while j < len(tok) and tok[j] == "?":
                j += 1
            parts.append("." if j - i == 1 else ".*")
            i = j
        else:
            parts.append(re.escape(tok[i]))
            i += 1
    return "^" + "".join(parts) + "$"


def wildcard_equal(a, b):
    try:
        return bool(re.match(qmark_regex(a), b)) or bool(re.match(qmark_regex(b), a))
    except re.error:
        return False


def classify_pair(z, it, zflags, zalts):
    if z == it:
        return "equal"
    if wildcard_equal(z, it):
        return "qmark"
    if it in zalts:
        return "alt_match"
    if "high_ascii" in zflags:
        return "zl_high_ascii"
    if "ligature" in zflags:
        return "zl_ligature"
    if "apostrophe" in zflags:
        return "zl_apostrophe"
    if "qmark" in it:
        return "it_qmark"
    return "substitution"


def align_tokens(zt, it):
    """Return list of (op, zl_index, it_index) for one line (-1 = absent)."""
    sm = SequenceMatcher(None, zt, it, autojunk=False)
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                out.append(("equal", i1 + k, j1 + k))
        elif tag == "replace":
            n = min(i2 - i1, j2 - j1)
            for k in range(n):
                out.append(("replace", i1 + k, j1 + k))
            for k in range(n, i2 - i1):
                out.append(("insert_zl", i1 + k, -1))
            for k in range(n, j2 - j1):
                out.append(("insert_it", -1, j1 + k))
        elif tag == "delete":
            for k in range(i1, i2):
                out.append(("insert_zl", k, -1))
        elif tag == "insert":
            for k in range(j1, j2):
                out.append(("insert_it", -1, k))
    return out


def line_status(zrec, irec):
    if zrec is None:
        return "missing_in_zl"
    if irec is None:
        return "missing_in_it"
    zt, it = zrec["tokens"], irec["tokens"]
    if not zt and not it:
        return "empty_both"
    if zt == it:
        return "identical" if zrec["seps"] == irec["seps"] else "separator_variant"
    if len(zt) != len(it):
        return "token_count_diff"
    labels = [classify_pair(z, i, f, a)
              for z, i, f, a in zip(zt, it, zrec["flags"], zrec["alts"])]
    qmark_ok = all(l in ("equal", "qmark") for l in labels)
    markup_ok = all(l in ("equal", "qmark", "alt_match", "zl_high_ascii",
                         "zl_ligature", "zl_apostrophe", "it_qmark") for l in labels)
    if not markup_ok:
        return "substitution"
    return "qmark_only" if qmark_ok else "markup_only"


def main():
    Z = load("zl")
    I = load("it")
    zpages = sorted({p for p, _ in Z})
    ipages = sorted({p for p, _ in I})

    pages_only_zl = sorted(set(zpages) - set(ipages))
    pages_only_it = sorted(set(ipages) - set(zpages))
    shared = sorted(set(zpages) & set(ipages))

    line_status_counts = {}
    pair_label_counts = {}
    op_counts = {}
    char_conf = {}
    tok_pair = {}
    sep_conf = {}
    count_dir = {"zl_more": 0, "it_more": 0}
    disagreements = []
    page_rows = []
    paired = unpaired_zl = unpaired_it = 0
    text_pairs = 0
    disagree_pairs = 0
    identical_pairs = 0
    count_diff_pairs = 0
    segmentation_only = 0
    token_matches = 0
    token_total = 0
    status_by_page = {}
    pairs_for_control = {}  # page -> list of (line, it record)

    for page in shared:
        zl_lines = {ln for (p, ln) in Z if p == page}
        it_lines = {ln for (p, ln) in I if p == page}
        all_lines = sorted(zl_lines | it_lines)
        n_text = 0
        n_dis = 0
        n_missing = 0
        p_matches = 0
        p_total = 0
        ctrl = []
        for ln in all_lines:
            zrec = Z.get((page, ln))
            irec = I.get((page, ln))
            if zrec is None or irec is None:
                n_missing += 1
                if zrec is None:
                    unpaired_zl += 1
                else:
                    unpaired_it += 1
                st = "missing_in_zl" if zrec is None else "missing_in_it"
                line_status_counts[st] = line_status_counts.get(st, 0) + 1
                if zrec is not None or irec is not None:
                    disagreements.append((page, ln,
                                          " ".join(zrec["tokens"]) if zrec else "",
                                          " ".join(irec["tokens"]) if irec else ""))
                continue
            paired += 1
            zt, it = zrec["tokens"], irec["tokens"]
            if not zt and not it:
                continue
            text_pairs += 1
            n_text += 1
            st = line_status(zrec, irec)
            line_status_counts[st] = line_status_counts.get(st, 0) + 1
            if st == "separator_variant":
                for zs, isep in zip(zrec["seps"], irec["seps"]):
                    if zs != isep:
                        sep_conf[(zs, isep)] = sep_conf.get((zs, isep), 0) + 1
            status_by_page.setdefault(page, []).append(st)
            ctrl.append((ln, irec))
            diff = zt != it
            if diff:
                n_dis += 1
                disagree_pairs += 1
                disagreements.append((page, ln, " ".join(zt), " ".join(it)))
                if len(zt) != len(it):
                    count_diff_pairs += 1
                    count_dir["zl_more" if len(zt) > len(it) else "it_more"] += 1
                    if "".join(zt) == "".join(it):
                        segmentation_only += 1
            else:
                identical_pairs += 1
            ops = align_tokens(zt, it)
            for op, zi, ij in ops:
                op_counts[op] = op_counts.get(op, 0) + 1
                if op == "replace":
                    ztok, itok = zt[zi], it[ij]
                    lab = classify_pair(ztok, itok, zrec["flags"][zi], zrec["alts"][zi])
                    pair_label_counts[lab] = pair_label_counts.get(lab, 0) + 1
                    if lab == "substitution":
                        tok_pair[(ztok, itok)] = tok_pair.get((ztok, itok), 0) + 1
                        sm2 = SequenceMatcher(None, ztok, itok, autojunk=False)
                        for tag, a1, a2, b1, b2 in sm2.get_opcodes():
                            if tag == "equal":
                                continue
                            key = (ztok[a1:a2], itok[b1:b2])
                            char_conf[key] = char_conf.get(key, 0) + 1
                if op == "equal":
                    p_matches += 1
            p_total += len(zt) + len(it)
        pairs_for_control[page] = ctrl
        n_status = len(status_by_page.get(page, []))
        rate = n_dis / n_text if n_text else None
        tok_dis = 1 - (2 * p_matches / p_total) if p_total else None
        page_rows.append({
            "page": page,
            "zl_lines": len(zl_lines),
            "it_lines": len(it_lines),
            "paired_lines": len(zl_lines & it_lines),
            "unpaired_lines": n_missing,
            "text_pairs": n_text,
            "disagree_lines": n_dis,
            "disagree_rate": rate,
            "token_disagree_rate": tok_dis,
        })
        token_matches += p_matches
        token_total += p_total

    # ---- permutation control ----
    rng = random.Random(20261216)
    obs_rate = identical_pairs / text_pairs if text_pairs else 0
    perm_rates = []
    for rep in range(20):
        matches = 0
        total = 0
        for page, ctrl in pairs_for_control.items():
            if len(ctrl) < 2:
                its = [r for _, r in ctrl]
            else:
                its = [r for _, r in ctrl]
                rng.shuffle(its)
            for (ln, _), ir in zip(ctrl, its):
                zrec = Z[(page, ln)]
                total += 1
                if zrec["tokens"] == ir["tokens"]:
                    matches += 1
        perm_rates.append(matches / total if total else 0)
    p_mean = sum(perm_rates) / len(perm_rates)
    p_sd = (sum((x - p_mean) ** 2 for x in perm_rates) / len(perm_rates)) ** 0.5

    # ---- top 10 pages ----
    eligible = [r for r in page_rows if r["text_pairs"] >= 10]
    eligible.sort(key=lambda r: (-r["disagree_rate"], -r["token_disagree_rate"], r["page"]))
    top10 = eligible[:10]

    # ---- write outputs ----
    with open(os.path.join(DATA, "disagreements.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["page", "line", "ZL_tokens", "IT_tokens"])
        for row in disagreements:
            w.writerow(row)
    with open(os.path.join(DATA, "page_stats.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(page_rows[0].keys()))
        w.writeheader()
        for r in page_rows:
            w.writerow(r)
    with open(os.path.join(DATA, "top10_pages.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(page_rows[0].keys()))
        w.writeheader()
        for r in top10:
            w.writerow(r)
    with open(os.path.join(DATA, "line_status.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["page", "line", "status", "ZL_count", "IT_count", "ZL_tokens", "IT_tokens"])
        for page in shared:
            for ln in sorted({l for (p, l) in Z if p == page} | {l for (p, l) in I if p == page}):
                zrec, irec = Z.get((page, ln)), I.get((page, ln))
                if zrec is None or irec is None:
                    continue
                w.writerow([page, ln, line_status(zrec, irec),
                            len(zrec["tokens"]), len(irec["tokens"]),
                            " ".join(zrec["tokens"]), " ".join(irec["tokens"])])
    # post-hoc robustness ranking: larger pages only (not pre-registered)
    large = [r for r in page_rows if r["text_pairs"] >= 30]
    large.sort(key=lambda r: (-r["disagree_rate"], -r["token_disagree_rate"], r["page"]))
    def merge_tokens(rec, join_seps):
        toks = list(rec["tokens"][:1])
        for sep, t in zip(rec["seps"], rec["tokens"][1:]):
            if sep in join_seps and toks:
                toks[-1] += t
            else:
                toks.append(t)
        return toks

    lenient = (line_status_counts.get("identical", 0)
               + line_status_counts.get("separator_variant", 0)
               + line_status_counts.get("qmark_only", 0)
               + line_status_counts.get("markup_only", 0))
    comma_joined_agree = 0
    for (page, ln), zrec in Z.items():
        irec = I.get((page, ln))
        if irec is None:
            continue
        if merge_tokens(zrec, {","}) == irec["tokens"]:
            comma_joined_agree += 1
    rates = sorted(r["disagree_rate"] for r in page_rows if r["disagree_rate"] is not None)
    summary = {
        "pages_zl": len(zpages),
        "pages_it": len(ipages),
        "pages_shared": len(shared),
        "pages_only_zl": pages_only_zl,
        "pages_only_it": pages_only_it,
        "paired_lines": paired,
        "unpaired_lines_zl_side": unpaired_zl,
        "unpaired_lines_it_side": unpaired_it,
        "text_line_pairs": text_pairs,
        "identical_token_lines": identical_pairs,
        "disagreeing_token_lines": disagree_pairs,
        "exact_agreement_rate": round(obs_rate, 6),
        "lines_with_differing_token_counts": count_diff_pairs,
        "count_diff_lines_that_are_pure_segmentation": segmentation_only,
        "line_status_counts": line_status_counts,
        "token_pair_labels": pair_label_counts,
        "token_ops": op_counts,
        "token_dice_disagreement": round(1 - (2 * token_matches / token_total), 6) if token_total else None,
        "page_rate_median": rates[len(rates) // 2] if rates else None,
        "page_rate_min": rates[0] if rates else None,
        "page_rate_max": rates[-1] if rates else None,
        "control_observed_agreement": round(obs_rate, 6),
        "control_permuted_mean": round(p_mean, 6),
        "control_permuted_sd": round(p_sd, 6),
        "control_permuted_min": round(min(perm_rates), 6),
        "control_permuted_max": round(max(perm_rates), 6),
        "control_z": round((obs_rate - p_mean) / p_sd, 3) if p_sd else None,
        "lenient_agreement_rate": round(lenient / text_pairs, 6),
        "zl_comma_merged_agreement_rate": round(comma_joined_agree / text_pairs, 6),
        "count_diff_direction": count_dir,
        "top_substitution_token_pairs": [
            {"zl": a, "it": b, "n": n}
            for (a, b), n in sorted(tok_pair.items(), key=lambda kv: -kv[1])[:15]],
        "top_char_confusions": [
            {"zl": a, "it": b, "n": n}
            for ((a, b), n) in sorted(char_conf.items(), key=lambda kv: -kv[1])[:15]],
        "top_separator_confusions": [
            {"zl_sep": a, "it_sep": b, "n": n}
            for ((a, b), n) in sorted(sep_conf.items(), key=lambda kv: -kv[1])[:10]],
        "posthoc_large_pages_top10": [
            {"page": r["page"], "text_pairs": r["text_pairs"],
             "disagree_rate": r["disagree_rate"],
             "token_disagree_rate": r["token_disagree_rate"]} for r in large[:10]],
    }
    with open(os.path.join(DATA, "alignment_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    print(json.dumps(summary, indent=2))
    print("\nTOP 10 PAGES")
    for r in top10:
        print(r)


if __name__ == "__main__":
    main()
