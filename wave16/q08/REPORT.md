# Q08 - Line-final comparison (S155): how weak an effect could still hide?

**Wave 16, Q08 · 2026-12-16 · Brooster One (SubQ Savant 1.4) · Voynich assault**

Pre-registration: `PRE-REGISTRATION.md` (written before any new computation).

## Résumé (français)

**Question.** Un effet plus faible que celui testé par l'étude 155 reste possible ; faut-il
continuer la recherche sans changer la longueur des finales ? **Source.** `docs/PISTES.md`
(après l'étude 155) et l'étude 155 de alxbouchard/voynich-research. **Données.** ZL3b-n.txt
et IT2a-n.txt, dont les empreintes SHA-256 sont exactement celles figées par ce dépôt.
**Méthode.** Réimplémentation fidèle de l'étude 155 (lecture stricte, permutations de lignes
entières à extrémités fixes, blocs de quatre), puis analyse de puissance pré-enregistrée.
**Résultats.** Les comptages publics sont reproduits exactement : 269 suites, 1 789 lignes,
104 points pour 101,63575 attendus (p = 0,40115) ; étalonnage identique (22/353/1000 et
15/382/999 détections aux poids 1 / 1,25 / 2). La puissance n'est que de 0,32 (ZL) et 0,46
(IT) au poids 1,25, et n'atteint 80 % que vers 1,4-1,5. Les données excluent un poids
supérieur à 1,29-1,32 (seuil unilatéral 95 %). Il faudrait 2,6 à 2,8 copies du manuscrit
pour 80 % de puissance à 1,25. **Limites.** Le poids est un paramètre formel d'étalonnage,
pas une grandeur physique ; les deux éditions ne sont pas indépendantes. **Prochain test.**
Aucun n'est possible à partir du texte seul ; un second manuscrit comparable ou une
prédiction externe serait nécessaire.

## 1. Question and source

