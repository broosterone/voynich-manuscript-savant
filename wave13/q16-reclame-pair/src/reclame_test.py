#!/usr/bin/env python3
"""T1 (exact quire-boundary repeat), T2 (fuzzy), T3 (page-level) tests.

Usage: python3 src/reclame_test.py <transcription.txt> [label]
Writes data/reclame_test_<label>.json and prints a summary.
"""
import json, random, sys
from collections import Counter
from parse_ivtff import parse
from quire_map import BOUNDARIES, QUIRE_RANGES
from language_labels import quire_languages
from extract_quires import quire_streams

K_QUIRE = 10
K_PAGE = 5

def match_len(a, b, K, mism=0, a_end=True):
    """Longest m<=K with suffix of a (or prefix if a_end False) matching prefix/suffix of b."""
    best = 0
    for m in range(1, K + 1):
        if len(a) < m or len(b) < m:
            break
        x = a[-m:] if a_end else a[:m]
        y = b[:m]
        d = sum(1 for t, u in zip(x, y) if t != u)
        if d <= mism:
            best = m
        else:
            break
    return best

def quire_pairs(qmap):
    langs, _ = quire_languages(sys.argv[1]) if False else (None, None)
    return None

def run_quire_tests(qmap, langs, K=K_QUIRE):
    qs = sorted(q for q in qmap if qmap[q])
    true_pairs = []
    for q, end, nxt, bridge in BOUNDARIES:
        if bridge and nxt and q in qmap and q + 1 in qmap:
            true_pairs.append((q, q + 1))
    true_set = set(true_pairs)
    ctrl = [(i, j) for i in qs for j in qs if i != j and (i, j) not in true_set]
    def m_of(i, j, mism=0):
        return match_len([t for _, t in qmap[i]], [t for _, t in qmap[j]], K, mism)
    m_ctrl = [m_of(i, j) for i, j in ctrl]
    m1_ctrl = [m_of(i, j, 1) for i, j in ctrl]
    ctrl_same = [(i, j) for i, j in ctrl if langs.get(i) == langs.get(j) and langs.get(i) in ("A", "B")]
    m_ctrl_same = [m_of(i, j) for i, j in ctrl_same]
    m1_ctrl_same = [m_of(i, j, 1) for i, j in ctrl_same]
    def pval(x, dist):
        return (1 + sum(1 for v in dist if v >= x)) / (1 + len(dist))
    rows = []
    for i, j in true_pairs:
        m = m_of(i, j); m1 = m_of(i, j, 1)
        rows.append(dict(pair=f"{i}->{j}", m=m, m1=m1,
                         p=pval(m, m_ctrl), p2=pval(m, m_ctrl_same),
                         p_fuzzy=pval(m1, m1_ctrl), p2_fuzzy=pval(m1, m1_ctrl_same)))
    S = sum(r["m"] for r in rows)
    rng = random.Random(20261216)
    dist_S = []
    for _ in range(10000):
        sub = rng.sample(m_ctrl, len(rows))
        dist_S.append(sum(sub))
    p_global = (1 + sum(1 for v in dist_S if v >= S)) / (1 + len(dist_S))
    return dict(rows=rows, m_ctrl_dist=dict(Counter(m_ctrl)),
                m1_ctrl_dist=dict(Counter(m1_ctrl)),
                n_ctrl=len(ctrl), n_ctrl_same=len(ctrl_same),
                S=S, p_global=p_global,
                m_ctrl_max=max(m_ctrl), m1_ctrl_max=max(m1_ctrl))

def run_page_test(pages, order, K=K_PAGE):
    seq = [(p, [t for line in pages[p] for t in line]) for p in order]
    seq = [(p, toks) for p, toks in seq if len(toks) >= K]
    labels = [p for p, _ in seq]
    toks = {p: t for p, t in seq}
    m_ctrl = []
    for i, pi in enumerate(labels):
        for j, pj in enumerate(labels):
            if i == j or j == i + 1:
                continue
            m_ctrl.append(match_len(toks[pi], toks[pj], K))
    hits = []
    for i in range(len(labels) - 1):
        p, q = labels[i], labels[i + 1]
        m = match_len(toks[p], toks[q], K)
        if m >= 1:
            pv = (1 + sum(1 for v in m_ctrl if v >= m)) / (1 + len(m_ctrl))
            hits.append(dict(pair=f"{p}->{q}", m=m, p=pv))
    return dict(n_consecutive=len(labels) - 1, n_ctrl=len(m_ctrl),
                m_ctrl_dist=dict(Counter(m_ctrl)),
                hits=sorted(hits, key=lambda h: h["p"])[:30])

if __name__ == "__main__":
    path = sys.argv[1]
    label = sys.argv[2] if len(sys.argv) > 2 else "zl"
    qmap = quire_streams(path)
    langs, _ = quire_languages(path)
    qt = run_quire_tests(qmap, langs)
    pages, order = parse(path)
    pt = run_page_test(pages, order)
    out = dict(label=label, quire=qt, page=pt)
    with open(f"data/reclame_test_{label}.json", "w") as f:
        json.dump(out, f, indent=1)
    print(f"== {label} ==")
    print("control m distribution:", qt["m_ctrl_dist"], " max:", qt["m_ctrl_max"])
    print("control m1 distribution:", qt["m1_ctrl_dist"], " max:", qt["m1_ctrl_max"])
    for r in qt["rows"]:
        print(f"  {r['pair']:>7s}  m={r['m']:2d} p={r['p']:.3f} p2={r['p2']:.3f} | "
              f"m1={r['m1']:2d} pf={r['p_fuzzy']:.3f} p2f={r['p2_fuzzy']:.3f}")
    print(f"  global S={qt['S']}  p={qt['p_global']:.4f}")
    print("page-level consecutive pairs:", pt["n_consecutive"], " controls:", pt["n_ctrl"])
    print("page control m dist:", pt["m_ctrl_dist"])
    for h in pt["hits"][:10]:
        print(f"  {h['pair']:>12s} m={h['m']} p={h['p']:.4f}")
