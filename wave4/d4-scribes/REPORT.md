# D4 - Scribe attribution from text features

Workstream D4 of the Voynich assault. Folder: `wave4/d4-scribes/`.
Date: 2026-12-16. All analysis was pre-registered in `PRE-REGISTRATION.md`
before any clustering was run.

## Question

Lisa Fagin Davis identified 5 hands paleographically. Using only page-level
text features - no hand labels - do the pages cluster into about 5 groups,
into 2 groups (the Currier A/B split), or into another structure?

## Data

- Primary: `ZL3b-n.txt` (EVA, ZL 3b), paragraph loci only. Pages with >= 50
  cleaned tokens and Currier `$L` in {A, B}: **189 pages (109 A, 80 B),
  34,671 word tokens**. Median 94 tokens per page, max 622.
- Replication transcription: `IT2a-n.txt` (EVA-T): 190 pages (109 A, 81 B),
  34,409 tokens, 189 pages in common with ZL.
- `GC2a-n.txt` (v101) excluded: different alphabet, no pre-registered crosswalk.
- Hand metadata in the file headers was **not used anywhere** - not as a
  feature, not as an input, not as an evaluation target. The only external
  label used is Currier A/B.

## Method (summary; full detail in PRE-REGISTRATION.md)

Per page: 40 suffix-class frequencies (top 20 two-character and top 20
three-character word endings), h2 (conditional character entropy), TTR,
Herdan C, mean and sd word length, short (<=3) and long (>=8) token fractions
= **47 features**, z-scored. (The pre-registration text says 46 dimensions;
that was an arithmetic slip - the listed feature set is 40 + 7 = 47. The
feature list, not the count, governed the analysis.)

- k-means, k = 2..10, 200 restarts, seed 0; k chosen by silhouette.
- Diagonal-covariance GMM, k = 1..10, 20 restarts, seed 0; k chosen by BIC.
- Agreement with Currier A/B: adjusted Rand index (ARI), normalised mutual
  information (NMI), Hungarian best-match accuracy.
- Controls: permutation null (1000 shuffles), token-resampling null (100
  structureless corpora with the same page sizes and unigram pool, whole
  pipeline rerun), split-half reliability (odd/even lines), and
  cross-transcription replication.

## Results

### 1. The dominant, reliable structure is 2 groups, and it is Currier A/B

| GMM k | BIC | ARI vs Currier |
|---|---|---|
| 1 | 25701.6 | 0.000 |
| **2** | 22213.1 | **0.857** |
| 3 | 21576.9 | 0.592 |
| 4 | 20801.4 | 0.439 |
| 5 | 20177.0 | 0.343 |
| **6** | **20126.6** | 0.294 |
| 7 | 20210.5 | 0.252 |

- k = 2: ARI 0.857, NMI 0.806, best-match accuracy 0.963, permutation
  p = 0.001. k-means gives ARI 0.837 at k = 2.
- Contingency at k = 2: one cluster = 102 A pages + 0 B; the other = 7 A + 80 B.
- Silhouette: k = 3 0.1463 vs k = 2 0.1462 (a tie), k = 5 0.128; the
  Calinski-Harabasz index is maximal at k = 2 (33.5, decreasing afterwards).
- PCA-10 + full-covariance GMM (67% variance retained): BIC minimum at
  **k = 2**, ARI 0.937.

### 2. BIC prefers 5-7 groups, but that structure is shallow and unstable

The BIC minimum is k = 6, but the curve is almost flat from 5 to 7
(20177.0 / 20126.6 / 20210.5; the k5-k6 gap is 50 BIC units, ~1.4% of the
3488-unit gain from k = 1 to k = 2).

- ARI vs Currier at k = 5 is 0.343 and at k = 6 is 0.294 (permutation
  p = 0.001, but see the resampling control below).
- Split-half ARI: **k = 2: 0.896; k = 6: 0.441** (pre-registered k*);
  post hoc k = 5: 0.480. Pre-registered reliability threshold 0.50 -> the
  k = 6 solution is not reliable, and k = 5 is borderline below it.
- Cross-transcription ARI (ZL vs IT): k = 2: 0.979; k = 5: 0.890;
  k = 6: 0.665. The BIC-best k differs between transcriptions
  (ZL 6, IT 5, suffix-only features 7): the exact k > 2 is not stable.
- Composition: k = 2 is essentially Currier; k = 5/6 split mostly Currier A
  into 3-4 groups and B into 2-3. NMI with Currier falls from 0.806 (k = 2)
  to 0.561 (k = 5) / 0.528 (k = 6), while NMI with the manuscript section
  rises from 0.285 (k = 2) to 0.404 (k = 5) / 0.423 (k = 6). At k = 6 one
  cluster contains all 19 pages of the "B" balneological section (plus 10
  star-section and 1 text-only page).

