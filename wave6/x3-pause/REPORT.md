# X3 - Pause without added ink: can the inversion be told from a real refill?

2026-12-16 - Workstream X3 of the Voynich assault - Folder `wave6/x3-pause/` -
Deliverables: `PRE-REGISTRATION.md`, `src/`, `data/`.

## Abstract (English)

When a quill rests, capillary exchange can refill its tip from the upper reservoir without any ink being added. Following the two-compartment model of the parallel project voynich-research (tip share p = 1/3, exchange lambda = ln2/5 per s), a 5 s pause predicts an early deposit surplus (maximum 15.6 nL cumulative at 35 mm) followed by a local deficit (minimum -0.40 nL per 5 mm), the cumulative surplus still being +11.4 nL at 100 mm. This inversion is **not** a pause signature: a dip that equilibrates the compartments without adding ink inverts more strongly (22.9 nL at 100 mm). With darkness noise calibrated to the D5 pen pilot (robust SD 0.082 on a median core depth of 0.3926), a pre-registered classifier separates the two histories under independent noise and an equilibrated dip: balanced error 0.2% at sigma = 0.05, 6.0% at 0.082 for the smallest dip. The late window that holds the inversion is at chance (AUC <= 0.68). If a dip fills only the tip, the error is 50% up to 22% of the refill family. **Verdict: the inversion itself is not identifiable; separating the two histories is possible only conditionally, and depends on the dip-loading model, the pause duration and the noise type.**

## Resume (francais)

En reprenant le modele a deux compartiments de voynich-research (p = 1/3, lambda = ln2/5 s-1), une pause de 5 s sans ajout d'encre predit un excedent de depot (maximum 15,6 nL cumules a 35 mm) puis un deficit local (minimum -0,40 nL par tranche de 5 mm), l'excedent cumule valant encore 11,4 nL a 100 mm. Ce renversement n'est pas propre a la pause : un trempage qui equilibre les compartiments sans ajouter d'encre l'accentue (22,9 nL a 100 mm). Avec le bruit de noirceur du pilote D5 (ecart robuste 0,082 sur une profondeur mediane de 0,3926), un classifieur preinscrit separe les deux histoires sous bruit independant et bec equilibre : erreur equilibree 0,2 % a sigma = 0,05 et 6,0 % a 0,082 pour le plus petit trempage. La fenetre tardive qui porte l'inversion est au niveau du hasard (AUC <= 0,68). Si le trempage ne remplit que le bec, l'erreur reste de 50 % jusqu'a 22 % de la famille. **Verdict : l'inversion elle-meme n'est pas identifiable ; la separation des deux histoires n'est possible que sous conditions, selon le modele de trempage, la duree de pause et le type de bruit.**

## 1. Question

The parallel project's lead "La pause sans encre ajoutee" (docs/PISTES.md, line 21)
observes that while the hand stops, ink already higher in the quill can feed the tip. Its
suite predicts a surplus at the start of the next stroke and then a local deficit, but
warns that another flow law can produce the same inversion. The question of this
workstream: **given only the deposit profile and realistic darkness noise, is that
inversion distinguishable from a real refill?**

- H_A: pause without ink. The pen is lifted for T seconds; tip and upper compartment
  exchange linearly; no external source.
- H_B: real refill. The pen is dipped and both compartments are brought to a common
  fill fraction f. The pre-event total is f0 = 0.7431, so z = f - f0 is the added ink
  in units of capacity C (C = 484.82 nL).

No word of the manuscript is involved; no Voynich page is scored.

## 2. Data and provenance

- The model, constants and published reference values are from
  alxbouchard/voynich-research (main), `research/2026-12-16-physique-de-la-plume/`
  (`ink.js`, `suite/rest.js`, `suite/prediction.js`) and its notes `suite/README.md`,
  `METHODS.md`, `PREDICTION.md`, `REPOS.md`, `TEMPS.md`, `ORDRE.md`, `RIVALES.md`,
  `ESSAI.md`, plus `docs/PISTES.md`. Read with curl; nothing written outside this folder.
- Darkness-noise calibration: this workspace's D5 pen pilot,
  `wave5/d5-pen-pilot/data/noise_estimate.json`, measured on the Yale scan f76v
  (5,691 text-like components): median core depth 0.3926, robust cross-component SD
  0.082, plain SD 0.0735, within-component median SE 0.011. D5 itself simulated
  sigma in {0.03, 0.05, 0.08}. These are an upper bound for fresh 1200 ppi scans.
- No other data. No manuscript image was used.

## 3. The model

