# TH80 pen threshold - Pre-registration

Version 1.0, 2026-12-16, written before any detector was scored in this workstream.
Workstream TH80 of the Voynich assault; folder wave11/th80-pen-threshold/.
Source under study: alxbouchard/voynich-research, research/2026-12-16-retour-a-lencrier/
(study 161), fetched 2026-12-16 from raw.githubusercontent.com at commit main.

## 1. Question

Study 161's pen pre-control measured 75.77% (5,835/7,701) recovery of strong
artificial ink breaks on the modern pen photograph pa8, against a pre-set bar of
80% (6,161/7,701), so no Voynich page was scored. We ask:

- Q1 can the 75.77% be reproduced exactly from the archived profile?
- Q2 do pre-registered alternative detectors beat 80% on the same data and protocol?
- Q3 is 80% a sensible operating point (false-positive rate, power on realistic ink
  noise, what the downstream manuscript decision needs)?
- Q4 what is the best achievable recovery with controls, and is 80% well calibrated,
  too lenient or too strict?

## 2. Data (fixed)

- data/161/resultats/calibrage.tsv: the archived per-bin profile of the single
  calibration photo (Kakimori steel, The Pen Addict). 1,899 quarter-pitch bins,
  1,873 kept (part 1: 1,158; part 2: 715), 27 rows (16 + 11). Local copy hash
  sha256 13c1cba031fcba78b393cd6f54cdd5932473af3e90d47fcf0ab006060031e706
  (wrapper-stripped copy of the repository file; field content unchanged).
- data/161/rank.py (sha256 b92846bc...), controls.py (281ca578...), measure.py
  (a19cccea...), MESURE.md, METHODS.md as published.
- No other data. No Voynich page is used in any claim about pens.

## 3. Injection protocol (unchanged from 161)

For each part independently, series = depths of kept bins in reading order.
For start in range(0, len(series)-31, 4): block = series[start:start+32].
For cut in 8..24 (zero-based index of the first unchanged bin):
    data = block.copy()
    for j in 1..8: data[cut-9+j] = round(block[cut-9+j] * (1 - amplitude*j/8), 6)
Amplitudes: 0, 0.25, 0.50, 0.75. This is 453 windows and 7,701 placements per
amplitude. Hit = |cut - argmax score| <= 2. First maximum wins on ties (Python max
over increasing index). Placements overlap and are dependent.

## 4. Detectors (all on the same 32-value blocks; candidate cuts i = 6..29)

Let x be the 32-value block, m3(t) = median(x[t:t+3]), mu3(t) = mean(x[t:t+3]).

- D0 R161 (replication): score(i) = m3(i) - m3(i-3) - max(0, 0.04 - (m3(i-6) - m3(i-3))).
- D1 J (jump-only): score(i) = m3(i) - m3(i-3).
- D2 DER (derivative/boxcar): score(i) = mu3(i) - mu3(i-3).
- D3 MF6 (matched filter, 6-bin linear ramp): w_j = j/6, j = 1..6;
      score(i) = sum_j w_j * (mu3(i) - x[i-6+j-1]) / sum_j w_j^2.
- D4 CUSUM (Page-Hinkley change point): m = median(x); S(t) = max(0, S(t-1) + m - x[t]),
      S(-1) = 0; score(i) = S(i-1). This localizes the end of a downward shift.
- D5 POOL (pooled across lines): D1 score standardized within its row:
      score(i) = (J(i) - mu_r) / sd_r, where r is the row of x[i] and mu_r, sd_r are
      the mean and SD (ddof 0) of D1 scores at all cuts whose window [i-6, i+3) lies
      inside row r of the CLEAN profile. Rows with fewer than 10 such cuts use the
      pooled mu, sd over all rows.

All six use the same candidate set (30 cuts), same tie rule, same hit rule.
Every detector is scored on every placement for every amplitude.

## 5. Reproduction and estimation

- R1: run the repository's own controls.injections() on the archived profile; the
  published tuple (7701, 1585, 3670, 4674, 5835) must come out exactly. A separate
  vectorized reimplementation must match it placement by placement.
- Uncertainty: window-cluster bootstrap over the 453 window origins, 2,000
  resamples, percentile 95% CI for hit rates and for differences between detectors.

## 6. Operating-point analysis (Q3)

For each detector and amplitude, record the winning score s* = max_i score(i).
- Null alarm rate at threshold tau: P(s* >= tau | amplitude 0).
- Power at tau: P(hit and s* >= tau | amplitude 0.75).
- False localization rate at tau: P(hit and s* >= tau | amplitude 0).
- tau_5 and tau_1: the 95% and 99% quantiles of s* at amplitude 0.
- AUC: Mann-Whitney separation of s* between amplitudes 0.75 and 0.
- Multiplicity separation: P(s*_0.75 > max of n null s*) estimated from the
  empirical null distribution, for n = 100 and n = 1000 candidate cuts.
- tau_80: smallest tau with power >= 0.80; report its null alarm rate.

## 7. Realistic ink noise (Q3, separate simulation)

Same 32-value blocks, same grid and hit rule, but an ADDITIVE ramp of absolute
depth J over the 8 bins before the cut: x'[cut-8+j-1] -= J*j/8 (floor 0.001), then
independent Gaussian noise N(0, sigma) added to all 32 values (the null blocks get
the same noise). J in {0.05, 0.10, 0.15, 0.20}; sigma in {0.03, 0.05, 0.08};
100 replications per cell, seed 20261216, master-stream seeds derived as
seed + 1000*rep + window_origin. Recovery is the hit rate; all six detectors.

## 8. Pre-registered verdict rules

- V1 (80% beatable): true if any of D1-D5 reaches >= 6,161/7,701 hits at amplitude
  0.75 with a null hit rate <= 25% (25% = a priori cap; chance with 30 candidate
  cuts and 5 within-2 slots is 16.7%, and the original rule's null is 20.6%).
- V2 (80% well calibrated as an operating point): true if the best detector's power
  at tau_5 (5% null alarm rate) is >= 0.80. If power at tau_5 < 0.80 while the
  unconditional rate is 0.80, the 80% bar sits at an alarm FPR well above 5% and is
  judged too lenient as a gate. If even the unconditional 80% is unreachable and
  the bar is at the edge of what the data allow, the bar is too strict as a rule
  test; both statements can coexist and will be reported separately.
- V3 (80% means realistic power): true if at J = 0.15 and sigma = 0.05 the best
  detector recovers >= 50%. Otherwise the 80% artificial bar is judged too lenient
  as a proxy for real ink.
- V4 (downstream): report the separation probabilities and the top-2 requirement
  (two refills both in the first two proposals) at the measured rates. No threshold
  decision is attached to V4; it describes what the manuscript decision needs:
  strict separation from single-charge witnesses and both known marks in the first
  two proposals (161's MESURE).

Final verdict maps to: well calibrated if V2 and V3 are true; too lenient if either
is false; too strict only if V1 is false. The verdict on the RULE test and the
verdict on the MANUSCRIPT gate are reported separately.

## 9. What will not be done

No threshold will be moved after results. No detector will be added after results.
No Voynich page will be scored. Negative results will be reported as negatives.
The single-photograph limitation is not repairable here and is stated everywhere.

## 10. Integrity

The SHA-256 of this file is written to results/registration.sha256 immediately
after it is saved and before any detector is run. External timestamping is absent,
as in 161; this is a dated in-repository commitment only.
