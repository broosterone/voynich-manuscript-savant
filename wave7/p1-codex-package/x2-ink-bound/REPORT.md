# X2 - Independent replication and extension of the ink bound

Workstream X2 of the Voynich assault, 2026-12-16.
Source replicated: `alxbouchard/voynich-research`, `research/2026-12-16-physique-de-la-plume/`
(`BORNE.md`, `QUESTIONS.md`, `bounds.js`, `ink.js`, `check.js`, `METHODS.md`),
main at commit `816e49d80f5451d258511b551060feb070ea9d41`.

## Résumé

Nous répliquons indépendamment la borne d'encre du projet `alxbouchard/voynich-research` :
pour un dépôt total `M`, une capacité `C` et `n` apports, `M <= (n+1) C`, donc
`n >= max(0, ceil(M/C) - 1)`. La dérivation par conservation est refaite à partir de zéro et vérifiée en
arithmétique rationnelle exacte contre un programme dynamique exhaustif (7 500 couples `(M,C)`, aucune
divergence), puis par énumération des positions possibles d'un unique apport (2 460 cas, fenêtre
`[max(0,M-C), min(M,C)]` ; pour 40 et 30 : `[10,30]`). Tous les nombres publiés sont retrouvés exactement :
sensibilités `1,1,1,0,0`, seuil `1/7`, et les décomptes `1 455` couples / `465` fenêtres. Trois extensions :
(a) la vitesse variable ne change ni la borne ni la fenêtre en encre cumulée, seulement sa position en
millimètres ; (b) l'évaporation préserve la borne en volume et en masse de pigment, mais resserre la
localisation et peut piéger la masse si l'on ne compte pas tous les trempages ; (c) le ménisque doit être
inclus dans la capacité, sinon une recharge est faussement imposée. Aucun décompte sur le Voynich n'en
découle : `M` et `C` n'y sont pas mesurés.

## 1. Question

The other project asks when ink quantity alone can force a refill. Its `BORNE.md` states a sufficient
condition: with capacity `C` and total deposit `M`, `n` additions give `M <= (n+1)C`. The task is to
replicate this independently, re-derive it, check edge cases, extend it to (a) variable speed,
(b) evaporation with conserved mass, (c) a dipped pen keeping a meniscus, and to report exact agreement
or disagreement with their numbers.

## 2. Data

- The six source files listed above, fetched read-only from `raw.githubusercontent.com` and kept
  under `data/reference/`; their SHA-256 hashes are listed in the reproduction section. Their unchanged
  `bounds.js` was also executed; its output is in `data/reference/bounds-output.txt`.
- No Voynich corpus data was used: the bound is a physical-conservation statement and neither `M` nor
  `C` is measured on the manuscript. As `BORNE.md` says, the grey of a pixel is neither a volume nor a
  mass, so this work gives no count on the Voynich.

## 3. Method

- **Re-derivation.** Let the tool start with charge `V0 <= C` and receive `n` net additions of at most
  `C` each. Ink entering the tool is at most `C + nC`. Every unit deposited has left the tool, while
  evaporation, blotting and the ink left at the end are non-negative. Hence `M <= (n+1)C`, and since
  `n` is a non-negative integer, `n >= max(0, ceil(M/C) - 1)`.
- **Exact computation.** `src/rational.mjs` implements arbitrary-precision fractions; `src/bound.mjs`
  implements the bound and the sensitivity under multiplicative uncertainty, an exhaustive integer
  dynamic program over pen states (initial charge free in `0..C`, optional top-up before each unit,
  partial fills allowed), and a brute-force enumeration of all single-addition positions.
- **Pre-registration.** `PRE-REGISTRATION.md` fixed the checks, ranges, tolerances and controls before
  any of my checks ran.
- **Extensions.** (a) uses the same contact demand law as the source (`q(v) = 2h(a/v + b)`,
  `a = 0.16A`, `b = 5.55R`, `A = phi gamma h / mu`, Kim et al. 2011 constants); (b) uses an explicit
  pen simulator tracking volume, pigment, evaporation and dips; (c) uses a two-reservoir pen
  (exterior meniscus, interior charge). All scripts are in `src/`; raw outputs in `data/`.

## 4. Results

### 4.1 The inequality, re-derived

For `M > 0`: `n_min = ceil(M/C) - 1`; for `M = 0`: `n_min = 0`. Edge cases (all exact, `src/check-bound.mjs`):

| case | value |
|---|---|
| `M = 0`, `C = 30` | 0 |
| `M = C = 30` | 0 (no refill imposed) |
| `M = 31`, `C = 30` | 1 |
| `M = (n+1)C`, `n = 0..5` | `n` |
| `M = (n+1)C + 1`, `n = 0..5` | `n+1` |
| `C = 1`, `M = 7` | 6 |
| `M = 40/3`, `C = 10/7` | 9 |

