# G2 suffix-class transition grammar - PRE-REGISTRATION

Workstream G2, wave 7, Voynich assault, 2026-12-16. Written before any transition
statistic of this workstream was computed. No word is assigned a meaning.

## Question

Build the matrix of transitions between suffix classes of adjacent words for ZL, IT,
Latin prose and Italian prose, and decide whether the Voynich matrix looks like a
natural-language matrix or like a constrained/generated one. Pre-registered measures:
sparsity, forbidden transitions, symmetry, second-order gain.

## Corpora (read-only sources)

| id | source | kind |
|---|---|---|
| ZL | tmp/voynich-2026-12-16/ZL3b-n.txt via wave3/c4-battery/data/corpora_full.json | Voynich EVA-, paragraph (P) lines |
| IT | tmp/voynich-2026-12-16/IT2a-n.txt via the same file | Voynich EVA-T, P lines |
| LATIN | wave2/e1-bounds/data/latin_pg218.txt (Caesar, Gutenberg #218) | natural language |
| ITALIAN | wave3/c4-battery/data/pg45334_raw.txt (Manzoni, I promessi sposi, #45334), text between the Gutenberg markers | natural language |
| NAIBBE | wave5/c7-ciphers/data/corpora/NAIBBE.txt | cipher control (homophonic cipher of LATIN) |
| TIMM | wave5/c7-ciphers/data/corpora/TIMM.txt | constrained generator control (self-citation caricature) |
| SHUF_V | ZL words shuffled within each line (seed 20261216, as in corpora_full.json) | independence control with Voynich unigrams |

Token cleaning is identical for every corpus: lowercase, remove accents by NFD,
keep only runs matching `[a-z]+`. For ZL/IT this keeps pure EVA tokens on paragraph
lines only (the same cleaning as wave2/b6 and wave5/b8). For LATIN the first five
lines of the Gutenberg header ("produced by judith boss ...") are dropped. Italian
and Latin lines are the typographic lines of the e-text; line breaks are never
crossed.

## Suffix classes

Primary: the class of a word is its last two characters; a one-character word is its
own class. In each corpus the 12 most frequent classes (by token count) are kept and
every other class is pooled into OTHER, giving K = 13 classes. Classes are computed
per corpus on the full token stream.

Secondary (sensitivity): last three characters (K = 12 + OTHER), and K = 8 and K = 16
for the primary two-character definition. The EVA digraphs (ch, sh, cth, ...) are
treated as plain characters; no glyph-unit parsing is used.

## Transition matrix

For each line with tokens w_1..w_n, all adjacent pairs (w_i, w_{i+1}) contribute one
count to cell N[c(w_i), c(w_{i+1})]. Primary matrix: all pairs. Sensitivity: interior
pairs only (both words neither line-first nor line-final). Row-conditional
probabilities p(j|i) = N_ij / n_i; joint p(i,j) = N_ij / N.

## Measures (primary variants fixed here)

- **M1 sparsity** S = share of the K x K cells with N_ij = 0, at matched sample size
  (below). Secondary: effective number of transitions exp(H of the joint cell
  distribution) and uncertainty coefficient H(C_next|C_prev)/H(C_next).
- **M2 forbidden transitions** F = number of cells with expected count E_ij =
  n_i * m_j / N > 5 under independence and observed N_ij = 0. F_norm = F / (number
  of cells with E_ij > 5). Chance expectation under independence is
  F_exp = sum_{E_ij>5} exp(-E_ij). Also list the forbidden cells.
- **M3 symmetry** D_sym = 0.5 * sum_ij |p(i,j) - p(j,i)| (total variation between the
  joint matrix and its transpose). Also the row-conditional version
  D_row = 0.5 * sum_i (n_i/N) * sum_j |p(j|i) - p(i|j)|.
- **M4 second-order gain** G2 = H(C_{i+1}|C_i) - H(C_{i+1}|C_i, C_{i-1}) in bits
  (in-sample, with a within-line shuffle null), and G2_cv = held-out log-loss
  difference (first-order minus second-order, bits per predicted word) from 5-fold
  cross-validation by lines, both models add-alpha smoothed (alpha in {0.01, 0.1,
  0.5, 1, 2}, chosen on an inner 20% validation split of each training set).
  G2_cv is the primary second-order measure; G2 is secondary.

## Nulls and controls

- **Within-line shuffle** of the words of each line, 499 permutations per corpus:
  preserves line lengths and the unigram distribution, destroys order. Gives a null
  for every measure (p = (1 + #{null >= obs}) / (1 + n_null) for upper-tail
  measures; D_sym is two-sided).
- **First-order Markov surrogate** (200 per corpus, same line lengths and initial
  class distribution): by construction it has the observed first-order matrix, so
  M1-M3 should reproduce the observed values within sampling error and M4 should be
  <= 0. This calibrates M4.
- **Second-order positive control**: a process copying the class bigram context of a
  real corpus (order-2 copy, 200 replicates) must give G2_cv > 0; otherwise M4 is
  declared uninformative.
- NAIBBE, TIMM and SHUF_V are the reference "constrained/generated" controls.

## Sample-size matching

Count-sensitive measures (M1, M2 and the cell-based M3) are computed on random line
subsets giving 10,000 adjacent pairs, 200 resamples, mean and 2.5-97.5 percentiles.
Information measures (M4) use all pairs for estimation and cross-validation. Italian
is 6-7x larger than the other corpora; a sensitivity run caps ITALIAN and LATIN at the
same 10,000 pairs for M4.

## Decision rules (fixed)

For each measure, a corpus is "inside the natural range" if its interval overlaps
the union of the LATIN and ITALIAN intervals (bootstrap 95%), and "outside" otherwise.
Voynich verdict for ZL and IT separately:

- **natural-like** if at least 3 of the 4 measures are inside the natural range;
- **constrained/generated-like** if at least 3 of 4 are outside the natural range
  and the nearest reference in the standardized 4-dimensional space (Euclidean,
  each measure divided by the pooled natural-language half-range) is NAIBBE, TIMM
  or SHUF_V;
- **undetermined/mixed** otherwise.

Per-measure p-values against the shuffle null are Bonferroni-corrected over 4
measures within each corpus; the overall verdict does not use p-values, only the
pre-registered intervals.

## Known limitations / expected negatives

- Suffix classes are a coarse proxy for morphology and differ in meaning across
  scripts; only the matrix shape measures are compared, never the labels.
- The 2-character class collapses distinctions such as -edy/-dy; the 3-character
  sensitivity run is the check.
- With ~10k pairs, cells with E > 5 are common but a zero cell is weak evidence
  unless F is far above F_exp.
- If G2_cv <= 0 for Latin and Italian, M4 is uninformative and will be reported as
  a documented negative.
- Typos and transcription noise add spurious rare classes; they are pooled in OTHER.