Two compartments with capacities pC (tip) and (1-p)C (upper), fill fractions x and y,
total charge fraction z = p x + (1-p) y. During contact at speed v the tip deposits
q0 x per mm. On lifting, the compartments exchange at rate lambda. With the other
project's constants (p = 1/3, lambda = ln2/5 s-1, v = 5 mm/s, q0 = 8.0803 nL/mm,
k = q0 v / C = 1/12 s-1):

    contact:  x' = (1-p) lambda (y-x) - k x/p,   y' = -p lambda (y-x)
    lifted:   x' = (1-p) lambda (y-x),           y' = -p lambda (y-x)

The preparation is 25 mm of writing at 5 mm/s from a full pen, leaving
x = 0.3921, y = 0.9186, z = 0.7431. The event follows, then 100 mm of continuation
at 5 mm/s in 5 mm bins. `src/inkmodel.py` is a direct port; `src/run_all.py port`
asserts 12 published values (rest.csv, prediction.csv) to 2e-9 - all pass.

## 4. What the pause predicts

### 4.1 Surplus then deficit

From `data/shape_summary.csv`, difference against the uninterrupted continuation
(5 mm bins, nL per bin):

| history | max cumulative excess | at | cumulative at 100 mm | min local diff | at | first sign change |
|---|---:|---:|---:|---:|---:|---:|
| pause 1 s | +4.05 | 35 mm | +2.96 | -0.103 | 70 mm | 35 mm |
| pause 5 s | +15.64 | 35 mm | +11.43 | -0.399 | 70 mm | 35 mm |
| pause 10 s | +23.46 | 35 mm | +17.15 | -0.599 | 70 mm | 35 mm |
| pause 15 s | +27.37 | 35 mm | +20.00 | -0.698 | 70 mm | 35 mm |

The exact analytic crossing for the 5 s pause is 37.007 mm (the other project's
`prediction.js`); on a 5 mm grid it falls in the 35-40 mm bin. The cumulative excess
decays only asymptotically: 73% of its maximum is still present at 100 mm. The local
deficit is largest near 70-75 mm (-0.399 nL per bin, about 6% of the local deposit).

### 4.2 The inversion is not unique to the pause

A dip also redistributes ink: it raises the tip and lowers the upper compartment.
Rows from the same table:

| history | max cumulative excess | cumulative at 100 mm | min local diff | sign change |
|---|---:|---:|---:|---:|
| dip f = 0.7431 (no ink added, equilibrated) | +31.28 | +22.86 | -0.798 | 35 mm |
| dip f = 0.7751 | +36.59 | +31.54 | -0.537 | 45 mm |
| dip f = 0.8001 | +41.10 | +38.32 | -0.343 | 50 mm |
| dip f = 0.8501 | +51.87 | +51.87 | +0.017 | none |
| dip f = 1.0000 (full) | +92.52 | +92.52 | +1.076 | none |

So a dip that adds little but equilibrates inverts **more strongly** than the pause,
and dips above f ~ 0.85 do not invert within 100 mm. An observed inversion therefore
does not point to a pause, and its absence does not rule one out.

## 5. Observation model and noise calibration

Observed: the 25 mm before the event (5 bins) and the 100 mm after (20 bins), as
darkness d_i = g q_i + o + eps_i, eps_i iid N(0, sigma^2), q_i in nL/mm.

- **O2 (primary, "deposit profile alone")**: g and o free. Darkness is not calibrated
  to ink volume, the same limitation the other project raises (absolute volumes are
  what separates rival histories).
- **O1 (secondary, generous)**: g known, o = 0; g is fixed so the mean darkness of the
  5 s pause profile is the D5 median 0.3926.
- **sigma grid**: {0.011, 0.03, 0.05, 0.082} in D5 depth units, i.e. relative SD
  {2.8%, 7.6%, 12.7%, 20.9%}. 0.05 is treated as central, 0.082 as pessimistic.
- **Secondary variants**: multiplicative lognormal noise (log-SD 0.076/0.127/0.209);
  a tip-only dip (all added ink enters the tip first); unknown pause duration.

## 6. Classifier and pre-registered design

Fixed in `PRE-REGISTRATION.md` before any simulation: a generalized likelihood ratio
with g (and o) fitted by least squares, f profiled over the dip family (0.001 steps),
decided by BIC at equal priors (call H_B iff n ln(RSS_B/RSS_A) < -ln n, n = 25, i.e. a
13.6% residual-variance reduction), 2000 Monte Carlo replicates per cell, and a
verdict scale on z* = the smallest z with balanced error <= 0.05. Window ablations
(early 0-25 mm, late 25-100 mm, full 0-100 mm) were pre-registered as well.

