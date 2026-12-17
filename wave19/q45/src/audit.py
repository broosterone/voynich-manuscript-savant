#!/usr/bin/env python3
"""Q45 audit: route inventory counts + extrapolation-burden coverage.

Read-only inputs: src/routes.csv (this workstream), wave3/c4-battery/data/corpora_full.json.
Outputs: data/audit.json, data/coverage.csv, data/repeat_profile.csv.
Pre-registered metrics and decision rule: ../PRE-REGISTRATION.md.
"""
import csv, json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]          # project root
HERE = Path(__file__).resolve().parents[1]          # wave19/q45
CORPORA = ROOT / "wave3" / "c4-battery" / "data" / "corpora_full.json"

# ---------------------------------------------------------------- route audit
with open(HERE / "src" / "routes.csv", newline="") as f:
    routes = list(csv.DictReader(f))

status_counts = Counter(r["status"] for r in routes)
capable = [r for r in routes if r["capable_of_I"] == "yes"]
available = [r for r in capable if r["status"] == "VAL"]
unt_runnable = [r for r in capable if r["status"] == "UNT"]

if available:
    verdict = "POSITIVE"
elif unt_runnable:
    verdict = "OPEN"
else:
    verdict = "NEGATIVE_BLOCKED"

audit = {
    "n_routes": len(routes),
    "status_counts": dict(sorted(status_counts.items())),
    "capable_of_I": len(capable),
    "available": len(available),
    "unt_runnable": len(unt_runnable),
    "verdict": verdict,
    "capable_routes": {r["id"]: r["status"] for r in capable},
}

# ---------------------------------------------------------------- coverage
corpora = json.load(open(CORPORA))

def metrics(train_lines, test_lines):
    train_tok = Counter(t for line in train_lines for t in line)
    train_types = set(train_tok)
    test_tokens = [t for line in test_lines for t in line]
    test_types = set(test_tokens)

    token_cov = (sum(1 for t in test_tokens if t in train_types) / len(test_tokens)
                 if test_tokens else float("nan"))
    type_cov = (len(test_types & train_types) / len(test_types)
                if test_types else float("nan"))

    train_bi = {(line[i], line[i + 1]) for line in train_lines for i in range(len(line) - 1)}
    test_bi = [(line[i], line[i + 1]) for line in test_lines for i in range(len(line) - 1)]
    bigram_cov = (sum(1 for b in test_bi if b in train_bi) / len(test_bi)
                  if test_bi else float("nan"))

    train_s = "\n".join(" ".join(line) for line in train_lines)
    train_4 = {train_s[i - 4:i] for i in range(4, len(train_s) + 1)}
    hit = tot = 0
    for line in test_lines:
        s = " ".join(line)
        for i in range(4, len(s) + 1):
            tot += 1
            if s[i - 4:i] in train_4:
                hit += 1
    char4_cov = hit / tot if tot else float("nan")

    return {
        "n_train_tokens": sum(len(line) for line in train_lines),
        "n_test_tokens": len(test_tokens),
        "token_cov": token_cov,
        "type_cov": type_cov,
        "bigram_cov": bigram_cov,
        "char4_cov": char4_cov,
    }

def splits(lines):
    return {
        "S-A-interleaved": (lines[0::2], lines[1::2]),
        "S-B-contiguous": (lines[:len(lines) // 2], lines[len(lines) // 2:]),
    }

rows = []
profiles = []
zl_tokens = sum(len(line) for line in corpora["ZL"])
for name in ["ZL", "IT", "LATIN", "ITALIAN"]:
    lines = corpora[name]
    variants = {"full": lines}
    if name == "ITALIAN":
        kept, n = [], 0
        for line in lines:
            if n >= zl_tokens:
                break
            kept.append(line)
            n += len(line)
        variants["size-matched-to-ZL"] = kept
    for vname, vlines in variants.items():
        for sname, (train, test) in splits(vlines).items():
            m = metrics(train, test)
            rows.append({"corpus": name, "variant": vname, "split": sname, **m})
    # repeatability profile on the full corpus
    c = Counter(t for line in vlines for t in line)
    tot = sum(c.values())
    profiles.append({
        "corpus": name, "variant": vname, "tokens": tot, "types": len(c),
        "singleton_type_share": sum(1 for v in c.values() if v == 1) / len(c),
        "occ_share_freq_ge2": sum(v for v in c.values() if v >= 2) / tot,
        "occ_share_freq_ge5": sum(v for v in c.values() if v >= 5) / tot,
        "occ_share_freq_ge10": sum(v for v in c.values() if v >= 10) / tot,
    })

# sanity control of the metric code: rename every test type to an unseen label
train, test = splits(corpora["ZL"])["S-A-interleaved"]
rename = {t: "\u00a7%d" % i for i, t in enumerate(sorted({t for line in test for t in line}))}
test_decoy = [[rename[t] for t in line] for line in test]
audit["sanity_control_renamed_test"] = metrics(train, test_decoy)

(HERE / "data").mkdir(exist_ok=True)
json.dump(audit, open(HERE / "data" / "audit.json", "w"), indent=2, ensure_ascii=False)
with open(HERE / "data" / "coverage.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
with open(HERE / "data" / "repeat_profile.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(profiles[0]))
    w.writeheader(); w.writerows(profiles)

print(json.dumps(audit, indent=2, ensure_ascii=False))
for r in rows:
    print(r["corpus"], r["variant"], r["split"],
          "tok %.4f type %.4f bi %.4f c4 %.4f" % (r["token_cov"], r["type_cov"], r["bigram_cov"], r["char4_cov"]))
for p in profiles:
    print(p["corpus"], p["variant"], "types", p["types"], "singl %.3f" % p["singleton_type_share"],
          "occ>=2 %.3f >=5 %.3f >=10 %.3f" % (p["occ_share_freq_ge2"], p["occ_share_freq_ge5"], p["occ_share_freq_ge10"]))
