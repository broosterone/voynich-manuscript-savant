#!/usr/bin/env python3
"""Q43 - closing S115: can a lengths-only lead become a reading?

Subagent Q43, wave19/q43. Pre-registration: ../PRE-REGISTRATION.md.
Outputs data/q43_out.json. No word is assigned a meaning.
"""
import csv, json, re, sys, hashlib, random
from collections import defaultdict, Counter
from itertools import product

SHARED = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
FILES = {"ZL": SHARED + "/ZL3b-n.txt", "IT": SHARED + "/IT2a-n.txt"}
HERE = "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave19/q43"
LINE_RE = re.compile(r"^<(f\d+[rv])\.(\d+),([^>]*)>\s?(.*)$")
INLINE = re.compile(r"<[^$][^>]*>")
SEED = 20261217

# ---------------------------------------------------------------- parsing
def parse_lines(path):
    faces = defaultdict(dict)
    for raw in open(path, encoding="utf-8"):
        m = LINE_RE.match(raw.rstrip("\n"))
        if not m:
            continue
        face, num, flags, text = m.group(1), int(m.group(2)), m.group(3), m.group(4)
        if "P0" not in flags:
            continue
        text = text.split("<$>")[0]
        text = INLINE.sub("", text).strip()
        if text:
            faces[face][num] = text
    return {f: [(n, faces[f][n]) for n in sorted(faces[f])] for f in faces}

def parts_seps(text):
    return re.split(r"[.,]", text), re.findall(r"[.,]", text)

def n_commas(text):
    return text.count(",")

def groups(text, bits, pos):
    """bits: list of 0/1 per comma (0 join, 1 split); pos: [index]."""
    parts, seps = parts_seps(text)
    out = [parts[0]]
    for p, s in zip(parts[1:], seps):
        if s == ",":
            if bits[pos[0]] == 1:
                out.append(p)
            else:
                out[-1] += p
            pos[0] += 1
        else:
            out.append(p)
    return out

OPAQUE = re.compile(r"[?\[\]{}@]")

def window_groups(face_lines, nums, bits=None):
    d = dict(face_lines)
    k = sum(n_commas(d[n]) for n in nums)
    if bits is None:
        bits = [0] * k
    assert len(bits) == k, (len(bits), k)
    pos = [0]
    out = []
    for j, n in enumerate(nums):
        gs = groups(d[n], bits, pos)
        # a group whose reading is obscured by IVTFF markup is anonymous
        out.append([g if not OPAQUE.search(g) else "OPAQUE_%d_%d" % (j, i)
                    for i, g in enumerate(gs)])
    return out

def normalize_words(s):
    toks = s.split()
    out = []
    for t in toks:
        t = t.lower()
        t = t.strip("[](){}<>,;.:?!\"'")
        if t:
            out.append(t)
    return out

def load_verses(path):
    notices = defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            n = int(row["dernier_mot_notice"]) - int(row["premier_mot_notice"]) + 1
            words = normalize_words(row["texte_edite"])
            assert len(words) == n, (row["rang_du_vers"], len(words), n, row["texte_edite"])
            notices[int(row["notice"])].append((int(row["rang_du_vers"]), n, words))
    for k in notices:
        notices[k].sort()
    return dict(notices)

# ---------------------------------------------------------------- test A
def conflicts(lines_g, lines_w):
    """lines_g: list of group lists; lines_w: list of word lists (same counts)."""
    m = defaultdict(set)
    for gs, ws in zip(lines_g, lines_w):
        for g, w in zip(gs, ws):
            m[g].add(w)
    return sum(1 for g in m if len(m[g]) >= 2), {g: sorted(s) for g, s in m.items() if len(s) >= 2}

def orientation_scan(lines_g, lines_w):
    n = len(lines_g)
    best = None
    zero = 0
    for o in range(1 << n):
        bits = [(o >> j) & 1 for j in range(n)]
        gs = [list(reversed(g)) if b else g for g, b in zip(lines_g, bits)]
        c, det = conflicts(gs, lines_w)
        if c == 0:
            zero += 1
        if best is None or c < best["c"]:
            best = {"c": c, "orientation": bits, "detail": det}
    return {"C_min": best["c"], "best_orientation": best["orientation"],
            "best_detail": best["detail"], "n_zero_conflict_orientations": zero,
            "n_orientations": 1 << n}

