# D5 Pen Pilot - Protocol

**Can ink contrast alone locate a quill refill? A blind calligrapher pilot with short Voynich words.**

Version 1.0 · 2026-12-16 · Status: pre-registration, no data collected.

This document fixes the design, the measurement definitions, the thresholds and the decision rules **before** any participant writes a stroke. It is the pre-registration for the study. Numerical constants are in Appendix A; every power number cited here is reproduced by src/power_analysis.py from the inputs in data/.

---

## 1. Purpose and the decision this study informs

Study 161 of the voynich-research repository asked whether a darker stroke reveals a return to the inkwell. Its pen-measurement procedure failed its own pre-control: the profile reader localized 75.8% of injected strong jumps against a pre-registered bar of 80% (5,835 of 7,701 placements, versus 6,161 required). No Voynich page was scored. The report's conclusion is that the detection rule is insufficient while the physical possibility remains open.

This pilot replaces the artificial injection with **real quill writing of known gesture**, on short Voynich words, and asks two questions:

- **(a) Detection.** Given a contrast profile along a written line, can a fixed, contrast-only rule locate the boundary where the pen was actually dipped, better than chance, and better than it locates a matched pause without a dip?
- **(b) Mechanism.** How much of the post-event contrast change is attributable to the dip, and how does that change depend on nib angle, pressure and pause duration?

The result will either give study 161 a real-data pre-control and an effect size, or close the question with a measured upper bound. It will not attribute any refill to the Voynich manuscript.

## 2. What is already established

- **Study 161 (pen branch).** The detector compares three successive medians of ink depth along a line: A over 6 slices before, B over the next 3, C over the 3 after a candidate boundary. Score = C - B - max(0, 0.04 - (A - B)). On a single photographed dip-pen trial, the synthetic-jump localization rates were 20.6% (no injection), 47.7% (25%), 60.7% (50%) and 75.8% (75%); the 80% bar was missed by 326 placements. The brush branch found a strong association between darkness rises and a calligrapher's self-marked reloads (73/74 comparisons) but could not attribute it to ink reloads, because thickness alone gave 72/74 and the artist chooses his marks to create contrast.
- **Repository draft pilot v1.1** (pilot/README.md, pilot/DECISIONS.md). Eight calligraphers write luna nova; a helper draws a slip for one of four gestures between the words (dip, sham dip, rotate, retrace); the reader is blind; pre-controls require 19/20 blank and written regions, then 3 of 4 refills for each of two development writers, then 3 of 4 for at least 5 of 6 reserved writers, plus the refill ranked above the sham in 19 of 24 sets.
- **What the draft does not do.** It uses two arbitrary Latin words rather than Voynich words, does not vary nib angle, pressure or pause, and does not quantify contrast dependence on those factors. This protocol keeps its blinding architecture and adds those elements.

## 3. Questions, hypotheses and estimands

**Q1 (detection).** For a line of 8 short Voynich words with one real dip and one control gesture at unknown boundaries:

- **E1 localization.** Does the primary contrast-only rule rank the true dip boundary first among the 7 inter-word boundaries?
- **E2 specificity.** Is the score at the dip boundary higher than at a matched sham-pause boundary in the same line?

**Q2 (mechanism).** For a controlled event between two written words:

- **H-dip.** A dip raises the post-event ink depth relative to the pre-event depth (one-sided, expected > 0).
- **H-pause.** A longer pause after a dip reduces the post-dip jump (one-sided, expected < 0: the ink dries or the nib empties).
- **H-angle.** The dip jump depends on nib rotation (two-sided; no direction pre-registered).
- **H-pressure.** The dip jump depends on pressure (two-sided; no direction pre-registered).

Estimands are reported in normalized depth units (0-1, Section 12.3): the mean post-minus-pre depth change, the dip-minus-sham difference, and the interaction coefficients with 95% cluster-robust confidence intervals.

## 4. What this pilot cannot decide

- It cannot show that any Voynich stroke was a refill: modern quills, modern ink and modern parchment differ from MS 408.
- It cannot establish a general sensitivity: 8 calligraphers, one ink, one parchment batch, right-handed writers only.
- It cannot separate "the pen returned to the inkwell" from "the pen was re-wetted by rotation or saliva": that is why rotate and retrace controls exist.
- It says nothing about language, cipher or meaning. The decipherment stop of the repository remains in force.

