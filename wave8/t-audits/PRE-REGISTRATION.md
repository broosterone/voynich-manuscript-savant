# Wave 8 / T-audits - PRE-REGISTRATION

Workstream T01-T03 audits, wave 8, Voynich assault. Registered 2026-12-16, before any
statistic of this workstream was computed. All decisions below are fixed in advance;
any deviation will be reported as an addendum with its reason.

Tests implemented here (definitions from `wave7/e4-decisive/DECISIVE_TESTS.md`):
T01 glyph-inventory robustness of S_dep, T02 position conditioning of S_dep,
T15 ZL/IT disagreement concentration, T03 register/section decomposition.

No word of Beinecke MS 408 is assigned a meaning anywhere. Every token is an unread form.

## Data and line set

Read-only inputs, copied into `data/`:
`tokens_zl.jsonl`, `tokens_it.jsonl`, `tokens_gc.jsonl` (parsed by wave1/b1-corpus from
ZL3b-n.txt, IT2a-n.txt, GC2a-n.txt) and `section_map.csv` (wave3/b5-sections S1 map).

- Primary line set: paragraph-type lines only (IVTFF locus meta contains "P"), the B6
  convention. All four tests use it; T15 additionally reports all lines as secondary.
- Token filter: after glyph-unit mapping, a token is kept only if every unit is a valid
  glyph unit of the inventory (no @NNN, no digits, no "?", no brackets).
- ZL and IT are analysed in their own alphabets; no glyph is renamed across
  transcriptions in T01/T02/T03 except in the pre-registered v101 mapping (T01-I3).
- Currier register: the $L tag of the page header (A or B). Section: S1 column of
  `section_map.csv` (herbal, astronomical, cosmological, biological, pharmaceutical,
  recipes); pages labelled `textonly` are reported separately and excluded from the
  six-section comparisons.

## Shared statistics (definitions fixed here)

Word = token; glyph units per inventory below. For each line, adjacent word pairs
(w_i, w_{i+1}): A = last glyph unit of w_i, B = first glyph unit of w_{i+1}.

- **S_dep / Delta_dep**: I(A;B) plug-in in bits minus the mean of I(A;B) under 999
  within-line permutations of B (E1 definition). Line-bootstrap 99% CI: 500 resamples
  of lines with replacement. Normalised variant Delta/min(H(A),H(B)) reported.
- **F7b**: NMI = I(class; position)/sqrt(H(class) H(position)) with class = last glyph
  unit of the word and positions first/second/middle/penult/last on lines with n >= 5
  (B6 convention; wave7/e4-decisive power_e4.py). Jackknife-over-lines SE reported.
- **h2**: H(g_{i+1} | g_i) over within-word adjacent glyph pairs, plug-in, bits.
- **G**: word-bigram Markov gain, 5-fold CV over lines (seed 20261216), vocabulary of
  the training fold with count >= 2, else UNK, interpolated bigram with lambda chosen
  on an inner 20% validation slice from the grid {0, .1, ..., .9, .95, .99},
  G = logloss(unigram) - logloss(interpolated bigram) on the test fold, bits per word.
  Fold SD reported. (B8 definition.)

## T01 - glyph-inventory robustness of S_dep

Four inventories, applied to ZL and IT (I1, I2, I4) and to GC (I3):

- **I1 EVA-greedy (baseline)**: greedy longest match over cth ckh cph cfh ch sh, else
  one character (E1 rule).
- **I2 EVA-single**: every character its own unit (ch = c,h; sh = s,h; cth = c,t,h; ...).
- **I3 v101 mapped to EVA**: GC characters mapped to EVA glyph units. The crosswalk is
  derived blind to any statistic by EM alignment: pair GC and ZL lines on (page, line),
  align GC character strings to ZL EVA-greedy glyph strings with Needleman-Wunsch
  (match score = current P(gc char -> eva unit) normalised, gap penalty -0.5,
  initial scores 1.0 for identical characters, 0.1 otherwise), 6 iterations, and keep
  the modal EVA unit per GC character if it holds >= 60% of that character's aligned
  occurrences with >= 20 occurrences; otherwise the GC character stays as its own
  unit `gc:<char>`. The full crosswalk and its coverage are reported. GC is then
  analysed with its own lines under this inventory.
- **I4 stroke-minimal**: I2 plus the decomposition a -> o+i, d -> o+l, y -> e+i,
  q -> o+l, m -> i+n (each composite is written as the sequence of simpler EVA
  characters whose shapes compose it; this is one operationalisation, not a
  paleographic fact). Sensitivity: each rule toggled off individually.

Positive and negative controls, run under every inventory: SYN-COPY (ZL line lengths
and word marginals; each word's first unit copied from the previous word's last unit
with probability 0.30, else drawn from the marginal; seed 20261216) must give
Delta_dep > 0.02; SYN-IND (same generator, copy probability 0) must give
|Delta_dep| <= 0.005.

