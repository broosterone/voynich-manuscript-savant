#!/usr/bin/env python3
"""Q20 / T1 - Selectivity of the circle-presence association (study 143).

Data: zodiac circular-text loci (@C*) of ZL3b-n.txt and IT2a-n.txt.
Pre-registered in PRE-REGISTRATION.md. Pure standard library.
"""
import os, sys, re, json, itertools, statistics, random
from collections import defaultdict, Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ivtff import clean_text

DATA = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
os.makedirs(OUT, exist_ok=True)

SIGNS = {
    "AR": ["f70v1", "f71r"], "TA": ["f71v", "f72r1"], "GE": ["f72r2"],
    "CA": ["f72r3"], "LE": ["f72v3"], "VI": ["f72v2"], "LI": ["f72v1"],
    "SC": ["f73r"], "SA": ["f73v"], "PI": ["f70v2"],
}
DOUBLE = ["AR", "TA"]
SINGLE = ["GE", "CA", "LE", "VI", "LI", "SC", "SA", "PI"]
ROLES = {
    "T_fle": ["CA", "LE", "SC", "PI"],
    "T_mel": ["TA", "GE", "VI"],
    "A_luna": ["AR", "CA", "SC"],
    "A_merc": ["GE", "SA"],
    "A_venus": ["TA", "LI"],
}
ROLE_NAMES = list(ROLES)

def circular_words(path):
    """{page: set(words)} from circular (@C*) loci only.
    Local reader: unlike ivtff.parse, it keeps text lines whose body starts
    with an inline comment (the ZL circular lines all start with <!HH:MM>)."""
    out = defaultdict(set)
    nlines = 0
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip("\n")
        mt = re.match(r"^<([^>]+)>\s+(.*)$", line)
        if not mt:
            continue
        locus, body = mt.group(1), mt.group(2)
        m2 = re.match(r"^([^.]+)\.(\d+),(\S*)$", locus)
        if not m2:
            continue
        page, code = m2.group(1), m2.group(3)
        kind = code[1] if len(code) > 1 and code[0] in "@+=*&~" else code[:1]
        if kind != "C":
            continue
        toks = clean_text(body)
        if toks:
            out[page].update(toks)
            nlines += 1
    return out, nlines

def sign_sets(edition_words):
    """{sign: set(words)} for one edition."""
    d = {}
    for s, panels in SIGNS.items():
        ws = set()
        for p in panels:
            ws |= edition_words.get(p, set())
        d[s] = ws
    return d