## 5. Design overview

Two tasks on the same sheets, both pre-registered:

| | S1 detection | S2 mechanism |
|---|---|---|
| Unit | line of 8 Voynich words | group of 3 Voynich words |
| Events | 2 per line: 1 real dip + 1 control (sham/rotate/retrace) | 1 event per group: dip or sham, at a controlled pause/angle/pressure |
| Per writer | 12 lines (6 per session) | 48 groups (24 per session) |
| Writers | 8 (2 development + 6 validation) | all 8 |
| Primary outcome | rank-1 exact-boundary hit for the dip | depth change around the event |
| Analysis | exact binomial + writer gate + Wilcoxon | OLS cell means, cluster-robust SE by writer |

Every sheet is written in two sessions of 45-60 min, 48 h apart. The 2 development writers' sheets are opened first; the 6 validation writers' key is opened only if the pre-controls pass (Section 17).

## 6. Calligraphers

- **N = 8**, right-handed, age 18-70, at least 3 years of continuous calligraphy practice and at least 20 h of quill use. Handedness is restricted because nib angle relative to the stroke depends on it; this is a limitation, not a claim about the scribe.
- Exclusions at intake: tremor or fine-motor condition, uncorrected visual impairment, allergy to iron gall ink or parchment, inability to attend two sessions.
- Each writer is paid the same flat fee for two sessions plus a materials allowance; no bonus depends on the result.
- Writers are informed that the study tests a measurement rule, not their skill, and that half of the events are not real dips.
- Writers are not told which of their lines are development or validation sheets, nor any hypothesis about angle or pressure.

## 7. Stimuli

- **Source.** ZL3b-n.txt (shared read-only corpus), with IT2a-n.txt as the second EVA transcription for cross-checking.
- **Selection.** Clean EVA tokens of 2-4 glyphs (multi-letter EVA units count as one glyph), frequency >= 20 in ZL and >= 5 in IT, no uncertain readings, ligatures or high-ascii signs, spanning 13 initial glyphs. Exactly 64 words: 16 of 2 glyphs, 24 of 3, 24 of 4. The list is data/stimuli.csv, generated by src/select_stimuli.py.
- **Templates.** Eight line templates T1-T8 of 8 words each, with all 64 words used once across templates. Words repeat across lines (about 1.5 times per writer over 12 lines); this is accepted for a pilot because the unit of analysis is the boundary, and word identity is a random effect in exploratory models.
- **Glyph chart.** The 20 most frequent EVA glyphs are printed with reference shapes traced from Beinecke scans (public domain), at the target x-height of 2.5 mm. Calligraphers copy shapes, not letters.
- Words are arbitrary strings from the manuscript, not a translation. Nothing is claimed about meaning.

## 8. Randomization and blinding

**Roles.** Coordinator (C) prepares and ships materials; writer (W); keyholder (K) holds schedules and videos; analyst (A) measures scans; witness (T) holds the salted hash; verifier (V) watches the videos for gesture ground truth.

- **Schedule generation.** K generates the full schedule with secrets-grade randomness (Python secrets seeded from os.urandom). The schedule file contains, for every line and group, the event type, order, boundary and cell.
- **Commitment.** Before any writing, K computes SHA-256 of the schedule file concatenated with a random 128-bit salt, and T receives the hash. The salt is revealed only after the results are deposited.
- **Cards.** Each event is printed on a separate folded card, sealed in an opaque envelope, one envelope per line or group. W opens one envelope per line, performs the gestures, and returns the card face down; K collects them.
- **Analyst blindness.** A receives only: scans renamed with random 8-character IDs, the line template order (so word boundaries are known from the printed layout), and a sheet map with no event information. A never sees the videos, the cards, or the schedule. A signs a blindness statement before any measurement.
- **What is not blind.** W necessarily knows each gesture, and V knows it from the video. This is an analyst-blind design with a committed key, not a double-blind one. It is described as such in the report.
- **Integrity check.** After unblinding, A's measured scores are compared with K's record; any pre-unblinding file whose hash changed is reported as a deviation.

## 9. Materials and apparatus

