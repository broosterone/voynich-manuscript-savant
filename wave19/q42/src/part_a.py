#!/usr/bin/env python3
"""Q42 part A: exact 2016 entry, word order, and attribution of the letter gap.

Reads data/page84.bbox.html (pdftotext -bbox of Q16-1006 p.84) and
data/wlc_lexicon.json. Writes data/part_a_results.json.
"""
import json
import math
import re
from collections import Counter
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
DATA = HOME / "data"

# 2018 quotation, logical (RTL) order, as printed in Moment (2018-11-15).
SEQ_2018 = "המצות ועשה לה הכהן איש אליו לביתו ו עלי אנשיו".split()
# 2016 VMS line as printed in the paper (matches voynich.now f1r.1).
VMS_LINE = "VAS92 9FAE AR APAM ZOE ZOR9 QOR92 9 FOR ZOE89".split()

def hebrew_words_from_bbox(path):
    lines = {}
    for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', path.read_text(encoding="utf8")):
        x0, y0, x1, y1, txt = float(m[1]), float(m[2]), float(m[3]), float(m[4]), m[5]
        if not re.search("[\u0590-\u05FF]", txt):
            continue
        if y0 > 500:  # only the sentence lines (y~368,382); later examples sit at y>599
            continue
        key = round(y0, 1)
        lines.setdefault(key, []).append((x0, txt))
    out = []
    for y in sorted(lines):
        for x, txt in sorted(lines[y]):
            # bbox strings are visual left-to-right: reverse letters,
            # map the extraction's Latin N back to final nun.
            w = txt[::-1]
            w = w.replace("N", "ן")
            w = re.sub("[^\u05D0-\u05EA]", "", w)
            if w:
                out.append((y, x, w))
    return out

def wlc_words(books):
    for verses in books.values():
        for ws in verses.values():
            yield from ws

def norm22(w):
    return w.translate(str.maketrans("ךםןףץ", "כמנפצ"))

def main():
    res = {}
    words = hebrew_words_from_bbox(DATA / "page84.bbox.html")
    printed = [w for _, _, w in words]
    res["printed_2016_reading_order"] = printed
    res["seq_2018"] = SEQ_2018
    # direction comparison
    res["printed_equals_reverse_2018_with_het"] = printed == [("לביחו" if w == "לביתו" else w) for w in reversed(SEQ_2018)]
    res["printed_equals_reverse_2018"] = printed == list(reversed(SEQ_2018))
    # per-position differences against the reversed 2018 sequence
    rev = list(reversed(SEQ_2018))
    res["diff_vs_reverse_2018"] = [
        {"pos": i + 1, "printed": p, "reverse_2018": q}
        for i, (p, q) in enumerate(zip(printed, rev)) if p != q
    ]
    # alternative: printed read in natural RTL direction (reverse of x order)
    res["printed_rtl_reading"] = list(reversed(printed))

    books = json.loads((DATA / "wlc_lexicon.json").read_text())
    all_words = list(wlc_words(books))
    cnt = Counter(all_words)
    # T1: whole-word counts
    res["T1_counts_27"] = {"לביתו": cnt.get("לביתו", 0), "לביחו": cnt.get("לביחו", 0)}
    cnt22 = Counter(norm22(w) for w in all_words)
    res["T1_counts_22"] = {"לביתו": cnt22.get("לביתו", 0), "לביחו": cnt22.get("לביחו", 0)}

    # T2: character trigram, 34-book corpus (Ps, Isa, Jer, Ezek, Job held out)
    hold = {"Ps", "Isa", "Jer", "Ezek", "Job"}
    train = [w for k, verses in books.items() if k not in hold for ws in verses.values() for w in ws]
    trig = Counter()
    for w in train:
        s = " " + w + " "
        for i in range(len(s) - 2):
            trig[s[i:i+3]] += 1
    vocab = set("אבגדהוזחטיכלמנסעפצקרשת ") | {"ך","ם","ן","ף","ץ"}
    total = sum(trig.values()) + 0.1 * len(vocab)

    def score(seq):
        s = " " + " ".join(seq) + " "
        return sum(math.log10((trig[s[i:i+3]] + 0.1) / total) for i in range(len(s) - 2))

    s_het = score([("לביחו" if w == "לביתו" else w) for w in SEQ_2018])
    s_tav = score(SEQ_2018)
    res["T2_log10_het"] = s_het
    res["T2_log10_tav"] = s_tav
    res["T2_delta_tav_minus_het"] = s_tav - s_het
    res["train_tokens"] = len(train)

    (DATA / "part_a_results.json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(json.dumps(res, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
