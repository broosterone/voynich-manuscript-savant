"""T2 - reserved elements: secondary-mark family (Q40, pre-registered).

Round-15 constraints: at most 4 distinct marks, at most 9 bases, a mark never
starts a word, a base carries at most one mark, no mark is a base.
Admissible marks I0 = signs with zero word-initial occurrences.
c(b, m) = occurrences of m immediately after b in interior words (positions
2..n-1 of a row).  M(Mset) = max explained occurrences with mark set Mset:
greedy on sorted weights with distinct bases (optimal for the partition
matroid).  Mmax = max over |Mset| <= 4.
"""
import itertools

MAX_MARKS = 4
MAX_BASES = 9


def tally(rows):
    """rows: list of rows, each a list of glyph lists.

    Returns (initial_counts, pair_counts, total_interior_signs,
             total_tokens, interior_words).
    """
    initial = {}
    pairs = {}
    total_signs = 0
    n_tok = 0
    n_int = 0
    for row in rows:
        for g in row:
            n_tok += 1
            if g:
                initial[g[0]] = initial.get(g[0], 0) + 1
                for x in g:
                    initial.setdefault(x, 0)
        for w in row[1:-1]:
            n_int += 1
            total_signs += len(w)
            for j in range(1, len(w)):
                b, m = w[j - 1], w[j]
                pairs[(b, m)] = pairs.get((b, m), 0) + 1
    return initial, pairs, total_signs, n_tok, n_int


def admissible(initial):
    signs = set(initial)
    return sorted(s for s in signs if initial[s] == 0)


def best_family(pairs, I0, max_marks=MAX_MARKS, max_bases=MAX_BASES,
                top_marks=None):
    """Exact max over mark subsets (|M| <= max_marks) of explainable pairs.

    Returns (best_total, best_marks, best_bases, n_ties).
    """
    pool = I0
    if top_marks is not None and len(pool) > top_marks:
        score = {}
        for m in pool:
            score[m] = max([c for (b, mm), c in pairs.items() if mm == m] or [0])
        pool = sorted(pool, key=lambda m: (-score[m], m))[:top_marks]
    best = -1
    best_sets = []
    for k in range(1, max_marks + 1):
        for M in itertools.combinations(pool, k):
            Mset = set(M)
            items = sorted(((c, b, m) for (b, m), c in pairs.items()
                            if m in Mset and b not in Mset), reverse=True)
            used = set()
            tot = 0
            chosen = []
            for c, b, m in items:
                if len(used) >= max_bases:
                    break
                if b in used:
                    continue
                used.add(b)
                chosen.append((b, m, c))
                tot += c
            if tot > best:
                best = tot
                best_sets = [(Mset, chosen)]
            elif tot == best:
                best_sets.append((Mset, chosen))
    return best, best_sets


def summarize_family(best_sets):
    M, chosen = best_sets[0]
    return {"marks": sorted(M), "bases": sorted(b for b, m, c in chosen),
            "n_mark_sets_tied": len(best_sets),
            "explained": sum(c for b, m, c in chosen)}
