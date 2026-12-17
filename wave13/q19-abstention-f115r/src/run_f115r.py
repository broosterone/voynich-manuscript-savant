"""Q19 Part A: f115r - text-only change-point check around the abstention.

Descriptive only: line-level text features cannot attribute a hand. The point is
whether the text resolves the Davis (after line 12) or Timm (after line 18)
boundary at all. Writes data/f115r.json. Pre-registration: ../PRE-REGISTRATION.md
"""
import json
import math
import random
import re
import sys
from collections import Counter

sys.path.insert(0, ".")
from lib_q19 import SHARED

PAGES = [("ZL", SHARED + "/ZL3b-n.txt"), ("IT", SHARED + "/IT2a-n.txt")]


def clean(body):
    body = re.sub(r"<[^>]*>", "", body)
    body = re.sub(r"\{[^}]*\}", "", body)
    body = re.sub(r"\[[^\]]*\]", "", body)
    return body.replace(",", ".")


def page_lines(path, page):
    """[(lineno, cleaned text)] for P0 lines of one page."""
    out = []
    for ln in open(path, encoding="utf-8"):
        m = re.match(r"<f([^.]+)\.(\d+),([^>]*)>", ln)
        if not m or m.group(1) != page:
            continue
        if not m.group(3).split(",")[0].endswith("P0"):
            continue
        out.append((int(m.group(2)), clean(ln.split(">", 1)[1])))
    return out


def units(s):
    out = []
    i = 0
    while i < len(s):
        if s.startswith("ch", i):
            out.append("C")
            i += 2
        elif s.startswith("sh", i):
            out.append("S")
            i += 2
        elif s[i].isalpha() and s[i].islower():
            out.append(s[i])
            i += 1
        else:
            i += 1
    return out


def llr(vectors, b):
    segs = [Counter(), Counter()]
    for i, v in enumerate(vectors):
        segs[0 if i < b else 1].update(v)
    total = Counter()
    for s in segs:
        total.update(s)
    N = sum(total.values())
    p = {c: v / N for c, v in total.items()}
    val = 0.0
    for s in segs:
        ns = sum(s.values())
        if not ns:
            continue
        for c, v in s.items():
            val += v * math.log((v / ns) / p[c])
    return val


def perm_test(vectors, boundary, reps=2000, seed=19, bmin=5, bmax=None):
    bmax = bmax or len(vectors) - 5
    obs = llr(vectors, boundary)
    all_b = {b: llr(vectors, b) for b in range(bmin, bmax + 1)}
    obs_max = max(all_b.values())
    b_max = max(all_b, key=all_b.get)
    rng = random.Random(seed)
    order = list(range(len(vectors)))
    ge = 0
    ge_max = 0
    null = []
    for _ in range(reps):
        rng.shuffle(order)
        perm = [vectors[i] for i in order]
        v = llr(perm, boundary)
        null.append(v)
        if v >= obs:
            ge += 1
        if max(llr(perm, b) for b in range(bmin, bmax + 1)) >= obs_max:
            ge_max += 1
    null.sort()
    return {"llr": obs, "p": (ge + 1) / (reps + 1),
            "max_llr": obs_max, "b_max": b_max, "p_max": (ge_max + 1) / (reps + 1),
            "null_median": null[len(null) // 2],
            "null_q95": null[int(0.95 * len(null))], "reps": reps}


def find_control_page(path, lang, min_lines=12, exclude=()):
    pages = []
    for ln in open(path, encoding="utf-8"):
        m = re.match(r"<f([^.]+)>.*\$L=([A-Z])", ln)
        if m and m.group(2) == lang and m.group(1) not in exclude:
            pages.append(m.group(1))
    for p in pages:
        if len(page_lines(path, p)) >= min_lines:
            return p
    return None


def vectors_of(lines):
    return [Counter(units(t)) for (_, t) in lines]


def main():
    out = {}
    for name, path in PAGES:
        lines = page_lines(path, "115r")
        vec = vectors_of(lines)
        res = {"page": name, "n_lines": len(lines),
               "paragraph_starts": sum(1 for ln in open(path, encoding="utf-8")
                                       if re.match(r"<f115r\.\d+,", ln) and "<%>" in ln),
               "hand_markers": [], "boundaries": {}}
        # hand markers from the raw file
        for ln in open(path, encoding="utf-8"):
            m = re.match(r"<f115r\.(\d+),.*?<@H=(\d)>", ln)
            if m:
                res["hand_markers"].append({"line": int(m.group(1)), "hand": int(m.group(2))})
        for b in (12, 18):
            res["boundaries"][str(b)] = perm_test(vec, b)
        out[name] = res

    # splice controls on ZL
    path = PAGES[0][1]
    base = page_lines(path, "115r")
    for label, lang in (("strong_CurrierA", "A"), ("weak_CurrierB", "B")):
        cp = find_control_page(path, lang, exclude=("115r",))
        other = page_lines(path, cp)[:12]
        vectors = vectors_of(base[:12]) + vectors_of(other)
        out["control_" + label] = {"page": cp, "n_lines": len(vectors),
                                   "boundary": 12,
                                   "test": perm_test(vectors, 12)}

    with open("data/f115r.json", "w") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
