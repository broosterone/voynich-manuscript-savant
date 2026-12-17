# X1 - Is a refill always visible?

**Identifiability of an ink input from a deposited-volume profile. Model calculation, 2026-12-16.**
Workstream X1 of the Voynich assault, extending the open question *"Une recharge est-elle toujours visible ?"* of the parallel project `alxbouchard/voynich-research` (`research/2026-12-16-physique-de-la-plume/`, files QUESTIONS.md, BORNE.md, SUITE.md read 2026-12-16). No Voynich page is used or classified here. No scribe, hand or pilot threshold is touched.

## Résumé (français)

On formalise une plume à deux variables : encre totale `M`, encre disponible à la pointe `V`. Trois lois d'alimentation sont comparées (débit constant, affaibli sous 15 % de la charge, proportionnel à la réserve), avec récupération capillaire pendant les pauses. Résultat principal : une recharge n'est **pas** identifiable en général à partir du seul profil de volume déposé par millimètre. Des paires d'histoires différentes (recharge contre récupération, recharge contre changement de vitesse, une recharge contre deux) donnent le même profil à `10^-13 q0` près, très en dessous du seuil préinscrit `10^-9 q0`. Cas positifs seulement : vitesse connue avec loi proportionnelle, ou redémarrage après assèchement complet. Contrôles : réserves identiques donnent des profils identiques (écart nul) ; bilan de volume conservé à `2×10^-15 C`.

## 1. Question

The parallel project asked whether a refill is always visible in the ink deposited along a stroke. Its QUESTIONS.md pre-registered the abandonment criterion: if two different histories produce the same deposited-volume profile, then knowing the profile does not recover the gesture. Its METHODS.md exhibited one such pair under a proportional supply law. This workstream extends that question to an explicit model family, adds the capillary recovery during a pause named in the task, and pre-registers which laws make a refill identifiable.

## 2. Model

Path coordinate `s` (mm), speed `v` (mm/s). State: total usable ink `M` (uL) and tip-available ink `V` (uL), `0 <= V <= M`. Nominal demand per mm follows the Kim et al. (2011) convention used by the parallel project: `q(v) = 2h(a/v + b)` with `q0 = q(5) = 0.008080263` uL/mm, `a = 0.16A`, `b = 5.55R`, `A = 16.578947` mm^2/s, `R = 0.05` mm, `h = 0.005` mm.

Supply factor with knee `K`: `g_K(V) = 0` if `V = 0`, `min(1, V/K)` if `K > 0`, `1` if `K = 0`. Laws: **L0** constant rate (`K = 0`), **L15** weakens below 15 % of the charge (`K = 0.15C`), **L1** proportional (`K = C`), with `C = q0 D`, `D = 60` mm, `C = 0.484816` uL.

Writing: `dD/ds = q(v) g_K(V)`, `dV/ds = dM/ds = -q(v) g_K(V)`. Pause at `s_p` (pen lifted, no evaporation), duration `T`, recovery time constant `tau`, refill `Delta`: first `M <- M + Delta`, `V <- V + Delta`, then `V <- V + lambda (M - V)` with `lambda = 1 - exp(-T/tau)`.

The observable is `D(s)`, the deposited volume per mm, binned at 0.1 mm. "Event-identifiable" means every pair of histories with the same profile has the same refill positions; "amount-identifiable" adds equal refilled volumes. Otherwise the refill is not identifiable, which is shown by an explicit pair of histories with equal profiles.

## 3. Pre-registration

Twelve predictions (P1-P12) with thresholds were written in `PRE-REGISTRATION.md` before any code was run: profile equality `max_bins |D_A - D_B| <= 10^-9 q0`, mass balance `<= 10^-9 C`, speed window `[1, 10]` mm/s, positive reserve on compared intervals, identical-history control `<= 10^-12 q0`, RK4 with 8 substeps per bin as independent solver.

## 4. Results

All twelve pre-registered predictions pass (`src/check.js`, outputs `data/results.json`, `data/cases.csv`, `data/profiles.csv`).

