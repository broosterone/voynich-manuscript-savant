# PRE-REGISTRATION - B6 line grammar

Workstream B6, Voynich assault, 2026-12-16. Written **before** any position
statistic was computed. Data are ZL3b-n.txt (primary) and IT2a-n.txt
(replication) from the shared read-only folder.

## Question

Do EVA word forms depend on their position inside a line (first, second,
middle, penultimate, last) and on whether the line starts a paragraph, and do
those dependencies exceed what simple generators produce?

## Units and cleaning (fixed now)

- Lines of paragraph type only: the IVTFF meta code after the marker starts
  with `P` (`@P0`, `+P0`, `+Pb`, `=Pt`, `*P0`, ...). Labels (`L`),
  radial (`R`), circular (`C`) etc. are excluded.
- A line is used for the position table if it has **n >= 5 tokens** (full
  token list, before cleaning).
- Position of a token is computed on the full token list:
  first = 1, second = 2, penultimate = n-1, last = n, middle = 3..n-2.
- A token enters the table only if it is *clean*: after lowercasing it matches
  `^[a-z]{1,20}$` (no `?`, `@`, apostrophe, digit, bracket leftovers).
  Unclean tokens keep their position slot but are not counted.
- No line or word is de-duplicated; all P lines count.
- ZL and IT are parsed with the same IVTFF rules and analysed independently.

## Suffix classes

Longest suffix wins, checked against, in this order:
`edy, dy, aiin, ey, ol, ar, al, or, in`, else `other`.
(`-edy` beats `-dy`, `-aiin` beats `-in`; no other pair can match the same
word.)

## Contingency tables

- **T1 (primary):** suffix class (10) x position (5), ZL.
- **T2:** suffix class x line type (paragraph-initial vs continuation), using
  only the **first clean token** of each P line. "Paragraph-initial" = marker
  `@` or `*`; "continuation" = marker `+`, `=` or `&`.
- **T3:** as T1 but continuation lines only (removes the paragraph-initial
  confound).
- **T4:** as T1 on IT (replication).

## Statistics

- Primary effect size: **Cramer's V** = sqrt(chi2 / (N * min(r-1, c-1))).
- Secondary: **normalized mutual information** NMI = I(suffix; position) /
  H(suffix), in bits.
- Per-cell: standardized Pearson residual r = (O-E)/sqrt(E(1-p_row)(1-p_col));
  cells with |r| >= 3 are reported.
- Per-suffix line-final odds ratio (last vs middle cells only, suffix k vs all
  other suffixes pooled):
  OR_k = (n_k,last / n_k,middle) / (n_rest,last / n_rest,middle),
  with +0.5 continuity correction. 99.5% bootstrap CI (2000 resamples of
  lines, seed 20261216), Bonferroni over 10 suffix classes (alpha=0.05).

## Controls (all generated with the same line lengths as the real text)

- **(a) Shuffle**, 1000 runs: words permuted across all lines, preserving each
  line's token count and the global unigram distribution exactly.
- **(b) Markov**, 200 runs: word bigram trained on the same corpus,
  P(w_j | w_{j-1}) = 0.8 * MLE_bigram + 0.2 * MLE_unigram (backoff to unigram
  for unseen contexts); first word of each line drawn from the unigram
  distribution; exactly n words per line.
- **(c) Self-citation**, 200 runs, in the style of Timm/Schinner: vocabulary
  starts with the first clean word; each slot cites an existing word weighted
  by its token frequency so far. With p_copy = 0.25 the word is copied; else
  the cited word keeps a random prefix (cut after 1..len-1 chars) and receives
  the tail (cut at 0..len-1) of a second frequency-weighted word. New words
  join the vocabulary and can be cited later. Words longer than 12 chars are
  retried.
- Generator seeds: 20261216 + run index.

## Decision rules (fixed before results)

Let V_real be the observed Cramer's V of a table and V_X the distribution of V
over control X runs.

- **GRAMMAR** (effect exists beyond chance): V_real >= 0.10 for T1/T3/T4,
  >= 0.08 for T2, **and** V_real > max(V_shuffle).
- **EXCEEDS-MARKOV**: V_real > max(V_markov) + 0.02.
- **EXCEEDS-SELFCITE**: V_real > max(V_selfcite) + 0.02.
- Verdict per table: *no grammar beyond chance* / *explained (not exceeding
  both generators)* / *partly exceeds generators* (one of the two) /
  *exceeds generators* (both).
- **Per-suffix robustness**: OR_k is confirmed only if its 99.5% CI excludes 1
  **and** OR_k lies outside the [min, max] range of all 200 generator runs of
  each of the three controls.
- **Replication (T4)**: replicated if V_IT passes GRAMMAR on IT and the
  Spearman correlation of log OR_k (ZL vs IT over the 10 suffix classes)
  is >= 0.7.
- **Exploratory, no claim**: Currier A vs B split by page header `$P`;
  char-trigram Markov variant; suffix breakdown inside `other`.

## Reporting

All numbers in REPORT.md; negative results reported as such. Code in src/,
tables in data/.
