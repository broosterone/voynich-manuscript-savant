# TH80 - Pen threshold: can study 161's 80% bar be beaten, and is it calibrated?

**Workstream TH80 · 2026-12-16 · Folder wave11/th80-pen-threshold/**
Source under study: alxbouchard/voynich-research, study 161 "Où la plume est-elle
retournée à l'encrier ?" (research/2026-12-16-retour-a-lencrier/).
Pre-registration: PRE-REGISTRATION.md, SHA-256 bc078607681b1eb908f6ee9b36eff521ee5b91d2d836f11cf8d79ad47e52bc69
(results/registration.sha256), frozen before any detector was scored.

## Résumé (français)

**Question.** Le seuil de 80 % du détecteur de retour à l'encrier de l'étude 161
est-il atteignable et bien calibré ?
**Source.** Étude 161 du dépôt alxbouchard/voynich-research, avec son profil de
plume archivé (photo Kakimori, The Pen Addict).
**Données.** 1 873 tranches retenues (1 158 + 715), 7 701 placements injectés par
amplitude, une seule photographie.
**Méthode.** Reproduction exacte des 75,77 %, puis cinq détecteurs pré-enregistrés
(saut seul, dérivée, filtre adapté, CUSUM, mise en commun par ligne) évalués sur le
même protocole, puis analyse du point de fonctionnement (taux de fausses alertes,
pouvoir de séparation) et simulation avec bruit d'encre réaliste.
**Résultats.** Le meilleur détecteur pré-enregistré atteint 76,39 % (dérivée) ; aucun
n'atteint 80 % (il faudrait 6 161 réussites, il en manque 278). À 5 % de fausses
alertes, la puissance n'est que de 5 à 9 % ; aucun seuil ne dépasse 76,4 % de puissance. La
séparation d'un vrai saut au-dessus du maximum de 100 positions sans saut n'est que
de 6 % au mieux. Avec un bruit d'encre réaliste (J = 0,15, sigma = 0,05), la meilleure récupération n'est que de 40,3 % ; même J = 0,20 avec peu de bruit ne donne que 46,9 %.
**Limites.** Une seule photographie, placements fortement dépendants, bruit de
numérisation moderne, aucune image de manuscrit utilisée.
**Prochain test.** Un détecteur de forme de rampe (contraste d'un modèle de rampe
contre un simple saut), puis le pilote aveugle à la plume de wave5.

## 1. Question

Study 161 tested whether a darker stroke reveals a return to the inkwell. Its pen
pre-control injected a known attenuation ramp into the archived depth profile of
one modern pen photograph and required the detector to recover the boundary. It
reached 75.77% against a pre-set 80% bar (6,161 of 7,701), so no Voynich page was
scored and the report kept the physical possibility open.

We ask: (Q1) can 75.77% be reproduced exactly? (Q2) do pre-registered alternative
detectors beat 80% on the same data and protocol? (Q3) is 80% a sensible threshold,
given its false-positive rate, its power on realistic ink noise, and what the
downstream manuscript decision actually requires? (Q4) what is the best achievable
recovery with controls, and is 80% well calibrated, too lenient or too strict?

## 2. Source and data

- Study 161 files fetched from raw.githubusercontent.com/alxbouchard/voynich-research
  (main) on 2026-12-16: RAPPORT.md, PROTOCOLE.md, MESURE.md, METHODS.md, SOURCES.md,
  common.py, rank.py, controls.py, measure.py, verify.py, entrees/bandes.tsv,
  entrees/sources.tsv, resultats/calibrage.tsv (and the pilot files). Stored under
  data/161/.
- The profile data/161/resultats/calibrage.tsv: 1,899 quarter-pitch bins of the one
  calibration photo (pa8, two pieces of graph paper), 1,873 kept (part 1: 1,158;
  part 2: 715), 27 rows (16 + 11). Local wrapper-stripped copy, SHA-256
  13c1cba031fcba78b393cd6f54cdd5932473af3e90d47fcf0ab006060031e706.
- Our wave5/d5-pen-pilot (PRE-REGISTRATION.md, REPORT.md, PROTOCOL.md) is the
  companion design study. It found, in a Gaussian simulation, that a jump-only rule
  beat 161's fade penalty, and estimated the dip J needed for 60% recovery at
  0.12/0.16/0.22 for sigma 0.03/0.05/0.08. Section 4.5 tests that claim on the real
  profile.
- No Voynich page image enters any pen claim.

## 3. Method

The injection protocol is 161's, unchanged (PRE-REGISTRATION.md section 3): per
part, 32-kept-bin windows at stride 4, boundary at cuts 8..24, the eight preceding
values multiplied by 1 - a*j/8 for j = 1..8, amplitudes a = 0, 0.25, 0.5, 0.75,
first maximum wins, hit within two bins. That is 453 windows and 7,701 dependent
placements per amplitude.

Six detectors are pre-registered with exact formulas (PRE-REGISTRATION.md section
4): D0 = 161's rule; D1 = jump-only median; D2 = derivative (3-mean difference);
D3 = matched filter for a 6-bin linear ramp; D4 = Page-Hinkley CUSUM; D5 =
jump-only standardized within each line (pooled across lines). All share the same
candidate set, tie rule and hit rule. Uncertainty is a window-cluster bootstrap
(453 clusters, 2,000 resamples).

Operating points are computed from each detector's winning score s*: null alarm
rate P(s* >= tau | a = 0), power P(hit and s* >= tau | a = 0.75), AUC, and the
probability that a true-dip score exceeds the maximum of n null scores (n = 100,
1,000), which is the separation the manuscript decision needs.

The realistic-noise simulation (pre-registered) adds an absolute-depth ramp
J in {0.05, 0.10, 0.15, 0.20} plus Gaussian noise sigma in {0.03, 0.05, 0.08} to
the same blocks, 100 replications per cell.

## 4. Results

### 4.1 Reproduction (Q1)

Running the repository's own controls.injections() on the archived profile returns
exactly the published tuple: 7,701 placements and 1,585/3,670/4,674/5,835 hits
(20.58%, 47.66%, 60.69%, 75.77%). A separate vectorized reimplementation gives
identical guesses placement by placement. An independent brute-force
implementation (pure Python, statistics.median) agrees on 150 random placements
at two amplitudes for D0-D3. The headline is 5,835/7,701 = 0.7577
(Wilson 95% CI 0.748-0.767; window-cluster bootstrap 0.730-0.783). The 80% bar
needs 6,161 hits: 326 more, z = -9.3 under p = 0.8 if placements are treated as
independent (they are not; the shortfall survives the cluster bootstrap).

### 4.2 Detector comparison (Q2)

Hit rate by amplitude (window-cluster bootstrap 95% CI at 0.75):

| detector | a=0 (null) | a=0.25 | a=0.5 | a=0.75 | CI at 0.75 |
|---|---:|---:|---:|---:|---|
| D0 161 rule | 20.58% | 47.66% | 60.69% | 75.77% | 73.0-78.3 |
| D1 jump-only | 19.98% | 46.88% | 60.12% | 73.78% | 71.0-76.5 |
| D2 derivative | 20.44% | 37.76% | 60.98% | **76.39%** | 73.8-78.8 |
| D3 matched filter | 20.13% | 43.07% | 64.46% | 75.63% | 73.2-78.0 |
| D4 CUSUM | 9.99% | 21.26% | 22.59% | 23.79% | 21.5-26.2 |
| D5 pooled lines | 19.98% | 46.88% | 60.17% | 73.94% | 71.2-76.6 |

No detector reaches 80%. The best is D2 at 76.39%, 278 hits short. The CUSUM
detector stays near the null rate: its statistic plateaus after the ramp and the
first-maximum rule then favors early positions (its null rate is half of chance). The matched filter is the
best at a = 0.5 (64.46%) but not at 0.75.

### 4.3 Operating point (Q3)

| detector | tau_5 | power at tau_5 | tau_1 | power at tau_1 | AUC | P(> max of 100 nulls) |
|---|---:|---:|---:|---:|---:|---:|
| D0 | 0.791 | 8.6% | 0.861 | 4.3% | 0.695 | 5.6% |
| D1 | 0.806 | 8.5% | 0.861 | 4.8% | 0.681 | 6.1% |
| D2 | 0.758 | 8.9% | 0.803 | 4.3% | 0.748 | 5.5% |
| D3 | 1.046 | 5.0% | 1.102 | 3.1% | 0.759 | 4.4% |
| D4 | 9.051 | 0.8% | 10.115 | 0.3% | 0.668 | 1.4% |
| D5 | 8.865 | 9.3% | 23.809 | 0.3% | 0.683 | 3.0% |

tau_5 and tau_1 are the 95% and 99% quantiles of the null winning score, so the
alarm rate at these thresholds is 5% and 1% by construction. The power is the
fraction of placements that both hit and exceed the threshold. No threshold on any
detector reaches 80% power, because power can never exceed the unconditional hit
rate (76.39% at best).

The high-score tail is barely enriched in true hits: for D0, P(hit | s* >= tau_5)
= 76.8% against 75.8% unconditionally; at tau_1 it is 89.3%, but only 4.8% of
placements reach tau_1. A threshold buys almost no specificity for the cost of
most of the power.

### 4.4 Realistic ink noise (Q3)

Hit rate with an additive depth ramp J and white noise sigma, 100 replications of
all 7,701 placements per cell (n = 770,100 per cell). The null rate (J = 0) is
20.6-20.7% for every sigma, so the excess over 20.6% is the usable signal.

| J (absolute depth) | sigma 0.03 D0 / best | sigma 0.05 D0 / best | sigma 0.08 D0 / best |
|---|---:|---:|---:|
| 0.05 | 28.0 / 28.6 | 26.3 / 26.4 | 24.8 / 24.8 |
| 0.10 | 37.0 / 37.6 | 33.3 / 33.6 | 29.8 / 29.9 |
| 0.15 | 43.3 / 43.3 | 39.9 / 40.3 | 35.4 / 35.5 |
| 0.20 | 46.9 / 46.9 | 45.2 / 45.3 | 40.8 / 41.0 |

Best detector per cell is D1 (with D5 tied; D0 wins one cell) everywhere: the
median jump is the most robust rule in this regime, while the matched filter and
the derivative, which won on the multiplicative injection, lose 3-11 points. At J = 0.15 and
sigma = 0.05 the best recovery is 40.3%, far below 80%. Even J = 0.20 with low
noise gives only 46.9%. The artificial 80% bar sits at an absolute dip of 0.73,
about 3.7x the largest J tested (0.20) and 4.9x the J = 0.15 cell, and no tested
cell comes close to 80%.

### 4.5 Post hoc diagnostics (not pre-registered)

- Rank of the true cut among the 30 candidates at a = 0.75: rank 1 in 33.3% (D0),
  34.0% (D1), 65.2% (D2), 64.4% (D3); rank <= 2 in 68.6%, 67.7%, 75.7%, 72.6%.
  The two-proposal rule of 161's protocol would need both known marks in the top
  two: at these rates the probability for two marks is roughly 0.57 at best if
  independent.
- Within-line restriction (cuts whose 9-bin window stays in one row) barely
  changes the hit rate: 76.7% versus 75.8% for D0 at a = 0.75. Line crossings are
  not the failure mode.
- The failures are natural dark-light transitions in the photograph: for a window
  containing a depth step from 0.19 to 0.97, the natural score (0.78) exceeds the
  injected dip score (0.64 median) even at a = 0.75. The detector cannot tell a
  quill return from a paper/grid edge.
- Exploratory variants, attempted after the pre-registered run and reported for
  completeness: a ramp-consistency bonus (A-B, kappa 0.5) reached 77.08%; log-depth
  and relative-jump variants were worse (72.2-74.6%). None reaches 80%.
- Cross-check with wave5: on this real profile the fade penalty is not the problem.
  D0 (75.77%) beats the jump-only rule D1 (73.78%) at a = 0.75, contrary to
  wave5's Gaussian simulation. The limiting factor is natural contrast structure,
  not the penalty.

## 5. Is 80% sensible? (Q3/Q4)

Pre-registered verdicts (PRE-REGISTRATION.md section 8):

- **V1 (80% beatable): false.** Best pre-registered detector 76.39% (CI upper
  78.8%); best post hoc variant 77.08%. No control-free detector reaches 6,161.
- **V2 (well calibrated at 5% alarm rate): false.** Power at the 5% operating
  point is at most 9.3%, and no threshold reaches 80% power. An unconditional
  80% (if it existed) could only be obtained at an alarm rate near 100%, because
  the score tail is not enriched in true detections (76.8% versus 75.8%).
- **V3 (80% implies realistic power): false.** At J = 0.15 and sigma = 0.05 the best detector recovers 40.3% (D1/D5), and the best cell of the whole grid is 46.9%.
- **V4 (downstream):** 161's MESURE requires the minimum score at the true marks to
  exceed the maximum of every single-charge witness, and both marks in the first
  two proposals. At a = 0.75 we estimate P(true score > max of 100 null cuts) =
  6.1% at best (D1), and rank <= 2 occurs for 75.7% of single marks
  (D2). A page has hundreds of candidate cuts, so the separation the decision
  needs is far out of reach, even at a dip far above anything real ink produces.
  Multiplicity arithmetic: even at a 5% per-block alarm rate, 30 lines per page
  give a 1 - 0.95^30 = 78.5% chance of at least one false alarm per page.

Interpretation: 80% is at best at the edge of what these score families can do on
this single photo (so as a rule test it is strict, and the pre-registered V1
labels it not beaten). But it is simultaneously far too lenient as a gate to the
manuscript (V2 and V3 false): a detector that did reach 80% would still have a ~20% chance-level
localization under the null, no useful ROC tail, and no separation from controls.
The defect is not the number 80 but the metric: a hit rate within +/-2 bins with an
always-on argmax does not measure specificity, and 80% of a huge artificial dip
(J = 0.73 absolute at a = 0.75, against a median clean step of 0.019 at the same positions) says little about
real ink.

## 6. Limitations

- One photograph, one ink, one pen; the 7,701 placements are 453 dependent
  windows. Bootstrap CIs account for the window dependence but not for photo
  generalization.
- The injection is a synthetic multiplicative ramp on an already processed depth
  profile; it is not rendered ink and does not model nib geometry, pooling or
  paper texture.
- The profile is very dark (median depth 0.975), so the absolute injected dip is
  much larger than on a manuscript page (f76v median core depth 0.39). This
  flatters every detector.
- The null "false alarm" is proximity to a nominal position, not a real refill; it
  is the same convention as 161 and is a fair upper bound on localization chance.
- The realistic-noise simulation adds white Gaussian noise; real scan noise is
  correlated and heavier-tailed.
- Detectors were pre-registered by the same analyst who implemented them; no
  external registration exists.

## 7. Next test

1. A shape-contrast detector that explicitly competes a fade-ramp model against a
   plain step (GLRT), pre-registered on a fresh photo set, not this one.
2. Repeat the pre-control on the other published pen samples (single-charge
   negatives, the bird-feather pair) so that the null is a real control document
   and not a nominal position.
3. Only if a detector shows both recovery and separation on modern ink, run the
   wave5 blind calligrapher pilot, which measures J on real dips and pauses.

## 8. Files

- PRE-REGISTRATION.md, results/registration.sha256
- src/detectors.py, src/evaluate.py, src/operating.py, src/realistic.py,
  src/posthoc.py
- results/hit_rates.tsv, results/operating_points.tsv, results/realistic_noise.tsv,
  results/posthoc_diagnostics.tsv, results/winning_scores.npz
- data/161/ (fetched study 161 files)
- MANIFEST.csv (SHA-256 of every delivered file)