**Decision rule (pre-registered).** An inventory *collapses* S_dep if
Delta_dep(inventory) < 0.5 * Delta_dep(I1) AND the upper bound of its 99% bootstrap CI
is below 0.5 * Delta_dep(I1). K2 is declared *transcription-dependent* if >= 2 of the 3
alternative inventories collapse on the same transcription; *robust* if >= 3 of 4
inventories (including I1) retain >= 50% of the baseline. Otherwise *mixed*.

## T02 - S_dep conditioned on position

Data: ZL and IT, primary line set, lines n >= 5 (all five position classes distinct),
C = (position class of w_i, position class of w_{i+1}) with the B6 classes.

- **Statistic 1 (matched null)**: CMI = I(A;B|C); null by permuting B within each
  position cell (999 draws); Delta_CMI = CMI_obs - mean(CMI_null); share =
  Delta_CMI / Delta_dep (same line set).
- **Statistic 2 (predictive model)**: the positional model P(B | C, A) against
  P(B | C). 5-fold CV by lines; Dirichlet smoothing with the corpus marginal
  (alpha = 10 pseudo-counts spread by P(B)); held-out logloss in bits per pair;
  G_pos = logloss(B|C) - logloss(B|C,A).
- Controls: LATIN Caesar prose (wave2/e1-bounds/data/latin_pg218.txt, EVA-greedy on
  letters) and SYN-POS (words drawn i.i.d. from the ZL empirical P(W|position) - by
  construction position-mediated, must give share <= 0.20).

**Decision rule.** Same as wave7/g1: POSITION-MEDIATED if Delta_CMI <= 0.02 bits and
share <= 0.20; PARTIALLY if share <= 0.50; NOT if share > 0.50. The predictive model
is *material* if G_pos >= 0.01 bits/pair and *negligible* if G_pos <= 0.005; the two
outcomes are reported together. If they disagree the verdict is *ambiguous*.

## T15 - ZL/IT disagreement concentration

- Pair ZL and IT lines on the exact (page, line) key. Agreement = identical token
  lists after the b1 normalisation (lowercase; one ? matches exactly one character, a
  run of >= 2 ? matches any run). Expected exact rate ~47.5% (b1).
- Subsets AGREE / DISAGREE. Statistics on ZL lines per subset: Delta_dep (999 perms),
  F7b. Concentration ratio r = Delta(DISAGREE)/Delta(AGREE); 99% CI by line bootstrap
  (500 draws, independent within subset).
- **Decision rule.** *Concentrated* (transcription-fragile) if r >= 2 and the 99% CI
  lower bound > 1; *not concentrated* (property of the script) if r <= 1.5 or the CI
  contains 1; otherwise *ambiguous*.
- Controls: random split of the same paired lines into two subsets of the same sizes
  (100 draws) gives the null distribution of r; the observed percentile is reported.
  Line-length distributions of both subsets are reported because agreement is
  length-correlated; a secondary analysis recomputes Delta_dep within length buckets
  (n = 2-4, 5-7, 8-10, 11+) for each subset.

## T03 - register and section decomposition

- Strata: Currier A and B (ZL, IT); the six S1 sections (ZL, IT).
- Statistics per stratum: Delta_dep (999 perms), F7b, h2, G (CV gain, fold SD).
- Null for heterogeneity: random partitions of the SAME lines into strata of the same
  sizes (200 draws); for each statistic the range R = max - min across strata is
  compared with the null distribution of R. Stratum sizes are kept, so small sections
  are automatically granted their large sampling noise.
- **Decision rule.** A statistic is *heterogeneous* if the observed range exceeds the
  99th percentile of the null range. The pattern is *register-carried* if the A/B pair
  is heterogeneous while the six-section range is not (for the same statistic);
  *section-carried* if the section range is heterogeneous while A/B is not;
  *both* if both are; *uniform* if neither is. The classification is applied per
  statistic per transcription; the verdict for the test is the majority across the
  four statistics in ZL, cross-checked in IT.

## Reporting

Every number with its n. Negatives reported with the effect size they exclude at 80%
power where the earlier waves give one (S_dep null SD scaling 1/sqrt(N), E1). All code
in `src/`, all numbers in `data/`, summary in `REPORT.md`.

## Addendum 1 (2026-12-16, before any S_dep result): v101 crosswalk

The 1:1 EM alignment pre-registered above cannot represent v101 characters that
merge several EVA glyphs into one (e.g. v101 m = EVA iin): a one-to-one map
forces one of the merged glyphs to be dropped. Because S_dep only uses the first
and the last unit of each word, the primary I3 mapping is now an EDGE mapping:
pair words positionally on lines where GC and ZL have equal token counts and take
the modal EVA first (last) unit for each GC first (last) character, keeping a map
entry only with >= 20 occurrences and >= 60% share. The full 1:1 EM map is still
computed and reported as a secondary artifact. No S_dep value under I3 had been
computed when this change was made; no threshold changed.
