"""MDL set-cover segmentation: cover all token types with U (whole tokens)
or P+S concatenations, minimising the number of lexicon entries, weighted
by token frequency. Then EM probability refinement."""
import sys
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import DATA, read_cipher
from collections import Counter, defaultdict

def greedy_cover(tokens):
    types = Counter(tokens)
    P, S, U = set(), set(), set()
    uncovered = dict(types)

    def splits(t):
        return [(t[:i], t[i:]) for i in range(1, len(t))]

    steps = 0
    while uncovered:
        steps += 1
        # index uncovered tokens
        pref = defaultdict(list)   # p -> [(t, s)]
        suff = defaultdict(list)   # s -> [(t, p)]
        for t, c in uncovered.items():
            for p, s in splits(t):
                pref[p].append((t, s))
                suff[s].append((t, p))
        best = None  # (score, kind, payload, gain)
        for t, c in uncovered.items():
            if t not in U:
                cand = (c / 1.0, "U", t)
                if best is None or cand[0] > best[0]:
                    best = cand
        seen = set()
        for t, c in uncovered.items():
            for p, s in splits(t):
                cost = (p not in P) + (s not in S)
                if cost == 0:
                    continue
                key = (p, s)
                if key in seen:
                    continue
                seen.add(key)
                gain = set()
                for tt, ss in pref.get(p, []):
                    if ss == s or ss in S:
                        gain.add(tt)
                for tt, pp in suff.get(s, []):
                    if pp == p or pp in P:
                        gain.add(tt)
                g = sum(uncovered[x] for x in gain)
                score = g / cost
                if best is None or score > best[0]:
                    best = (score, "PS", (p, s), g)
        score, kind, payload = best[0], best[1], best[2]
        if kind == "U":
            U.add(payload)
        else:
            p, s = payload
            P.add(p); S.add(s)
        # recompute covered
        new_unc = {}
        for t, c in uncovered.items():
            if t in U:
                continue
            ok = False
            for p, s in splits(t):
                if p in P and s in S:
                    ok = True
                    break
            if not ok:
                new_unc[t] = c
        if len(new_unc) == len(uncovered):
            raise RuntimeError("no progress")
        uncovered = new_unc
        if steps % 50 == 0:
            print("step", steps, "lex", len(U) + len(P) + len(S), "uncovered types", len(uncovered), "tokens", sum(uncovered.values()))
    return U, P, S

def main():
    lines = read_cipher(DATA + "/dev_cipher.txt")
    tokens = [t for l in lines for t in l]
    U, P, S = greedy_cover(tokens)
    print("final lexicon U", len(U), "P", len(P), "S", len(S), "total", len(U) + len(P) + len(S))
    import json
    json.dump({"U": sorted(U), "P": sorted(P), "S": sorted(S)},
              open(DATA + "/cover_dev.json", "w"), indent=0)

main()