### 3. Controls

**Permutation null (1000 shuffles of Currier labels).** k = 2 observed 0.857,
null 95th percentile 0.012, p = 0.001; k = 5: 0.343 vs 0.013, p = 0.001;
k = 6: 0.294 vs 0.010, p = 0.001.

**Token-resampling null (100 structureless corpora, same page sizes and
unigram pool).**

| Statistic | Null mean | Null 95th pct | Observed |
|---|---|---|---|
| max silhouette | 0.081 | 0.096 | 0.146 |
| BIC gain over k = 1 | 1393 | 1601 | 5575 |
| ARI(k = 2, Currier) | 0.063 | 0.136 | 0.857 |
| ARI(BIC-best k, Currier) | 0.288 | 0.365 | 0.294 |

Null BIC-best k was 2 in 53, 3 in 36 and 4 in 11 of 100 runs; null
silhouette-best k was 2 in 96. So: real page-level structure exists far
beyond sampling noise, and the k = 2 solution's Currier agreement is far
beyond the null; but the BIC-best solution's Currier agreement (0.294) sits
at the 47th percentile of the null - completely ordinary for a 6-cluster
partition of structureless data. The BIC-best k = 6 exceeds the null range
(2-4), which points to real non-Gaussian/section structure, not to a scribal
partition.

### 4. Feature ablation and robustness sets

- Suffix-only (40 dims): silhouette best k = 2 (0.156), BIC best 7,
  ARI at k = 2 = 0.876. Suffix classes alone carry the A/B signal.
- All pages (n = 192, including 3 without Currier): ARI on the A/B subset at
  k = 2 = 0.876.
- IT replication: BIC best k = 5, ARI at k = 2 = 0.877. Currier labels are
  identical in ZL and IT (ARI 1.0) - they are not independent evidence.

## Verdict against the pre-registered decision rules

- **2-structure supported** required BIC-best k in {2, 3} AND ARI(k = 2) >=
  0.30 with p <= 0.01. The alignment clause passes (0.857, p = 0.001); the
  BIC-k clause fails (k* = 6). **Not literally supported.**
- **5-structure supported** required BIC-best k in {4, 5, 6} AND split-half
  ARI >= 0.50 AND ARI(k = 5) < 0.30. The first passes, the second fails
  (0.441) and the third fails (0.343). **Not supported.**
- Literal outcome: **other structure (BIC k = 6) with no reliable structure
  beyond k = 2**.

Substantively, the evidence is consistent and one-sided: text features
robustly recover **2 groups that are Currier A/B** (ARI 0.86, split-half
0.90, cross-transcription 0.98, far outside every null). There is **no
reliable evidence for about 5 groups** at page level: the k = 5-7 solutions
are BIC-favoured but unstable across half-pages and transcriptions, and they
track manuscript sections rather than a stable 5-way partition. This does not
refute Davis's five hands; it says page-level text statistics do not
recover them.

## Limitations

- Hand labels were excluded by design, so Davis's 5 hands cannot be tested
  directly; the test is whether the text itself prefers ~5 groups.
- Currier A/B is confounded with section and content; the extra clusters
  correlate with both.
- Pages are short (median 94 tokens; the smallest split half has 24), so h2
  and suffix frequencies are noisy.
- The suffix vocabulary is learned from the same corpus; there is no external
  known-language control here.
- The diagonal GMM is an approximation, and BIC is sensitive to
  non-Gaussianity in 47 dimensions with 189 points.
- ZL and IT are two transcriptions of one manuscript, not independent
  samples; Currier labels agree perfectly between them.
- No power analysis for scribal sub-groups confined to few pages: page-level
  features need many tokens per page, so a hand that wrote only a handful of
  pages could not be detected.

## Next test

Line-level rather than page-level clustering **within Currier B**, where a
page may contain more than one hand: split pages into runs of lines and test
whether a 3-4 way hand structure appears once the A/B contrast is removed.
If Davis's published hand table is available, pre-register a direct
comparison on that subset.

## Files

- `PRE-REGISTRATION.md` - thresholds and decision rules written before results.
- `REPORT.md` - this report.
- `src/` - `ivtff.py` parser, `features.py`, `cluster.py` (k-means, GMM, ARI/NMI),
  run scripts, null summariser.
- `data/` - `primary_FS2_ZL.json`, `secondary.json`, `posthoc.json`,
  `null_resampling.json`, `page_assignments.csv`.
