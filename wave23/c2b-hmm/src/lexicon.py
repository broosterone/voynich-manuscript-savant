"""Unigram-LM segmentation EM for Naibbe-style tokens.

A token is 1 glyph (a unigram) or 2 glyphs (prefix+suffix). The glyph
inventory is unknown; we learn it with EM over a substring lexicon with
separate distributions for the three states (unigram U, prefix P, suffix S).
"""
import json
import math
from collections import Counter, defaultdict

MAXPIECE = 8
EPS = 1e-9
LOG_P1 = math.log(17 / 36)   # P(1-letter token)
LOG_P2 = math.log(19 / 36)   # P(2-letter token)

def logsumexp(xs):
    m = max(xs)
    return m + math.log(sum(math.exp(x - m) for x in xs))

class LexiconEM:
    def __init__(self, tokens, min_count=20, max_pieces=3000, cap=0, seed=0):
        self.cap = cap  # if >0, hard cap per state after every round
        self.tokens = tokens
        self.max_pieces = max_pieces
        # candidate pieces: all substrings with raw count >= min_count
        raw = Counter()
        for tok in tokens:
            L = len(tok)
            for i in range(L):
                for j in range(i + 1, min(L, i + MAXPIECE) + 1):
                    raw[tok[i:j]] += 1
        self.lex = {g: c for g, c in raw.items() if c >= min_count}
        for tok in tokens:  # the full token itself is always a candidate
            self.lex[tok] = max(self.lex.get(tok, 0), raw[tok])
        n = len(self.lex)
        # init probabilities proportional to raw counts, state-shared
        self.cU = Counter(); self.cP = Counter(); self.cS = Counter()
        for g, c in self.lex.items():
            self.cU[g] = c * 0.4; self.cP[g] = c * 0.3; self.cS[g] = c * 0.3
        self.nU = sum(self.cU.values()); self.nP = sum(self.cP.values()); self.nS = sum(self.cS.values())
        self.n = n

    def _lp(self, c, tot, g):
        return math.log((c.get(g, 0) + EPS) / (tot + EPS * self.n))

    def lpU(self, g): return self._lp(self.cU, self.nU, g)
    def lpP(self, g): return self._lp(self.cP, self.nP, g)
    def lpS(self, g): return self._lp(self.cS, self.nS, g)

    def segmentations(self, tok):
        cands = []
        if tok in self.cU:
            cands.append(((tok,), LOG_P1 + self.lpU(tok)))
        L = len(tok)
        for i in range(1, L):
            g1, g2 = tok[:i], tok[i:]
            if g1 in self.cP and g2 in self.cS:
                cands.append(((g1, g2), LOG_P2 + self.lpP(g1) + self.lpS(g2)))
        return cands

    def step(self, tokens=None):
        tokens = tokens if tokens is not None else self.tokens
        cU = Counter(); cP = Counter(); cS = Counter()
        ll = 0.0
        for tok in tokens:
            cands = self.segmentations(tok)
            if not cands:
                continue
            z = logsumexp([s for _, s in cands])
            ll += z
            for seg, s in cands:
                w = math.exp(s - z)
                if len(seg) == 1:
                    cU[seg[0]] += w
                else:
                    cP[seg[0]] += w; cS[seg[1]] += w
        self.cU, self.cP, self.cS = cU, cP, cS
        self.nU = sum(cU.values()); self.nP = sum(cP.values()); self.nS = sum(cS.values())
        # prune to max_pieces by total expected count
        total = Counter()
        for d in (cU, cP, cS):
            for g, c in d.items():
                total[g] += c
        if self.cap:
            for st, c in (("U", self.cU), ("P", self.cP), ("S", self.cS)):
                if len(c) > self.cap:
                    keep = set(g for g, _ in c.most_common(self.cap))
                    if st == "U": self.cU = Counter({g: v for g, v in c.items() if g in keep})
                    elif st == "P": self.cP = Counter({g: v for g, v in c.items() if g in keep})
                    else: self.cS = Counter({g: v for g, v in c.items() if g in keep})
            self.nU = sum(self.cU.values()); self.nP = sum(self.cP.values()); self.nS = sum(self.cS.values())
        if len(total) > self.max_pieces:
            keep = set(g for g, _ in total.most_common(self.max_pieces))
            self.cU = Counter({g: c for g, c in cU.items() if g in keep})
            self.cP = Counter({g: c for g, c in cP.items() if g in keep})
            self.cS = Counter({g: c for g, c in cS.items() if g in keep})
            self.nU = sum(self.cU.values()); self.nP = sum(self.cP.values()); self.nS = sum(self.cS.values())
        self.n = len(total)
        return ll

    def viterbi(self, tok):
        cands = self.segmentations(tok)
        if not cands:
            return (tok,)
        return max(cands, key=lambda x: x[1])[0]

    def export(self):
        return {"U": dict(self.cU), "P": dict(self.cP), "S": dict(self.cS),
                "nU": self.nU, "nP": self.nP, "nS": self.nS}

def main():
    import sys
    sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
    from common import DATA, read_cipher
    path = sys.argv[1] if len(sys.argv) > 1 else DATA + "/dev_cipher.txt"
    out = sys.argv[2] if len(sys.argv) > 2 else DATA + "/lexicon_dev.json"
    lines = read_cipher(path)
    tokens = [t for line in lines for t in line]
    print("tokens", len(tokens))
    model = LexiconEM(tokens)
    print("initial candidates", len(model.lex))
    for it in range(30):
        ll = model.step()
        print(it, "ll/token", round(ll / len(tokens), 4), "nU", len(model.cU), "nP", len(model.cP), "nS", len(model.cS))
    json.dump(model.export(), open(out, "w"))

if __name__ == "__main__":
    main()
