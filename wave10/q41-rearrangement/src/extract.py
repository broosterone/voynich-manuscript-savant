"""Extract filtered word tokens from the three IVTFF transcriptions.

Outputs data/tokens_<name>.jsonl with one record per token.
MAIN analysis set: locus meta contains 'P0' and the token has no '?' unreadable
mark, no '@' high-ascii glyph, no ligature braces, no apostrophe.
ROBUSTNESS set: all clean tokens on any text line.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
FILES = [("ZL", "ZL3b-n.txt", True), ("IT", "IT2a-n.txt", True), ("GC", "GC2a-n.txt", False)]

def main():
    sys.path.insert(0, HERE)
    from ivtff import parse_file
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    summary = {}
    for name, fn, lower in FILES:
        parsed = parse_file(os.path.join(SRC, fn), name, lowercase=lower)
        rows = []
        for page in parsed["page_order"]:
            pdata = parsed["pages"][page]
            for lineno in sorted(pdata["lines"]):
                rec = pdata["lines"][lineno]
                meta = rec["meta"] or ""
                for k, (tok, flags) in enumerate(zip(rec["tokens"], rec["flags"])):
                    if not tok:
                        continue
                    bad = any(ch in tok for ch in "?@{}'*")
                    rows.append({
                        "file": name, "page": page, "line": lineno, "meta": meta,
                        "idx": k, "word": tok, "flags": flags,
                        "p0": ("P0" in meta), "clean": not bad,
                    })
        with open(os.path.join(ROOT, "data", "tokens_%s.jsonl" % name.lower()), "w", encoding="utf-8") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + chr(10))
        main_toks = [r for r in rows if r["p0"] and r["clean"]]
        all_toks = [r for r in rows if r["clean"]]
        summary[name] = {
            "all_clean_tokens": len(all_toks),
            "p0_clean_tokens": len(main_toks),
            "p0_clean_types": len(set(r["word"] for r in main_toks)),
            "pages": len(set(r["page"] for r in main_toks)),
            "mean_word_len": round(sum(len(r["word"]) for r in main_toks) / max(1, len(main_toks)), 3),
        }
        print(name, summary[name])
    json.dump(summary, open(os.path.join(ROOT, "data", "extract_summary.json"), "w"), indent=2)

if __name__ == "__main__":
    main()
