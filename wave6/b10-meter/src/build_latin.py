"""Extract Latin control corpora from the downloaded Gutenberg texts."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import lib  # noqa: E402

RAW = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "latin_lines.json")

PROSE = {
    "Caesar": "pg218.txt",
    "Sallust": "pg7402.txt",
}
VERSE = {
    "Vergil_Aeneid": "pg227.txt",
    "Vergil_Georgics": "pg231.txt",
}

ENGLISH = set("the and of to in is that which with by for not as was on from his her their this be are at an it he she they we you or had has have were been but all".split())
LATIN = set("et in est non cum ad quod qui quae sed ut ex de hoc haec neque enim atque si ab ante apud post tam quam esse sunt fuit fuerunt ille illa hic".split())


def body(path):
    txt = open(path, encoding="utf-8", errors="replace").read().replace("\r\n", "\n")
    m = re.search(r"\*\*\* START OF THE PROJECT GUTENBERG EBOOK.*?\*\*\*", txt)
    if m:
        txt = txt[m.end():]
    m = re.search(r"\*\*\* END OF THE PROJECT GUTENBERG EBOOK", txt)
    if m:
        txt = txt[:m.start()]
    return txt


def clean_line(s):
    s = s.strip()
    s = s.replace("_", "").replace("#", "")
    return s


def latin_score(tokens):
    en = sum(t.lower() in ENGLISH for t in tokens)
    la = sum(t.lower() in LATIN for t in tokens)
    return la, en


def prose_paragraphs(path):
    paras = []
    cur = []
    for raw in body(path).split("\n"):
        s = clean_line(raw)
        if not s:
            if cur:
                paras.append(" ".join(cur))
                cur = []
            continue
        if re.search(r"[0-9\[\]{}*^|<>]", s):
            continue
        letters = [c for c in s if c.isalpha()]
        if letters and sum(c.isupper() for c in letters) / len(letters) > 0.7:
            continue
        cur.append(s)
    if cur:
        paras.append(" ".join(cur))
    keep = []
    for p in paras:
        toks = lib.latin_tokens(p)
        if len(toks) < 5:
            continue
        la, en = latin_score(toks)
        if en > la:
            continue
        keep.append(p)
    return keep


def verse_lines(path):
    out = []
    for raw in body(path).split("\n"):
        s = clean_line(raw)
        if not s:
            continue
        if s.endswith("-"):
            continue
        if re.search(r"[0-9\[\]{}*^|<>_]", s):
            continue
        toks = lib.latin_tokens(s)
        if not (3 <= len(toks) <= 12):
            continue
        letters = [c for c in s if c.isalpha()]
        if letters and sum(c.isupper() for c in letters) / len(letters) > 0.6:
            continue
        out.append(toks)
    return out


def main():
    data = {"prose": {}, "verse": {}}
    for name, fname in PROSE.items():
        paras = prose_paragraphs(os.path.join(RAW, fname))
        toks = [t for p in paras for t in lib.latin_tokens(p)]
        data["prose"][name] = {"paragraphs": paras, "n_tokens": len(toks)}
        print(f"prose {name}: {len(paras)} paragraphs, {len(toks)} tokens")
    for name, fname in VERSE.items():
        lines = verse_lines(os.path.join(RAW, fname))
        data["verse"][name] = {"lines": lines, "n_tokens": sum(len(x) for x in lines)}
        print(f"verse {name}: {len(lines)} lines, {data['verse'][name]['n_tokens']} tokens")
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
