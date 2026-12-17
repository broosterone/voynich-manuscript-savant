"""H3 GC replication - shared loading, mapping and token helpers.

Sources are read-only; the v101 -> EVA mapping is C6's learned equivalence
table (wave4/c6-robustness).
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff import parse_file  # noqa: E402

CLEAN_EVA = re.compile(r"^[a-z]{1,20}$")


def is_prose(meta):
    """B6/G1 convention: paragraph-type IVTFF lines."""
    return len(meta) >= 2 and meta[0] in "@+*=~&" and meta[1] == "P"


def load_p_lines(path, lowercase=True):
    """P-type lines of an IVTFF file as raw token lists (order preserved)."""
    parsed = parse_file(str(path), "X", lowercase=lowercase)
    lines = []
    for page in parsed["page_order"]:
        for lineno in sorted(parsed["pages"][page]["lines"]):
            rec = parsed["pages"][page]["lines"][lineno]
            if not is_prose(rec["meta"]):
                continue
            lines.append(rec["tokens"])
    return lines


def load_map(path):
    raw = json.load(open(path))
    return {k: v["eva"] for k, v in raw.items()}


def gc_inventory(lines):
    alpha = set()
    for toks in lines:
        for t in toks:
            if "?" in t or "@" in t:
                continue
            alpha.update(t)
    return alpha


def map_tokens(toks, mp):
    """Map one v101 token to EVA; '?'/'@NNN' tokens are dropped (C6 rule)."""
    out = []
    for t in toks:
        if "?" in t or "@" in t:
            continue
        m = "".join(mp.get(c, "") for c in t)
        if m:
            out.append(m)
    return out
