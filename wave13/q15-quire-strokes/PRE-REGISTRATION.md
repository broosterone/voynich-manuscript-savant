# PRE-REGISTRATION - Q15: geometric control for small strokes under quire marks 1 and 3

Date: 2026-12-16. Written before any registration measurement on the two Q15 pairs.

## Question and source

Q15 (OPEN_QUESTIONS_MAP.md, from Codex study 148, docs/PISTES.md "Apres l'etude 148"):
"De petits traits sous les marques des cahiers 1 et 3 demandent un controle geometrique
separe avant toute hypothese d'ordre." - Small strokes under quire marks 1 and 3 need a
separate geometric control before any hypothesis about page order.

Study 148 details (PHOTOS.md, versos.csv, details.csv):
- d02 (f7v, Yale IIIF 1006089/2092,3560,299,136): a single small stroke.
- d03 (f8v, 1006091/2097,3397,381,301): quire mark 1 ("p" with small stems); "the small
  stroke of d02 is on the leaf underneath".
- d07 (f23v, 1006119/2407,3508,251,185): a dot, then a small stroke, still visible on d08.
- d08 (f24v, 1006121/2396,3402,332,293): quire mark 3; "below, the dot and stroke of d07
  are visible again".

Competing hypotheses:
- H_under: the small strokes are the same physical ink as the marks seen on the leaf
  underneath (a different layer from the quire-mark page). Then the two photographs
  should be related by one similarity transform, validated on a held-out window.
- H_same: the small strokes belong to the quire-mark page. Then a cross-photo
  registration of the strokes should fail (or require an implausible transform).

The control is geometric, not a reading: it decides which layer the strokes belong to,
not what they say.

## Data

Native-resolution IIIF detail crops (already listed above), downloaded from Yale
University Library (Beinecke MS 408). Images are data, not redistributed insight.

## Method (fixed before results)

Reimplementation of the method described in study 148 METHODS.md:
high-pass shade = positive part of (grayscale blurred sigma 10 - blurred sigma 1);
similarity transform with linear part rows (1+k, -t), (t, 1+k) about the fit-patch
centre; bilinear sampling; Pearson correlation; Nelder-Mead refinement from coarse
FFT normalized-cross-correlation starts at scales s in {0.90, 0.95, 1.00, 1.05, 1.10}
(k = s - 1, t = 0), keeping the best fit correlation.

Window rule for a pair (S = small-view crop, M = mark-view crop), mechanical:
1. Ink mask of S by Otsu threshold; discard components touching the image border.
2. Keep components with area >= 20; sort by area descending.
3. Fit window = bounding box of component 1, padded by 6 px.
4. Check window = bounding box of component 2, padded by 6 px; if it overlaps the fit
   window, shrink to the largest disjoint sub-box or skip the pair as underdetermined.
Both windows are evaluated in both images under the single transform from S to M.

Amendment (2026-12-16, still before any target correlation): if the Otsu rule leaves
fewer than two non-border components of area >= 20 in S, fall back to the fixed
percentile threshold thr = max(30, p99 of (local background - a)), take the two largest
components of area >= 20 that do not touch the border, and pad each bounding box by
6 px. If still fewer than two, the pair is underdetermined and is reported as such.

## Controls

- C1 positive control (same ink, known success): d06 -> d05 with the published boxes
  fit (124,95,180,148), check (180,94,246,180). Study 148 reports left 0.958, right 0.962.
  Required: fit >= 0.90 and check >= 0.90 for the method to be declared sensitive.
- C2 negative control (unrelated views): d02 -> d05 with the same window rule.
  If C2 yields check >= 0.90 with a plausible transform, specificity is not established
  and no Q15 claim can be made.
- Local shift controls: the check window shifted by +/-40 px in x and y under the same
  transform.

## Decision thresholds

A geometric correspondence is claimed only if, on the Q15 pair:
- fit correlation >= 0.90 and check correlation >= 0.90;
- check correlation exceeds every +/-40 px shift control by at least 0.50;
- the transform is plausible: |k| <= 0.20 and |t| <= 0.20;
and only if C1 passes and C2 does not.

Outcome labels:
- "supported": all conditions above.
- "partial": fit >= 0.90 but check < 0.90 (transform not validated on the held-out window).
- "not established": fit < 0.90.
- "insensitive": C1 fails (no conclusion).
- "nonspecific": C2 passes (no conclusion).

Honest negative results are reported as such. The test cannot prove H_same; failure to
register only means no geometric evidence of a second layer was found in these crops.

## Text-only part

Check the ZL3b transcription for any repetition between the end of f8v and the start of
f9r, and between f24v and f25r, that could act as a catchword - independently of the
image geometry. Report matches and non-matches.

## Deliverables

src/registration.py (method), src/run_q15.py (pairs), data/*.jpg, data/registration_q15.csv,
REPORT.md (English, short French abstract).