| ID | What it tests | Outcome | Numbers |
|---|---|---|---|
| P1 | identical histories (control) | pass | same-path diff 0; analytic vs RK4 `1.03×10^-13 q0` |
| P2 | volume conservation, 18 runs | pass | worst residual `1.86×10^-15 C` |
| P3 | L0, refill mid-stroke, V > 0 | **not identifiable** | max diff 0; `V_end = 0.4667C` in both |
| P4 | L0, exhaustion, 1 refill vs 2 | **event yes, split no** | restart at 8 mm both; 66 mm inked both; refill counts 1 vs 2; diff 0 |
| P5 | L0, recovery vs refill | **not identifiable** | diff 0; hidden `M_end` 0.400C vs 0.800C; `V_end` equal |
| P6 | L1, speed matching, 200 bins | **not identifiable** | max diff `2.06×10^-13 q0`; `v_B` 2.5055-3.1187 mm/s; deposit 0.137430 uL both |
| P7 | L1, speed known = 5 | **identifiable** | consistency residual exactly `0.2 q0` after the refill; control `2.5×10^-15 q0` |
| P8 | L1, upward jump ratio 3 | **ambiguous** | max diff `5.15×10^-14 q0`; `v_B` 1.0491-5.0 mm/s |
| P9 | L1, upward jump ratio 8 | **input proven** | `8 > q(1)/q(10) = 5.39855`; required `v = 0.653` mm/s < 1 |
| P10 | L1, recovery vs refill | **not identifiable** | diff 0; `M_end` 0.8199C vs 1.0699C; `V_end` equal |
| P11 | L15, refill while saturated | **not identifiable** | diff 0; `V_end = 0.3667C` both (>= knee 0.15C) |
| P12 | L1, third stroke, 30 mm | **distinguishable** | 0.136686 vs 0.082611 uL; ratio 0.604388 = `2 - e^{1/3}` |

Control required by the task: two identical reserves must give identical profiles. Explicit check C1: reserve 0.4C with hidden total ink 0.4C versus 0.9C gives max diff exactly 0. The same follows from P5, P10 and P11, where the two histories have equal `V_end` and equal profiles although `M` differs.

### 4.1 The counterexamples

- **Refill invisible under L0 (P3).** With a constant supply rate the deposit is `q(v)` whenever `V > 0`, independent of how much ink remains. A pen starting at 0.8C and a pen starting at 0.3C refilled by 0.5C at mid-stroke deposit exactly the same profile; both end at 0.4667C.

- **Only the restart is visible (P4).** After a dry gap the profile restarting at 8 mm proves that ink entered. But one refill of C and two refills of C/2 (the second during a still-wet segment) give the same 66 inked millimetres: the decomposition is not identifiable, only the total.

- **Recovery mimics a refill (P5, P10).** A pause with `lambda = 0.5` raises `V` exactly as a refill of `lambda (M - V)` would. The profiles are identical, while the total ink after the pause differs (P5: 0.400C vs 0.800C; P10: 0.8199C vs 1.0699C). `M` is invisible until another recovery occurs.

- **Speed-reserve degeneracy (P6, P8).** Since `D = q(v) g(V)` is one equation in the two unknowns `v` and `V`, the deposit determines only their product. For any smooth positive target profile, `V_B(s) = V_B(0) - int D` is fixed and `v_B(s) = q^{-1}(K D/V_B)` is computable. P6 reproduces the parallel project's pair: a refilled pen at 5 mm/s is matched by an unreplenished pen slowing from 3.1187 to 2.5055 mm/s, with max bin difference `2.06×10^-13 q0` over 200 bins. P8 shows that even a discontinuous upward jump by a factor 3 is matched by a speed jump, with `v_B` staying in `[1.049, 5]`.

- **Saturation (P11).** While `V >= K`, a refill changes nothing; it is exactly equivalent to having started with a larger reserve. Two histories ending with the same `V` produce the same profile.

### 4.2 The positive case and the threshold

If the speed is known (`v = 5` constant), L1 makes the reserve reconstructible from the profile: `V_hat(s) = V0 - int_0^s D` must satisfy `D = q0 V_hat/C`. A hidden refill of 0.2C breaks this by exactly `0.2 q0`, while the control without refill stays at `2.5×10^-15 q0` (P7). With `v` unknown this test disappears.

A discontinuity can still prove an ink input when it is large enough. At fixed `V`, a speed change in `[1, 10]` mm/s can change `q` by at most `q(1)/q(10) = 5.39855`. An upward jump of ratio 8 therefore requires a jump of `V`, hence ink entering (P9). A jump of ratio 3 does not (P8). This threshold uses the numerical speed window of the parallel project, not a historical range.

