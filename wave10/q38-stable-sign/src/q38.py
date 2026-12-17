"""Q38 production analysis: repeat-identity statistics for the Voynich manuscript.

Statistics (all computed identically for every corpus):

P1  repeated-sign prediction skill
    Cases: word tokens whose multiset has exactly one distinct sign repeated
    (count >= 2).  The predictor is a leave-one-out naive Bayes over
    word-internal co-occurrence (smoothing alpha = 0.5) that scores a
    candidate repeated sign by the product of its smoothed co-occurrence
    probabilities with every other sign of the word.  Skill = accuracy minus
    the accuracy of always predicting the most frequent repeated sign;
    normalised skill = (acc - base) / (1 - base).

P2  doublet share: adjacent identical pairs / all repeat events.

P3  repeat-identity concentration: share of repeat events carried by the
    five most-repeating signs.

P4  2,1,1,1 census: for words with profile exactly (2,1,1,1), the five most
    frequent repeated signs and their share.

Sign alphabets are used as they come, except that high-ascii references
@NNN are mapped to one private-use sign and tokens containing '?' are
dropped.  Nothing is ever rewritten outside this directory.
"""
import collections
import json
import math
import random
import sys

import corpora as C


# ---------- cleaning ----------

def clean_words(words):
    """Map @NNN to one sign; drop tokens with unreadable '?' characters."""
    import re
    out = []
    for w in words:
        if "?" in w:
            continue
        w = re.sub(r"@(\d{3})", lambda m: chr(0xE000 + int(m.group(1))), w)
        if w:
            out.append(w)
    return out


# ---------- statistics ----------

def repeat_cases(words):
    cases = []
    for w in words:
        c = collections.Counter(w)
        rep = [s for s, k in c.items() if k >= 2]
        if len(rep) != 1:
            continue
        s = rep[0]
        rest = list(w)
        rest.remove(s)
        rest.remove(s)
        cases.append((tuple(sorted(rest)), s))
    return cases


def loo_accuracy(cases, alpha=0.5):
    cooc = collections.Counter()
    n = collections.Counter()
    target = collections.Counter()
    for rest, s in cases:
        target[s] += 1
        n[s] += 1
        for t in rest:
            cooc[(s, t)] += 1
    signs = sorted(target)
    correct = 0
    top = target.most_common(1)[0][0]
    base_correct = 0
    for rest, s in cases:
        for t in rest:
            cooc[(s, t)] -= 1
        n[s] -= 1
        scores = {}
        for cand in signs:
            nc = n[cand]
            if nc <= 0:
                scores[cand] = -1e9
                continue
            sc = 0.0
            for t in rest:
                sc += math.log((cooc.get((cand, t), 0) + alpha) / (nc + alpha * len(signs)))
            scores[cand] = sc
        n[s] += 1
        for t in rest:
            cooc[(s, t)] += 1
        pred = max(scores, key=scores.get)
        correct += pred == s
        base_correct += top == s
    m = len(cases)
    return (correct / m if m else float("nan"),
            base_correct / m if m else float("nan"),
            m)


def repeat_events(words):
    n = collections.Counter()
    r = collections.Counter()
    for w in words:
        c = collections.Counter(w)
        for s, k in c.items():
            n[s] += k
            if k > 1:
                r[s] += k - 1
    return n, r


def doublet_share(words):
    adj = 0
    for w in words:
        for i in range(1, len(w)):
            if w[i] == w[i - 1]:
                adj += 1
    tot = sum(r for r in repeat_events(words)[1].values())
    return adj / tot if tot else float("nan")


def top5_share(words):
    _, r = repeat_events(words)
    tot = sum(r.values())
    return sum(sorted(r.values(), reverse=True)[:5]) / tot if tot else float("nan")


def profile_census(words, profile=(2, 1, 1, 1), top=5):
    r = collections.Counter()
    m = 0
    for w in words:
        c = collections.Counter(w)
        prof = tuple(sorted((k for k in c.values() if k >= 1), reverse=True))
        if prof != profile:
            continue
        m += 1
        rep = [s for s, k in c.items() if k >= 2]
        if len(rep) == 1:
            r[rep[0]] += 1
    tot = sum(r.values())
    return {"words": m, "repeat_words": tot,
            "top": [[s, k] for s, k in r.most_common(top)],
            "top5_share": (sum(k for _, k in r.most_common(top)) / tot if tot else float("nan"))}


def summarize(words, label):
    words = clean_words(words)
    acc, base, m = loo_accuracy(repeat_cases(words))
    return {
        "corpus": label,
        "tokens": len(words),
        "types": len(set(words)),
        "signs": len(set("".join(words))),
        "cases": m,
        "acc": acc,
        "base": base,
        "skill": acc - base,
        "nskill": (acc - base) / (1 - base) if base < 1 else float("nan"),
        "doublet": doublet_share(words),
        "top5": top5_share(words),
        "census21111": profile_census(words),
    }


if __name__ == "__main__":
    pass
