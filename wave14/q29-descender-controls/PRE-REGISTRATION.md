# PRE-REGISTRATION - Q29: descender controls with independent manual landmarks

Subagent workstream Q29, wave14/q29-descender-controls. Written 2026-12-16 before any
manuscript crop was viewed. Frozen once the first crop is opened; any later change is
recorded as an AMENDMENT with its timestamp and reason.

## Question

Q29 (from the open-questions map): "S134: descender controls would need independent manual
landmarks that account for each label's orientation; flipping the prediction sign after
observation is not validation."

Source: study 134 "Le retour de plume porte-t-il une distinction oubliée ?" in
alxbouchard/voynich-research, research/2026-12-15-retour-de-plume/ (RAPPORT.md,
PROTOCOLE.md, ENCRE.md, METHODS.md, RESULTATS.csv). All fetched result files were checked
against the SHA-256 registry in RESULTATS.csv (10/10 match).

## Materials used

- data/codex-134/resultats/photographs.csv - 51 labels ending in ain/aiin, whole-group ink
  box, human-mask reference span ("truth"), the program's per-threshold votes and estimate.
- data/codex-134/resultats/alignment.csv - mask-based audit of group right edge vs final
  glyph right edge.
- data/codex-134/resultats/paired.csv - the 160 long/short pairs of the context test.
- data/codex-134/resultats/context.json, ink.json, ink_gate.json, text_gate.json.
- Yale IIIF image server (collections.library.yale.edu/iiif/2/<oid>/<region>/full/0/default.jpg),
  full-resolution region crops only, read-only. oids from photographs.csv.
- EVA strings from photographs.csv (used only to identify signs visually, never masks).

## Study A - sign-flip audit of the context test (text only)

Claim under audit: after the context test came out in the direction opposite to the
prediction, one could "invert the rule" and call the result a validation of the reversed
hypothesis.

A1. From paired.csv recompute the score S = sum over pairs of 2 if margin > 0, 1 if
margin = 0, 0 otherwise; accuracy = S/(2*160); same for whole_margin. Report.

A2. The pre-registered one-sided permutation p-values in the predicted direction are
taken as published (pairs 0.9865, blocks 0.9799); the draws are not distributed, so exact
reverse-direction p-values cannot be recomputed locally. Approximate reverse one-sided
p is 1 - p_forward (plus the point mass at the observed statistic). Any reverse claim is
post hoc: the direction was chosen after seeing the data.

A3. Pre-registered decision rule: the reverse rule is NOT a finding of this project
unless it passes on data not used to choose the direction. Here it is reported as
"exploratory only". For illustration, a two-sided p on the same pairs would be
min(1, 2*min(p, 1-p)) (approximately 0.027 for pairs and 0.040 for blocks) - this number
must never be quoted as validation, only as the size of the temptation.

A4. Clustering note: 160 pairs come from 28 bifolios, so the effective sample size is
smaller than 160; the block permutation p (0.9799) already partly accounts for this.

## Study B - orientation audit and independent manual landmarks (images)

### Sample (frozen before viewing)

Deterministic rule independent of all results: every third label in lexicographic order of
loc (indices 0, 3, ..., 48 of the 51 sorted labels: 17 labels), plus f72r1.9.w1, the one
label the source report identifies as rotated on the foldout, because the orientation
control must contain it. Union n = 18. The frozen list is data/sample.csv.

### Image preparation

For each sampled label, fetch the Yale IIIF region (x0-130, y0-105, x1+15, y1+15) clamped
to the inventory width/height, at full resolution. Convert to grayscale, display at 4x with
a grid: thin lines every 10 original px, thick lines every 50 original px, coordinate
tickers in ORIGINAL page coordinates every 50 px. Panels are captioned with loc, EVA and
oid only. No truth, estimate, votes or human mask is rendered or consulted during
annotation.

### Annotation protocol (per label, recorded in data/manual_landmarks.csv)

- Orientation side in {left, right}: side of the final 'n' (the final hump with the long
  descender) relative to the horizontal midpoint of the group. Determined by reading the
  drawn signs against the known EVA string (e.g. the 'o' circle marks the start of otaiin).
  Recorded with a confidence high/medium/low.
