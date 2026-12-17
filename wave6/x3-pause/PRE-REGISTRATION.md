# PRE-REGISTRATION - X3: pause without added ink vs a real refill

Folder wave6/x3-pause/. Written 2026-12-16, before any simulation of this workstream was run.
The only numbers already known are the other project's published examples (25 mm preparation,
5 s rest, 100 mm continuation) and the D5 pen-pilot noise estimate.

## 1. Question and hypotheses

When the hand pauses, ink already in the upper reservoir can flow to the tip by capillary
exchange. The other project predicts an **excess** deposit just after the pause and later a
**local deficit**, i.e. an inversion of the difference against an uninterrupted continuation.
A dip into the inkwell (a real refill) also raises the early deposit. Question: **can the two
histories be told apart from the deposit profile alone, at darkness noise realistic for
Voynich scans?**

- **H_A (pause, no ink added):** the pen rests T seconds, lifted, with linear exchange between
  tip and upper compartment and no external source.
- **H_B (real refill):** the pen is dipped and its two compartments are brought to a common
  fill fraction f; f = 0.7431 is the pre-event total, so z = f - 0.7431 is the ink added, in
  units of capacity C.

## 2. Model (all constants taken unchanged from alxbouchard/voynich-research)

Two compartments, tip share p = 1/3, exchange rate lambda = ln2/5 per s, nominal speed
5 mm/s, capacity C = 60 mm x q0, q0 = 8.0802 nL/mm, contact demand k = 1/12 per s.
Preparation: 25 mm of writing at 5 mm/s from a full pen (tip 0.3921, upper 0.9186, total
0.7431). Event at s = 0. Continuation: 100 mm at 5 mm/s in 5 mm bins.

- H_A primary: T = 5 s. H_A family (secondary): T in {1, 5, 10, 15} s, profiled.
- H_B primary: f in {0.7431, 0.75, 0.775, 0.80, 0.85, 0.90, 0.95, 1.00}
  (z in {0, 0.0069, 0.0319, 0.0569, 0.1069, 0.1569, 0.2069, 0.2569}).
- H_B secondary: tip-priority dip (all added liquid enters the tip first).

## 3. Observation model

The observed profile has 5 pre-event bins (25 mm) and 20 post-event bins (5 mm each).
Darkness d_i = g * q_i + o + eps_i, with q_i the deposit in nL/mm and eps_i iid Gaussian.

- **O2 (primary, "deposit profile alone"):** g and o are free nuisance parameters, because
  darkness is not calibrated to ink volume (the other project makes the same point: absolute
  volumes are what separates rival histories).
- **O1 (secondary, generous):** g known and o = 0, with g fixed so that the mean darkness of
  the H_A(5 s) post-event profile equals 0.3926, the D5 median core depth.
- **Noise sigma (depth units):** grid {0.011, 0.03, 0.05, 0.082}. Calibration: D5 pen pilot
  (wave5/d5-pen-pilot/data/noise_estimate.json) measured on f76v, 5691 components: median core
  depth 0.3926, robust cross-component SD 0.082, plain SD 0.0735, within-component median SE
  0.011. D5's own detector simulation used sigma in {0.03, 0.05, 0.08}. With the O1
  normalization these are relative SDs of 2.8%, 7.6%, 12.7% and 20.9% of the mean.
- **Multiplicative sensitivity variant:** lognormal noise on g*q_i with log-SD
  {0.076, 0.127, 0.209} (the same relative values).

The D5 values are an **upper bound** for fresh 1200 ppi scans (JPEG compression at moderate
resolution inflates them), so sigma = 0.082 is pessimistic and sigma = 0.03 optimistic.

## 4. Classifier (fixed now)

Generalized likelihood ratio with nuisance parameters fitted by least squares:

1. For each hypothesis profile q (H_A: one profile; H_B: the f grid at 0.001 steps), fit g
   (and o under O2) by projection, and record RSS.
2. Decision by BIC at equal priors: call H_B iff n ln(RSS_B / RSS_A) < -ln n with n = 25 bins,
   i.e. H_B must reduce the residual variance by more than n^(-1/n) = 0.864 (a 13.6%
   reduction), the fair price for its one extra fitted parameter. For the H_A family both
   sides have three parameters, so the same rule is a plain likelihood ratio.
3. Metrics per cell, 2000 Monte Carlo replicates: P(call B | A), P(call A | B),
   balanced error rate BER = (P(B|A) + P(A|B))/2, and the AUC of the log-likelihood ratio.
4. Window ablation, same rule: **early** (first 25 mm after the event, bins 0-4), **late**
   (25-100 mm, bins 5-19), **full** (0-100 mm).

## 5. Pre-registered verdict scale

For each sigma and observation model, z* = smallest z with BER <= 0.05; report z*/0.2569, the
share of the full-refill family that remains confusable with a pause.

- **Identifiable** if z* <= 0.02 C (z* <= 0.0051): only a dip that adds almost nothing can
  be mistaken for a pause.
- **Partially identifiable** if z* <= 0.10 C (0.0257).
- **Not identifiable** otherwise.
- Separately: the **inversion itself** is declared unobservable if the late-window AUC is
  <= 0.6 at sigma = 0.05 or at 0.082 for every z tested, and observable if it exceeds 0.8
  for at least one z.

## 6. Controls (fixed now)

- **Positive control:** f = 1.00 (full dip) must give BER <= 0.01 at every sigma.
- **Null control:** H_A against itself with independent noise draws must give BER within
  Monte Carlo error of 0.5.
- **No-refill rivals:** (i) no exchange (lambda = 0); (ii) one-reservoir model with its rate
  multiplied by 1.5 (the rival of the other project's RIVALES.md, inversion near 48.66 mm).
  Both are no-refill histories; report how the classifier labels them.
- **Sanity check of the port:** the model must reproduce rest.csv and prediction.csv of the
  other project to 1e-9 before any experiment runs.

## 7. What would change the conclusion

- If late-window information alone separates H_A from H_B at D5 noise, the inversion is a
  usable signature.
- If only the early amplitude separates, then the classification is really "how much ink was
  added", not "was there an inversion", and the verdict must say so.
- If the H_A family (unknown T) is itself classified as H_B at z = 0, the model's own
  flexibility destroys the signature and the identifiability verdict is negative.

## 8. Limitations stated in advance

The model is a mathematical counterexample, not a fitted quill; p and lambda are arbitrary
choices of the other project. Pause duration, writing speed and the compartment split of a dip
are idealized and unknown in a manuscript. Noise is treated as independent across bins, while
real strokes have correlated width and pressure variation. Darkness is not ink volume; only a
monotone linear relation is assumed. No Voynich page is scored in this workstream.