Q08 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`:

> Line-final comparison (S155): a weaker effect than the one tested remains possible;
> should the search continue without changing final lengths?

Source: `docs/PISTES.md`, decision after study 155:

> « La comparaison des finales ne permet pas de retrouver une ligne perdue. Les contrôles
> détectent les fortes préférences simulées. Un effet plus faible reste possible. Arrêt sur
> cette piste sans changer la longueur des finales. »

The S155 protocol itself fixes the stop:

> « Si le critère échoue, arrêt sans essayer une autre longueur de finale, un autre partage
> ou une nouvelle sélection de pages. »

S155 tested whether shared two-character word endings can recover line order: inside
paragraph runs, it permuted whole interior lines and compared the observed score with the
exact first moment. It found no excess beyond chance (ZL 104 vs 101.64, p = 0.401; IT 121
vs 116.89, p = 0.324) and no better-than-chance block ordering. The open question is how
far that negative result extends: what size of "weaker effect" survives it, and whether a
search for it should continue.

## 2. Data

The shared transcriptions, read-only:

| file | SHA-256 | same as S155's pinned input |
|---|---|---|
| `tmp/voynich-2026-12-16/ZL3b-n.txt` | bf5b6d4a...beccafc | yes |
| `tmp/voynich-2026-12-16/IT2a-n.txt` | 7f27a8b0...536fb5 | yes |

Both files are byte-identical to the ones S155 pins, so its reading can be reproduced
exactly. Currier B is the protocol's primary pool; Currier A was descriptive in S155 and is
not used here. GC2a (v101 alphabet) is not EVA-comparable and is not used.

## 3. Method

`src/lines155.py` and `src/orders155.py` are ports of the public S155 sources
(`lines155.py`, `orders155.py` of alxbouchard/voynich-research, read-only use; paths and
output location adapted, selection logic kept verbatim). They implement:
strict P0 prose rows of one Currier language with paired explicit paragraph tags and a
known hand; runs broken at any page, hand, paragraph or reading change; both loci touching
a `=` mark excluded; a border field counts as empty if it is blank, a ligature, an
uncertain reading or an uncertain space; a join scores 1 iff the last word of a line and
the first word of the next are legible, distinct, at least 3 characters long and share
their last two EVA characters; whole-line interior permutations with both endpoints of
each run fixed; the exact expectation `A/m + B(m-r)/(m(m-1))`; 19,999 reference shuffles;
and disjoint quadruples ABCD vs ACBD with a conditional binomial test on decisive blocks.

New work (pre-registered): `src/power.py` generalises S155's own calibration. For each run
a pool of 512 interior orders is drawn; a synthetic manuscript draws one order per run
with probability proportional to `w^score`, where `w` is the preference weight (w = 1 is
the null, w = 2 the strong preference already used by S155). Power is the fraction of
4,000 synthetic manuscripts whose total score reaches the pre-registered 0.025 threshold
(the 97.5th percentile of the reference distribution, +1). The observed-data bound inverts
the same distributions; the scaling test repeats the procedure with k independent copies
of the run pool; the block test compares its win probability with the observed 52/98.

**Deviation, reported honestly.** A first pass used a 0.1-step weight grid that omitted the
pre-registered 1.25 point. The analysis was rerun on a grid containing every pre-registered
point; all values below come from the second pass, and the first pass is kept in
`data/power_first_pass_0.1grid.json`.

## 4. Results

### 4.1 Exact replication of S155 (T1)

| quantity | ZL ours | ZL published | IT ours | IT published |
|---|---:|---:|---:|---:|
| runs / lines / junctions / quadruples (B) | 269 / 1789 / 1520 / 379 | same | 270 / 1788 / 1518 / 377 | same |
| observed score | 104 | 104 | 121 | 121 |
| exact expectation | 101.635750 | 101.63575 | 116.890925 | 116.890925 |
| Monte Carlo mean / sd | 101.6981 / 7.5101 | 101.698135 / 7.510078 | 116.8940 / 8.0105 | 116.893995 / 8.010511 |
| shuffles at least observed / p | 8022 / 0.40115 | 8022 / 0.40115 | 6484 / 0.32425 | 6484 / 0.32425 |
| quadruples win / loss / tie | 52 / 46 / 281 | same | 59 / 51 / 267 | same |
| quadruple p | 0.306867 | 0.306867 | 0.252342 | 0.252342 |
| calibration detections w=1 / 0.5 / 1.25 / 2 | 22 / 0 / 353 / 1000 | same | 15 / 0 / 382 / 999 | same |

The Currier A inventory also matches the published one (ZL 199 runs / 1398 lines / 1199
junctions / 292 quadruples; IT 200 / 1385 / 1185 / 289), which is a further check of the
port. Exact agreement on all these numbers means the implementation is the published one,
not an approximation.

### 4.2 The power curve (T2)

Power to reach the 0.025 threshold, 4,000 synthetic manuscripts per weight:

| w | 1.0 | 1.1 | 1.2 | 1.25 | 1.3 | 1.4 | 1.5 | 1.6 | 2.0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL | 0.017 | 0.079 | 0.222 | **0.320** | 0.434 | 0.659 | 0.826 | 0.929 | 1.000 |
| IT | 0.030 | 0.123 | 0.320 | **0.456** | 0.590 | 0.793 | 0.920 | 0.973 | 0.99975 |

- Negative control (w = 1): 0.017 / 0.030, consistent with the nominal 0.025.
- Reverse control (w = 0.5): 0 detections in the S155 calibration, reproduced.
- Power is monotone in w; ZL and IT differ by at most 0.16 at any w.
- 80% power is reached only at **w ≈ 1.48 (ZL)** and **w ≈ 1.41 (IT)**.

The seed-to-seed spread of the power estimate (5 seeds, 2,000 replicates, pool randomness
beyond binomial noise) is 0.332-0.384 for ZL and 0.396-0.426 for IT at w = 1.25, and
0.838-0.857 / 0.891-0.911 at w = 1.5.

### 4.3 What the observed data exclude (T3)

Inverting the same distributions at the observed score gives a one-sided 95% upper bound:

| edition | observed | bound on w (this run) | bound (first pass) |
|---|---:|---:|---:|
| ZL | 104 | **1.316** | 1.304 |
| IT | 121 | **1.291** | 1.300 |

So a preference **w >= ~1.3** is excluded; w = 1.25 is not (lower-tail probability 0.109
ZL, 0.087 IT), while w = 1.35 is (0.031 / 0.024).

### 4.4 What it would take (T4)

Power with k independent copies of the run pool:

| w | k=1 | k=2 | k=3 | k=4 |
|---|---:|---:|---:|---:|
| 1.25 ZL | 0.378 | 0.644 | 0.835 | 0.921 |
| 1.25 IT | 0.414 | 0.695 | 0.871 | 0.953 |
| 1.5 ZL | 0.867 | 0.994 | 1.000 | 1.000 |
| 1.5 IT | 0.904 | 0.996 | 1.000 | 1.000 |

80% power at w = 1.25 needs **k ≈ 2.8 (ZL) / 2.6 (IT)**: about three times the text.
At w = 1.5 one copy already suffices.

### 4.5 The quadruple test cannot help (T5)

Observed 52 wins, 46 losses, 281 ties (ZL): p = 0.307, 95% interval of the win probability
among decisive blocks [0.427, 0.632]. But the block-local win probability moves from 0.500
(w = 1) to only 0.504 (w = 1.25), 0.507 (w = 1.5) and 0.511 (w = 2). The second S155 test
is almost powerless for any plausible preference: its negative result adds nothing beyond
the global score.

### 4.6 What we established instead

The descriptive cross-line resemblance is real but is not a line-order signal. S155's
marginal audit gives, after paragraph correction, 155 matches for 136.6 expected in ZL
(ratio 1.13) and 158 for 137.5 in IT (1.15) under a page-level shuffle of endings. Once
whole lines are kept intact, the excess drops to 2.3-3.5% (p = 0.40 / 0.32). The difference
is the line-final register that our B6 measured strongly (Cramer V = 0.1127, NMI = 0.0117)
and that H1 showed is not packing mechanics: line-final and line-initial positions have
their own word-shape preferences, which the page shuffle confounds with adjacency. Under a
whole-line permutation there is no additional coupling between consecutive lines.

## 5. Verdict on Q08

**Not closed positively; closed as a track.** The pre-registered rule applies: T3 does not
exclude w = 1.25 (bounds 1.29-1.32) and T4 needs k >= 2 (2.6-2.8). The result is sharper
than a generic "underpowered": the excluded region (w > ~1.3) and the 80%-power region
(w > ~1.4-1.5) barely overlap, so the whole remaining window w in (1, 1.3] is invisible to
this test. Exact agreement with S155 rules out implementation error as the cause.

**Exactly what is missing:** 2-3 times more text with the same scribal conventions (a
second comparable manuscript), or an external prediction that fixes the rule in advance.
Neither can be obtained from this manuscript.

**Why no further progress from text alone:** the only remaining moves would be a new
statistic, another final length, another split or another page selection on the same
pages - precisely what the S155 stop rule forbids. Our power analysis shows that any such
re-tuning could only chase w <= 1.3, where even the original design has under 50% power.

## 6. Limitations

- `w` is a formal preference parameter of S155's calibration (weight `w^score` over a
  512-permutation pool), not a physical effect size; the bounds are conditional on that
  design.
- The 512-order pool per run discretises the permutation distribution; power estimates
  inherit pool randomness (seed spread reported above).
- ZL and IT are two readings of the same manuscript, not independent evidence; their
  agreement is consistency, not replication.
- The k-copy scaling is a statistical idealisation of "more text", not a real second corpus.
- The bound inversion is Monte Carlo (4,000 trials per weight), with roughly ±0.02 on w.
- Currier A and GC2a are outside the protocol's primary pool.
- No images or new pages were examined.

## 7. Next test

None can be run on this text. The question would reopen only with an independent corpus of
the same kind (2-3 manuscript equivalents) or with an externally documented prediction of
which lines should couple, tested on held-out pages. Until then the S155 stop stands.

## Reproduction

```sh
cd wave16/q08
PYTHONPATH=src python3 src/power.py      # writes data/power.json, ~11 s
```

Files: `PRE-REGISTRATION.md`, `src/lines155.py`, `src/orders155.py`, `src/power.py`,
`data/power.json`, `data/inventory_ours.csv`, `data/power_first_pass_0.1grid.json`,
`data/power_run.log`.
