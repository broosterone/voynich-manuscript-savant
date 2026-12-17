"""E2 - Can a corpus's own unigram word lexicon recover its spaces?

Split tokens in half: lexicon from first half, Viterbi segmentation of the
space-free second half, boundary F1 against the true spaces.
"""
import json, math, random, statistics
from collections import Counter

RAW = json.load(open("/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave3/c4-battery/data/corpora_full.json"))

def flatten(v):
    out = []
    for x in v:
        if isinstance(x, list):
            out.extend(flatten(x))
        else:
            out.append(x)
    return out

CORPORA = {k: flatten(v) for k, v in RAW.items()}

def merge_digraphs(tokens, digraphs=("ch", "sh", "ee")):
    out = []
    for w in tokens:
        s = w
        for d in digraphs:
            s = s.replace(d, d[0].upper())
        out.append(s.lower())
    return out

class Segmenter:
    def __init__(self, train_tokens):
        self.counts = Counter(train_tokens)
        self.total = sum(self.counts.values())
        self.maxlen = min(20, max((len(w) for w in self.counts), default=1))
        self.char = Counter()
        for w, c in self.counts.items():
            self.char.update(w * c)
        ctot = sum(self.char.values()) or 1
        self.pchar = {c: n / ctot for c, n in self.char.items()}
        self.min_pchar = min(self.pchar.values()) if self.pchar else 1e-9
        self.p_stop = 1.0 / max(2.0, sum(len(w) * c for w, c in self.counts.items()) / max(1, self.total))

    def word_score(self, w):
        n = self.counts.get(w, 0)
        if n:
            return math.log(n / self.total)
        s = math.log(0.5)
        for c in w:
            s += math.log(self.pchar.get(c, self.min_pchar * 0.01))
        s += (len(w) - 1) * math.log(self.p_stop)
        return s

    def segment(self, text):
        L = len(text)
        best = [(-1e18, 0)] * (L + 1)
        best[0] = (0.0, 0)
        for i in range(1, L + 1):
            for ln in range(1, min(self.maxlen, i) + 1):
                w = text[i - ln:i]
                sc = best[i - ln][0] + self.word_score(w)
                if sc > best[i][0]:
                    best[i] = (sc, ln)
        bounds, i = [], L
        while i > 0:
            ln = best[i][1]
            i -= ln
            if i > 0:
                bounds.append(i)
        return sorted(bounds)

def f1(pred, true, L):
    P, R = len(pred), len(true)
    tp = len(set(pred) & set(true))
    p = tp / P if P else 0.0
    r = tp / R if R else 0.0
    return (2 * p * r / (p + r)) if p + r else 0.0

def evaluate(tokens, n=10000, seed=1):
    toks = tokens[:n]
    half = len(toks) // 2
    train, test = toks[:half], toks[half:]
    text = "".join(test)
    true = []
    pos = 0
    for w in test[:-1]:
        pos += len(w)
        true.append(pos)
    seg = Segmenter(train)
    pred = seg.segment(text)
    base = f1(pred, true, len(text))
    # shuffled-boundary control
    rng = random.Random(seed)
    lens = [len(w) for w in test]
    sh = []
    for _ in range(20):
        rng.shuffle(lens)
        p = 0
        s = []
        for ln in lens[:-1]:
            p += ln
            s.append(p)
        sh.append(f1(pred, s, len(text)))
    # oracle lexicon (from test itself) - secondary diagnostic, not pre-registered
    oracle = Segmenter(test)
    pred_o = oracle.segment(text)
    base_o = f1(pred_o, true, len(text))
    return {"n_tokens": len(toks), "F1": round(base, 4),
            "F1_shuffled_mean": round(statistics.mean(sh), 4),
            "F1_shuffled_sd": round(statistics.pstdev(sh), 4),
            "F1_oracle_lexicon": round(base_o, 4),
            "vocab_train": len(seg.counts), "oov_token_rate": round(sum(1 for w in test if w not in seg.counts) / len(test), 4)}

res = {}
for name in ["ZL", "IT", "LATIN", "ITALIAN"]:
    res[name] = evaluate(CORPORA[name], n=10000)
    res[name + "_20k"] = evaluate(CORPORA[name], n=20000)
# Italian stability across 5 random subsamples
random.seed(7)
it_subs = []
for k in range(5):
    sub = random.sample(CORPORA["ITALIAN"], 10000)
    it_subs.append(evaluate(sub, n=10000)["F1"])
res["ITALIAN_subsample_F1"] = it_subs
# digraph variant for the Voynich corpora
for name in ["ZL", "IT"]:
    res[name + "_digraphs"] = evaluate(merge_digraphs(CORPORA[name]), n=10000)
print(json.dumps(res, indent=1))
json.dump(res, open("data/e2_space_recovery.json", "w"), indent=1)
