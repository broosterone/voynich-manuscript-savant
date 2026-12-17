# Q31 · Why `ee` and `dy` co-occur less than expected

Workstream Q31, wave 17, Voynich assault, 2026-12-17. Folder: `wave17/q31/`.
Pre-registration: [PRE-REGISTRATION.md](PRE-REGISTRATION.md), written before any Q31 statistic was computed.
Code: `src/q31.py` (main), `src/verify.py` (controls). Outputs: `data/`. No word is assigned a meaning.

## Résumé (français)

Q31 demande d'expliquer la co-occurrence plus faible que prévu de `ee` et `dy` à page et début fixés (étude 132). Nous reproduisons exactement le résultat amont (rapport de cotes 0,45 en IT, 0,43 en ZL, 0,48 sur les formes communes). Les habitudes de main n'expliquent rien: les mains 2 et 3 donnent 0,47 et 0,45, sans hétérogénéité (p = 0,84). La place disponible n'explique rien: l'association est aussi forte loin de la fin des lignes (0,40 en IT, 0,38 en ZL), sans hétérogénéité, et la longueur du mot ne dépend pas de l'espace restant. Une préférence de longueur lisse est contredite par l'échelle des courbures; elle reste concevable sous une forme non lisse. Il manque une mesure indépendante de la préférence de longueur du scribe et des données en variété A. Aucune hypothèse de valeur n'est nécessaire.

## Question

Q31 of the parallel project's register (`docs/PISTES.md`, entry "Après l'étude 132", PISTES.md SHA-256 `30f5064afbd9bd51b0c8ef76d266b60ac979d963e705d00ad7715a27fcc83563`):

> "S132: explain why `ee` and `dy` co-occur less than expected at fixed page and start, integrating available space, length and hand habits before any value hypothesis."

Study 132 examined sixteen forms `(o|qo)(k|t)(ee?)(d?y)`, each with a single construction in the upstream table. If the middle were chosen independently, the odds of `ee` against `e` would be the same before `y` and before `dy`. Upstream found 0.45 in IT (99% CI 0.32-0.63, p = 1.5e-10) and 0.43 in ZL, dominated by Currier B, and left length compensation or a graphic effect open.

## Sources and our relevant waves

- `docs/PISTES.md` and `research/2026-12-15-racines-et-table/` (RAPPORT.md, MILIEU.md, middle132.py, masked132.py, resultats/middle*.csv): study 132's finding and protocol.
- Our wave8 H2 (`wave8/h2-length`): length does not explain the within-line word-boundary dependence (r = 0.859, 14% explained). Different statistic, same family of question.
- Our wave14 Q28 (`wave14/q28-anticipation`): on study 135's design, shortening `ee` to `e` near a boundary closes at most 24.4% of the deficit (last rank) or 58.0% (last two ranks), and the association stays strong at 3+ fields from any boundary. That already bounds the space side; this report does not redo it.

## Data

Read-only shared corpus, pinned by SHA-256:

- `IT2a-n.txt` (Takahashi, EVA-T) `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5`
- `ZL3b-n.txt` (Zandbergen-Landini, EVA) `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`

Sample: P0 fields on pages with Currier language A or B, strict IVTFF field policy (bracket groups become `?`, a comma never splits a field, only `^[a-z]+$` fields are eligible) - exactly study 132's policy. `same` is the set of targets identical in both editions at the same page, line, field index, field count and exact word. IT, ZL and same are dependent readings of one manuscript; all three are reported.

## Method

