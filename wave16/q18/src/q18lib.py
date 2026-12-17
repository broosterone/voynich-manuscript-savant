"""Q18 library: text-layer test of the 'space above a first line' prediction.

Mirrors the permutation design of Codex study 146 on EVA transcriptions.
No word is assigned a meaning.
"""
import re
import numpy as np
from pathlib import Path
from ivtff import parse_file

CORP = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
CLEAN = re.compile(r"^[a-z]+$")
GAL = set("ktpf")
PF = {"p", "f"}


def is_prose(meta):
    return len(meta) >= 2 and meta[0] in "@+*=~&" and meta[1] == "P"


def load_lines(path, name="ZL"):
    """P0 lines with tokens, width, paragraph start/end flags, in page order."""
    parsed = parse_file(str(path), name)
    lines = []
    for pi, page in enumerate(parsed["page_order"]):
        recs = parsed["pages"][page]["lines"]
        for lineno in sorted(recs):
            rec = recs[lineno]
            if not is_prose(rec["meta"]) or rec["meta"][1:] != "P0":
                continue
            toks = [t.lower() for t in rec["tokens"]]
            if not toks:
                continue
            raw = rec["raw"]
            lines.append({
                "page": page, "page_order": pi, "lineno": lineno,
                "tokens": toks,
                "width": sum(len(t) for t in toks) + (len(toks) - 1),
                "pstart": "<%>" in raw, "pend": "<$>" in raw,
            })
    return lines


def folio_of(page):
    m = re.match(r"f(\d+)", page)
    return int(m.group(1)) if m else None


def make_pairs(lines):
    pairs = []
    for i, l in enumerate(lines):
        if not l["pstart"] or i == 0 or len(l["tokens"]) < 3:
            continue
        if l["page"].startswith("f115r"):
            continue
        prev = lines[i - 1]
        if (prev["page"] == l["page"] and prev["lineno"] == l["lineno"] - 1
                and prev["pend"] and not prev["page"].startswith("f115r")):
            pairs.append((prev, l))
    return pairs


def sites_of(tokens):
    """(glyph, offset) of standalone k t p f, not in first token, single per token."""
    out = []
    off = 0
    for ti, tok in enumerate(tokens):
        if ti > 0 and CLEAN.match(tok):
            pos = []
            for ci, ch in enumerate(tok):
                if ch in GAL:
                    if ci > 0 and tok[ci - 1] == "c" and ci + 1 < len(tok) and tok[ci + 1] == "h":
                        continue
                    pos.append((ci, ch))
            if len(pos) == 1:
                ci, ch = pos[0]
                out.append((ch, off + ci + 0.5))
        off += len(tok) + 1
    return out


class Design:
    """Flat site arrays plus per-line bookkeeping for a set of pairs."""

    def __init__(self, pairs):
        offsets, is_pf, line_idx, widths, pages = [], [], [], [], []
        n_lines = 0
        for prev, l in pairs:
            st = sites_of(l["tokens"])
            if not st:
                continue
            for g, o in st:
                offsets.append(o)
                is_pf.append(1.0 if g in PF else 0.0)
                line_idx.append(n_lines)
            widths.append(prev["width"])
            pages.append(l["page_order"])
            n_lines += 1
        self.o = np.asarray(offsets, dtype=np.float64)
        self.g = np.asarray(is_pf, dtype=np.float64)
        self.lid = np.asarray(line_idx, dtype=np.int64)
        self.E = np.asarray(widths, dtype=np.float64)
        self.page_of_line = np.asarray(pages, dtype=np.int64)
        self.n_lines = n_lines
        self.n_sites = len(self.o)
        self.G = np.bincount(self.lid, weights=self.g, minlength=n_lines)
        self.N = np.bincount(self.lid, minlength=n_lines).astype(np.float64)

    def code(self, E_assigned, m=1.0):
        d = self.o - E_assigned
        if m == "cont":
            return np.clip(d / 4.0, -1.0, 1.0)
        return np.where(d >= m, 1.0, np.where(d <= -m, -1.0, 0.0))

    def score(self, E, m=1.0):
        c = self.code(np.asarray(E)[self.lid], m)
        s1 = np.bincount(self.lid, weights=c, minlength=self.n_lines)
        s2 = np.bincount(self.lid, weights=c * self.g, minlength=self.n_lines)
        return float(np.sum(s2 - s1 * self.G / self.N))

    def scores_many(self, E_mat, m=1.0):
        """E_mat: (B, n_lines) endpoints per permutation."""
        B = E_mat.shape[0]
        d = self.o[None, :] - E_mat[:, self.lid]
        if m == "cont":
            c = np.clip(d / 4.0, -1.0, 1.0)
        else:
            c = np.where(d >= m, 1.0, np.where(d <= -m, -1.0, 0.0))
        cg = c * self.g[None, :]
        out = np.empty(B)
        for b in range(B):
            s1 = np.bincount(self.lid, weights=c[b], minlength=self.n_lines)
            s2 = np.bincount(self.lid, weights=cg[b], minlength=self.n_lines)
            out[b] = np.sum(s2 - s1 * self.G / self.N)
        return out

    def permuted_endpoints(self, rng, B, E_alt=None):
        """Shuffle whole endpoints independently within each page."""
        E_mat = np.empty((B, self.n_lines))
        src = self.E if E_alt is None else np.asarray(E_alt, dtype=np.float64)
        for pg in np.unique(self.page_of_line):
            idx = np.where(self.page_of_line == pg)[0]
            vals = src[idx]
            if len(idx) == 1:
                E_mat[:, idx] = vals[0]
            else:
                order = np.argsort(rng.random((B, len(idx))), axis=1)
                E_mat[:, idx] = vals[order]
        return E_mat

    def sextile_groups(self):
        bounds = np.linspace(0, self.n_lines, 7).astype(int)
        groups = np.empty(self.n_lines, dtype=int)
        for k in range(6):
            groups[bounds[k]:bounds[k + 1]] = k
        return groups

    def group_sums(self, E, groups, m=1.0):
        c = self.code(np.asarray(E)[self.lid], m)
        s1 = np.bincount(self.lid, weights=c, minlength=self.n_lines)
        s2 = np.bincount(self.lid, weights=c * self.g, minlength=self.n_lines)
        contrib = s2 - s1 * self.G / self.N
        return np.array([contrib[groups == k].sum() for k in range(groups.max() + 1)])


def p_value(s_obs, s_perm):
    b = len(s_perm)
    ge = int(np.sum(s_perm >= s_obs))
    return (1 + ge) / (1 + b), ge
