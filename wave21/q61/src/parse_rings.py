"""Q61 - extract zodiac label lines with ring assignment from the shared ZL3b transcription.

Ring assignment follows the transcriber's comments, with the same keyword mapping as
the Codex study (research/2026-12-11-zodiaque-anneaux/zodiaque.py) so that the
replication uses the same ring inventory. Counts only at this stage: no form or
length statistic is computed here.
"""
import json, re, sys

ZL = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt"
OUT = sys.argv[1] if len(sys.argv) > 1 else "data/labels_rings.json"


def anneau_de(commentaire):
    c = commentaire.lower()
    if "central" in c: return "centre"
    if "top row" in c: return "haut"
    if "middle" in c or "second ring" in c: return "milieu"
    if "outer" in c: return "exterieur"
    if "inner" in c: return "interieur"
    return None


def clean_text(t):
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = t.replace("{", "").replace("}", "").replace(",", ".").replace("!", "").replace("%", "")
    return t


def lire():
    out, page, zod, anneau = [], None, False, None
    for line in open(ZL, encoding="latin-1"):
        m = re.match(r"<(f\w+)>\s+<!(.*)>", line)
        if m:
            page, zod, anneau = m.group(1), "$I=Z" in m.group(2), None
            continue
        if not zod:
            continue
        if line.startswith("#"):
            low = line.lower()
            if "label" in low or re.match(r"#\s*(inner|outer|middle|top row|central)", low):
                a = anneau_de(line)
                if a:
                    anneau = a
            continue
        m = re.match(r"<(f\w+)\.(\d+\w*),.Lz>\s*(?:<!(\d\d:\d\d)>)?(.*)", line)
        if not m:
            continue
        words = [w for w in re.split(r"[.\s]+", clean_text(m.group(4))) if w]
        out.append(dict(page=page, locus=m.group(2), ring=anneau, clock=m.group(3),
                        words=words, readable=bool(words) and all(re.fullmatch(r"[a-z]+", w) for w in words)))
    return out


if __name__ == "__main__":
    E = lire()
    import collections
    c = collections.Counter((e["page"], e["ring"]) for e in E)
    pages = []
    for e in E:
        if e["page"] not in pages:
            pages.append(e["page"])
    for p in pages:
        print(p, {a: n for (q, a), n in c.items() if q == p},
              "illisibles", sum(1 for e in E if e["page"] == p and not e["readable"]))
    print("total", len(E), "readable", sum(e["readable"] for e in E))
    json.dump(E, open(OUT, "w"), ensure_ascii=False, indent=0)