## 7. Results

### 7.1 Error rates, equilibrated dip, independent noise (`data/error_rates.csv`)

Balanced error (BER) over 2000 replicates; z = 0 is the dip that adds no ink but
equilibrates, the hardest case.

| sigma_D | z=0 | 0.0069 | 0.0319 | 0.0569 | 0.1069 | 0.1569 | 0.2069 | 0.2569 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| O2 0.011 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| O2 0.03 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| O2 0.05 | 0.0018 | 0.0013 | 0.0007 | 0.0003 | 0.0005 | 0.0010 | 0.0005 | 0.0005 |
| O2 0.082 | 0.0598 | 0.0415 | 0.0205 | 0.0110 | 0.0095 | 0.0075 | 0.0083 | 0.0083 |
| O1 0.05 | 0.0015 | 0.0000 | 0.0003 | 0.0003 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| O1 0.082 | 0.0397 | 0.0277 | 0.0087 | 0.0040 | 0.0040 | 0.0025 | 0.0047 | 0.0047 |

At the pessimistic sigma the errors are almost all *missed* small dips (P(A|B) = 0.10
at z = 0), not false refill calls (P(B|A) = 0.019). When the classifier errs on a
pause, it attributes it to the *smallest* dip (best f at the family boundary in at
least 99.7% of replicates): a pause is never taken for a large refill.

Pre-registered verdict, primary O2: **identifiable** at sigma <= 0.05,
**partially identifiable** at 0.082 (z* = 0.0069, 2.7% of the refill family). O1:
identifiable at every sigma.

### 7.2 Where the information is (`data/ablation.csv`)

| window | AUC range | BER range |
|---|---|---|
| early (0-25 mm) | 0.50-0.55 | 0.48-0.50 |
| late (25-100 mm) | 0.55-0.68 | 0.43-0.50 |
| full (0-100 mm) | 0.99-1.00 | 0.00-0.05 |

**The inversion region carries essentially no information.** The late-window AUC is at
most 0.61 at sigma = 0.05 and 0.58 at 0.082; the early window is pure chance. The full
window works because the curvature over the whole profile is fitted jointly, with the
identical pre-event bins anchoring gain and offset. The pre-registered statement "the
inversion is unobservable if late AUC <= 0.6 at sigma 0.05 or 0.082" is met at 0.082;
at 0.05 the best cell is 0.61, still effectively chance.

### 7.3 Unknown pause duration (`data/family.csv`)

T profiled over {1, 5, 10, 15} s for H_A (3 parameters on each side, plain LR):

| sigma_D | T_true | BER z=0 | BER z=0.0319 | BER z>=0.0569 | P(B\|A) at large z |
|---|---:|---:|---:|---:|---:|
| 0.05 | 5 s | 0.125 | 0.020 | <=0.002 | 0.000 |
| 0.05 | 10 s | 0.134 | 0.025 | 0.008-0.013 | 0.016-0.022 |
| 0.082 | 5 s | 0.169 | 0.070 | 0.001-0.029 | 0.001-0.003 |
| 0.082 | 10 s | 0.224 | 0.126 | 0.053-0.056 | 0.099-0.113 |

A 10 s pause at the pessimistic noise is called a refill 10-11% of the time no matter
the true refill size: that is a confusion floor between a long pause and a dip.

### 7.4 Other noise and dip models

- **Multiplicative noise** (`data/multiplicative.csv`), BER at z = 0 / full dip:
  0.030/0.007 (log-SD 0.076), 0.131/0.035 (0.127), **0.270/0.079** (0.209).
  Multiplicative noise hurts much more than additive because the early, informative
  bins have the largest deposit.
- **Tip-only dip** (`data/tip_only.csv`): the pause and the refill families touch at
  z = 0, so BER is exactly **0.50 for z <= 0.057** at every sigma. At sigma <= 0.05
  separation starts at z = 0.107 (BER 0.0007-0.016); at 0.082 that cell still has
  BER 0.11. The answer to the question then changes from "yes" to "no".
- **Noiseless shape distance** (`data/shape_distance.json`): the pause is closest to
  the smallest dip, at 17.0% relative residual under free gain (10.6% under known
  gain); even noiseless profiles are not identical.

### 7.5 Controls (`data/controls.json`, sigma = 0.05)

