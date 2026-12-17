# Q27 candidate rows - REPORT

Workstream **Q27 candidate rows**, wave 11, Voynich assault, 2026-12-16.
Folder: `wave11/q27-candidate-rows/`. Pre-registration: `PRE-REGISTRATION.md` (written
before any outcome statistic was computed). Code in `src/`, raw outputs in `data/`.

**Headline:** the lossy-generator table leaves several rows for one form in 31.1% of
occurrences, but the MAP row is the only defensible choice *inside* the table's own model
(90.9% recovery in simulation, well calibrated) and has **no external validity as a row
selector**: on the independent ZL space reading, when rows compete the MAP row is
significantly *worse* than a uniformly random candidate row (37.7% vs 60.4% of separators,
p = 0.0003), while some candidate row's boundary captures 96.2% of separators. Internal
heuristics (attestation, split-first) do not repair this. Recurrence across forms known to
share a row raises recovery by 7 points, but that grouping is exactly what is missing.

## Résumé (français)

Question : la table du générateur avec perte peut produire une même forme par plusieurs
rangées ; comment choisir la bonne ? Source : étude 136 du projet `alxbouchard/voynich-research`
(`docs/PISTES.md`, « Après l'étude 136 »). Données : IT2a-n (EVA-T) pour reconstruire la loi
GenB exacte, ZL3b-n (EVA-) pour un jugement indépendant sur les espaces. Méthode :
pré-enregistrement des seuils avant tout résultat ; recensement de l'ambiguïté ; simulation
à vérité connue (MAP, découpage d'abord, attestation, aléatoire, oracle) ; test externe des
séparateurs ZL aux frontières de rangée ; mise en commun par récurrence. Résultats :
31,1 % des occurrences ont plusieurs rangées candidates ; sous la loi, le MAP retrouve la
bonne rangée dans 90,9 % des cas ambigus, avec une calibration correcte, et aucune règle ne
le dépasse ; mais quand plusieurs rangées sont candidates, la rangée MAP place les
séparateurs ZL bien moins souvent qu'une rangée tirée au hasard (20/53 contre 32/53 en
moyenne, p = 0,0003), alors qu'une frontière d'une rangée candidate quelconque en capte
51/53. Limites : 53 séparateurs seulement pour ce test, et les virgules sont des espaces
incertains ; le critère externe valide une segmentation, pas une signification. Prochain
test : prédire la rangée par le contexte des mots voisins, puis valider hors échantillon
sur ZL sans régler le seuil sur ces mêmes cas.

## 1. Question and source

Q27 from `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md` (source `docs/PISTES.md`,
"Après l'étude 136", 2026-12-15, repo state open):

> S136: a table can leave several candidate rows for one form; how can the right row be chosen?

Study 136 (`research/2026-12-15-deux-lectures/RAPPORT.md`) tested whether one EVA group can
come from two successive readings of the lossy-generator table (GenB). It found that even a
unique cut can leave the choice of rows (135 of its 208 single-cut forms) and that two
readings barely predict the other transcription's spaces better than the middle cut. The
PISTES note adds that attributing a concept to a row would require checking its recurrence
"where the same thing is designated". Q27 asks for the selection principle itself.

## 2. Data

| file | source | role |
|---|---|---|
| `data/IT2a-n.txt` | shared `tmp/voynich-2026-12-16/IT2a-n.txt` (EVA-T) | builds the GenB law (same corpus as study 136) |
| `data/ZL3b-n.txt` | shared `tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA-) | independent space judgement (Part C) |
| `data/sub4_decomposition.json` | upstream `analysis/slot4_decomposition.json` at b07cd8d | S4 sub-slot counts |

The upstream code (`slot_analysis.py`, `parse_ivtff.py`, `synthetic_generator.py`,
`table136.py`) was used as a specification only and re-implemented in `src/`.

## 3. Reconstruction of the table

A row is `(S1,S2,S3,S5)`; a form is `S1+S2+S3+x+y+z+S5` with `x,y,z` from the S4 sub-slot
distributions (`d` when empty); a path has weight `n(row)*n(x)*n(y)*n(z)`.

Rebuilt from IT with the upstream word regex and parser rules, the law reproduces the
published study-136 asserts exactly: **879 rows, 29,973 admissible tokens, 51,068 distinct
forms, 52,740 paths**, total weight `29973*29420^3`. Two additional checks: brute-force
enumeration agrees with the indexed candidate lists on all 51,068 forms (0 mismatches), and
200,000 sampler draws match the exact probabilities of the 100 most probable forms
(max absolute difference 0.00036 against a maximum binomial SE of 0.00019).

The S4 inventory covers 98.2% of tokens: 553 of the 29,973 regex-admissible IT tokens
(1.8%) have S4 content outside `sub4a/b/c` and cannot be produced by the reconstructed law;
they are excluded from the law analyses and this is a property of the table, not of the text.

## 4. Method

All thresholds were fixed in `PRE-REGISTRATION.md`; the summary here is not a substitute
for it. Four parts:

- **A. Census** of the row posterior over the admissible IT corpus.
- **B. Simulation with known truth** from the exact law: compare MAP, split-first (SPLIT),
  attestation (ATTEST), random row and oracle; repeat with rows drawn uniformly to test
  prior misspecification.
- **C. External criterion:** on IT/ZL lines with identical character sequences, test whether
  internal ZL separators (dots and commas) fall on the MAP row's internal boundaries
  (`cut1 = len(S1+S2+S3)`, `cut2 = len(w)-len(S5)`). Baselines: matched uniform positions,
  uniform random candidate row, and the union over all candidate rows (ANY).
- **D. Recurrence:** pool two surface forms generated by the same row and measure whether
  the shared-row posterior recovers the row better than the first form alone.

## 5. Results

### 5.1 Part A - the ambiguity is real but the posterior is usually peaked

| quantity | value |
|---|---:|
| admissible occurrences | 29,420 |
| occurrences with >1 candidate row | 9,155 (**31.12%**) |
| types with >1 candidate row | 375 / 2,790 (13.44%) |
| occurrence-weighted mean MAP share | 0.9798 |
| occurrence-weighted mean effective rows (2^entropy) | 1.068 |
| occurrences with MAP share >= 0.9 | 94.35% |
| MAP ties | 0 |

The pre-registered prediction P1 (>= 20% multi-row) is confirmed. Most ambiguity is a thin
tail of low-probability rows. Our analogue of study 136's "unique cut, several rows" is
40 of 5,980 single-two-reading-cut forms; this is a different population from their 208
and is not comparable numerically.

### 5.2 Part B - inside the table's model, MAP is optimal and calibrated

3,835 ambiguous draws (law prior) out of 20,000:

| rule | accuracy | 95% CI |
|---|---:|---|
| MAP | **0.9087** | [0.8992, 0.9174] |
| SPLIT | 0.9087 | [0.8992, 0.9174] |
| ATTEST | 0.8960 | [0.8859, 0.9052] |
| RANDOM | 0.4900 | [0.4742, 0.5058] |
| ORACLE | 1.0000 | [0.9990, 1.0000] |

No rule beats MAP: ATTEST is 1.3 points *worse* (McNemar 58 vs 9 discordant, p = 6.8e-10);
SPLIT is identical to MAP on every draw. MAP calibration is adequate: for posterior buckets
0.4-0.6, 0.6-0.8, 0.8-1.0 the accuracies are 0.552, 0.681, 0.966 against mean MAP shares
0.567, 0.700, 0.965 (172, 523, 3,140 cases).

With rows drawn **uniformly** instead of by their corpus counts (2,232 ambiguous draws), MAP
drops to 0.551, ATTEST to 0.548, RANDOM to 0.521, and the posterior is badly miscalibrated
(0.8-1.0 bucket: accuracy 0.583 at mean share 0.920). So the posterior's value depends on
the table's row prior being the right one - and there is no independent reason it is.

### 5.3 Part C - the external space criterion: boundaries are real, MAP selection is not

Evaluation set: 16,055 IT tokens on exactly matching IT/ZL lines, 296 internal ZL
separators (38 dots, 258 commas).

| set | seps | MAP hits | matched uniform | random candidate row | ANY candidate |
|---|---:|---:|---:|---:|---:|
| all tokens | 296 | 170 (57.4%) | 134.8 (45.6%) | 182.0 (61.6%) | 201 (67.9%) |
| single-row tokens | 243 | 150 (61.7%) | 114.2 (47.0%) | 150.0 | 150 (61.7%) |
| multi-row tokens (C2) | 53 | 20 (37.7%) | 20.6 (38.8%) | 32.0 (60.4%) | 51 (96.2%) |

- **The boundary model has external validity.** Where the row is unambiguous, its slot
  boundaries capture ZL separators at 61.7% against 47.0% for matched uniform positions
  (permutation p = 0.0001). Dots are stronger than commas (26/33 vs 124/210).
- **The literal C1 decision is met** (57.4% >= 50%, +12.6 points over uniform, p = 0.0001),
  **but the pre-registered random-row control does better** (61.6%). The effect therefore
  comes from the boundary structure shared by candidate rows, not from the MAP choice.
- **The C2 result is a significant negative for MAP.** Among multi-row tokens, MAP captures
  20/53 separators while a uniformly random candidate row averages 32/53; MAP is worse with
  p = 0.0003 (9,999 permutations). Cut1 alone: 10 hits vs 26 expected from random rows.
  ANY captures 51/53: the candidate set almost always contains a matching row, but MAP does
  not find it.
- Exploratory (not pre-registered) row rules on the same 53 separators: ATTEST 19,
  SPLIT 20, MAP 20, random-row expectation 32, ANY 51. None of the internal rules helps.
- Breakdown of the 52 multi-row cases: 8 MAP rows have no internal boundary at all (short
  words); for length 6, MAP hits only 3 of 18. The sample is small and the pattern is not
  homogeneous across lengths.

### 5.4 Part D - recurrence helps only with an oracle grouping

Two independent S4 triples from one row, 39,187 cases where the first form alone is
ambiguous:

| rule | accuracy |
|---|---:|
| SINGLE (MAP of first form) | 0.9092 |
| POOLED (shared row, both forms) | **0.9798** |
| ORACLE | 1.0 |

Gain +7.06 points, McNemar 501 vs 3,269 discordant, p < 1e-300. This is the quantitative
version of the PISTES "recurrence where the same thing is designated": pooling helps a lot -
**provided the two forms are known to share a row**. In the manuscript that grouping is
exactly what the row would supply, so the result is circular for decipherment.

## 6. Answer to Q27

There is no available internal criterion that chooses the right row. Under the table's own
law the MAP row is the Bayes-optimal single choice (Part B) and is well calibrated, but this
optimality is only as good as the table's prior, and against the one independent reading
available (ZL spaces) the MAP row is not better - it is *worse* than picking a candidate row
at random when several rows compete (Part C). The candidate set is nearly always rich
enough to contain a row whose boundary matches the external reading (96%), so the problem
is not coverage but selection. Attestation and split-first do not help (Parts B, C).

The only mechanism that measurably improves row recovery is recurrence across forms that
share a row (+7 points, Part D), but it requires knowing the grouping in advance: it is a
useful test *if* a concept-based grouping can be established independently, not a way to
establish it. For now the honest output for an ambiguous form is the full row posterior
with an abstention when it is flat, and the statement that any single row is unverified.

## 7. Limitations

- The ZL test of row choice rests on 53 separators in 52 tokens; its 95% uncertainty is
  wide even where the permutation p is small. Dots (38) and commas (258 overall) are
  different kinds of evidence: a comma is an uncertain space, not a confirmed one.
- A ZL separator may mark a two-reading junction (the object of study 136) rather than a
  slot boundary; the test asks only whether row boundaries predict separators.
- The law is the upstream GenB fit to IT; its row prior is not independently justified, and
  1.8% of IT tokens fall outside its S4 inventory.
- Uniform random candidate row is a control, not a proposed method: its success shows the
  external signal is not aligned with the posterior, not that randomness is a good rule.
- No claim is made about meaning; a boundary match is a segmentation fact only.

## 8. Next test

Pre-register a context-based row predictor: estimate, from IT alone, the slot-transition
likelihoods between a word and its neighbours (`S1->S2`, `S3->S5`), choose the row that
maximises the context likelihood, and validate it on the same ZL separator criterion with
the threshold fixed in advance and the evaluation tokens disjoint from any token used to
estimate the transitions. A second, stronger test would use a genuinely independent
grouping - a repeated label attached to the same drawing - to see whether recurrence
(Part D) can be triggered without circularity.

## 9. Reproduction

```
cd wave11/q27-candidate-rows
python3 src/build_law.py      # reconstructs and verifies the law -> data/law.json.gz
python3 src/controls.py      # brute force + sampler -> data/controls.json
python3 src/part_a.py        # census -> data/part_a_census.json
python3 src/part_b.py        # simulation -> data/part_b_simulation.json
python3 src/part_c.py        # ZL test -> data/part_c_zl.json, data/part_c_tokens.csv
python3 src/part_c_extra.py  # exploratory row rules -> data/part_c_extra.json
python3 src/part_d.py        # recurrence -> data/part_d_recurrence.json
```

Seeds: 20261216 everywhere. Data files are the shared read-only transcriptions, copied
unchanged.

## 10. Deviations from the pre-registration

- The evaluation set is 16,055 tokens and 296 separators (registered: 16,054 and 296);
  one token differs after a bracket-flag detail in the cleaner. No threshold or outcome
  depends on it.
- The random-row permutation p-values, the single-row/multi-row decomposition, the
  four-boundary variant and the ATTEST/SPLIT comparison in Part C are reported in addition
  to the pre-registered outcomes; the last is explicitly exploratory. No pre-registered
  threshold was changed.
- The pre-registered C1 decision rule is met literally, but the report does not conclude
  that MAP is supported, because the pre-registered R control contradicts that reading.
  Both facts are reported above.