- **Parchment.** One batch of calf vellum offcuts, 24 sheets of approximately 15 x 20 cm, same supplier and lot, stored at 45-55% RH. 2 practice sheets of the same batch.
- **Ink.** One batch of iron gall ink: 20 g oak galls, 10 g ferrous sulfate, 10 g gum arabic, 200 mL rainwater, filtered, aged 14 days. 30 mL amber bottles, one per session; opened date and bottle ID recorded; a bottle is discarded after 14 days. Ink batch is a limitation: the Voynich ink is not this ink.
- **Quills.** Goose quills, cured, cut by the same pen master to a nominal tip width of 1.0-1.2 mm with a 5-6 mm slit. Three quills per writer, ID recorded per line, checked under a loupe every 6 lines (tip width within +/- 15% or replaced between lines).
- **Writing support.** A light table with a printed guide template underneath the parchment; guide dots (1 mm, outside the writing area) mark start and baseline for each word. No marks on the writing surface.
- **Inkwell.** A 3 cm glass well with a rim for the tap, fixed to the table.
- **Pressure training.** A digital scale (0.01 g) for a 10-minute training only: normal 0.5 N +/- 0.15, heavy 1.2 N +/- 0.2. No scale during writing.
- **Angle jig.** A printed protractor card and a marked collar on the shaft; theta0 is the writer's natural grip, measured once; the rotated condition is theta0 + 30 degrees.
- **Scanner.** Flatbed, 1200 ppi, 48-bit RGB, no sharpening, ICC profile embedded, IT8/ColorChecker target scanned with each batch.
- **Camera.** Overhead 1080p60 video with a visible timecode, framing hands, pen, inkwell and paper; no face, no voice.
- **Environment.** Temperature and RH logged per session (target 20-24 C, 40-55% RH).

## 10. Writing procedure

### 10.1 Training (day 0, 60 min, paper only)

1. 15 min: copy the glyph chart and 10 stimulus words.
2. 15 min: pressure control on the scale at the two target levels, then on paper.
3. 10 min: nib-angle drill with the protractor card.
4. 10 min: dip / sham / rotate / retrace drill; the timing rule is explained (total no-contact time fixed; dip in the first 3 s, then hold at ready position).
5. 10 min: a full mock line and a mock group with the sealed-card procedure.

### 10.2 Sessions

Two sessions per writer, 48 h apart, same time of day. Each session: 6 S1 lines then 24 S2 groups, with a 10-minute break. Per session: 1 ink bottle, 3 quills, 1 calibration strip. The order of lines and groups is randomized by K within the session.

### 10.3 S1 lines

- One line = 8 words from one template, written left to right without lifting except within words (normal pen mechanics).
- Two events per line at distinct boundaries at least 2 boundaries apart, one real dip and one control, in random order.
- Control schedule per writer over 12 lines: 6 sham pauses, 3 rotations, 3 retraces.
- **Dip:** submerge to the shoulder for 3 s, tap once on the rim, return and resume. Total no-contact time exactly 5 s (from last stroke end to first stroke start), metronome-paced, verified from video.
- **Sham:** identical total 5 s, pen held 1-2 cm above the paper, no dip, no tap.
- **Rotate:** rotate the shaft by 30 degrees and back during 5 s, no dip.
- **Retrace:** one pass over the last stroke of the left word during 5 s, no dip.
- After the line: the writer fills the log (line ID, quill ID, ink ID, time) and returns the cards.

### 10.4 S2 groups

- One group = 3 words; the event occurs between word 2 and word 3.
- 24 cells per session (Section 15.1): pause 0/5/20 s x angle normal/rotated x pressure normal/heavy x dip/sham, plus the dip-at-0 s and baseline cells.
- For pause 0 s: the pen is lifted and resumed as fast as possible; the measured pause (video) is recorded and used as a continuous covariate, not assumed to be 0.
- Pressure: "heavy" means the trained heavy level; the calligrapher is cued by a card symbol. Manipulation check by measured stroke width (Section 15.2).

### 10.5 Calibration strip

Before and after each session, the writer draws 5 horizontal strokes of 3 cm at normal speed and pressure on a strip of the same parchment, with the session's quill and ink. The strip is scanned with the session's sheets and used to estimate session-level ink/pen variation.

## 11. Imaging