def main():
    zl, zl_lines = circular_words(os.path.join(DATA, "ZL3b-n.txt"))
    it, it_lines = circular_words(os.path.join(DATA, "IT2a-n.txt"))
    zl_s, it_s = sign_sets(zl), sign_sets(it)
    signs = list(SIGNS)

    # Word vocabulary and per-sign masks.
    vocab = sorted(set().union(*[zl_s[s] for s in signs], *[it_s[s] for s in signs]))
    widx = {w: i for i, w in enumerate(vocab)}
    def mask(pred):
        m = 0
        for w in vocab:
            if pred(w):
                m |= 1 << widx[w]
        return m
    M_joint = {s: mask(lambda w, s=s: w in zl_s[s] and w in it_s[s]) for s in signs}
    M_zl = {s: mask(lambda w, s=s: w in zl_s[s]) for s in signs}
    M_it = {s: mask(lambda w, s=s: w in it_s[s]) for s in signs}

    # Descriptive table.
    desc = {s: {"panels": SIGNS[s], "n_zl": len(zl_s[s]), "n_it": len(it_s[s]),
                "n_joint": bin(M_joint[s]).count("1")} for s in signs}

    def cand_masks(role_signs, M, perm):
        # perm: dict sign name -> original sign whose content now sits there
        m = ~0
        for x in role_signs:
            m &= M[perm[x]]
        return m

    def has_sdr(cands):
        match = {}  # word bit -> role index
        def aug(r, seen):
            avail = cands[r] & ~seen[0]
            while avail:
                w = avail & -avail
                avail ^= w
                seen[0] |= w
                if w not in match or aug(match[w], seen):
                    match[w] = r
                    return True
            return False
        for r in range(len(cands)):
            if not aug(r, [0]):
                return False
        return True

    def count_tables(cands):
        # injective assignments via partition Mobius inversion
        import math
        n = len(cands)
        total = 0
        def partitions(lst):
            if not lst:
                yield []
                return
            first, rest = lst[0], lst[1:]
            for p in partitions(rest):
                for i in range(len(p)):
                    yield p[:i] + [[first] + p[i]] + p[i+1:]
                yield [[first]] + p
        for part in partitions(list(range(n))):
            prod = 1
            for block in part:
                inter = ~0
                for r in block:
                    inter &= cands[r]
                prod *= bin(inter).count("1")
                prod *= (-1) ** (len(block) - 1) * math.factorial(len(block) - 1)
            total += prod
        return total

    # All 2! x 8! reallocations as (perm dict, label).
    perms = []
    for dperm in itertools.permutations(DOUBLE):
        for sperm in itertools.permutations(SINGLE):
            perm = {s: s for s in signs}
            for name, content in zip(DOUBLE, dperm):
                perm[name] = content
            for name, content in zip(SINGLE, sperm):
                perm[name] = content
            perms.append(perm)
    NPERM = len(perms)

    def run_model(M, label, sample_perms=None):
        plist = perms if sample_perms is None else sample_perms
        npass = 0
        forced_oteos = 0
        for perm in plist:
            cands = [cand_masks(ROLES[r], M, perm) for r in ROLE_NAMES]
            if has_sdr(cands):
                npass += 1
        return {"model": label, "n_perm": len(plist), "n_pass": npass,
                "frac_pass": npass / len(plist), "forced_oteos": forced_oteos}

    # Identity diagnostics.
    ident = {s: s for s in signs}
    ident_cands = {r: cand_masks(ROLES[r], M_joint, ident) for r in ROLE_NAMES}
    cand_words = {r: sorted(vocab[i] for i in range(len(vocab)) if ident_cands[r] >> i & 1) for r in ROLE_NAMES}
    ident_tables = count_tables([ident_cands[r] for r in ROLE_NAMES])

    # Exclusive variant: word appears in exactly the required sign set (joint).
    exact = {}
    for w in vocab:
        has = frozenset(s for s in signs if w in zl_s[s] and w in it_s[s])
        exact[has] = exact.get(has, 0) | (1 << widx[w])
    def excl_mask(required):
        return exact.get(frozenset(required), 0)
    excl_cands = {r: excl_mask(ROLES[r]) for r in ROLE_NAMES}
    excl_tables = count_tables([excl_cands[r] for r in ROLE_NAMES])
    excl_pass = 0
    for perm in perms:
        # exclusive sets are properties of the word, not of the sign position:
        # after reallocation the sign names in a role change, so recompute per perm
        cands = []
        for r in ROLE_NAMES:
            req = set(perm[x] for x in ROLES[r])
            cands.append(excl_mask(req))
        if has_sdr(cands):
            excl_pass += 1

    # Local f72 control: permute GE,CA,LE,VI,LI (5 signs on f72), others fixed.
    F72 = ["GE", "CA", "LE", "VI", "LI"]
    local_pass = 0
    local_forced = 0
    for fperm in itertools.permutations(F72):
        perm = {s: s for s in signs}
        for name, content in zip(F72, fperm):
            perm[name] = content
        cands = [cand_masks(ROLES[r], M_joint, perm) for r in ROLE_NAMES]
        if has_sdr(cands):
            local_pass += 1
            idx = widx.get("oteos")
            if idx is not None:
                o = 1 << idx
                tot = count_tables(cands)
                with_o = count_tables([cands[0] & o] + cands[1:])
                if tot > 0 and with_o == tot:
                    local_forced += 1

    # Random role-set control: same sizes as AT, sampled sign sets, 500 sampled perms.
    rng = random.Random(20261216)
    sizes = [len(ROLES[r]) for r in ROLE_NAMES]
    sample_perms = [perms[rng.randrange(NPERM)] for _ in range(500)]
    rand_fracs = []
    for _ in range(200):
        sets = [rng.sample(signs, k) for k in sizes]
        npass = 0
        for perm in sample_perms:
            cands = [cand_masks(s, M_joint, perm) for s in sets]
            if has_sdr(cands):
                npass += 1
        rand_fracs.append(npass / len(sample_perms))

    res = {
        "n_circular_loci_zl": zl_lines, "n_circular_loci_it": it_lines,
        "n_vocab": len(vocab), "desc": desc,
        "candidates_identity_joint": {r: {"n": len(cand_words[r]), "words": cand_words[r][:40]} for r in ROLE_NAMES},
        "complete_tables_identity": ident_tables,
        "exclusive": {"tables_identity": excl_tables, "n_pass": excl_pass, "frac_pass": excl_pass / NPERM},
        "main_joint": run_model(M_joint, "joint_strict"),
        "main_zl": run_model(M_zl, "zl_only"),
        "main_it": run_model(M_it, "it_only"),
        "local_f72": {"n_pass": local_pass, "n": 120, "forced_oteos": local_forced},
        "random_roleset_control": {
            "sizes": sizes, "n_configs": 200, "perms_per_config": len(sample_perms),
            "median": statistics.median(rand_fracs),
            "p05": sorted(rand_fracs)[9], "p95": sorted(rand_fracs)[189],
            "min": min(rand_fracs), "max": max(rand_fracs),
        },
    }
    with open(os.path.join(OUT, "t1_circles.json"), "w") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    print(json.dumps({k: res[k] for k in ("main_joint", "main_zl", "main_it", "local_f72", "complete_tables_identity", "exclusive")}, indent=1))
    print("candidate counts:", {r: len(cand_words[r]) for r in ROLE_NAMES})
    print("random control:", res["random_roleset_control"])

if __name__ == "__main__":
    main()