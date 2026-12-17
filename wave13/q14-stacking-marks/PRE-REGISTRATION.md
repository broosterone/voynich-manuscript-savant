# Q14 - Stacking marks - PRE-REGISTRATION

Workstream Q14 of the Voynich assault, wave 13. Date: 2026-12-16.
Operator: Brooster One (OpenClaw), subagent, text-only run. No word is assigned a meaning.

## Question (verbatim, translated)

Codex repo open question Q14 (from docs/PISTES.md, "Apres l'etude 149"):

> S149: edge marks would inform the stacking at numbering time; a drawing crossing the
> parchment fold raises the question of pages worked side by side.

Source study: alxbouchard/voynich-research, research/2026-12-15-au-bord-du-cahier/
(RAPPORT.md, PROTOCOLE.md, METHODS.md, APRES.md, points.csv, resultats/*.csv).

## Scope of this run

This is a TEXT-ONLY run. The visual adjudication of drawings crossing a fold, and the
visual re-annotation of ink marks, require image inspection by a human (or a validated
vision pipeline). This run makes NO claim about image content. It executes the parts
that are computable from text/numeric data, and it specifies the exact image data that
a visual follow-up needs.

All files produced stay in wave13/q14-stacking-marks/. Shared data under
tmp/voynich-2026-12-16/ is read-only. The Codex repository is fetched read-only.

## Data used (all read-only)

- Collation (bifolium list): Table 4 (Voynich) of Layfield & Davis 2026, "Singulion
  Structure and the Voynich Manuscript", Digital Medievalist 19 (HTML and local PDF
  text copy in wave4/d3-page-order/src/).
- Folio labels and IIIF canvas/image ids: Yale IIIF manifest (manifest.json).
- Transcriptions: ZL3b-n.txt (EVA, primary), IT2a-n.txt (EVA-T), GC2a-n.txt (v101).
- Study 149 published tables: points.csv, resultats/pairs.csv, controls.csv,
  sensitivity.csv.

## Part A - Contact model for the numbering event

Observed input (published by study 149): the quire-number mark on f24v aligns with the
lower ink trace on f23v at 3.61 px (2014 series Y, threshold 6); the f8v/f7v candidate
gives 10.0 px (fails); the closest decoy, f32v against f23v, gives 7.62 px.

Model: a quire is a vertical stack of layers. Each bifolium (i, j), i < j, is in one of
four states:
  - folded with leaf i outside (i above j),
  - folded with leaf j outside (j above i),
  - open flat with the inner side up (up: i.v | j.r; down: i.r | j.v),
  - open flat with the outer side up (up: i.r | j.v; down: i.v | j.r).
A layer is one leaf (folded) or one half-sheet pair (open). A page-pair is in contact
when one page is the bottom surface of a layer and the other is the top surface of the
next layer.

Arrangement families enumerated exhaustively:
- BOOK: nested order, closed front-up; closed back-up; and open at every opening
  position. (Prediction of the classical bound codex.)
- PILE: every permutation of the bifolia x every state combination (m! * 4^m).

Statistics: for a given page pair, p_contact = fraction of arrangements in a family
where the pair is in contact.

Pairs examined: (24v, 23v), (8v, 7v) - both within one 8-leaf quire - and the
cross-quire decoy (32v, 23v) and the stacked-quires prediction (24v, 25r).

Decision rules (fixed now):
- If p_contact(BOOK) = 0 for (24v, 23v) and (8v, 7v), then a real junction of that kind
  is incompatible with every book arrangement and requires a pile-like stacking.
- Quires 1 and 3 have the same size (4 bifolia each), so the PILE probability of
  (24v, 23v) equals that of (8v, 7v) exactly. If so, the model cannot discriminate the
  two observations; only the pixel evidence can. This will be stated as such.
- For the cross-quire decoy, under stacked quires the probability is
  P(23v is on the bottom surface of quire 3) x P(32v is on the top surface of quire 4).
- Predictions: among PILE arrangements that put (24v, 23v) in contact, rank the other
  contact pairs by frequency; the top 10 are image-testable predictions.

## Part B - Fold-pair catalog and text-side symmetry

B1 Catalog. All extant bifolia from the collation. For each bifolium (i, j) the two
fold page-pairs are F1 = (i.v, j.r) (inner side up) and F2 = (i.r, j.v) (outer side up).
The five claimed illustration crossings in the paper's text are 78v|81r, 10v|15r,
33v|40r, 58v|65r, 76v|83r. Statistic: how many of the five are F1. Interpretation rule:
under an equiprobable fold-side null, 5/5 gives exact two-sided binomial p = 0.0625;
reported as a pattern, not a proof. The count 5/5 is called "consistent with working
inside-up".

B2 Symmetry tests. For every fold pair with text on both pages:
  dLines = |written lines(a) - written lines(b)|
  dLen   = |mean EVA line length in characters(a) - ...(b)| (lines with > 0 words).
Controls: every non-conjoint pair of text pages within the same quire.
Decision rules (fixed now): evidence for single-sheet ruling/writing when the fold-pair
mean is lower than the control mean by at least 2.2 lines / 2.2 characters AND a
one-sided permutation test (fold labels vs control pool) gives p < 0.05; "weak" for a
drop of 0.5-2.2 with p < 0.05; otherwise "none". Achieved power (smallest detectable
shift at 80%, two-sample) is reported from the observed SD and n. Replicated on IT2a-n
and GC2a-n. The five claimed pairs are reported descriptively (n = 5, no test).
A paragraph-continuation test across fold pairs was considered and REJECTED as
impossible: IVTFF continuation markers (+) refer to the reading-order predecessor, not
to the fold partner, so they cannot witness side-by-side writing. This negative design
decision is reported.

## Part C - Reproduction and robustness of the study 149 numbers

C1 Reproduction: recompute the M0 distances of pairs.csv from points.csv with the
documented model (translation only; residual = D - C - (B - A); lower points at
y -/+ 15 from the top pair). Criterion: exact agreement to < 0.01 px on every row; a
mismatch is reported, not patched.

C2 Leave-one-out (LOO) internal consistency: for each 4-point junction (Y and D
series), refit the translation on 3 correspondences (least squares) and predict the
4th. Criterion fixed now: "internally consistent" if max LOO <= 6 px (Y) or <= 9 px
(D); otherwise "fragile".

C3 Rotation adequacy: fit rotation + translation (no scale) to the 4 points. If the
residual halves only with a rotation above 10 degrees, the translation-only model is
inadequate; otherwise it is adequate.

No new p-values are attached to these descriptors; they qualify a published number.

## What this study will NOT do

- No visual claim about manuscript images, ink, or drawings.
- No claim about the direction of ink transfer or about dating.
- No modification of shared data or of the Codex repository.

## Reporting rules

Every registered test is reported, including negatives. Anything computed after this
file and not listed above is labelled EXPLORATORY.