- Sheets are scanned within 24 h, flatbed 1200 ppi, 48-bit RGB, fixed orientation, no sharpening or automatic exposure.
- The ColorChecker is scanned with each batch; the gray step wedge is used to verify density linearity (pre-control C2).
- Files: TIFF, named <randomID>.tif; EXIF stripped; a manifest maps IDs to writer/session/line without events.
- Video files are kept by K, named by sheet ID, never delivered to A.

## 12. Measurement definitions

The measurement code is frozen and hashed before scans are delivered. All parameters below are fixed in advance; none may be tuned on the validation sheets.

### 12.1 Region of interest

For each line, A receives a crop containing the full line plus a 1 cm margin. Word bounding boxes are found by vertical projection: ink columns with depth above threshold, separated by gaps >= 1.5 mm. The 8 words must be found; a line with a different count is flagged and automatically excluded from ranking (reported).

### 12.2 Background and ink mask

- Convert to luminance L = 0.2126 R + 0.7152 G + 0.0722 B after linearization of sRGB.
- Background BG = 85th percentile of L in the 15 px ring around the line's bounding box.
- Ink mask = pixels with L < 0.65 * BG, restricted to the line box.
- Clear connected components smaller than 4 px.

### 12.3 Stroke depth D and width W

- Skeletonize the ink mask (Zhang-Suen thinning).
- For each skeleton branch (a stroke), D = 1 - median(L over skeleton pixels) / BG.
- Width W = 2 * area / perimeter of the component's thresholded pixels (in px, converted to mm by the scan resolution).
- Strokes are ordered by the writing direction: left to right by the x coordinate of their first skeleton pixel; ties by top-to-bottom.
- Strokes are grouped into words by the word boxes.
- **Normalization: none beyond the local background.** Within-line z-scores are used only for paired tests, never for the raw estimates.

### 12.4 Repeatability

10 lines per writer set are re-scanned; ICC(2,1) of D and W per stroke must be >= 0.90 (pre-control C1).

## 13. Detectors

At each inter-word boundary b (7 per line), let pre be the last up to 3 strokes of the left word and post the first up to 3 strokes of the right word. A boundary with fewer than 2 strokes on either side is not evaluable and is excluded from the ranking (pre-registered; counted and reported).