def test_a(lines, verses):
    target = [n for (r, n, w) in verses if 441 <= r <= 450]
    words = [w for (r, n, w) in verses if 441 <= r <= 450]
    assert len(target) == 10
    nums = list(range(23, 33))
    d = dict(lines["f84v"]) if False else None
    face = dict(lines["f84v"])
    for n in nums:
        assert n in face, n
    k = sum(n_commas(face[n]) for n in nums)
    matches = []
    for bits in product((0, 1), repeat=k):
        gs = window_groups(lines["f84v"], nums, list(bits))
        if [len(g) for g in gs] == target:
            matches.append(list(bits))
    out = {"n_commas": k, "n_vectors": 2 ** k, "matching_vectors": matches}
    scans = []
    for bits in matches:
        gs = window_groups(lines["f84v"], nums, bits)
        s = orientation_scan(gs, words)
        s["comma_bits"] = bits
        scans.append(s)
    out["scans"] = scans
    out["C_min_over_all_conventions"] = min(s["C_min"] for s in scans) if scans else None
    out["n_zero_conflict_over_all"] = sum(s["n_zero_conflict_orientations"] for s in scans)
    out["groups"] = [window_groups(lines["f84v"], nums, m) for m in matches[:1]]
    return out

def test_a_control(verses, n_trials=100):
    words = [w for (r, n, w) in verses if 441 <= r <= 450]
    rng = random.Random(SEED)
    ok = 0
    neg = 0
    for t in range(n_trials):
        vocab = sorted({w for ws in words for w in ws})
        toks = ["t%04d" % i for i in range(len(vocab))]  # injective by construction
        rng.shuffle(toks)
        sub = dict(zip(vocab, toks))
        gs = [[sub[w] for w in ws] for ws in words]
        s = orientation_scan(gs, words)
        ok += (s["C_min"] == 0)
        # negative control: merge two frequent words to a single token
        freq = Counter(w for ws in words for w in ws)
        a, b = [w for w, _ in freq.most_common(2)]
        gs2 = [[("MERGED" if w in (a, b) else sub[w]) for w in ws] for ws in words]
        s2 = orientation_scan(gs2, words)
        neg += (s2["C_min"] >= 1)
    return {"trials": n_trials, "substitution_C_min_zero": ok, "merged_token_C_min_ge1": neg}

# ---------------------------------------------------------------- test B
def run_windows(lines, nlines):
    out = []
    for face, items in lines.items():
        nums = [n for n, _ in items]
        runs, cur = [], [nums[0]]
        for n in nums[1:]:
            if n == cur[-1] + 1:
                cur.append(n)
            else:
                runs.append(cur); cur = [n]
        runs.append(cur)
        for run in runs:
            for i in range(len(run) - nlines + 1):
                out.append((face, run[i:i + nlines]))
    return out

def window_ranges(lines, win):
    face, nums = win
    face_d = dict(lines[face])
    lo, hi = [], []
    for n in nums:
        t = face_d[n]
        k = n_commas(t)
        g0 = groups(t, [0] * k, [0])
        g1 = groups(t, [1] * k, [0])
        lo.append(len(g0)); hi.append(len(g1))
        assert hi[-1] - lo[-1] == k
    return lo, hi

def attainable(lo, hi, cap=200000):
    total = 1
    for a, b in zip(lo, hi):
        total *= (b - a + 1)
        if total > cap:
            return None
    return list(product(*[range(a, b + 1) for a, b in zip(lo, hi)]))

def verse_windows(notices, length, need=None):
    out = []
    for notice, vs in notices.items():
        counts = [n for (r, n, w) in vs]
        span = length if need is None else need
        for i in range(len(counts) - span + 1):
            out.append(tuple(counts[i:i + length]))
    return out

def prepare_ms(ms_w):
    """Precompute exact tuples and attainable sets (None = product too large)."""
    exact, att, ranges = [], [], []
    for lo, hi in ms_w:
        exact.append(tuple(lo))
        att.append(attainable(lo, hi))
        ranges.append((lo, hi))
    return exact, att, ranges

