# Q35 - Pre-registration: stroke grouping and the escape clauses of study 128

Date: 2026-12-17. Written before any statistic of this workstream was computed.
Workstream Q35, wave18/q35, Voynich assault. No word is assigned a meaning.

## Question

Q35 comes from docs/PISTES.md ("Après l'étude 128") and the report of
research/2026-12-15-signes-au-choix (study 128, "Deux signes peuvent-ils cacher
la même lettre ?"). Study 128 proves, for a fixed sign inventory, that random
homophonic replacement is heavily constrained (on Reddy B, a 22-value key with
at most two equiprobable signs per value would need at least 26 values). Two
things escape that proof:

- (a) a choice dictated by the neighbouring value, by position, or by an
  abbreviation convention;
- (b) the grouping of strokes into signs: the units fed to the test are EVA
  characters, and the grouping (cth ckh cph cfh ch sh iii ii eee ee) is assumed
  before any permutation. The grouping must be justified independently.

## Data

- Shared read-only ZL3b-n.txt (EVA-) and IT2a-n.txt (EVA-T), copied into data/.
  Paragraph-type IVTFF lines only; tokens matching ^[a-z]{1,20}$ (the B6/G1
  convention; other tokens are dropped).
- Documented evidence only, for cross-convention witnesses: C6's learned
  v101-EVA correspondence table (wave4/c6-robustness/data/v101_equivalence_
  table.csv) and the Reddy & Knight example published in study 128's RAPPORT.md.
- Study 128's own published grouped/ungrouped minimum-value table (RAPPORT.md).

## Composite inventory

The ten grouped EVA units of study 128: cth ckh cph cfh ch sh iii ii eee ee,
matched greedily (longest first, their convention).

## Tests and pre-registered decisions

T1 - Continuation profiles. For each first character X of a composite, the
empirical distribution of the next character in clean tokens and H(next|X).
Descriptive: it shows where a split changes the representation at all.

T2 - Position homogeneity. For each composite g with X = g[0]: among the
occurrences of X in clean tokens, the 2 x 3 table (next char is g[-1]: yes/no)
x (position class of X in the word: initial, medial, final). G statistic;
p from 10,000 permutations of the yes/no labels. Bonferroni over the ten
composites at family alpha = 0.01 (per-test 0.001). Decision:
POSITION-DEPENDENT if p < 0.001, otherwise NO POSITION EFFECT.

T3 - Grouped versus split model selection. Segmentation A = the greedy
grouping above; segmentation B_g = the same list without g. Unit-level unigram
model with add-0.5 smoothing. Page-parity cross-validation: train on the pages
of one parity, score words of the other, both directions, averaged. Primary
statistic: held-out bits per word, Delta = loss(B_g) - loss(A); positive
favours grouped. Decision per composite: GROUPED if Delta >= +0.01 bits/word,
SPLIT if Delta <= -0.01, TIE otherwise. Secondary: BIC difference in bits on
the full corpus. Controls run through the identical procedure:
- (o,k): two signs that surely are not a unit -> expected SPLIT;
- (q,o): q is almost always followed by o, yet it is certainly two strokes ->
  if this control comes out GROUPED, the criterion cannot certify a unit;
- (e,e) = ee is already in the inventory and serves as the non-trivial case.

T4 - Cross-convention witnesses (documented, not recomputed): which composites
correspond to a single glyph in the v101 transcription (C6 table) and in
Reddy & Knight (study 128 report). The independence of those conventions from
EVA is undocumented and is not assumed.

T5 - Sensitivity of study 128's conclusion to grouping: quoted from their own
grouped/ungrouped table.

## Closing rule

Q35 is CLOSED-POSITIVELY only if T2 finds no position dependence for the ten
composites, T3 finds GROUPED for all ten, and T4 provides witnesses independent
of EVA for all ten. It is CLOSED-NEGATIVELY (no independent justification
possible from text alone) if the (q,o) control is GROUPED - i.e. if the
criterion cannot tell a unit from a fixed digraph - or if the T4 witnesses are
absent or circular. Otherwise PARTIAL, with the exact missing data listed.
Expected before computing: the (q,o) control will be GROUPED, which caps what
T3 can ever prove.
