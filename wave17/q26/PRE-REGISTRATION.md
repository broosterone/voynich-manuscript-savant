# PRE-REGISTRATION - Q26

Workstream Q26, wave 17, Voynich assault, 2026-12-17. Written **before** any
new statistic of this workstream was computed. Folder: `wave17/q26/`.
No word is assigned a meaning anywhere in this work.

## Source question

Q26 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from
`alxbouchard/voynich-research`, `docs/PISTES.md` (Après l'étude 137):

> S137: attributing a concept to a row would require verifying its recurrence
> where the same thing is designated.

Its origin is study 137 (`research/2026-12-15-concept-et-rangee/RAPPORT.md`,
"Le même dessin renvoie-t-il à la même rangée ?"), which follows the remark of
study 136: a table can leave several candidate rows for one form, so
attributing a concept to a row would require checking its recurrence where
the same thing is designated. Our relevant wave is `wave4/b4-label-registers`
(register overlap and label repetition measured; no concept assignment).

## What is already published (context, not new results)

- The row model of the lossy-generator hypothesis (Showerhead,
  `dapmeupfam/voynich-lossy-generator`): 879 rows, 51,068 surface forms,
  49,398 forms with a single possible row, 1,668 with two, 2 with three;
  80.45% of the output mass on single-row forms; best-row recovery 98.23% in
  simulation; conditional row entropy 0.062 bits (`resultats/inverse.json`
  of study 137).
- Study 137 ran 19 visually proposed label-target plant pairs in 4 editions
  (`resultats/paires.csv`). Only 2 of the 19 labels have any row in the
  dictionary (`okam` -> `o||k|m`, `opchor` -> `o||p|r`); all other 17 are
  outside the model. On the nominated target pages the number of notice
  positions sharing a row with the label is 0 in all editions. `opchor` has
  intersections on two competitor pages (f51r, f96v); `okam` on none.
- Our waves: b4 found label registers almost disjoint in vocabulary
  (primary O_within p = 0.0001 ZL / 0.0092 IT) with repetition driven by
  single-character tokens; b2 found no excess token recurrence across zodiac
  diagrams (upper-tail p ~ 0.99) and no clock consistency (p = 0.70).

## Data (read-only)

- `tmp/voynich-2026-12-16/IT2a-n.txt` - Takahashi EVA-T transcription, the
  transcription on which the row model was built.
- `ZL3b-n.txt` - used only for descriptive token checks, never for a row
  statistic (the row model is defined on EVA-T).
- Published upstream files, downloaded into `data/`: `row_clusters.json`
  (879 row signatures with their token counts and pages),
  `slot4_decomposition.json` (the three middle-slot distributions),
  `parse_ivtff.py` (upstream parser).
- Published study-137 files: `resultats_inverse.json`, `resultats_paires.csv`.

## The row law, fixed before use

As in the upstream reconstruction (study 136's `table136.py`): a word is a
7-slot sequence a b c x y z d. The outer row is (a,b,c,d); x, y, z are drawn
from the three middle distributions. A path (row, x, y, z) has weight
n(row) * i(x) * j(y) * k(z), where n is the row count and i, j, k the middle
counts. J(w, r) = sum of the weights of all paths giving surface w from row r;
T = total weight; p_r = sum_w J(w, r) / T; R(w) = {r : J(w, r) > 0};
q_w(r) = J(w, r) / J(w, .) is the row posterior of form w.

## A1 - Control: reconstruction must reproduce the published scalars

The reconstruction is **valid** only if, to a relative tolerance of 1e-9, it
reproduces, from `row_clusters.json` + `slot4_decomposition.json` alone:
879 rows and 29,973 row occurrences; 51,068 surface forms; total weight; the
counts of forms by number of rows (49,398 / 1,668 / 2); best-row recovery
0.9823406295322309; single-row mass share 0.8045272022806598; row entropy
7.541993706178548 bits; mutual information 7.480150907410385 bits. If any
check fails, no A2-A5 statistic is reported as a result and the report says
the reconstruction failed.

## A2 - Row-collision baseline (new)

Under the reconstructed law, c := sum_r p_r^2 is the probability that two
independent output draws share at least one row (with single-row posteriors),
and 1/c is the effective number of rows. Report c and 1/c. Check whether c
equals the published `prior_rate` (descriptive; either outcome is reported).

## A3 - The recurrence criterion on the 19 published pairs (new)

For a label w and a page P with dictionary-supported words u_1..u_n, the
null probability of no shared row at any position is
P0(w, P) = prod_i (1 - <q_w, q_{u_i}>), where <.,.> is the dot product of row
posteriors. This is exact under the model if the rows of independent words
are independent posterior draws.

- Statistic M = number of the 19 labels with at least one shared row on
  their nominated target page (IT edition). Published value: M = 0.
- Pre-registered decision rules (fixed now):
  - P(M >= 1 | null) >= 0.2 -> the observed M = 0 is **uninformative**;
    Q26 stays open.
  - P(M >= 1 | null) <= 0.05 -> **informative negative** for this batch;
    Q26 stays open as a general question but the batch cannot support a
    recurrence claim.
  - otherwise **weak**.
- Secondary, descriptive: the smallest number m* of shared-row labels such
  that P(M >= m* | null) <= 0.05; and the power if k of the pairs were true
  and both words in the dictionary (each then shares with probability 1).

## A4 - Off-target intersections (new, descriptive)

For each label, over all competitor pages of its block (pages of the other
records in the same quire x language block), the null probability of at least
one intersection is 1 - prod_P P0(w, P). Report the expected number of
labels with a competitor intersection and compare with the observed count
(1: `opchor` on f51r and f96v). Call the observed count "expected" if it lies
inside the central 95% interval of the null distribution (Poisson-binomial
exact). No positive claim is attached: intersections on competitor pages are
the multiple-candidate problem named by study 136.

## A5 - What would be needed (new, power statement)

Assume k verified same-designation pairs whose two words are in the
dictionary and whose concept uses one row. Each pair shares a row with
probability 1; independent pairs share with probability c. Report the
smallest k such that requiring all k pairs to share gives a one-sided exact
p = c^k <= 0.05, and k for 80% power if a fraction f = 0.5 of the pairs is
true. This is a statement about the design, not about the manuscript.

## Controls

- C1 (calibration): 100,000 pairs of independent draws from the law; the
  empirical share rate must lie within 3 binomial standard errors of c, and
  the M-test's rejection rate at its nominal level must be ~5%.
- C2 (positive control): 1,000 pairs drawn from a common row; the share rate
  must be 1 for forms in the dictionary (up to floating point).
- C3 (pair table): my J must reproduce the published `row_n` column of
  `paires.csv` (IT edition): 2 labels with row_n = 1, 17 with row_n = 0, and
  the same row signatures for the 2.

## Sensitivities (pre-declared)

- S1: restrict A3 to the 6 pairs with attachment "sure".
- S2: use the ZL edition of the pair table for the descriptive intersection
  count only (row model not defined on ZL; no row statistic).
- S3: leave out the f66r/f49v/f57v key-like pages - not applicable here, no
  target page is one of them.

## Limitations stated in advance

The row model is fitted on IT including the compared pages; the 19 visual
links are proposed similarities, not certified identities; only 1 pair has a
sure attachment and reader agreement; the model covers a transcription
filter, not the manuscript's signs. No result here estimates the chance that a
plant was real or names any species.
