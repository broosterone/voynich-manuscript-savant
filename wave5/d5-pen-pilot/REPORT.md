# D5 Pen Pilot - Report

**Question: can ink contrast alone locate a quill refill, and how much does the contrast jump depend on nib angle, pressure and pause?**

2026-12-16 · Workstream D5 · Deliverables: PROTOCOL.md (pre-registration), PRE-REGISTRATION.md (one-page extract), src/, data/.

## 1. Question

Study 161 of the voynich-research repository tested whether a darker stroke reveals a return to the inkwell. Its profile reader reached 75.8% localization of injected strong jumps against a pre-registered 80% bar, so no Voynich page was scored; the report kept the physical possibility open. The repository's draft pilot v1.1 proposed a blind quill test with eight calligraphers writing luna nova, but it used non-Voynich words and did not separate nib angle, pressure or pause.

This workstream asks:

1. **(a) Detection.** Can a fixed, contrast-only rule locate a real dip at a word boundary, and does it beat a matched pause without a dip?
2. **(b) Mechanism.** How large is the post-dip contrast jump, and how does it change with nib angle, pressure and pause?

No new handwriting was collected in this wave. The deliverable is a fully pre-registered protocol plus the quantitative design analysis behind it.

## 2. Data

- Study 161 report and its PROTOCOLE, MESURE, METHODS and SOURCES documents, plus the draft pilot README and DECISIONS, fetched from raw.githubusercontent.com/alxbouchard/voynich-research (main) and stored in data/.
- The shared read-only transcriptions ZL3b-n.txt and IT2a-n.txt (EVA) for stimulus selection; GC2a-n.txt was inspected and set aside because it uses the v101 alphabet, so string comparison with EVA is meaningless.
- The shared Yale scan f76v.jpg for an empirical noise bound.
- No Voynich page image was used for any claim about ink refills.

## 3. Method