def count_prepared(prep, verse_counts):
    exact, att, ranges = prep
    vc = Counter(verse_counts)
    ex = sum(vc.get(t, 0) for t in exact)
    wi = 0
    for a in att:
        if a is not None:
            for t in a:
                wi += vc.get(t, 0)
    # fallback for windows whose attainable product exceeded the cap
    big = [r for r, a in zip(ranges, att) if a is None]
    if big:
        for t in vc:
            c = vc[t]
            for lo, hi in big:
                if all(lo[i] <= t[i] <= hi[i] for i in range(len(lo))):
                    wi += c
    return ex, wi

def permute_verses(notices, rng):
    out = {}
    for k, vs in notices.items():
        vs = vs[:]
        rng.shuffle(vs)
        out[k] = [(r, n, w) for (r, n, w) in vs]
    return out

def test_b(lines_by_ed, notices, nperm=200):
    res = {}
    rng = random.Random(SEED)
    for tag, nlines, need in [("all10", 10, None), ("s115_18", 18, 18)]:
        res[tag] = {}
        for ed, lines in lines_by_ed.items():
            ms = run_windows(lines, nlines)
            ranges = [window_ranges(lines, w) for w in ms]
            ms_lo = [r[0] for r in ranges]
            ms_hi = [r[1] for r in ranges]
            # for the 18-line windows the match is on the first 10 lines only
            ms_lo = [r[:10] for r in ms_lo]
            ms_hi = [r[:10] for r in ms_hi]
            prep = prepare_ms(list(zip(ms_lo, ms_hi)))
            vw = verse_windows(notices, 10, need)
            ex, wi = count_prepared(prep, vw)
            null_ex, null_wi = [], []
            for p in range(nperm):
                vw_p = verse_windows(permute_verses(notices, rng), 10, need)
                e, w = count_prepared(prep, vw_p)
                null_ex.append(e); null_wi.append(w)
            import statistics as st
            def summ(obs, null):
                p_ = (1 + sum(1 for x in null if x >= obs)) / (1 + len(null))
                return {"observed": obs, "null_mean": st.mean(null), "null_sd": st.pstdev(null),
                        "null_max": max(null), "p": p_}
            res[tag][ed] = {"n_ms_windows": len(ms), "n_verse_windows": len(vw),
                            "exact": summ(ex, null_ex), "within_ranges": summ(wi, null_wi)}
    return res

# ---------------------------------------------------------------- test C
def test_c(lines_by_ed, notices):
    out = {}
    for ed, lines in lines_by_ed.items():
        face = dict(lines["f84v"])
        out[ed] = {}
        for span, verses_span in [(range(23, 33), (441, 450)), (range(23, 41), (441, 452))]:
            nums = list(span)
            k = sum(n_commas(face[n]) for n in nums)
            target = [n for (r, n, w) in notices[11] if verses_span[0] <= r <= verses_span[1]]
            match = 0
            for bits in product((0, 1), repeat=k):
                gs = window_groups(lines["f84v"], nums, list(bits))
                match += ([len(g) for g in gs] == target)
            out[ed]["%d-%d_vs_%d-%d" % (nums[0], nums[-1], verses_span[0], verses_span[1])] = {
                "n_commas": k, "n_vectors": 2 ** k, "matching_vectors": match,
                "target": target}
    return out

# ---------------------------------------------------------------- main
def main():
    lines_by_ed = {ed: parse_lines(p) for ed, p in FILES.items()}
    notices = load_verses(HERE + "/data/vers.tsv")
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    out = {}
    if stage in ("a", "all"):
        out["A"] = {ed: test_a(lines, notices[11]) for ed, lines in lines_by_ed.items()}
        out["A_control"] = test_a_control(notices[11])
    if stage in ("b", "all"):
        out["B"] = test_b(lines_by_ed, notices)
    if stage in ("c", "all"):
        out["C"] = test_c(lines_by_ed, notices)
    path = HERE + "/data/q43_out.json"
    if stage == "all":
        json.dump(out, open(path, "w"), indent=1)
    else:
        old = {}
        try:
            old = json.load(open(path))
        except Exception:
            pass
        old.update(out)
        json.dump(old, open(path, "w"), indent=1)
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()

