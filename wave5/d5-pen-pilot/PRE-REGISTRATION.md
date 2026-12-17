# D5 Pen Pilot - Pre-registration (one-page extract)

Study: can ink contrast alone locate a quill refill? Blind calligrapher pilot with short Voynich words.
Version 1.0, 2026-12-16. The full design is PROTOCOL.md; this page is the frozen decision summary.

## Primary endpoints

**S1 detection** (6 validation writers, 72 real dips, 8-word lines, 7 candidate boundaries)

- E1: rank-1 exact-boundary hits with rule R1 = median(first 3 post strokes) - median(last 3 pre strokes).
- E1-gate: at least 4 of 6 writers with at least 5 of 12 hits.
- E2: one-sided Wilcoxon on within-line z(dip) - z(sham), 36 pairs, alpha 0.01.

**Thresholds (frozen)**

- E1 passes at 20 or more of 72: exact one-sided binomial tail 0.0021 under chance 1/7.
- E1-gate null probability 2.2e-6; power 0.91 at a per-writer rate of 0.5.
- E2 passes at p <= 0.01 and a positive median difference.

**Decision classes**

- A: E1 + gate + E2 pass (supported).
- B: E1 + gate pass, E2 fails (detects, not specific).
- C: E1 or gate fails (not detected; report exact CI).
- D: R1 fails but the width-only rule passes (contrast not sufficient).

**S2 mechanism** (8 writers, 384 groups, 24 cells x 2 sessions, 16 per cell)

Four pre-registered contrasts from OLS cell means with cluster-robust SE by writer (7 df):

- dip_main (one-sided > 0), dip_x_pause (one-sided < 0), dip_x_angle and dip_x_pressure (two-sided, Holm).

Informative if the dip_main 95% CI half-width is 0.03 or less.

## Update rule for study 161

- A: 161's rule, not physics, caused the stop; re-run its 80% synthetic pre-control with R1.
- B: 161's stop stands for refill attribution.
- C: 161's stop confirmed on real data; report CI.
- D: contrast alone insufficient; pursue width.
- If the measured dip jump J is below J_min (0.12 / 0.16 / 0.22 at noise sigma 0.03 / 0.05 / 0.08), the signal is below what a scan can carry, independent of the rule.

## Integrity

Before data collection, SHA-256 of this file and PROTOCOL.md is published; the random schedule is committed with a salted hash held by a witness. No threshold may change after any scan is measured. A failed pre-control is reported as a negative, not as inconclusive.
