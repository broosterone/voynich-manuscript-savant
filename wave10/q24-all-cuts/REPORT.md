# Q24 all cuts at f56r - REPORT

Workstream **Q24 all cuts**, wave 10, Voynich assault, 2026-12-16. Code `src/q24.mjs`, outputs `data/`. No word is assigned a meaning.

**Résumé (français).** Q24 demandait de contrôler la compatibilité de toutes les coupures à f56r en comptant chaque signe une fois. Avec une coupure unique par mot (convention de l'étude 139), aucune affectation complète n'existe: la contradiction annoncée est confirmée. En autorisant des coupures indépendantes par liaison sans réutiliser un signe, une affectation unique existe (7 signes inutilisés), mais un quart à un tiers des permutations des mêmes mots en produisent aussi une: ce succès n'a aucune valeur probante. Les modèles à couverture exacte et à unité centrée échouent. Les raccords isolés de f56r ne composent donc pas un geste de copie démontrable.

## 1. Question

Q24 from `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md` (source `docs/PISTES.md`, "Après l'étude 139", 2026-12-15, repo state open):

> S139: control the compatibility of all cuts at f56r, counting each sign exactly once.

The S139 context (French original): at f56r one can make three isolated joins work, but their cuts contradict each other; a fifth imitation idea places each blank at the centre of a unit; "il faut alors contrôler la compatibilité de toutes les coupures, en comptant chaque signe une fois".

## 2. Source of the question

Fetched 2026-12-16 from `alxbouchard/voynich-research` (main): `docs/PISTES.md`, `research/2026-12-15-atelier-de-copie/RAPPORT.md`, `PROTOCOLE.md`, `GESTES.md`, `blancs139.py`, `resultats/bords_possibles.csv`. The exact case is the row

`IT,1,f56r.1,8,f56r.2,4,chor chy chy,kor chy chykey choty,1 2 1`

whose last column gives the number of working cut pairs per join when each join is considered in isolation.

## 3. Data

- `tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA-) and `IT2a-n.txt` (EVA-T), read-only; the f56r section is copied to `data/f56r-ZL.ivtff.txt` and `data/f56r-IT.ivtff.txt`.
- Cleaning: `<%>` and `<$>` removed, `[x:y]` replaced by its first alternative, `.` separates words. Words containing `@ ? <-> , ! *` are *unclean*; any window containing one is skipped. Commas are within-word markers in ZL (`qot,chor` = IT `qotchor`).
- **Primary window:** IT f56r.1 words 8-10 `chor chy chy` above f56r.2 words 4-7 `kor chy chykey choty`, direction **R** - the direction of the S139 diagnostic ("dans l'autre sens d'assemblage": top = prefix of the right lower word + suffix of the left one).
- **Edition control:** ZL segments the same passage differently (`chorchy`, `korchy` are single words); the whole page is scanned in ZL as well.

## 4. Method

**Directions.** R: top = prefix(right) + suffix(left); L (the direction in which the S139 *gesture* itself is recoverable): top = prefix(left) + suffix(right).

**Models** (formal definitions in `PRE-REGISTRATION.md`; each cut is a split into two non-empty pieces):

| id | rule |
|---|---|
| R1 | one cut per lower word, shared by both adjacent joins (S139 convention; each sign counted exactly once by construction) |
| R2 | independent cuts per join; per word, largest prefix + largest suffix used <= word length (no sign used twice; signs may stay unused) |
| R2e | R2 with exact consumption of the two interior words |
| R4 | R2 with equal prefix and suffix lengths (blank at the centre of a unit) |
| STRICT | the same checks with only the mechanical split of S139 |

All assignments are enumerated exhaustively. Controls: S139 fabricated example (positive in L, opposite witness in R), a mirrored fabricated example (positive in R), an independent DP re-implementation of R1 (8,000 random comparisons), 9,999-permutation nulls plus exact permutation nulls (24 lower and 3 upper distinct permutations), and a scan of all 17 adjacent line pairs of f56r in each edition with a 199-permutation null. Thresholds and decision rules were fixed in `PRE-REGISTRATION.md` (with one direction-naming amendment recorded before any compatibility result).

## 5. Results

### 5.1 Primary window (IT f56r.1-2, direction R)

| model | complete assignments | min unused signs | null rate, lower shuffled (MC / exact) | null rate, upper shuffled (MC / exact) |
|---|---:|---:|---|---|
| R1 | **0** | - | 0/9999 / 0/24 | 0/9999 / 0/3 |
| R2 | **1** | 7 | 2506/9999 = 25.07% / 6/24 = 25% | 3338/9999 = 33.39% / 1/3 = 33.3% |
| R2e | **0** | - | 0/9999 / 0/24 | 0/9999 / 0/3 |
| R4 | **0** | - | 0/9999 / 0/24 | 0/9999 / 0/3 |
| STRICT (all models) | **0** | - | - | - |

Direction L: every model gives 0.

The unique R2 witness is `k|or + ch|y ; ch|y + ch|ykey ; chyke|y + ch|oty`. Word `chy` is cut once (`ch|y`) and serves as prefix in join 1 and suffix in join 2; word `chykey` is cut twice (`ch|ykey` for join 2, `chyke|y` for join 3), which R1 forbids and R2 accepts because 2 + 1 <= 6. The isolated join counts computed by our code are 1, 2, 1 - identical to the repo's `bords_possibles` row.

**Length budget (explains R2e = 0):** the three top words total 9 signs; exact consumption of the interior words would need 3 + 6 = 9 signs there plus at least one on each outer word = 11 > 9.

### 5.2 Page scan

378 clean 3/4-word window pairs tested (IT 133 per direction, ZL 56 per direction, both directions), 17 adjacent pairs per edition. Complete assignments: IT R2 = 1 (the primary window only), IT R1 = R2e = R4 = 0, ZL all models = 0. Under the S139-style null that shuffles both lines, the mean number of R2 windows per page is 0.06 and the primary window has a raw p = 0.035 - not significant after Bonferroni over the 378 windows tested (or even over the 133 IT windows). Under the pre-registered one-line nulls the same window is at 25% (lower) / 33% (upper).

### 5.3 Controls

- S139 example `kchedy kary okeey qokar shy` -> `kedy okary qokeey shar`: in L, R1-strict = 1 (slack 0) and R2 = 1; in R, 0. Passed.
- Mirrored example `kchary keey okar qoky`: in R, R1-strict = 1 and R2 = 1. Passed.
- R1 product enumeration vs independent DP: 8,000/8,000 comparisons agree.
- Exact and Monte Carlo nulls agree (6/24 vs 25.07%, 1/3 vs 33.39%).

## 6. Interpretation

Q24 is answered. At f56r.1-2 the contradiction is real for the single-cut convention: R1 has no assignment, exactly as S139 states. But it is not a sign-level contradiction: allowing one independent cut per join while counting each sign at most once gives exactly one complete assignment. That assignment is nevertheless unremarkable - the same words rearranged produce one in a quarter to a third of cases - so it carries no evidence for the copy gesture. Exact sign counting and the centred-unit reading fail. The ZL segmentation gives no comparable window and no hit anywhere on f56r. In short: the three isolated joins of f56r do not compose into a demonstrable gesture under any counting rule.

## 7. Limitations

- One page, one primary window; the scan adds context but no statistical power (short words, many unclean groups).
- Transcription-dependent: IT vs ZL segmentation changes the window; words with markup are skipped rather than resolved.
- R2 is permissive by construction and its null is high because `ch`, `y`, `or` are frequent pieces; the one-line and both-line null conventions disagree on the nominal p (0.25 vs 0.035) but agree on non-significance.
- R4 is one interpretation of "blank at the centre of a unit" (equal halves); other readings are possible.
- No claim about the language or the meaning of any word.

## 8. Next test

Run the same exhaustive solver on all S139 border-compatible candidates (`bords_possibles.csv`, 60 rows), with the one-line shuffle null pre-registered and a shared Bonferroni; a copy gesture would need a minimal-slack assignment that beats the null. Second, extend the R2 model to arbitrary unit boundaries (pieces not restricted to whole-word ends) to cover the dictation reading where a space falls inside the copied unit.

## Files

`PRE-REGISTRATION.md` (with Amendment 1), `src/q24.mjs`, `data/f56r-IT.ivtff.txt`, `data/f56r-ZL.ivtff.txt`, `data/controls.json`, `data/primary.json`, `data/scan.csv`, `data/scan_hits.csv`.