- Landmarks of the final 'n', in original page pixels, rounded to 1 px:
  - F1 = median x of the lowest 3 original rows of the descender;
  - V1 = leftmost x of the top return stroke at its terminal tip;
  - Span1 = F1 - V1 (signed, positive when the return extends left of the foot,
    the same convention as the source's span()).
  - Secondary definition: F2 = midpoint x of ink in the lowest row; V2 = leftmost dark
    x in the top third of the sign's height; Span2 = F2 - V2.
- Identifiability: ok / ambiguous / not-visible. Ambiguous and not-visible count as
  missing and stay in the denominator.

### Success criteria (control is "established" only if ALL hold)

B1. Coverage: final sign identifiable in >= 80% of the 18 labels (>= 15).
B2. Agreement with the human-mask reference: |Span1 - truth| <= 8 px in >= 80% of the
identified labels, AND Spearman rank correlation between Span1 and truth >= 0.70.
B3. Agreement with the program: among identified labels where the program returned an
estimate, |estimate - Span1| <= 8 px in >= 80%.
B4. Landmark robustness: |Span1 - Span2| <= 5 px in >= 80% of identified labels.

Any failed criterion => the independent-landmark control is NOT established, and the
report says so plainly.

### Orientation cross-check

The mask-based alignment.csv (group right edge minus final annotated glyph right edge)
is not independent. It is compared with my visual orientation calls: expected agreement
for all sampled labels whose |difference| <= 10, and for f72r1.9.w1 (difference 102) the
expectation is side=left. A disagreement would show that the annotated mask order does
not follow the visual word order.

## Study C - orientation-aware re-run (conditional)

Condition to run: the exact source algorithm can be executed locally with cv2 (installed
inside this folder) AND a frame reconstructed from IIIF crops reproduces the published
votes: for >= 80% of sampled labels that have votes, at least one published vote matches a
recomputed vote within 2 px (or the medians within 4 px). Otherwise Study C is documented
as not executed, with the exact missing ingredients.

If run: for labels annotated side=left, mirror the frame horizontally about the group
center, mirror the box, run the unmodified sense(), and map the span back by
span_original = -span_mirrored. Pre-registered expectation: the unmirrored estimate is
off by > 8 px while the mirrored estimate is within 8 px of truth. With n=1 left label
this is descriptive, not a statistical test.

## Known limitations stated in advance

- I have read the published results (photographs.csv, RAPPORT.md) before this
  pre-registration. "Blind" can only mean: truth/votes/estimates are not consulted while
  annotating; it is not pristine blindness. Pre-registered rules and the recorded raw
  coordinates mitigate but do not remove this.
- I am a single annotator, not an independent human expert; the manual landmarks are
  independent of the volunteer masks, not of me.
- IIIF crops are re-encoded by the server; pixel values may differ marginally from the
  original JPEGs used by the source. This affects Study C's tolerance, not the visual
  landmarks.
- My visual coordinate readings are limited by the grid (about +/- 2-3 px).


## AMENDMENT 1 (2026-12-16 22:40 CET) - image inspection not possible; Study D added

**Image route closed.** The runtime provides a view_image tool, but images arrive only as
base64 data that this run cannot decode into visual content. A calibration image
(data/vision-calibration.png, a random three-digit number drawn with PIL, key not read)
could not be read back. Therefore the manual-landmark annotation of Study B cannot be
executed in this run, and none of the 18 pre-registered crops were interpreted. The IIIF
crops and gridded sheets exist in data/ and would be the input of a future visual pass.
Study C is likewise not executable without a visual reference step.

**Study D (text-only, registered before computation).** The source study's hypothesis is
that a long pen return may stand for an extra minim ("Xain" with a long return behaves
like "Xaiin"). Its context test failed; the ink reference spans of the 51 human-traced
labels can be compared directly. Prediction if the long return encodes an extra minim:
the mask span of the final n is larger (more positive) for aiin than for ain labels.
Test: exact two-sided Mann-Whitney U over the 51 truth values (ain vs aiin), alpha 0.05;
effect size = rank-biserial correlation; plus Spearman of truth with EVA length, and a
page-stratified sign comparison for pages containing both forms (exact sign test).
Exploratory companions, reported but not decisive: the same tests restricted to the 34
labels the program returned a value for. If the ain/aiin difference is not significant,
the ink side gives no support to the "long return = extra minim" hypothesis either.
