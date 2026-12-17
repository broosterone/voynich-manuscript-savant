# B8 neighbor structure - PRE-REGISTRATION

Workstream B8 (neighbor dependence), wave 5, Voynich assault, 2026-12-16.
Registered before any statistic of this workstream was computed. All decisions below are fixed; anything not listed is exploratory and will be labelled as such in REPORT.md.

## Question

How does word-to-word dependence in the Voynich text behave at the level of (1) a first-order Markov model over word types, (2) suffix-class structure, (3) individual word pairs (PMI), and (4) distance beyond adjacency (lag 2, 3)? Controls with a known answer are run through the same pipeline: Latin prose (a natural language), a homophonic verbose cipher (Naibbe ciphertext), and a self-citation generator (Timm/Schinner-style caricature).

## Data

Read-only inputs (never modified):

- ZL: `tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA-), via `wave1/b1-corpus/data/tokens_zl.jsonl`.
- IT: `tmp/voynich-2026-12-16/IT2a-n.txt` (EVA-T), via `wave1/b1-corpus/data/tokens_it.jsonl`.
- LATIN: `wave2/e1-bounds/data/latin_pg218.txt` (Caesar, Gutenberg #218).
- TIMM: `wave2/e1-bounds/data/timm_selfcitation.txt` (self-citation caricature, seed 20261216).
- NAIBBE: `wave2/e1-bounds/data/naibbe_ciphertext.txt` (Naibbe encryption of the Latin).

GC (v101) is excluded: its alphabet is not EVA-comparable (same exclusion as E1).

## Preprocessing (fixed)

- Token filter: keep tokens matching `^[a-z]+$` after lowercasing (EVA letters only); drop `@NNN`, `?`, bracketed and digit-bearing tokens.
- Each line is a sequence; lines are independent units. Empty lines are dropped.
- Glyph units for suffix classes: greedy longest match over `cth ckh cph cfh ch sh`, else single characters.
- Suffix class of a word: its last two glyph units; a 1-glyph word is padded with `#` on the left; the UNK token has class `UNK`.

## Experiment 1 - Markov vs class vs shuffled (cross-validated perplexity)

Design: 5-fold cross-validation over lines (line order shuffled once with seed 20261216, folds assigned round-robin). Vocabulary is built on each training fold: types with training count >= 2; every other token, and every test token unseen in training, becomes UNK.

Models (per-word probability, interpolated with the training unigram `p_u`):

- M0 unigram: `p_u(w) = (c(w) + 0.5) / (N + 0.5 V)` over the fold vocabulary including UNK.
- M1 word bigram: `p(w_i | w_{i-1}) = lambda * p_ML(w_i | w_{i-1}) + (1-lambda) * p_u(w_i)`.
- M2 suffix-class bigram: same formula with context `c(w_{i-1})` (suffix class) instead of the word type.
- M4 word order-2 (secondary, used by Experiment 3): `lambda2 * p_ML(w_i | w_{i-1}, w_{i-2}) + (1-lambda2) * [lambda1 * p_ML(w_i | w_{i-1}) + (1-lambda1) * p_u(w_i)]`.
- S1 shuffled baseline: the whole corpus is shuffled within lines (seed 20261216) and the M0/M1 pipeline is rerun; S1's Markov gain calibrates how much of G is an artifact of estimation.

lambda grids: {0, 0.1, ..., 0.9, 0.95, 0.99} (M1, M2) and the same grid jointly for (lambda1, lambda2) with lambda2 <= lambda1 (M4). lambda is chosen per fold by log-loss on a 20% inner validation slice of the training lines (inner split by the same seeded line shuffle), then counts are refitted on the full training fold.

Metrics: per-word test log-loss in bits, pooled over folds; fold mean +/- SD; perplexity = 2^bits. Markov gain `G = bits(M0) - bits(M1)`; class capture `C = (bits(M0) - bits(M2)) / G`; order-2 gain `G2 = bits(M1) - bits(M4)`.

Decision rules (fixed):

- D1 "adjacent dependence is real": G > 0 in both ZL and IT with paired fold t-test p < 0.01 (one-sided).
- D2 "class-driven" if C >= 0.5; "partly class-driven" if 0.2 <= C < 0.5; "type-specific" if C < 0.2. Reported separately for ZL and IT.
- D3 "shuffled control valid": |G(S1)| <= 0.02 bits/word or <= 10% of G(ZL); if violated, the perplexity comparison is reported as inconclusive.
- D4 "Voynich X-like": the closest control by |G - G_control|; "distinct" from a control if the difference exceeds 0.02 bits/word with fold t-test p < 0.01.

## Experiment 2 - PMI of word pairs

- Adjacent within-line pairs. Word set: types with corpus count >= 20. Pair set: pairs with count >= 10. `PMI(x,y) = log2(N * n_xy / (n_x * n_y))` in bits, N = number of counted pairs.
- Inspection set: top 50 pairs by PMI (primary) and top 50 by `n_xy * PMI` (secondary).
- Class PMI for the same pair: same formula with suffix classes of x and y.
- Pre-registered classification of the top-50-by-PMI set:
  - "class-driven" if median(classPMI / PMI) >= 0.5 (ratio only where PMI > 0);
  - "formulaic" if the median dominant-trigram share `max_t n(x,y,t) / n(x,y)` >= 0.5;
  - otherwise "mixed/type-specific".
- Bias floor: 99th percentile of PMI in a within-line shuffled copy of the corpus (seed 20261216); an observed pair is only discussed if its PMI exceeds the shuffled floor.

## Experiment 3 - local vs longer-range dependence

- Representation for the MI scan: words with corpus count >= 5, else UNK.
- `I_k = I(W_i; W_{i+k})` for k = 1, 2, 3 over within-line position pairs (plugin estimate, bits). Effect `Delta_k = I_k(obs) - mean(I_k(perm))` over 499 within-line shuffles (each line's word multiset preserved). Permutation p = (1 + #{perm >= obs}) / (1 + 499).
- D5 "dependence at lag k": p < 0.01.
- D6 "beyond first order" (primary): `G2 = bits(M1) - bits(M4) > 0.01` bits/word with paired fold t-test p < 0.01 in the same corpus.
- D7 corroboration (secondary): `CMI_2 = I(W_i; W_{i+2} | W_{i+1})` (plugin, words with count >= 5 else UNK) compared to 200 first-order Markov surrogates generated from the fold-best interpolated M1 chain, same line lengths and first word per line. Corroborated if observed CMI_2 > 99th percentile of surrogate CMI_2. If D6 and D7 disagree, D6 is primary and the disagreement is reported.
- MI decay ratios Delta_2/Delta_1 and Delta_3/Delta_1 are descriptive.

## Multiple comparisons and reporting

Exploratory follow-ups are labelled as such. Main claims require the pre-registered rule plus the same direction in ZL and IT (for Voynich claims). Negative results are reported with the same detail as positives. All code and intermediate numbers are kept in this folder.
