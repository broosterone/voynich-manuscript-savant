# PRE-REGISTRATION - Q02: pause without added ink

Wave 15, workstream Q02, folder `wave15/q02-pause-without-ink/`. Written 2026-12-16 **before any code of this workstream was run**.
The only numbers already known at this point are: the parallel project's published notes (`docs/PISTES.md`, `research/2026-12-16-physique-de-la-plume/SUITE.md` and `suite/README.md`, `suite/METHODS.md`, `suite/ESSAI.md`, `suite/RIVALES.md`), our wave6 X1/X3 reports and their data, and the D5 pen-pilot noise estimate.

## 1. Question

Q02 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`: **"Pause without added ink: measure absolute charges and deposits over several pause durations, controlling contact and angle, before attributing an inversion to a real quill."**

This is a measurement requirement on a physical quill, so it cannot be answered by text alone. The text-only part that can be settled, and that this workstream pre-registers, is:

1. the **exact falsifiable predictions** of the linear-exchange model across several pause durations (the parallel project's ESSAI.md lists them informally);
2. whether a **multi-duration design** separates exchange from refill and from other flow laws better than the single profile of X3;
3. the **measurement precision** a bench must reach on each channel (deposit profile, absolute mass).

## 2. Model

Two-compartment linear exchange, ported unchanged from `wave6/x3-pause/src/inkmodel.py` (itself a port of the parallel project's `ink.js` + `suite/rest.js`). Tip share p, exchange rate lambda, capacity C = 60 mm x q0, q0 = 8.0802 nL/mm, speed 5 mm/s, contact demand k = q0 v / C = 1/12 per s. Preparation: 25 mm at 5 mm/s from a full pen (tip 0.392117, upper 0.918603, total 0.743108). Event at s = 0, continuation 100 mm in 5 mm bins. Defaults p = 1/3, lambda = ln2/5 per s are the parallel project's **choices, not measurements**.

## 3. Predictions and thresholds

All thresholds are fixed now.

### P1 - Proportionality across pause durations (exact structure)

For any p in (0,1), any lambda > 0, fixed speed and fixed preparation, the deposit difference against the uninterrupted continuation is exactly proportional across durations: `D_T(s) - D_0(s) = (1 - exp(-lambda T)) (D_eq(s) - D_0(s))`, where `D_eq` is the equilibrium-rest profile (computed as T = 2000 s). This is the formal version of ESSAI.md prediction (ii) ("the differences between rest durations must decay according to a common ratio between zero and one").

- Configurations: p in {1/5, 1/3, 1/2} x lambda in {ln2/10, ln2/5, ln2/2.5}, T in {1, 5, 10, 15} s (36 cells).
- Threshold: `max_s |D_T - D_0 - (1-e^{-lambda T})(D_eq - D_0)| <= 1e-10 * max_s |D_eq - D_0|`.
- **P1 passes iff all 36 cells are below threshold.**

### P2 - Amplitude ratios 4:6:7 and recovery of lambda

With lambda = ln2/5 and A_T = max_s |D_T - D_0|, the model predicts A_5 : A_10 : A_15 = (1-1/2) : (1-1/4) : (1-1/8) = 4 : 6 : 7, i.e. A_5/A_10 = 2/3, A_10/A_15 = 6/7, A_5/A_15 = 4/7. The ratio A_5/A_10 = 1/(1+u) with u = exp(-5 lambda) gives lambda back **without knowing p, gain or speed**: lambda_hat = -ln(A_10/A_5 - 1)/5.

- Threshold: all three ratios within 1e-10 relative, for each p in {1/5, 1/3, 1/2}; |lambda_hat - ln2/5| <= 1e-8.
- **P2 passes iff all six ratio checks and all three lambda recoveries pass.**

### P3 - Invariance of the crossing, variation across configurations

The zero crossing s* of the difference is the same for every positive T in a fixed configuration (a consequence of P1), but depends on p and lambda. The published value for p = 1/3, lambda = ln2/5 is 37.007 mm (prediction.js).

- Threshold: for each of the 9 configurations, |s*(T) - s*(5)| <= 0.02 mm for T in {1, 10, 15} (grid resolution 0.01 mm); port check |s*(5; p=1/3, lambda=ln2/5) - 37.007| <= 0.02 mm; across the 9 configurations max(s*) - min(s*) >= 1 mm.
- **P3 passes iff all three conditions hold.**

### P4 - A dip has a flat duration dependence

For a rest followed by an equilibrated dip of fill f (no matter how little ink it adds), the post-event state is (f, f) whatever T was: the profile is exactly independent of T. Its amplitude ratio vector is therefore (1, 1, 1), against (0.5, 0.75, 0.875) for a 5/10/15 s exchange, the smallest component gap being 0.125.

- f in {0.743108, 0.75, 0.775, 0.8}, T in {0, 5, 10, 15} s.
- Threshold: max over (T,T') of max_s |D_T - D_{T'}| <= 1e-12 * max_s |D|; each |A_T/A_5 - 1| <= 1e-12; min component gap to (0.5, 0.75, 0.875) >= 0.124.
- **P4 passes iff all f pass.**

### P5 - Joint multi-duration classification (Monte Carlo)

Observation: three independent runs T in {5, 10, 15} s, each with 5 pre-event bins and 20 post-event bins, own free gain and offset (O2 of X3), iid Gaussian noise with sigma in D5 depth units {0.05, 0.082} (2000 replicates) and {0.011, 0.03} (1000 replicates, secondary).

- H_A primary: pause, lambda = ln2/5 known. H_A secondary: lambda profiled over {ln2/10, ln2/5, ln2/2.5}.
- H_B: equilibrated dip, f = F0 + z on the X3 z-grid {0, 0.0069, 0.0319, 0.0569, 0.1069, 0.1569, 0.2069, 0.2569}.
- Decision: BIC-GLRT exactly as X3 (score = n ln(RSS_B/RSS_A), n = 75; call H_B iff score > (n_par_B - n_par_A) ln n; primary penalty ln 75, secondary 0).
- Baseline: X3 single-duration BER at z = 0 is 0.0018 at sigma = 0.05 and 0.0598 at 0.082 (read from `wave6/x3-pause/data/error_rates.csv`).
- Verdict scale (fixed): **superior** iff BER_multi(z=0) <= 0.5 x BER_single(z=0) at both sigma = 0.05 and 0.082; **inferior** iff it is > 0.8 x BER_single at either; otherwise **no material change**. Report z* (smallest z with BER <= 0.05) with the X3 labels for each sigma.
- **P5 passes if the positive control (z = 0.2569) has call-B rate >= 0.99 at sigma = 0.05 and the null control has BER within 0.03 of 0.5.**

### P6 - Absolute charge: what a mass channel must resolve

- (a) The pause conserves total charge exactly: for all T in {1,5,10,15} and all 9 (p, lambda), |total(T) - total(0)| / C <= 1e-15.
- (b) An equilibrated dip adds exactly z C: verify for the z-grid that added_nL = z x 484.816 matches the X3 table column (3.35, 15.47, 27.59, 51.83, 76.07, 100.31, 124.55 nL) within 0.01 nL.
- (c) Pre-registered bench requirement: to separate a dip of size z from a pause at 3 sigma, the mass-channel SD must satisfy sigma_M <= z C / 3. Required values (computed now): z = 0.0069 -> sigma_M <= 1.12 nL; z = 0.0319 -> 5.16 nL; z = 0.0569 -> 9.20 nL. For reference, 1 nL of ink of density 1 g/mL weighs 1 microgram.
- **P6 passes iff (a) and (b) hold numerically.**

### P7 - Deposit-only precision (matched filter, analytic)

Under O2 (free gain and offset per run), the optimal test of exchange against no exchange has noncentrality `SNR^2 = sum_T ||P_perp D_T||^2 / sigma_s^2`, where `P_perp` removes span{1, D_0} in each run and sigma_s is the per-bin noise SD. Power = Phi(SNR - 1.6449) at alpha = 0.05 one-sided. With sigma_rel the per-bin relative SD (fraction of the mean 5 s post-event deposit):

- Pre-registered relation: the joint {5,10,15} design needs a sigma_rel exactly sqrt(0.5^2+0.75^2+0.875^2)/0.5 = 2.5125 times larger than the 5 s design (tolerance 0.01), because the shapes are proportional.
- Report sigma_rel required for 80% power for T = 5, T = 15 and the joint design. Decision rule: if the 5 s requirement exceeds 5% the profile-only route on scans is impractical (the D5 central noise is 12.7%); if it is below 1% only a high-precision densitometry or mass channel qualifies.
- **P7 passes iff the ratio prediction holds within tolerance.**

## 4. Controls

- C1: the model port reproduces the 12 published values of `wave6/x3-pause/data/port_check.json` to 2e-9.
- C2: identical histories give identical profiles (max difference exactly 0).
- C3: volume conservation during a stroke, 18 runs, <= 1e-15 C.
- C4: a no-exchange pause (lambda = 0) gives exactly zero difference for every T.
- C5: a full dip (f = 1) is called H_B with rate >= 0.99 at sigma = 0.05 in the multi-duration classifier.

## 5. Verdict rules

- The text-only claims (P1-P4, P6-P7 and the P5 design numbers) count as **established** only if their pre-registered checks pass and the controls hold.
- Q02 itself is declared **closed from text** only if a text channel can decide the pause-vs-refill attribution without new physical measurement. Given the sources, the pre-registered expectation is that it **cannot**: the verdict will then be "requires a physical bench", with the exact missing quantities listed and the bench specification above.
- If P5 came out superior with z* = 0 at sigma = 0.082 (every dip separated) the scan route would become conditionally viable; that would not close Q02 either, since p and lambda remain unmeasured.

## 6. What would change the conclusion

- A multi-duration profile set that is NOT proportional (P1 fails) would refute the linear-exchange model itself as a description of the bench data.
- A measured ratio vector of (1, 1, 1) with a positive mass change would indicate a dip; (0.5, 0.75, 0.875) with zero mass change would indicate exchange.
- Any duration dependence of the dip family would indicate that the dip is not equilibrating.

## 7. Limitations stated in advance

- The two-compartment model with linear exchange is a mathematical counterexample, not a fitted quill; p and lambda are arbitrary. The exchange could be nonlinear, saturating, or accompanied by evaporation.
- Darkness is assumed linear in deposit; real ink saturates.
- The Monte Carlo classifier assumes iid Gaussian noise across bins, whereas real strokes have correlated width and pressure.
- Nothing here measures a real quill, ink or support. No manuscript page is scored.
