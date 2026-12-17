# Q01-A - Film information audit: pre-registration

**Question Q01 (quill-gesture trial).** Written before any code of this workstream was run, 2026-12-16. This is the pre-registration of a *design calculation*, not of a human experiment. It analyses, with the two-compartment quill model already used in wave6/x3-pause, what a filmed trial could and could not establish.

## 1. Why a calculation and not the trial

Q01 asks for filmed refills and pauses without refill, rotations and retouches, on reserved writers, with comparable quills, ink and support, and matching final scans. No film of quill gestures exists in any data we hold, and no public paired (gesture, scan) set is known to us. What can be fixed now is the analysis the film would feed and the sample sizes it would need. Every number below is a property of the model, not a measurement on the manuscript.

## 2. Model and data

- Two-compartment quill from alxbouchard/voynich-research (`research/2026-12-16-physique-de-la-plume`, ink.js + suite/rest.js), ported unchanged in wave6/x3-pause: tip share p = 1/3, exchange lambda = ln2/5 s^-1, q0 = 8.0803 nL/mm at 5 mm/s, capacity C = 484.82 nL, k = q0 v / C = 1/12 s^-1.
- Preparation: 25 mm of writing at 5 mm/s from a full pen; tip x0 = 0.3921169, upper y0 = 0.9186035, total F0 = 0.7431080.
- Observable: 5 pre-event bins of 5 mm + 20 post-event bins of 5 mm over 100 mm of continuation, free gain and offset (observation model O2 of X3).
- Noise: additive iid Gaussian in D5 depth units, sigma in {0.05, 0.082}. 0.082 is D5's robust cross-component SD on the Yale f76v scan (median core depth 0.3926); 0.05 is D5's central value. These are upper bounds for a 1200 ppi pilot scan.

## 3. Histories

- **Pause**: pen lifted for T seconds, no ink added, capillary exchange only.
- **Equilibrated refill**: a dip sets both compartments to a common fill f; the added ink is z = f - F0 (in units of C).
- **Tip-only refill**: a dip puts all added ink in the tip, x = min(1, x0 + z/p), upper unchanged.

The film measures the gesture type and T (timestamps) and the number of events. It does not measure z (ink uptake) nor the internal loading. A mass channel would measure z. This asymmetry is the object of the audit.

## 4. Analyses (all Monte Carlo, 4000 replicates per pool, seeds fixed in the script)

- **A1 (port control).** Reproduce X3's published O2 sigma = 0.082 BER for pause 5 s against the equilibrated dip family at z = 0: 0.0598 with T known, 0.1688 with T profiled over {1, 5, 10, 15} s (plain LR, 3 parameters each side, as in X3 `family.csv`). Pass: absolute difference <= 0.01 for both.
- **A2 (loading identification).** With z known (mass channel), classify tip-only(z) against equilibrated(z) for z in {0, 0.0069, 0.0319, 0.0569, 0.1069, 0.1569, 0.2069}, sigma in {0.05, 0.082}, N in {1, 3, 5, 10, 20, 50} filmed events pooled by summing log-likelihood-ratio scores. Both hypotheses are simple profiles, so the decision threshold is 0. Report BER(N) and N* = smallest N with BER <= 0.05.
- **A3 (gesture identification).** Pause true (T = 5 s known from film) against a refill of size z, loading fixed (equilibrated or tip-only), z profiled over its family. Threshold per event ln(25) (BIC, one extra parameter), pooled as N ln(25). Report BER(N) and N*. Also report the same cells with z known (threshold 0) as a secondary condition.
- **A4 (family overlap without mass).** Deterministic shape distance: for each tip-only z, min over the equilibrated grid of RSS_free / ||q_eq - mean||^2. Report the minimum and its argmin pair. This says whether some tip-only history is nearly indistinguishable from an equilibrated one at a different z when z is not measured.

## 5. Predictions and pass criteria

- **P1.** A1 passes. If not, the port is invalid and A2-A4 are not reported.
- **P2.** A2 at z = 0: N* = 1 at both sigmas. Noiseless shape distance between the pause-equilibrated dip and the unchanged pen is d_o2 = 0.1698 (X3), far above the noise.
- **P3.** A3 under tip-only loading at z = 0.0319, sigma = 0.082: BER(50) > 0.05. X3 measured per-event AUC 0.237 there (< 0.5), so the score points against the true refill and pooling should not rescue it.
- **P4.** A3 under equilibrated loading at z = 0, sigma = 0.082: N* <= 20. X3's per-event BER was 0.0598 (T known).
- **P5 (descriptive, no pass/fail).** A4's minimum. Any value below 0.01 would mean that without a mass channel the loading model is not identifiable from the scan at any N.

## 6. What this calculation cannot establish

It cannot establish any property of a real quill, ink or parchment: the model is an effective two-compartment idealization with a demand law fitted to a modern pen on model substrates. It does not model rotations, retouches, pressure, nib wear or the optical response of parchment. It gives no verdict about the Voynich manuscript. A null result here bounds what a *scan-based* filmed trial could conclude; a positive result would motivate, not replace, the physical bench of the Codex project's ESSAI.md.

## 7. Reporting

All cells go to `data/` as CSV plus a JSON summary; every BER is reported with its Monte Carlo standard error (about sqrt(BER(1-BER)/4000), and larger for pooled cells because of resampling). Negative and null results are reported in full. No cell is dropped after the fact.
