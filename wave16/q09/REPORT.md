# REPORT - Q09: which information would justify a restart?

Workstream Q09, wave 16, Voynich assault, 2026-12-16. Folder: `wave16/q09/`.
Project: Voynich assault (Beinecke MS 408). **No decipherment is claimed.**
Pre-registration: `PRE-REGISTRATION.md` (with AMENDMENT 1), written before the full run.

## Résumé (français)

**Question.** Après l'arrêt du déchiffrement (étude 154), quelle information justifierait une reprise : une glose à l'alignement démontré (A) ou un témoin qui prédit des éléments masqués sans changer les règles (B) ?
**Source.** `docs/PISTES.md` (« Après l'étude 154 ») et le bilan final de l'étude 154 du projet `alxbouchard/voynich-research`.
**Données.** `ZL3b-n.txt`, un texte latin de Gellius, et les rapports de nos vagues 2, 5, 7 et 15.
**Méthode.** Comparaison formelle de A et B, puis simulation pré-enregistrée à trois niveaux : simple alignement exhibé (L1), test corrigé sur les mêmes données (L2), prédiction sur une moitié tenue à l'écart avec table figée (L3) ; contrôle positif et deux témoins négatifs ; table de puissance exacte pour B.
**Résultats.** L1 « démontre » un alignement sur du texte sans rapport dans 100 % des 100 réplications des deux témoins négatifs, alors que L3 y reste calibré (p < 0,05 dans 0-4 %) et détecte une vraie relation (93-100 % à p ≤ 0,05). A n'est donc décisif que lorsqu'il contient une prédiction hors échantillon, c'est-à-dire lorsqu'il est un cas particulier de B. Aucun candidat existant n'atteint B.
**Limites.** Simulation jouet ; p-values à 99 permutations (granularité 0,01) ; prédictions supposées indépendantes ; audit sur rapports, sans recalcul.
**Prochain test.** Appliquer la porte d'acceptation (ensemble de prédictions pré-enregistré, clé figée, seuil binomial, leurres, abstention) au prochain lecteur candidat.

## Question

Q09, from `docs/PISTES.md` ("Après l'étude 154", repo `alxbouchard/voynich-research`):
after the decipherment stop, **which information would justify a restart - a demonstrated-alignment gloss, or a reader that predicts hidden elements without changing rules after each attempt?**

The fuller source (`research/2026-12-15-le-compte-des-lignes/BILAN_FINAL.md`) lists three kinds of reopening evidence: a related manuscript identified without using Voynich words that predicts image order and hidden details; a readable gloss with a demonstrable attachment to a sequence; or a frozen rule that recovers unknown keys on realistic examples, refuses fakes, and predicts a held-out passage.

## Source

- `docs/PISTES.md`, paragraph "Après l'étude 154" (and the earlier stop paragraph after study 101, line "Une glose datable et alignée, ou un lecteur qui récupère des clés cachées et s'abstient sur des témoins adverses").
- `research/2026-12-15-le-compte-des-lignes/RAPPORT.md` and `BILAN_FINAL.md` (local copies in `wave9/q1-open-questions/data/repo/`).
- The map entry Q09 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md` (status "partial"; related waves `wave7/e4-decisive`, `wave2/c2-solver`).

## Data

| input | role |
|---|---|
| `tmp/voynich-2026-12-16/ZL3b-n.txt` | Voynich sign stream (cleaned: letters only, 20 most frequent signs = inventory) |
| `wave2/c2-solver/data/latin_plain.txt` (Gellius) | Latin gloss, folded to the same 20-letter alphabet |
| `wave2/c2-solver/REPORT.md` | audit: our unsupervised solver |
| `wave5/c7-ciphers/REPORT.md` | audit: cipher-family profile |
| `wave7/e4-decisive/REPORT.md` | audit: decisive-test design |
| `wave15/q54/REPORT.md` | audit: HMM homophone reader |
| `wave9/q1-open-questions/data/repo/...` | Codex documents audited (S127, S146, S154, S118-S128) |

## Method

**Criterion A (gloss)**: a readable gloss has a *demonstrable attachment* to a sequence.
**Criterion B (reader)**: a *frozen rule* recovers unknown keys on realistic examples,
rejects fakes, and predicts a held-out passage.

A is operationalized at three increasing strengths, so that "demonstrated" is not left
undefined:

- **L1 (naive)**: fit the letter-to-sign mapping on all the data, exhibit the alignment,
  and compare the number of matches with that of random mappings on the same alignment.
  This is what a gloss claim typically exhibits.
- **L2 (corrected, in-sample)**: repeat the whole fitting search under permutations of the
  sign stream (the null re-runs the optimization, so the selection bias is included).
- **L3 (held-out, = B)**: fit on the first half, **freeze the mapping**, predict the second
  half; the alignment may adapt, the mapping may not.

Simulation (`src/restart_gate.py`, 100 replicates per condition, 99 permutations per
replicate, `L = 300` gloss letters, alignment slack `delta` signs; primary `delta = 30`
= 10 %, robustness `delta = 0`): a Latin gloss is aligned to (i) a real Voynich passage,
(ii) a shuffled version of it, (iii) a positive control where the gloss is genuinely
encoded by a bijective substitution plus `delta` filler signs. Thresholds P1-P5 were
fixed in the pre-registration. AMENDMENT 1 (before the full run) records the smoke-test
diagnosis that motivated the bounded slack.

The power of B was computed exactly: for `m` independent predictions with chance `p0`,
a reader of accuracy `q` scores `Bin(m, q)`; the critical value `h` is the smallest
integer with `P(Bin(m, p0) >= h) <= alpha`.

## Results

### 1. Three-level alignment test (`data/results.json`)

Match fractions are medians over 100 replicates; the random-mapping level is 1/20 = 0.05.

| setting | condition | in-sample match | held-out match | P(p_L1 < 0.01) | P(p_L2 < 0.05) | P(p_L3 < 0.05) |
|---|---|---:|---:|---:|---:|---:|
| delta = 30 (primary) | null: real Voynich | 0.318 | 0.250 | **1.00** | 0.05 | 0.04 |
| | null: shuffled | 0.320 | 0.240 | **1.00** | 0.02 | 0.00 |
| | true: substitution | 1.000 | 0.967 | 1.00 | 0.99 | **0.93** |
| delta = 0 (robustness) | null: real Voynich | 0.223 | 0.107 | **1.00** | 0.03 | 0.02 |
| | null: shuffled | 0.222 | 0.107 | **1.00** | 0.05 | 0.04 |
| | true: substitution | 1.000 | 0.993 | 1.00 | 1.00 | **1.00** |

- **P1 (pre-registered: naive L1 passes on nulls in >= 95 %) is met**: p_L1 is at its floor
  (0.005) in 100/100 replicates of both nulls, in both settings. An exhibited alignment
  with a fitted mapping is therefore satisfied by a gloss attached to unrelated text.
- **P2 and P3 are met**: L2 and L3 are calibrated (2-5 % and 0-4 % at the 0.05 level).
  Median p_L3 on the nulls is 0.44 and 0.63 (delta 30), 0.58 and 0.54 (delta 0).
- **P4 (p_L3 < 0.01 in >= 90 % of the positive control) failed (0 %) - by construction**:
  with 99 permutations the smallest attainable p is 1/100 = 0.01, so the strict threshold
  `p < 0.01` can never be reached. At the attainable level `p <= 0.01` the positive
  control passes in 92 % (delta 30) and 100 % (delta 0) of replicates. We report the
  failure as pre-registered and do not change the threshold.
- **P5 (descriptive)**: the in-sample match on the real Voynich equals the shuffled one
  (0.318 vs 0.320; 0.223 vs 0.222): the "demonstration" is explained by unigram frequency
  matching alone, with no manuscript-specific structure. The raw held-out match in the
  nulls (0.25 at delta 30) is far above 0.05 because the fitted mapping transfers frequency
  information - which is exactly why only the permutation-calibrated p, and never the raw
  held-out percentage, is a valid criterion.

### 2. Power of a frozen-rule reader (`data/results.json`, `power_table`)

Smallest number of predictions `m` reaching 80 % power (dash: no `m <= 40`):

| chance p0 | alpha | q = 0.5 | q = 0.6 | q = 0.7 | q = 0.8 | q = 0.9 |
|---|---:|---:|---:|---:|---:|---:|
| 1/2 | 0.01 | - | - | - | 27 | 14 |
| 1/2 | 0.0005 | - | - | - | - | 22 |
| 1/4 | 0.01 | 39 | 19 | 13 | 9 | 6 |
| 1/4 | 0.0005 | - | 34 | 19 | 14 | 8 |
| 1/26 | 0.01 | 8 | 4 | 4 | 3 | 3 |
| 1/26 | 0.0005 | 10 | 8 | 7 | 4 | 4 |

A binary prediction ("hidden element is X or not") needs about 27 trials even at 80 %
accuracy, and a 70 %-accurate binary reader is not demonstrable within 40 predictions.
Fine-grained predictions (1 of 26 signs) need only 4-10. This is the quantitative content
of "predicts hidden elements": the predictions must be numerous or fine-grained, and
pre-registered.

### 3. Audit of existing candidates

Verdict rule: **meets B** iff a frozen rule made held-out predictions, passed a
pre-declared threshold, rejected decoys and abstained where required.

| candidate | strongest standard met | verdict |
|---|---|---|
| C2 unsupervised Naibbe solver (wave2) | B attempted on a known cipher: held-out char accuracy 0.228, token 0.035, against pre-registered 0.80 / 0.60 | fails B |
| S127 word-order key (Codex) | B attempted: key fitted on 20 faces scores 62.94 / 52.35 / 10.34 % against announced minima 75 / 55 / 12 %, and fails on the 23 following pages | fails B |
| Q54 HMM homophone reader (wave15) | B attempted with a power gate: positive control 10.7 % exact letters against a 50 % gate; witness held-out likelihood -2.48 bits/piece, worse than a relaxed solution at -2.06 | fails B (powerless) |
| S146 crossbar height and sign choice (Codex) | A in-sample only: sign choice 3/19,999 swaps; crossbar higher in 61/72 (k) and 27/38 (t) comparisons, but overlapping lines, no held-out prediction | A only |
| S154 187-character count (Codex) | no gloss and no rule: 16/1,512 orders equal or better; rank 1,497/1,512 under v101, 1,265/1,512 under Currier; 32 other paragraphs fail | not a reading |
| S118-S128 Hebrew ranking (Codex) | B attempted: the published ranking is reproduced, but also by artificial sequences carrying no new message | fails B |
| C7 cipher families (wave5) | no family reproduces the anomaly profile (best partial match 2 of 4 criteria) | not a reading (constrains families) |
| E4 decisive tests (wave7) | design only: EIG ranking of what would move each family | not a reading (decision design) |

No candidate in either project meets B today, and none meets A beyond the in-sample level.

## Answer to Q09

**The two options are not equivalent alternatives; the second dominates the first.**

1. B implies A on its predicted elements: a frozen rule that predicts hidden elements
   produces a demonstrated alignment of its output on held-out material. A does not imply
   B: an alignment can be exhibited in-sample by fitting the mapping to the data - as our
   nulls show, with 100 % success and with the same score on a shuffled text as on the real
   one.
2. A "demonstrated alignment" is therefore decisive only at the L3 level, i.e. when it is
   already a special case of B. At L2 it is valid evidence of association but not a
   restart criterion, because it predicts nothing new; at L1 it is vacuous.
3. The information that would justify a restart is thus: **a pre-registered set of
   held-out predictions made by a frozen rule, passing a binomial threshold (table
   above), with decoy rejection and abstention**. A datable gloss with the same property
   on the glossed elements qualifies; a gloss without it does not.
4. No current candidate meets this standard (audit). What is missing is not more text
   statistics but external material: a related manuscript or datable gloss that supplies
   an independent prediction before any fitting. That cannot be manufactured from the
   text alone, which is why the question is closed here at the methodological level and
   the external branch stays open by definition.

In the vocabulary of `OPEN_QUESTIONS_MAP.md`, Q09 is now **addressed**: the criterion is
decided and operationalized, and the remaining branch requires external evidence.

## Limitations

- The simulation is a toy: one gloss corpus, a fixed 20-sign inventory, a simple
  substitution, no syntax or semantics. It demonstrates the specificity failure of
  unconstrained alignment, not the difficulty of any particular real cipher.
- L1 is one operationalization of the naive demonstration. A proponent could answer that
  "demonstrated" always meant the corrected test; our reply is that L2 is then necessary
  but still not sufficient, since only L3 predicts new data.
- With 99 permutations the p-value granularity is 0.01, which is why P4 was unattainable.
  More permutations (or a parametric null) would fix the granularity, not the conclusion.
- The power table assumes independent predictions. Real readers predict overlapping
  elements of the same passage, so the effective m is lower than the nominal one and the
  table is optimistic.
- The audit uses numbers as published in the local reports; none was recomputed here.

## Next test

Apply the acceptance gate to the next reader candidate rather than to the manuscript: a
written prediction set (elements, alternatives, chance level), a key frozen before
scoring, the binomial threshold from the table, explicit decoy witnesses and an
abstention rule. The natural first candidate is the mapped-sign-factorisation attack
announced by C2, calibrated on Naibbe with the same held-out split.

## Reproduce

```
cd wave16/q09
python3 src/restart_gate.py --out data/results.json   # ~5 min, 100 reps x 99 permutations x 3 conditions x 2 settings
```

A one-replicate smoke run (`--quick`, 1 replicate x 2 permutations, output discarded) was
used to debug the code before the full run; it motivated AMENDMENT 1. After the full run,
one code bug was fixed in the power-table helper (`min_h` returned the largest admissible
instead of the smallest threshold); the alignment results were unaffected and the power
table was recomputed from the same pre-registered formulas.

## Files

- `PRE-REGISTRATION.md` - protocol and thresholds, including AMENDMENT 1.
- `src/restart_gate.py` - alignment engine, simulation, power table.
- `data/results.json` - all per-replicate values, summaries and the power table.
- `REPORT.md` - this report.