1. Select 64 short Voynich words from the ZL corpus (2-4 glyphs, clean, frequent, cross-checked in IT) and build 8 line templates (src/select_stimuli.py).
2. Estimate stroke-level depth noise from f76v.jpg: local background by downsampled median filter, connected components of the ink mask, robust SD of component core depths (src/estimate_noise.py).
3. Simulate contrast profiles of 8-word lines with depletion, a decaying dip jump J and noise sigma, and score two rules at the 7 boundaries: R1 (jump only) and R2 (study 161's fade-penalty rule). 4,000 lines per condition.
4. Compute exact power for the S1 criteria and simulate the S2 factorial with cluster-robust tests (src/power_analysis.py).
5. Fix thresholds, decision classes and the update rule for study 161 in PROTOCOL.md.

## 4. Results

### 4.1 Stimulus set

64 words: 16 of 2 glyphs, 24 of 3, 24 of 4; ZL frequency 24 to 546; 13 distinct initial glyphs (o 16, d 8, a 7, k 6, s 6, ch 4, qo 4, sh 4, cth 3, t 2, l 2, y 1, ckh 1). The ZL corpus contributes 36,033 clean tokens (7,075 distinct) and IT 36,074 (7,664 distinct). GC was not used for selection: its 9,067 clean tokens are in the v101 alphabet.

### 4.2 Noise bound from a real Voynich page

On f76v, 5,691 text-like components: median core depth 0.3926; robust SD across components 0.082 (plain SD 0.0735); median within-component standard error 0.011. This is an **upper bound** for the pilot, because the Yale JPEG is compressed and at moderate resolution while the pilot scans at 1200 ppi. It is used as the pessimistic sigma in the simulation.

### 4.3 Detector simulation

Rank-1 exact-boundary hit rate for R1 (jump only), 4,000 lines per cell:

| sigma | J = 0.05 | 0.10 | 0.15 | 0.20 | 0.30 | J for 60% hit |
|---|---|---|---|---|---|---|
| 0.03 | 0.33 | 0.51 | 0.71 | 0.85 | 0.97 | 0.12 |
| 0.05 | 0.27 | 0.43 | 0.58 | 0.72 | 0.91 | 0.16 |
| 0.08 | 0.24 | 0.34 | 0.46 | 0.57 | 0.77 | 0.22 |

At J = 0 the hit rate is 0.14, the chance value 1/7. R2 is lower than R1 in every simulated cell, for example 0.58 versus 0.72 at sigma = 0.05 and J = 0.20. **This is a negative result for study 161's exact shape rule**: the fade penalty costs more than it gains in these profiles, which is why R1, not R2, is the primary rule in the protocol, while R2 is retained as the direct replication of 161.

With the noise of the existing Yale scan, a dip must raise depth by roughly 0.2 for the rule to work about two thirds of the time. Whether real quill dips reach that is what S2 measures.

### 4.4 S1 power

- E1 threshold 20 of 72 hits: exact type-I error 0.0021 at chance 1/7; power 0.70 at a true hit rate of 0.3, 0.99 at 0.4, 1.00 at 0.5.
- Writer gate (at least 4 of 6 writers with 5 of 12 hits): null probability 2.2e-6; power 0.91 at a per-writer rate of 0.5.
- Specificity (Wilcoxon on 36 dip-sham z-differences, alpha 0.01 one-sided): power 0.98 at a standardized difference of 0.8, 0.70 at 0.5.

### 4.5 S2 power

8 writers, 2 sessions, 24 cells, 2 replicates, 384 groups (16 per cell). Simulated with writer intercept SD 0.03, contrast heterogeneity SD 0.03, session SD 0.01 and residual SD 0.05; cluster-robust tests with 7 df. Power at an effect of 0.04: 0.84 (dip main), 0.93 (dip x pause), 0.87 (dip x angle), 0.87 (dip x pressure). At 0.03: 0.60, 0.61, 0.66, 0.64. At 0.02: 0.31, 0.38, 0.39, 0.32. Null rejection rates 0.03-0.06.

The pilot is therefore powered for effects of about 0.04 and is explicitly underpowered for 0.02. This is a pilot: it sizes the effect, it does not prove a small one.

### 4.6 Writing burden

Per writer: 12 lines x 8 words + 48 groups x 3 words = 240 word tokens (about 20 minutes of actual writing), spread over two sessions of 45-60 minutes each, plus 60 minutes of training; 8 writers = 1,920 tokens. Validation events: 72 real dips and 72 controls (36 sham, 18 rotate, 18 retrace); S2: 384 controlled events.

### 4.7 The repository draft v1.1 is underpowered

The draft requires 3 of 4 refills per writer for at least 5 of 6 writers. With a per-refill hit rate of 0.5, each writer passes with probability 0.3125, and the whole rule passes with probability 0.013. At 0.7 the power is 0.32; even at 0.8 it is 0.70. The pooled criterion adopted here (20 of 72) has 0.99 power at 0.4. This is why PROTOCOL.md keeps the draft's blinding but replaces its success rule.

### 4.8 Design decisions locked

- 8 calligraphers: 2 development + 6 validation, right-handed.
- 12 lines per writer; 72 validation dips; E1 threshold 20/72; writer gate 4/6.
- R1 primary, R2 as the 161 replication, width-only as the contrast control.
- Pre-controls C0-C4 on the development writers, including a real-dip pre-control at 8/24.

## 5. How this updates study 161

The protocol fixes a decision table (PROTOCOL.md, Section 19):

- **A (supported):** 161's stop was caused by its rule, not by physics; replace the slice rule with R1 and re-run 161's synthetic pre-control against the same 80% bar.
- **B (detects, not specific):** the jump is shared with pauses and other gestures; 161's stop stands for refill attribution.
- **C (not detected):** 161 is confirmed on real data, with an exact confidence interval.
- **D (width only):** contrast alone is insufficient; width is the variable to pursue.
- **J below J_min:** an ergonomic bound independent of the rule; the signal is below what a scan can carry.

## 6. Limitations

- No new data: every power number is model-based. The detector simulation assumes a specific depletion (0.015 depth per stroke), a decaying jump (1, 0.6, 0.3) and Gaussian noise; real ink may behave differently.
- The noise bound comes from a compressed Yale JPEG, not from the pilot's 1200 ppi scans.
- 8 right-handed writers, one ink and one parchment lot: no generalization to the manuscript's scribe.
- The writer is not blind to the gesture; only the analyst is. The video verifier is the ground truth.
- R2 is adapted from slice windows to stroke windows; this is a fixed, documented choice, but not 161's exact code.
- The S2 interaction estimates are powered for 0.04, not for small effects; a null interaction is not evidence of absence.

## 7. Next test

1. Recruit the 2 development writers and run the pre-controls C0-C3 (about 2 weeks). C3 is the real-data analogue of 161's failed injection check; if it fails, the validation key stays sealed.
2. If C3 passes, run the 6 validation writers and open the decision classes.
3. Cheaper desk alternative if no calligraphers are available: apply R1 to the public quill photographs used by study 161 (Kakimori, Mori no Teroru's two pen states) with their documented dip marks, to compare R1 and R2 and estimate J from real ink. This does not replace the blind pilot but would already test whether the fade penalty is the failing part.