A refinement: a dip can add at most `C - r` when the residual is `r`, so with known residuals
`M <= (n+1)C - sum(r_i)`. The bound is tight: the writer can empty the pen exactly at each refill, and
the exhaustive program attains `n_min` for every pair tested. Positions with exactly one addition:
`p in [max(0, M-C), min(M, C)]` in cumulative deposit (segment 1 needs `p <= C`, segment 2 needs
`M - p <= C`). For `M = 40`, `C = 30`: `[10, 30]`, 21 integer positions. If `M <= C` the whole
`[0, M]` is possible; if `M > 2C` the window is empty, as the bound requires two additions.

### 4.2 Agreement with the source's numbers

| item | source | mine | verdict |
|---|---|---|---|
| `bound` at `(0,1),(30,30),(31,30),(60,30),(61,30),(40,60)` | `0,0,1,1,2,0` | `0,0,1,1,2,0` | agree |
| single-refill window, `M=40`, `C=30` | `[10,30]` | `[10,30]` | agree |
| sensitivities `e = 0,10,14,15,20 %` | `1,1,1,0,0` | `1,1,1,0,0` | agree |
| forcing threshold, equal errors | `e < 1/7` | first zero at `e = 0.142858` on a `10^-6` grid (`1/7 = 0.1428571...`) | agree |
| exhaustive pairs / windows (`C=1..30`, `M=1..3C+2`) | `1455 / 465` | `1455 / 465` (`sourceRanges`) | agree |
| their `bounds.js` executed unchanged | `PASS: 1455 ... 465 ...` and the five sensitivities | reproduced verbatim | agree |

My verification is wider than theirs: 7 500 pairs (`C = 1..60`, `M = 0..4C+2`) with 0 mismatches against the
dynamic program, and 2 460 window cases (`C = 1..40`, `M = 1..3C`) with 0 mismatches. No disagreement was found.

### 4.3 Extension (a): variable speed

The inequality involves only the total deposit `M`, so no speed profile can change it. What speed changes
is the distance location of the window: with cumulative deposit `D(s) = int_0^s q(v) du`, the ink window
`[M-C, C]` maps to `[D^-1(M-C), D^-1(C)]`. On a 20 mm stroke (`q0 = 0.00808026 uL/mm`, `C = 0.75 M` as in the 40:30 example):

| speed profile (mm/s) | total deposit `M` (uL) | distance window (mm) | Jensen gap `M - q(v_bar)L` |
|---|---:|---|---:|
| constant 5 | 0.161605 | `[5.000, 15.000]` | 0 |
| ramp 2 to 8 | 0.178078 | `[3.283, 13.253]` | 0.016472 |
| piecewise 2 then 8 | 0.221256 | `[3.449, 10.914]` | 0.059651 |
| sinusoid 1 to 9 | 0.232342 | `[9.228, 15.935]` | 0.070737 |

All four profiles have the same distance-average speed, 5 mm/s, yet deposits differ by +10.2 %, +36.9 %
and +43.8 % from the constant case. Because `q` is convex in `v`, `M >= q(v_bar) L` (Jensen), with equality only
at constant speed: estimating `M` from an average speed under-counts deposit and can miss a forced refill.
If only a maximum speed is known, `M >= q(v_max) L`: 0.121816 uL for `v_max = 8`, 0.114447 uL for 9.

### 4.4 Extension (b): evaporation, conserved mass

- **Volume form survives.** Total volume entering is at most `(n+1)C`; volume leaving is deposit + evaporation +
  ink left, so `M_v <= (n+1)C`. In 10 000 random trajectories (random cuts, refills, evaporation up to 0.5 per
  volume deposited): 0 volume violations, 0 bookkeeping failures.
- **Localization shrinks.** For `M = 40`, `C = 30` and evaporation 0.2 per unit deposited, the feasible refill
  positions are `[15, 25]` (simulated) instead of `[10, 30]`: the pen runs dry sooner, with
  `p <= C/(1+eps) = 25` and `p >= M - C/(1+eps) = 15`. In general the window is
  `[max(0, M-C+E2), min(M, C-E1)]` for evaporated volumes `E1` before and `E2` after the addition.
- **Mass.** Pigment is conserved: `M_p <= P0 + n c0 C` because each dip adds `c0 (C-V) <= c0 C`. If the initial
  charge is a fresh dip, `P0 <= c0 C` and `M_p <= (n+1) c0 C`. A fully evaporated charge deposits exactly
  `c0 C` pigment (10 volume carrying 30 with `C = 30`, `c0 = 1`) with no refill: equality.
