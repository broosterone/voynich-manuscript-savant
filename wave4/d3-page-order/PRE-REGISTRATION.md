# D3 page order - PRE-REGISTRATION

Workstream D3, wave 4, Voynich assault, 2026-12-16. Written before any order-dependent
statistic was computed on the corpus. No word is assigned a meaning anywhere in this work.

## Questions

1. What does Layfield & Davis 2026 ("Singulion Structure and the Voynich Manuscript",
   Digital Medievalist 19, DOI 10.4000/16k0a) claim about page order, and what reordering
   does it actually give?
2. Which measurements produced in waves 1-3 depend on the current folio order, which depend
   only on page grouping/identity, and which are within-line and therefore order-free?
3. If the paper gives a usable reordering, does it change one order-dependent measurement?
   How large can page order influence be at most (permutation bound)?

## Data

- ZL3b-n.txt (Zandbergen-Landini, IVTFF Eva- 2.0), shared read-only copy. Only P0
  (ordinary prose) loci; tokens kept if they match `^[a-z]{1,20}$` after lowercasing
  (same filter as wave3/c4-battery and wave2/e3-replication). Pages are parsed in file
  order, which is the current binding order.
- Paper full text: journals.openedition.org/digitalmedievalist/2331 (PDF in src/).

## Paper reordering used

The paper proposes a singulion reading (each bifolium = four consecutive pages
`p.r, p.v, q.r, q.v` for bifolium p|q, p<q) and gives explicit optimal bifolium sequences
only for Quire 13 (balneological, ff. 75-84) and Quire 20 (marginal stars, ff. 103-116):

- Q13: 77|82, 78|81, 75|84, 76|83, 79|80  (their Table 14, highest LSA facing score)
- Q20: 105|114, 104|115, 106|113, 107|112, 108|111, 103|116

The paper gives no global reordering of the manuscript; all other quires stay in current
order in the recomputation.

## Order-dependent statistics

Boundary coding exactly as C4-F5: greedy EVA glyph split (`cth ckh cph cfh ch sh`, else one
character); for consecutive lines i, i+1 the pair is (last glyph of the last word of line i,
first glyph of the first word of line i+1). Plug-in mutual information in bits,
`Delta = MI_obs - mean(MI over 999 permutations of the b-side)`, seed 20261216.

- **S1** = Delta over all P0 line junctions in page order (the C4-F5 definition).
- **S2** = Delta restricted to page junctions: line i is the last P0 line of a page and
  line i+1 is the first P0 line of the next page in the order.

## Analyses (fixed in advance)

- **A. Baseline**: S1 and S2 in current order.
- **B. Paper reordering**: S1 and S2 for Q13-only, Q20-only and both quires reordered.
- **C. Permutation bound**: 10,000 random permutations of the full page sequence (page
text intact, internal line order preserved). For S1 and S2: MI_obs distribution (mean, SD,
q01, q99, min, max) and the percentile of the baseline and of each B variant. The null mean
is verified to be permutation-invariant on 200 of the permutations (Delta recomputed with
199 nulls) before MI_obs is used as the bound scale.
- **D. Exhaustive within-quire**: all 120 singulion permutations of the Q13 bifolia and all
720 of Q20. For each: S2 restricted to junctions inside the quire and S1 over the quire's
lines. Report the rank of the paper's sequence (1 = highest).
- **E. Support criterion**: the paper's sequence counts as supported by our statistic in a
quire if its within-quire S2 exceeds the 95th percentile of that permutation distribution;
for the combined two-quire claim we also require each quire to exceed the 97.5th percentile
(Bonferroni).
- **F. Invariance check**: the multiset of within-page line junctions (and their MI) must be
identical under every page permutation; asserted numerically, since only page boundaries
can change.
- **G. Secondary, descriptive (no gate)**: page-text similarity with plain TF-IDF cosine
(word tokens, no stop-word removal) for ZL pages. Mean cosine for the three codicological
classes of each extant bifolium p|q: confoliate (p.r-p.v and q.r-q.v), conjoint (p.v-q.r),
facing in the current order (p.v-q.r for adjacent openings = same as conjoint for nested
bifolia; defined as the two pages that face each other in the current binding). The paper's
claim is conjoint ~ confoliate > facing in the Voynich. We report the three means with a
10,000-label permutation test for conjoint vs facing (two-sided).

## Decision rules

- A measurement is **robust to page order** if the change produced by the paper's
reordering is smaller than 1 SD of the permutation bound; otherwise it is **order-fragile**.
- Audit classification: **ORDER-DEPENDENT** = uses the sequence across page boundaries or
page adjacency; **GROUPING-DEPENDENT** = uses page identity or section membership but not
sequence; **ORDER-INDEPENDENT** = within-line / within-page / global multiset statistics.

## Honest reporting

Negative results are deliverables. Our MI statistics are not the paper's LSA cosine; no
replication or refutation of their LSA numbers is claimed from S1/S2. Analysis G is the only
direct contact with their central claim and is descriptive.
