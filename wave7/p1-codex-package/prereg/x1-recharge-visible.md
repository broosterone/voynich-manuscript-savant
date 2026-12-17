# Pre-registration: X1 refill visibility

**Written 2026-12-16, before any code of this workstream was run.** Workstream X1 extends the open question *"Une recharge est-elle toujours visible ?"* from the parallel project `alxbouchard/voynich-research` (files `research/2026-12-16-physique-de-la-plume/{QUESTIONS,BORNE,SUITE}.md`, read 2026-12-16). No manuscript observation is used or produced here. All numbers are model quantities in millimetres, seconds and microlitres.

## 1. Model family

Path coordinate `s` in mm along the written path. State at `s`: total usable ink `M(s)` (uL) and tip-available ink `V(s)` (uL), with `0 <= V <= M`. "Usable ink" counts the ink on the outside of the nib and in the slit, as in BORNE.md.

Speed `v` in mm/s. Nominal demand per mm (Kim et al. 2011 convention, as in the parallel METHODS.md):

`q(v) = 2 h (a/v + b)`, with `h = 0.005` mm, `a = 0.16 A`, `b = 5.55 R`, `R = 0.05` mm, `A = phi gamma h / mu = 16.578947...` mm^2/s for `phi = 0.2`, `gamma = 0.063` N/m, `mu = 0.0038` Pa s. Hence `q0 = q(5) = 0.008080263...` uL/mm.

Supply factor for a law with knee `K >= 0`:

`g_K(V) = 0` if `V = 0`; `min(1, V/K)` if `K > 0`; `1` if `K = 0` and `V > 0`.

Three law labels: **L0** = constant rate (`K = 0`), **L15** = weakens below 15 % of the charge (`K = 0.15 C`), **L1** = rate proportional to reserve (`K = C`), with `C = q0 D` and `D` a nominal length in {30, 60} mm.

Writing (pen in contact, speed `v(s) > 0`):

`dD/ds = q(v) g_K(V)`, `dV/ds = -q(v) g_K(V)`, `dM/ds = -q(v) g_K(V)`, where `D(s)` is the deposited volume per mm.

Pause at position `s_p`, duration `T >= 0`, capillary recovery time constant `tau >= 0`, refill `Delta >= 0`:

1. refill: `M <- M + Delta`, `V <- V + Delta`;
2. capillary recovery: `V <- V + lambda (M - V)` with `lambda = 1 - exp(-T/tau)` (`lambda = 0` if `T = 0` or `tau = infinity`; `lambda -> 1` as `tau -> 0`).

No evaporation, no absorption during the pause, pen lifted (the stationary-blot law is separate and not used). A refill is a pause event with `Delta > 0`. Ink is conserved during writing and pauses: `M + deposited = M0 + sum(Delta)`.

A **history** `H = (K, tau, V0, M0, v(.), {(s_i, T_i, Delta_i)})`. The **observable** is `O(H)(s) = D(s)` on the written path, binned in 200 bins per compared interval of 20 mm (bin 0.1 mm), or exactly per formula where stated.

## 2. Definitions of identifiability

- **Event-identifiable:** for every pair `H, H'` with `O(H) = O(H')` (threshold below), the sets of refill positions with `Delta > 0` are equal.
- **Amount-identifiable:** in addition, the total refilled volume between any two observable restarts is equal.
- Otherwise **not identifiable**, which is established by an explicit pair `H != H'` with equal profiles.

## 3. Numerical conventions and thresholds (pre-registered)

- T-eq: two profiles are "the same" iff `max_bins |D_A - D_B| <= 1e-9 q0`.
- T-mass: every run must satisfy `|M0 + sum(Delta) - M_end - integral D ds| <= 1e-9 C`.
- T-speed: any constructed speed must stay in `[1, 10]` mm/s (numerical window of the parallel project, not a historical range).
- T-pos: a counterexample that requires a positive reserve must keep `V > 0` on the compared interval.
- T-ctrl: identical histories must give exactly 0 difference on the same code path, and `<= 1e-12 q0` when one side is integrated with the independent RK4 solver.
- Independent solver: classical RK4, 8 substeps per bin, speed evaluated at substep midpoints; it is fed only `v(s)` and the constants, never the target profile.
- Exhaustion is `V = 0` exactly (floating point: `V <= 1e-15 C` treated as 0 in segment bookkeeping).

## 4. Pre-registered predictions

Verdicts are YES (identifiable), NO (not identifiable), PARTIAL (event yes, amount no), or a numeric prediction.

| ID | Law, settings | Histories compared | Predicted verdict |
|---|---|---|---|
| P1 | all laws | identical histories (control) | YES: profiles identical, diff = 0 |
| P2 | all runs | mass balance | PASS: residual <= 1e-9 C |
| P3 | L0, tau=inf, V>0 | H_A: V0=0.8C, no refill. H_B: V0=0.3C, refill +0.5C at s=10 mm; v=5, 20 mm | NO: exact equality (D = q(v) independent of V) |
| P4 | L0, tau=inf, exhaustion | H_A: V0=0.1C, refill C at s=6 mm. H_B: same, refills C/2 at s=6 and C/2 at s=36 mm; v=5 | PARTIAL: restart event identifiable; split not identifiable (exact equality) |
| P5 | L0, tau with lambda=0.5 | H_A: V0=0.1C, M0=0.9C, pause recovery only. H_B: same, no recovery, refill +0.4C | NO: identical profiles, different M |
| P6 | L1, tau=inf, v free | parallel project pair: refilled pen at 5 mm/s vs unreplenished pen with v_B(s); second 20 mm path | NO: max bin diff <= 1e-9 q0, v_B in [1,10], mass balance <= 1e-9 C |
| P7 | L1, tau=inf, v known = 5 | one hidden refill +0.2C at s=10 mm, V0=0.5C, 20 mm | YES: consistency residual = 0.2 q0 after s=10 (>> threshold) |
| P8 | L1, tau=inf, v may jump | H_A: refill giving upward jump ratio r=3. H_B: no refill, speed jumps | NO: exact match achievable, v_B in [1,10] |
| P9 | L1, tau=inf, v continuous | upward jump ratio r=8 at one point | YES (input proven): required q ratio 8 > q(1)/q(10) = 5.3987..., so no speed-only explanation; V must jump |
| P10 | L1, tau with lambda=0.5 | H_A: recovery only. H_B: no recovery, refill equal to the recovery gain | NO: identical profiles on the next segment |
| P11 | L15, tau=inf, V>=K | H_A: V0=0.7C, no refill. H_B: V0=0.5C, refill +0.2C at s=10 mm; v=5, 20 mm | NO: exact equality (both saturated, then same V) |
| P12 | L1, continuation | P6 pair, then 30 mm at 5 mm/s for both | Distinguishable: deposits 0.136686 vs 0.082611 uL, ratio 0.604388 = 2 - exp(1/3) |

Notes recorded before running: P6 is a reproduction of the parallel project's published counterexample and is a positive control of my implementation. P12 is their SUITE.md continuation. P9's threshold `q(1)/q(10)` is computed from the constants above. P5, P10 and P11 are new counterexamples targeting the recovery term and the knee.

## 5. What would falsify this workstream

- P1 or P2 failing: implementation error, stop and fix.
- P6 failing beyond 1e-9 q0: my model does not reproduce the parallel result; report as a negative.
- P8 with v_B outside [1,10]: the ambiguity claim at r=3 would be unproven in the window; report honestly.
- P12 numbers not matching the parallel values to their 6 decimals: discrepancy to report.

No Voynich page is classified, no scribe is identified and no pilot threshold is changed by this work.
