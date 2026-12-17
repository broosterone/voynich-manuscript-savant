#!/usr/bin/env python3
"""Q12 shared library.

Question (Codex repo study 151/152 follow-up): inside a paragraph body, can the
place where the scribe left space be predicted from the exact intervals of the
line above?

Data:
  glyph-map/words.tsv, letters.tsv   Ryan Allen glyph map, snapshot 2026-11-22,
                                    archive SHA-256 d0b9bf0b...b02e (CC BY 4.0)
  ZL3b-n.txt                        Zandbergen-Landini ZL 3b (CC0)

All coordinates are pixels of the Yale full-size JPEG named in words.tsv.
No word is given a meaning.
"""
import csv, math, collections

ZL = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt"
MAPDIR = "data/glyph-map"

MAX_GAP = 77          # study 152: a blank is 1..77 px; wider = interruption
WINDOW = 55           # 45 (baseline offset) + 10 (band half-width)
BAND = 10

class Line:
    __slots__ = ("page", "num", "marker", "type", "words", "image")
    def __init__(self, page, num):
        self.page, self.num = page, num
        self.marker = None
        self.type = None
        self.words = []
        self.image = None

def parse_zl_markers():
    """(page, line) -> (marker, type) from the ZL IVTFF locus tags."""
    out = {}
    for raw in open(ZL, encoding="utf-8"):
        if not raw.startswith("<"):
            continue
        inner = raw[1:raw.index(">")]
        parts = inner.split(",")
        locus = parts[0]
        typ = parts[1] if len(parts) > 1 else ""
        if "." not in locus or not typ:
            continue
        page, ln = locus.rsplit(".", 1)
        if not ln.isdigit():
            continue
        out[(page, int(ln))] = (typ[0], typ[1:2])
    return out

def parse_zl_language():
    """page -> Currier language tag ($L=A/B) from the ZL page headers."""
    out = {}
    for raw in open(ZL, encoding="utf-8"):
        if raw.startswith("<f") and "$L=" in raw:
            page = raw[1:raw.index(">")].split(".")[0].split(",")[0]
            for tok in raw.split():
                if tok.startswith("$L="):
                    out[page] = tok[3:]
    return out

def load_lines():
    """Build {(page, line): Line} from words.tsv, merged with ZL markers."""
    markers = parse_zl_markers()
    lines = {}
    with open(MAPDIR + "/words.tsv", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            page = row["page"]
            locus = row["locus"]
            ln = int(locus.rsplit(".", 1)[1])
            key = (page, ln)
            ln_obj = lines.get(key)
            if ln_obj is None:
                ln_obj = lines[key] = Line(page, ln)
            if ln_obj.image is None:
                ln_obj.image = row["image"]
            elif row["image"] != ln_obj.image:
                ln_obj.image = ""      # line assembled from several photos: not comparable

            ln_obj.words.append({
                "i": int(row["word"]),
                "id": row["word_id"],
                "reading": row["reading"].replace(" ", ""),
                "ink": (int(row["ink_x0"]), int(row["ink_y0"]), int(row["ink_x1"]), int(row["ink_y1"])),
                "trust": row["trust"],
            })
    for key, ln_obj in lines.items():
        ln_obj.words.sort(key=lambda w: w["i"])
        if key in markers:
            ln_obj.marker, ln_obj.type = markers[key]
    return lines

def load_tall_letters():
    """All single k/t/p/f letters with their exact ink box."""
    out = []
    with open(MAPDIR + "/letters.tsv", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row["eva"] not in ("k", "t", "p", "f"):
                continue
            wid = row["word_id"]
            parts = wid.split(".")
            page, ln, wname = parts[0], int(parts[-2]), parts[-1]
            out.append({
                "word_id": wid, "page": page, "line": ln,
                "wi": int(wname[1:]),
                "eva": row["eva"],
                "image": row["image"],
                "x0": int(row["x0"]), "x1": int(row["x1"]),
                "trust": row["trust"],
            })
    return out

def runs_of(words):
    """Split an ordered word list into maximal runs of consecutive indices with
    gap <= MAX_GAP (boxes that touch or overlap count as one run)."""
    runs = []
    cur = []
    for w in words:
        if not cur:
            cur = [w]
            continue
        prev = cur[-1]
        gap = w["ink"][0] - prev["ink"][2]
        if w["i"] == prev["i"] + 1 and gap <= MAX_GAP:
            cur.append(w)
        else:
            runs.append(cur)
            cur = [w]
    if cur:
        runs.append(cur)
    return runs

def documented_run(line, x, half=WINDOW, image=None):
    """Run of line covering [x-half, x+half], or None."""
    if line is None:
        return None
    if image is not None and line.image != image:
        return None
    for run in runs_of(line.words):
        if run[0]["ink"][0] <= x - half and run[-1]["ink"][2] >= x + half:
            return run
    return None

def blank_presence(run, x, band=BAND):
    """Fraction of [x-band, x+band] covered by inter-word blanks of the run."""
    lo, hi = x - band, x + band
    covered = 0.0
    for a, b in zip(run, run[1:]):
        g0, g1 = a["ink"][2], b["ink"][0]
        if g1 <= g0:
            continue
        cov = max(0.0, min(hi, g1) - max(lo, g0))
        covered += cov
    return covered / (hi - lo)

def precision(line, x, image=None):
    """Blank presence at x minus mean presence at x-45 and x+45, or None if the
    neighbourhood is not documented."""
    run = documented_run(line, x, image=image)
    if run is None:
        return None
    return blank_presence(run, x) - 0.5 * (blank_presence(run, x - 45) + blank_presence(run, x + 45))

def is_prose(line):
    return line is not None and line.type == "P"

def paragraph_neighbour(lines, line, offset):
    """The line at offset (-1/+1) if it exists and belongs to the same paragraph."""
    if line is None:
        return None
    nb = lines.get((line.page, line.num + offset))
    return nb
