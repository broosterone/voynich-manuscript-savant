"""Part A - ambiguity census over the admissible IT corpus."""
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from helpers import law, it_words, posterior

occ = Counter(it_words())
law_ = law()

multi_occ = 0
total_occ = 0
multi_types = 0
total_types = 0
map_shares = []
effective = []
ties = 0
for w, n in occ.items():
    if w not in law_.cand:
        continue
    total_occ += n
    total_types += 1
    post = posterior(w)
    if len(post) > 1:
        multi_occ += n
        multi_types += 1
    best = max(post.values())
    map_shares.append((best, n))
    h = -sum(p * (p and __import__('math').log2(p)) for p in post.values())
    effective.append((2 ** h, n))
    if sum(1 for p in post.values() if p == best) > 1:
        ties += n

# occurrence-weighted mean MAP share and effective rows
mean_share = sum(s * n for s, n in map_shares) / total_occ
mean_eff = sum(e * n for e, n in effective) / total_occ
share_90 = sum(n for s, n in map_shares if s >= 0.9) / total_occ

# analogue of study 136's "unique cut, several rows" (our own population)
unique_cut = 0
unique_cut_multi = 0
for w in law_.cand:
    cuts = [j for j in range(1, len(w)) if w[:j] in law_.cand and w[j:] in law_.cand]
    if len(cuts) == 1:
        unique_cut += 1
        if len(posterior(w)) > 1:
            unique_cut_multi += 1

out = {
    "admissible_occurrences": total_occ,
    "admissible_types": total_types,
    "multi_row_occurrences": multi_occ,
    "multi_row_occurrence_share": multi_occ / total_occ,
    "multi_row_types": multi_types,
    "multi_row_type_share": multi_types / total_types,
    "occ_weighted_mean_map_share": mean_share,
    "occ_weighted_mean_effective_rows": mean_eff,
    "occ_share_map_share_ge_0.9": share_90,
    "occurrences_with_tied_map": ties,
    "unique_two_reading_cut_types": unique_cut,
    "unique_cut_with_multiple_rows": unique_cut_multi,
}
Path("data/part_a_census.json").write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