- **Caveat (refinement, not contradiction).** With `C = 30`, `c0 = 1`: dip (P = 30), evaporate 20, dip again
  (P = 50). A following stroke deposits all 50 pigment with no addition during it. The naive mass bound
  `(n+1)c0C = 30` is violated, while `60` counting both charges holds; the volume bound `30 <= 30` holds and says
  nothing. Mass accounting is only safe if every dip is counted, or if `P0` is measured: "one initial charge"
  is not `c0 C` after pre-concentration.

### 4.5 Extension (c): dipped pen with a meniscus

`BORNE.md` counts the exterior ink in the capacity. The checks confirm this is necessary: with interior
`C_int = 30` and meniscus `m = 10`, a pen can deposit 40 without any refill, so the interior-only bound
falsely forces a refill for every `M` in `(30, 40]`. With `C_tot = C_int + m`:

- one-refill window grid: 450 cases (`C_int in {10,20,30}`, `m in {0,5,10}`, `M <= 2 C_tot`), 0 mismatches with
  `[max(0, M-C_tot), min(M, C_tot)]`;
- replenished vs not, `M = 75`, one addition, `C_int = 30`, `m = 10`: feasible if each dip refills the meniscus
  (window `[35, 40]`), infeasible if it does not (`40 + 30 = 70 < 75`);
- localization: the meniscus is deposited first. With `m = 10` drained over the first 2 mm and the interior at
  1/mm, `M = 45`, `C_tot = 40` gives an ink window `[5, 40]` and a distance window `[1, 32]` mm, against
  `[5, 40]` mm under the uniform-deposit assumption.

### 4.6 Controls

- The same dynamic program against the wrong formula `ceil(M/C)` gives 630 mismatches over 650 pairs: the test
  has power.
- Constant-speed limit reproduces the uniform window; zero evaporation and zero meniscus reproduce the base case.
- Two additions outside the single-refill window suffice: segments `8, 24, 8` with `C = 30`, total 40, refills after
  8 and 32 units. The one-addition hypothesis is essential for localization.

## 5. Limitations

- The bound is necessary, not sufficient: a real refill can happen even if the condition fails (small additions).
- It gives no probability, no writer intention and, without the single-addition hypothesis, no location.
- Pixel greyness is neither volume nor mass; no `M` or `C` has been measured on the Voynich, and the study 161
  measurements concern neither.
- The extensions are model-level: quasi-static demand law, no pressure or tip-evolution dynamics, meniscus as a
  fixed reservoir, evaporation linear in deposit. The mass statement depends on the dip accounting discussed above.

## 6. Next test

A bench test with a real nib on a microbalance: weigh the pen full, empty and after each dip to measure
`C_int` and `m` separately, deposit a known stroke on a weighed substrate to measure `M`, and repeat with an
evaporating ink to test whether `C_tot = C_int + m` and the pre-concentration caveat are realized. For the
manuscript itself, the missing input is an imaging method calibrated to ink mass, which does not exist yet.

## Reproduction

```sh
# from the package root
(cd src/x2 && node check-bound.mjs > ../../data/x2/x2-bound-results.json)  # C1-C4, edge cases, controls
(cd src/x2 && node run-all.mjs     > ../../data/x2/x2-extensions.json)     # extensions a, b, c
```

The source `bounds.js` was executed unchanged in a checkout of the host repository
at the commit above; its output is quoted in section 4.2. The reference files are
not redistributed here. Their hashes in the host tree:

```
d4549b8a1507e7b97a560b76f9898916344903f66698311db9acb735ec35045d  BORNE.md
fa17f849609669299fb286d078e798574e0cc8d7aff4912dfd34c99d59014137  bounds.js
b43e13256f92441861969df8761e6450762922b88f55a4335165b9876c4441af  cases.csv
0ec82b8dcf91d24e7eefb682c8bca9835848a4ec2499bef234ae47920320d857  check.js
8d7ac72a82cff28dc61b614c049f123bd432c1c4679a0bf88799f32a65875823  deposit.png
cc931937a2b33aed101bf3e6eaee147e5272bd5df41a2f38405b66316d33cab2  ink.js
04f80c4f96e12363487466379f0cd0873dc04c25ad3a1a82a640ea404e7bce56  METHODS.md
34ac765f46a1aaa8941bbd793c2e697199eb5128c6561b9ff5b0ab6fcf1c8d39  profile.csv
baaaf72dd3a6014114eb5cf390b482d2aeb86702828e067527e8e98711ed1074  QUESTIONS.md
b941227a90965d67385719c9d626d2f5ee845be966fe057ba60237ce131d172c  README.md
```