### 4.3 Continuation

After the P6 pair, a common 30 mm stroke at 5 mm/s deposits 0.136686 uL on the refilled pen and 0.082611 uL on the other (ratio 0.604388). The third stroke thus distinguishes the reserves that the first 40 mm did not. This confirms SUITE.md and shows that the information exists beyond the original profile, but it requires controlling the future stroke, which a historical page cannot provide.

### 4.4 Numerical verification

The independent RK4 solver (8 substeps per bin) agrees with the analytic profiles to `2×10^-13 q0` on the P6 matching, four orders below the pre-registered `10^-9`. A convergence check with 4, 8, 16 and 32 substeps gives `1.37, 2.06, 2.75, 2.75 ×10^-13 q0`: the residual is at the floating-point floor rather than a resolvable discretization slope. One implementation note: a first version evaluated the speed only at substep midpoints, which limits the solver to O(h^2) and gave `1.28×10^-9 q0`; evaluating `v` at the RK stage times restores the fourth order. This is a solver correction, not a model change.

## 5. Identifiability map

| Law | speed known | speed free | pause recovery `lambda > 0` |
|---|---|---|---|
| L0 constant | refill invisible while `V > 0`; event visible only at a restart; total amount yes, split no | same (the profile determines `v` uniquely, so no worse) | **not identifiable** (recovery = refill in `V`) |
| L15 knee 15 % | invisible while `V >= K`; below the knee as L1 | not identifiable while saturated | **not identifiable** |
| L1 proportional | **identifiable** (event and amount, given `K`) | **not identifiable**; jumps up to 5.39855 ambiguous | **not identifiable** (`M` hidden) |

Structural facts behind the table:

1. After any event the profile depends only on `V` at that point, never on how `V` was reached. Decomposition of an input (refill versus recovery, one versus several) is therefore never identifiable.
2. `D = q(v) g(V)` is one equation for two unknowns. The speed-reserve degeneracy is the root cause; it disappears only if `v(s)` is known.
3. A refill inside a saturated segment is exactly a larger initial reserve.
4. A visible upward discontinuity proves an ink input only if its ratio exceeds `q(1)/q(10) = 5.39855`; it never proves a *refill* rather than a recovery.

## 6. Limitations

- The model is one effective tip compartment. Pressure, angle, wear, evaporation, absorption into parchment, and the geometry of the nib slit are absent. Continuous capillary exchange during writing is lumped into `g_K`.
- `q(v)` comes from a fit to a modern pen on model substrates (Kim et al. 2011). The parallel project already documented that the fitted widths miss their observed values; nothing here is a claim about the Voynich ink or support.
- The speed window `[1, 10]` mm/s is a numerical device, not a historical estimate. The ratio threshold `5.39855` depends on it.
- Recoveries are modelled as pause events with a single time constant. A real quill may recover during contact as well, which would only blur identifiability further.
- The positive results are conditional on knowing `K`, `v`, `lambda` and `M`. On a manuscript none of these is measured. No verdict for the Voynich follows, in either direction.

## 7. Next test

The only designed way to separate reserves that a deposit profile confuses is to append a controlled stroke (P12), which requires a physical experiment, not an old page. The minimal experiment: a real quill, an ink whose deposited volume is measured independently of darkness, fixed speed and contact, repeated identical loads, and a recovery pause of controlled duration. Its purpose would be to estimate `K` and `tau` and to test whether a refill and a pause recovery can be told apart in `V` at all. On the manuscript side, the useful next step is instead the BORNE.md bound: a *sufficient* condition on total deposited volume versus capacity, which does not depend on the speed history.

## Files

- `PRE-REGISTRATION.md` - model, definitions, thresholds, P1-P12 (written before the runs)
- `src/model.js` - constants, supply laws, analytic segment step, RK4, history runner
- `src/check.js` - all pre-registered checks and the control; writes `data/`
- `data/results.json` - verdicts, constants, per-prediction numbers, RK4 convergence
- `data/cases.csv` - one row per simulated history (18 runs): reserves, refills, deposit, mass residual
- `data/profiles.csv` - the 200-bin P6 matching: `D_A/q0`, `D_B/q0`, difference, `v_B`

Reproduce from `src/` with `node check.js` (Node.js, no third-party packages).
