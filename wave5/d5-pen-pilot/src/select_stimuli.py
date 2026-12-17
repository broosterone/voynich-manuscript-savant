#!/usr/bin/env python3
"""Select short Voynich words as writing stimuli for the D5 pen pilot.

Reads the shared read-only ZL/IT/GC transcriptions, keeps clean short tokens
(2-4 EVA glyphs), stratifies by glyph count, and writes 64 stimuli plus 8
line templates.

IVTFF subset: locus lines <page.line,meta> text; word separators '.' and ',';
[a:b] uncertain reading -> first option; {..} ligature -> kept but flagged;
@NNN; high-ascii and '?' -> token excluded.
"""
import csv, json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path

SHARED = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
OUT = Path(__file__).resolve().parent.parent / "data"
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt", "GC": "GC2a-n.txt"}

# EVA multi-letter glyph units, longest first.
UNITS = ["cth", "ckh", "cph", "cfh", "sh", "ch", "qo"]
ALLOWED = set("aoeinmlrshctkpfdyq")
LOCUS_RE = re.compile(r"^<([^>]+)>[ \t]*(.*)$")
HIGH_ASCII_RE = re.compile(r"@(\d{3});")
INLINE_RE = re.compile(r"<![^>]*>")


def clean(body: str):
    """Return list of (token, flags). flags: set of {'uncertain','ligature','bad'}."""
    body = INLINE_RE.sub("", body)
    body = body.replace("<%>", "").replace("<$>", "")
    out, cur, flags, i = [], [], set(), 0
    def flush():
        nonlocal cur, flags
        if cur:
            out.append(("".join(cur), set(flags)))
        cur, flags = [], set()
    while i < len(body):
        c = body[i]
        if c in ".,":
            flush(); i += 1; continue
        if c == "[":
            j = body.find("]", i)
            if j == -1:
                cur.append(body[i + 1:]); flags.add("uncertain"); i = len(body); continue
            inner = body[i + 1:j]
            depth, k = 0, 0
            for k, ch in enumerate(inner):
                if ch == "{": depth += 1
                elif ch == "}": depth -= 1
                elif ch == ":" and depth == 0: break
            else:
                k = len(inner)
            cur.append(inner[:k]); flags.add("uncertain"); i = j + 1; continue
        if c == "{":
            j = body.find("}", i)
            if j == -1:
                cur.append(body[i + 1:]); flags.add("ligature"); i = len(body); continue
            cur.append(body[i + 1:j]); flags.add("ligature"); i = j + 1; continue
        if c == "@" and HIGH_ASCII_RE.match(body, i):
            m = HIGH_ASCII_RE.match(body, i)
            cur.append("@" + m.group(1)); flags.add("bad"); i = m.end(); continue
        if c == "?":
            cur.append(c); flags.add("bad"); i += 1; continue
        if c == "-":
            flush(); i += 1; continue
        cur.append(c); i += 1
    flush()
    return out


def glyph_count(tok: str) -> int:
    s = tok
    for u in UNITS:
        s = s.replace(u, "X")
    return len(s)


def eva_units(tok: str):
    units, i = [], 0
    while i < len(tok):
        for u in UNITS:
            if tok.startswith(u, i):
                units.append(u); i += len(u); break
        else:
            units.append(tok[i]); i += 1
    return units


def load(path: Path):
    toks = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = LOCUS_RE.match(line)
        if not m:
            continue
        locus, body = m.groups()
        if "." not in locus:      # page header line
            continue
        toks.extend(clean(body))
    return toks


def main():
    counts, clean_counts = {}, {}
    for name, fn in FILES.items():
        p = SHARED / fn
        if not p.exists():
            print(f"missing {p}", file=sys.stderr); continue
        toks = load(p)
        ok = []
        for t, fl in toks:
            if "bad" in fl or "uncertain" in fl or "ligature" in fl:
                continue
            if not set(t) <= ALLOWED or not t:
                continue
            ok.append(t)
        counts[name] = Counter(ok)
        clean_counts[name] = sum(counts[name].values())
        print(f"{name}: {len(toks)} raw tokens, {sum(counts[name].values())} clean tokens, "
              f"{len(counts[name])} distinct")

    zl = counts["ZL"]
    # eligible short words, present in all three transcriptions (conservative)
    cand = []
    for t, n in zl.items():
        g = glyph_count(t)
        if 2 <= g <= 4 and n >= 20 and t.isascii():
            # IT is a second EVA transcription: require it to agree the word exists.
            # GC uses the v101 alphabet, so string comparison there is meaningless.
            if counts["IT"].get(t, 0) >= 5:
                cand.append((t, g, n))
    cand.sort(key=lambda x: (-x[2], x[0]))

    # stratify by glyph count with a cap per 2-glyph skeleton to keep shapes diverse
    quota = {2: 16, 3: 24, 4: 24}
    chosen, per_skel = [], Counter()
    for g in (2, 3, 4):
        pool = [c for c in cand if c[1] == g]
        for t, _, n in pool:
            if len([c for c in chosen if c[1] == g]) >= quota[g]:
                break
            skel = t[:2]
            if per_skel[skel] >= 4:
                continue
            chosen.append((t, g, n)); per_skel[skel] += 1

    chosen.sort(key=lambda x: (x[1], -x[2], x[0]))
    # eight line templates of eight words, shuffled once with a fixed seed
    words = [c[0] for c in chosen]
    rng_state = 20261216
    def next_rand():
        nonlocal rng_state
        rng_state = (1103515245 * rng_state + 12345) % (2**31)
        return rng_state / 2**31
    for _ in range(20):  # shuffle
        for i in range(len(words) - 1, 0, -1):
            j = int(next_rand() * (i + 1))
            words[i], words[j] = words[j], words[i]
    templates = [words[k * 8:(k + 1) * 8] for k in range(8)]

    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "stimuli.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["set", "position", "eva", "glyph_count", "freq_ZL", "freq_IT"])
        for ti, tpl in enumerate(templates, 1):
            for pi, t in enumerate(tpl, 1):
                g = glyph_count(t)
                w.writerow([f"T{ti}", pi, t, g, zl.get(t, 0), counts["IT"].get(t, 0)])
    stats = {
        "clean_tokens": {k: v for k, v in clean_counts.items()},
        "distinct_clean": {k: len(v) for k, v in counts.items()},
        "selected": len(chosen),
        "by_glyph_count": {g: sum(1 for c in chosen if c[1] == g) for g in (2, 3, 4)},
        "freq_range": [min(c[2] for c in chosen), max(c[2] for c in chosen)],
        "initials": dict(Counter(eva_units(c[0])[0] for c in chosen)),
        "templates": templates,
        "GC_note": "GC2a-n.txt uses the v101 alphabet; string-level comparison with EVA is not meaningful.",
    }
    (OUT / "stimulus_stats.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in stats.items() if k != "templates"}, indent=2))
    print("wrote", OUT / "stimuli.csv")


if __name__ == "__main__":
    main()