- **R1 (primary, jump only).** S_R1(b) = median(post) - median(pre).
- **R2 (secondary, study 161's shape rule adapted to strokes).** With A = median of up to 6 strokes ending 3 strokes before b, B = median(pre), C = median(post): S_R2(b) = C - B - max(0, 0.04 - (A - B)). Not evaluable with fewer than 4 strokes before b.
- **R-W (control, width only).** S_W(b) = median(W of post) - median(W of pre).
- Ranking within a line: descending score; ties broken by the physical order (left first). The top boundary is the detector's single proposal.

The primary rule is R1, not R2, because the pre-data simulation (Section 16.1) predicts a consistently higher localization for the jump-only rule at every noise level and jump size tested. R2 is kept because it is the exact rule that failed in study 161; comparing R1 and R2 is the direct update.

## 14. S1 endpoints, thresholds and decision rules

### 14.1 Endpoints

- **E1 (primary).** Number of dip events whose true boundary is ranked first by R1, pooled over the 6 validation writers (72 events).
- **E1-gate (co-primary).** Number of validation writers with at least 5 of 12 hits; the gate passes with at least 4 of 6 writers.
- **E2 (specificity).** Paired within-line difference z(S_R1 at dip) - z(S_R1 at the sham boundary), over all dip-sham lines (36 pairs), where z is taken over the 7 boundary scores of the line. Tested by a one-sided Wilcoxon signed-rank at alpha = 0.01.
- **Secondary (no gate).** R2 hits; near hits (within +/-1 boundary) for R1 and R2; width-only hits; dip-vs-rotate and dip-vs-retrace z-differences (18 pairs each, descriptive); per-writer and per-quill hits; hits by word length and boundary position.

### 14.2 Thresholds

- E1 passes if hits >= 20/72. Under the chance rate 1/7 the exact one-sided binomial tail is 0.0021; the threshold was fixed at an alpha of 0.005.
- E1-gate passes if at least 4 of 6 writers have >= 5/12 hits. Under chance this has probability about 2 x 10^-6; it has 0.91 power at a per-writer hit rate of 0.5.
- E2 passes if the Wilcoxon p <= 0.01 one-sided and the median paired difference is positive.

### 14.3 Decision classes (fixed)

- **A - supported.** E1 and E1-gate and E2 pass. The contrast-only rule localizes real refills specifically.
- **B - detects but not specific.** E1 and E1-gate pass, E2 fails. The rule finds an event but cannot distinguish a refill from a pause.
- **C - not detected.** E1 or E1-gate fails. Report the observed rate with its exact 95% CI; the design has 0.99 power at a true hit rate of 0.4 and 0.70 at 0.3, so failure bounds the rate below about 0.35.
- **D - width only.** R1 fails but R-W passes E1. Contrast alone is not sufficient; width carries the signal.

No outcome is renamed, no threshold moves, and a failed pre-control is not converted into "inconclusive".

## 15. S2 mechanism analysis

### 15.1 Cells

24 cells per session: dip x pause {5, 20} x angle {normal, +30 degrees} x pressure {normal, heavy} (16), dip at 0 s x angle x pressure (4), baseline no event x angle x pressure (4). One group per cell per session per writer, 2 replicates: 8 writers x 2 sessions x 24 cells = 384 groups, 16 per cell.

### 15.2 Outcomes and manipulation checks

- Primary: Delta = median(D of the first 2 post strokes) - median(D of the last 2 pre strokes).
- Secondary: Delta_W (same with width), post-stroke depth decay over the next 5 strokes, and the estimated jump J = Delta for dip at 5 s, normal angle, normal pressure.
- Manipulation checks: heavy pressure must give W >= 1.2 x the normal-pressure W in the same writer (else the cell is flagged "failed pressure cue" and analyzed as treated). Rotated nib must change W by >= 10% in at least 70% of writers (else angle is reported as not manipulated). Pause durations are measured from video; a deviation > 10% of the target excludes the group.

### 15.3 Model

OLS with 24 cell dummies and 7 writer dummies; cluster-robust (CR0 with G/(G-1) correction) covariance by writer, t-tests with 7 df. Pre-registered contrasts:

- dip_main: mean over dip cells minus mean over sham cells at pause 5/20, averaged over angle and pressure (weights +/-1/16).
- dip_x_pause: (dip - sham at 20 s) - (dip - sham at 5 s).
- dip_x_angle: (dip - sham at rotated) - (dip - sham at normal), averaged over pause and pressure.
- dip_x_pressure: same for pressure.

### 15.4 Decision rules

- H-dip supported if dip_main > 0 with one-sided 95% CI above 0.
- H-pause supported if dip_x_pause < 0 with one-sided 95% CI below 0.
- H-angle and H-pressure are tested two-sided at 0.05 with Holm correction over the two.
- The estimate is called **informative** if the half-width of the 95% CI of dip_main is <= 0.03. Otherwise it is reported as inconclusive with the achieved width.
- The measured within-word stroke noise sigma_d from the baseline cells, together with the detector simulation (Section 16.1), gives J_min, the jump needed for a 60% hit rate. If the estimated J < J_min, the pilot reports that even a perfect ground-truth-informed rule cannot reach 60% localization at the achieved noise: an ergonomic bound that explains the failure of study 161 independently of its rule.

## 16. Sample size justification

### 16.1 Detector simulation

Profiles are simulated from the 8 line templates (stroke counts from glyph counts), with within-word depletion, a decaying dip jump J, and Gaussian stroke noise sigma. 4,000 lines per condition.

| sigma | J = 0.05 | 0.10 | 0.15 | 0.20 | 0.30 | J for 60% hit |
|---|---|---|---|---|---|---|
| 0.03 | 0.33 | 0.51 | 0.71 | 0.85 | 0.97 | 0.12 |
| 0.05 | 0.27 | 0.43 | 0.58 | 0.72 | 0.91 | 0.16 |
| 0.08 | 0.24 | 0.34 | 0.46 | 0.57 | 0.77 | 0.22 |

Hit rates are for R1; R2 is lower in every cell (e.g. 0.58 vs 0.72 at sigma = 0.05, J = 0.20). At J = 0 the hit rate is 1/7 = 0.14, as expected. The three sigma values are: an optimistic fresh-scan value, a mid value, and the upper bound measured on the existing Yale scan of f76v (component core-depth SD 0.082, robust; data/noise_estimate.json).

Consequence: with the noise of the existing Yale scan, a dip must raise depth by about 0.2 for the rule to work two thirds of the time. Whether real quill dips reach that is exactly what S2 measures.

### 16.2 S1

With 72 dips, the E1 threshold of 20 has an exact type-I error of 0.0021 and power 0.70 / 0.99 / 1.00 at true hit rates 0.3 / 0.4 / 0.5. The writer gate (>= 4/6 with >= 5/12) has power 0.91 at a per-writer rate of 0.5 and a null probability of about 2 x 10^-6. The Wilcoxon specificity test on 36 pairs has 0.98 power at a standardized paired difference of 0.8 and 0.70 at 0.5 (alpha 0.01 one-sided, normal approximation). For comparison, the repository draft's rule (3 of 4 refills per writer, 5 of 6 writers) has only 0.013 power at a per-refill rate of 0.5 and 0.32 at 0.7; the pooled criterion is used instead.

### 16.3 S2

Simulated with writer intercept SD 0.03, contrast heterogeneity SD 0.03, session SD 0.01, residual SD 0.05, 500 replicates per condition, cluster-robust tests with 7 df. At the assumed values, power for an effect of 0.04 is 0.84 (dip_main), 0.93 (dip_x_pause), 0.87 (dip_x_angle) and 0.87 (dip_x_pressure); at 0.03 it is 0.60, 0.61, 0.66 and 0.64; at 0.02 it is 0.31, 0.38, 0.39 and 0.32. Null rejection rates are 0.03-0.06. The pilot is powered for effects of 0.04 and not for 0.02; this is stated in the report.

## 17. Pre-controls and stop rules

Run on the 2 development writers only, before the validation key is opened.

1. **C0 segmentation.** On each development sheet, 20 blank and 20 written regions: at least 19/20 correct in each category.
2. **C1 repeatability.** ICC >= 0.90 for D and W on 10 rescanned lines.
3. **C2 density linearity.** Gray step wedge: R^2 >= 0.99 between measured optical density and nominal steps.
4. **C3 real-dip pre-control.** Pooled over the 2 development writers (24 dips), R1 must localize at least 8 of 24 exactly (one-sided exact p under chance = 0.01; power 0.97 at a true rate of 0.5). This is the real-data replacement for study 161's synthetic injection.
5. **C4 code freeze.** The measurement code hash is recorded before scans are delivered.

Stop rules, fixed:

- If C0-C2 fail, the cause is diagnosed and reported; no validation sheet is opened.
- If C3 fails, the validation key stays sealed and the study reports a negative pre-control, like study 161. This is a valid deliverable.
- If a validation writer's video shows fewer than 9 of 12 compliant events, that writer is reported as incomplete, not as a detector failure.
- No threshold may be changed after any scan is measured.

## 18. Exclusions, missing data and deviations

- A line is excluded (and reported) if: word segmentation does not find 8 words; the video shows a timing error > 0.5 s for a 5 s pause or > 10% for 5/20 s; a quill was replaced mid-line; an ink blot > 2 mm touches the event boundary; the scan is smudged or torn in the measured region.
- Exclusions are listed one by one with reasons. Missing data are never counted as failures; every denominator is reported both as "planned" and as "evaluable".
- The first compliant session per writer is used (repository draft rule). Later sessions are kept as sensitivity analyses.
- All deviations are reported in a table with their effect on the primary outcome, and the analysis is run both with and without them.

## 19. How the results update study 161

| Outcome of this pilot | Update to study 161 |
|---|---|
| **A** (R1 supported and specific) | 161's stop was caused by its rule, not by physics. Replace the slice-profile rule with R1 (stroke medians, 3+3), re-run 161's synthetic pre-control with the same 80% bar, and report the comparison. A pass would re-open the line-level question for a new pre-registered study; no Voynich page is scored in this pilot. |
| **B** (detects, not specific) | 161's stop stands for refill attribution. The contrast jump is shared with pauses and other gestures; future work needs non-contrast evidence (width, color, spectroscopy) or filmed gestures. |
| **C** (not detected) | 161's stop is confirmed with a real-data pre-control: contrast alone does not localize known dips at word scale. Report the exact 95% CI. |
| **D** (width only) | Contrast alone is not sufficient, and 161's conclusion is unchanged; width is the variable to pursue. |
| **J estimate** | If J < J_min at the measured noise, the pilot gives an ergonomic explanation of 161's failure independent of its rule: the signal is below what a scan can carry. If J >= J_min, 161's failure is attributable to the rule and can be retried. |
| **S2 interactions** | If pause or angle effects are comparable to the dip effect, they quantify why a contrast-only rule is ambiguous, and they set the size of a matched-pause control that any future refill detector must beat. |

## 20. Data management and reproducibility

- Folder layout: data/raw/ (scans; videos held separately by K), data/derived/ (stroke tables), src/ (frozen code), key/ (held by K, encrypted with age; passphrase with T).
- Every file is listed in MANIFEST.csv with size and SHA-256.
- The pre-registration hash is published in the repository before writing; the salt and key are revealed after the results are deposited.
- Analysis scripts read only data/derived/ and reproduce every reported number. The simulation in this protocol is reproduced by src/power_analysis.py.
- No participant name, face or voice is published; participant IDs are random codes. Consent forms are held by C.

## 21. Limitations

- 8 writers, right-handed, one ink and one parchment lot: no generalization to the manuscript's scribe.
- Modern iron gall ink and modern vellum differ from the 15th-century materials; ink flow and drying are not the same.
- Only contrast (depth) and width are measured: no raking light, UV, infrared or spectroscopy.
- The writer is not blind to the gesture; the analyst is. The video verifier is the ground truth.
- Short words limit the strokes between events; some boundaries are not evaluable.
- The pressure and angle levels are coarse; the pilot sizes effects at 0.04 or larger.
- The JPEG-derived noise estimate is an upper bound, not the pilot's own noise.

## 22. Roles, timeline, ethics

Roles: C coordinator, W writer, K keyholder, A analyst, V video verifier, T witness, PM pen master.

Timeline: week 1 recruitment and training; weeks 2-3 writing sessions; week 4 scanning and code freeze; weeks 5-6 measurement and unblinding; week 7 report. Each step's files are committed with hashes.

Ethics: informed consent; no historical document is handled; ink contact is patch-tested; participants may withdraw before the key is opened, in which case their sheets are excluded and reported.

---

## Appendix A - Fixed constants

| Constant | Value |
|---|---|
| Writers | 8 = 2 development + 6 validation |
| Words per line | 8; 7 boundaries |
| Dip/control lines per writer | 12 (6 per session) |
| Control mix per writer | 6 sham, 3 rotate, 3 retrace |
| Dip pause | 5 s total no-contact, dip during the first 3 s |
| S2 cells per session | 24; 2 sessions; 16 groups per cell overall |
| Pause levels | 0, 5, 20 s |
| Angle levels | theta0, theta0 + 30 degrees |
| Pressure levels | 0.5 N, 1.2 N (training targets) |
| Stroke windows | pre 3, post 3, A 6 |
| R2 constants | delta = 0.04, lambda = 1 |
| E1 threshold | >= 20 of 72 (alpha 0.005 exact) |
| Writer gate | >= 4 of 6 writers with >= 5 of 12 |
| E2 | Wilcoxon one-sided, alpha 0.01, 36 pairs |
| S2 informative width | 95% CI half-width <= 0.03 |
| Scan | 1200 ppi, 48-bit RGB |
| Ink mask | L < 0.65 BG |
| Background | 85th percentile, 15 px ring |

## Appendix B - Power summary

| Test | Threshold | Null error | Power at the design assumption |
|---|---|---|---|
| E1 (72 dips) | >= 20 | 0.0021 | 0.99 at p = 0.4; 0.70 at p = 0.3 |
| Writer gate | >= 4/6 with >= 5/12 | ~2e-6 | 0.91 at p = 0.5 |
| E2 (36 pairs) | Wilcoxon p <= 0.01 | 0.01 | 0.98 at delta = 0.8 |
| S2 dip main | 95% CI > 0 | 0.05 | 0.84 at 0.04 |
| S2 dip x pause | 95% CI < 0 | 0.05 | 0.93 at 0.04 |
| S2 dip x angle | Holm 0.05 | 0.05 | 0.87 at 0.04 |
| S2 dip x pressure | Holm 0.05 | 0.05 | 0.87 at 0.04 |