- Full refill: called H_B 100% of the time (positive control passes).
- Pause against itself: BER 0.500 (implementation sane); false-refill rate 0.1%.
- No-exchange pause (lambda = 0) and the one-reservoir rival with rate x 1.5 (the
  RIVALES.md mechanism, crossover near 48.66 mm): both called H_A 100%, never H_B.

### 7.6 Exploratory robustness (post hoc, NOT pre-registered)

- **p and lambda unknown to the classifier** (profiled over p in {1/5, 1/3, 1/2},
  lambda in {ln2/10, ln2/5, ln2/2.5}): BER 0.021 at sigma 0.05 and 0.141 at 0.082
  (z = 0); <= 0.002 at large z. The arbitrary model parameters cost little.
- **Correlated noise** (AR(1), 10 mm correlation length, same marginal SD): BER 0.018
  at 0.05, 0.100 at 0.082 (z = 0), 0.034 at full dip. Comparable to independent noise.
- **No pre-event segment** (post 100 mm only): BER 0.307 at sigma 0.05 and 0.431 at
  0.082 even though AUC is 0.81. The pre-event bins do much of the work.

## 8. Identifiability verdict

1. **The inversion is not identifiable.** It is shared by pauses and by small dips
   (section 4.2), and the late-window signal is below the noise (AUC <= 0.68). Nothing
   in this work supports reading "surplus then deficit" as evidence of a pause, or its
   absence as evidence of a refill.
2. **The two histories are separable only conditionally.** Under the pre-registered
   primary assumptions (equilibrated dip, iid additive noise, known pause duration) the
   pre-registered verdict is *identifiable* at D5 central noise (BER <= 0.2%) and
   *partially identifiable* at the pessimistic bound (BER 6% for the smallest dip).
3. The separation collapses (BER 0.27-0.50) if the dip fills only the tip, if pause
   duration is unknown and long at pessimistic noise (11% false refills), if noise is
   strongly multiplicative, or if there is no pre-event segment.

The honest one-line answer: **the deposit profile alone does not identify the
mechanism behind the inversion; it separates the two histories only when the dip
equilibrates the compartments, the pause is short or known, the noise is close to
independent, and a preceding segment is available.**

## 9. Limitations

- The two-compartment model with p = 1/3 and lambda = ln2/5 is a mathematical
  counterexample, not a fitted quill; the other project says the same. The exploratory
  check shows the parameters matter little, but other model classes were not tested.
- Darkness is assumed linear in deposit; real ink saturates (our own D2 work found
  near-black saturated cores). Saturation would compress the early differences and
  make classification worse than reported.
- Noise is treated as independent across bins except in the exploratory AR(1) check;
  real stroke width and pressure vary smoothly.
- Speed is fixed at 5 mm/s. A writer who slows after a pause deposits more per mm
  without any capillary exchange - another route to the same inversion, not tested here.
- The event location is assumed known; in a manuscript it is not.
- Pause duration, dip geometry and the compartment split are idealized. 2000
  replicates give Monte Carlo SE about 0.005 on a BER of 0.05.
- Nothing here measures a real quill, a real ink or a Voynich page.

## 10. Next test

1. On a real pen bench (the other project's ESSAI.md), measure paired 5 s rests
   *without* ink contact against dips of controlled uptake on the same pen and paper,
   with a mass channel independent of grey level. That is the only way to fix the
   dip-loading model, which is what decides the verdict.
2. Film the pause: the tip state during the lift (its darkness before the stroke) is
   the physical quantity that distinguishes exchange from refill; a profile-only
   measurement throws it away.
3. If only scans are available: measure along lines with many bins and a long clean
   pre-event segment, and pre-register the free-gain model of section 5; do not
   attempt a refill call from a single inversion.

## 11. Files

- `PRE-REGISTRATION.md` - hypotheses, models, sigma grid, classifier, verdict scale, controls, fixed before the runs.
- `src/inkmodel.py` - two-compartment model ported from the other project.
- `src/classify.py` - profile library, observation models, GLRT/BIC classifier, AUC.
- `src/run_all.py` - pre-registered experiments (`port shape main ablation family mult tiponly controls verdict`).
- `src/explore.py` - exploratory checks (`e1` parameters unknown, `e2` AR(1) noise, `e3` post-only window).
- `data/` - port_check.json, shape_summary.csv, shape_distance.json, error_rates.csv,
  ablation.csv, family.csv, multiplicative.csv, tip_only.csv, controls.json,
  verdict.json, explore_params.csv, explore_ar1.csv, explore_postonly.csv.
  Every table is reproduced byte-identically by a clean rerun of the two scripts.