Full definitions and decision rules are in the pre-registration. In short: 2x2 tables (middle e/ee) x (end y/dy) within page x start x tall strata; exact conditional test by convolving hypergeometric laws; conditional MLE, two-sided p, 99% CI by tail inversion at 0.005 (study 132's convention). The three named factors are tested as follows: **H** per hand ($H$ is a page attribute) with a parametric-bootstrap homogeneity test between hands 2 and 3; **S** per remaining-space bin (N1: R <= 10, N2: 11-24, N3: >= 25 EVA characters left in the line) with the same homogeneity test; **L** an identifiability argument plus a curvature ladder `kappa(L) = log f(L-1) + log f(L+1) - 2 log f(L)` estimated by three contrasts (start o: L=5; start qo: L=6; ee/eee at start qo: L=7), and an external comparison with the corpus length distribution.

## Controls

- **C1 estimator.** Fed the upstream `middle_strata.csv` (their own 941 strata), our code returns exactly their published values: IT `theta = 0.4516713`, CI (0.3241594, 0.6262504), p = 1.515564e-10; ZL 0.4272443, (0.3037328, 0.5976424), 2.298663e-11; same 0.4782704, (0.2999500, 0.7547696), 2.251940e-05.
- **Extraction.** Our per-stratum counts agree with all 941 rows of the upstream inventory, and our aggregate (1954 groups, 333 strata, 125 informative, cells 217/594/588/555) reproduces their middle.csv exactly.
- **Exact law** (`src/verify.py`, `data/verify.json`): Vandermonde identity to 0.0 over every n <= 9, k, d; convolution against direct enumeration 1.1e-16; conditional MLE against brute-force likelihood maximisation (0.48310 vs 0.48312).
- **C2 power.** False positive rate at theta = 1 is 0.6-1.0% (<= 3%). Power at theta = 0.45 is 100% overall, 96-99% for hands 2 and 3, 93% for N3. N1 is underpowered (39%, below the 50% pre-registered floor) and is not interpreted alone.

## Results

### 1. Replication (exact)

| reading | groups | strata | informative | e_y | e_dy | ee_y | ee_dy | theta | 99% CI | p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| IT | 1954 | 333 | 125 | 217 | 594 | 588 | 555 | **0.452** | 0.324-0.626 | 1.5e-10 |
| ZL | 1895 | 334 | 122 | 207 | 577 | 568 | 543 | **0.427** | 0.304-0.598 | 2.3e-11 |
| same | 1126 | 274 | 84 | 115 | 351 | 313 | 347 | **0.478** | 0.300-0.755 | 2.3e-05 |

Per context (IT): ok 0.390, ot 0.354, qok 0.474, qot 0.725; ZL: 0.339, 0.386, 0.444, 0.643. All raw odds ratios are below 1, and `e_y` is the smallest cell in all four contexts. Variety A is uninformative (144 targets, 79 strata, **one** informative stratum, theta = 0 to a CI ending at 39.8); the result is a Currier B statement (B: 0.457 IT). Decision R: **replicated**.

### 2. H - hand habits

| reading | hand 2 | hand 3 | hand 5 | homogeneity 2 vs 3 |
|---|---|---|---|---|
| IT | 0.470 (0.284-0.769), p = 6e-5, n = 867 | 0.447 (0.281-0.703), p = 3e-6, n = 897 | 0.481 (0.032-5.24), n = 50 | delta = 0.051, **p = 0.84** |
| ZL | 0.442 (0.263-0.732) | 0.435 (0.269-0.695) | 0.299 (0.022-2.50) | delta = 0.015, **p = 0.96** |
| same | 0.471 (0.235-0.918) | 0.493 (0.253-0.944) | 0.414 (0.001-29.3) | delta = -0.047, **p = 0.90** |

Hand 1 (128 targets) has one informative stratum and no power; hand 4 and unknown-hand pages are too small. Hands 2 and 3 carry 90% of the data and show the same association. Decision H: **hand habits do not explain**.

### 3. S - available space

| reading | N1 (R <= 10) | N2 (11-24) | N3 (R >= 25) | N1 vs N3 | length vs R |
|---|---|---|---|---|---|
| IT | 0.538 (0.210-1.299), n = 457 | 0.548 (0.284-1.039), n = 625 | **0.403 (0.234-0.681)**, p = 5e-6, n = 872 | p = 0.48 | rho = -0.004, p = 0.91 |
| ZL | 0.381 (0.134-0.984) | 0.527 (0.268-1.016) | **0.382 (0.222-0.645)**, p = 1e-6 | p = 1.00 | rho = -0.032, p = 0.28 |
| same | 0.510 (0.120-1.894) | 0.673 (0.268-1.658) | 0.474 (0.210-1.023) | p = 0.92 | rho = 0.033, p = 0.18 |

The association is present in every space bin and is significant where there is the most space left (N3), with no heterogeneity across bins and no coupling between word length and remaining space. Together with Q28's bound (at most 24-58% of the deficit could be boundary shortening), available space is not the origin. Decision S: **space does not explain**.

### 4. L - length

**L0.** Within the 2x2 table the interaction is exactly the second difference of the log length preference at L = 6, and any 2x2 table can be fitted by some preference. Length is therefore not identifiable from the sixteen forms alone.

**L1 curvature ladder** (99% CI):

| reading | kappa(5), start o | kappa(6), start qo | kappa(7), ee/eee at qo | spread |
|---|---|---|---|---|
| IT | -0.99 (-1.55, -0.45) | -0.68 (-1.10, -0.27) | -2.21 (-4.56, -0.61) | 1.53 |
| ZL | -1.02 (-1.60, -0.45) | -0.75 (-1.18, -0.33) | -2.20 (-4.56, -0.59) | 1.45 |
| same | -0.78 (-1.63, 0.05) | -0.72 (-1.29, -0.16) | -2.65 (-8.05, -0.31) | 1.93 |

The first two points are mutually consistent (a single curvature near -0.8 would reproduce the 0.45 odds ratio); the third is far more negative (7 `eee_dy` events; theta = 0.11, p = 1e-4). Decision L1: **refuted as a smooth (constant-curvature) preference** - spread > log 2 in all three readings.

**L2 external plausibility** (declared non-decisive in advance): the global word-length distribution has curvature -0.19 (IT) / -0.23 (ZL) at L = 6, well below the ~0.8 required; the k/t + y/dy family alone has -1.04 / -1.08. So the corpus does not show a global length preference of the required sharpness, while the relevant word family does - by construction partly through the effect itself.

### 5. G - context (descriptive)

For the whole k/t family, the e/ee count ratio varies from 0 (`ey`, 0/61) to 4.4 (`ol`, 149/34); `dy` is mid-range (594/555 = 1.07) and `y` is among the most `ee`-preferring (217/588 = 0.37); `ody` 2.5, `or` 2.1, `o` 0.5, `d` 0.46. The `ee`/`dy` association is thus one instance of a general ending-specific e/ee preference rather than an isolated anomaly of `dy`.

## Verdict

Pre-registered decisions: R replicated; H **do not explain**; S **do not explain**; L1 **refuted as a smooth preference**. By the pre-registered rule, Q31 is **CLOSED-NOT-EXPLAINED-BY-MECHANICS**: the association is a form-specific correspondence, not an artifact of available space, hand habits or a smooth length preference, and no value hypothesis is implied.

Caveat, stated in the report: kappa(7) rests on 7 events and may mix a different morpheme class, so the refutation covers the constant-curvature model only. A non-smooth length preference is not excluded. What is missing to fully close the length component: an independent measurement of the scribe's length preference (or a semantics-independent way to separate length from morphology), and variety A data (144 targets, one informative stratum, no statement possible).

## Limitations

- The reading is dominated by Currier B; nothing can be said about variety A.
- Hands 1, 4, 5 and unknown-hand pages are too small for hand-specific statements; the hand verdict rests on hands 2 and 3.
- N1 (<= 10 characters left) is underpowered (39%); the space verdict rests on N3, where the effect is strong.
- The eee class is rare; the L1 refutation is driven by it.
- IT and ZL differ slightly in ambiguous fields; the strict policy removes them and reproduces the upstream sample exactly.

## Files

- `PRE-REGISTRATION.md` - thresholds and decisions, written before the statistics.
- `REPORT.md` - this report.
- `src/q31.py` (main), `src/verify.py` (controls), `src/ivtff.py` (parser), `src/PISTES.md`, `src/racines-et-table/` (study 132 sources), `src/corpus_upstream.py` (upstream field policy), `src/explore.py`, `src/recon*.py` (reconnaissance).
- `data/summary.json`, `data/main.csv`, `data/hands.csv`, `data/space.csv`, `data/verify.json`, `data/run.log`, `data/upstream/` (upstream middle outputs).

