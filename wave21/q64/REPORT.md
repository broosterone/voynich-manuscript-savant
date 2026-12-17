# Q64 - Resource scaling after calibration: larger lexicons, other languages, abbreviation models, bigger budgets

Workstream Q64, wave 21, Voynich assault, 2026-12-17.
Folder: `wave21/q64/`. Pre-registration: `PRE-REGISTRATION.md`
(sha256 `c7b3cd4f...fe63e1`), written before any new condition was run.
No word of the Voynich manuscript is assigned a meaning.

## Question (source)

Codex repo `docs/PISTES.md`, "Autres pistes non épuisées" (line 153, copy in
`src/PISTES.md`, sha256 `30f5064a...83563`):

> Lexiques historiques plus larges, autres langues, modèles adaptés aux
> abréviations et budgets de recherche plus importants, après calibration
> appropriée.

= larger historical lexicons, other languages, abbreviation-adapted models
and bigger search budgets, after proper calibration. This is a resource-scaling
wish-list conditioned on a working calibration, not a single statistic.

## Prior state (what wave2/c2-solver established)

The only calibration we own is C2: an unsupervised solver (BPE atoms + hard EM
letter mapping scored by a character 5-gram Latin LM) had to recover the Latin
plaintext of a Naibbe-encrypted Gellius text, with a held-out split of 194
lines / 7,017 tokens / 10,650 letters. It failed: token accuracy 0.0355,
character accuracy 0.2278, against 0.60 / 0.80.

C2's diagnosis: segmentation is not the main bottleneck (BPE vs true glyph
boundaries F1 = 0.716); the homophonic mapping is (true segmentation + the
same EM reaches 0.052 token accuracy; the marginal-frequency control reaches
0.021). The Naibbe control has 23 letters and a median of 18 distinct glyph
strings per letter (409 total; computed here from `wave1/c1-naibbe` tables).

## Design

All conditions reuse the same held-out split, seed 20261216 and solver code
(read-only from `wave2/c2-solver/src/solver.py`), and differ only in the
resource that Q64 names:

| ID | merges / restarts / rounds | LM | Resource tested |
|---|---|---|---|
| R1 | 300 / 3 / 5 | Cicero (12,280 words) | replication of the published negative |
| R2 | 300 / 8 / 12 | Cicero | bigger search budget (6.4x EM rounds) |
| R3 | 300 / 3 / 5 | ORACLE (trained on the held-out plaintext) | perfect in-domain lexicon |
| R4 | 300 / 8 / 12 | ORACLE | perfect lexicon + big budget |
| R5 | 600 / 3 / 5 | Cicero | larger atom inventory (bigger effective glyph search space) |

Success criteria are unchanged from C2: POSITIVE only if token accuracy
>= 0.60 AND character accuracy >= 0.80. The ORACLE LM is a diagnostic upper
bound on lexicon quality, never a fair decipherment.

A power control P1 was pre-registered to check that the metric can reach the
bar at all: same BPE segmentation, but each atom receives the majority true
letter over its character span (true Naibbe glyph split, tables from
`wave1/c1-naibbe`; the same logic as c2 `diagnose.py`). It uses ground truth
and is a control, not a solver.

## Results

Held-out split, identical metrics and evaluator as C2:

| ID | token acc | char acc | LM score | atoms |
|---|---|---|---|---|
| R1 replicate | 0.0355 | 0.2278 | -30,580 | 315 |
| R2 big budget | **0.0620** | 0.2382 | -30,423 | 315 |
| R3 oracle LM | 0.0215 | 0.2306 | -29,543 | 315 |
| R4 oracle + big | 0.0537 | 0.2397 | -29,248 | 315 |
| R5 merges 600 | 0.0168 | 0.2286 | -27,171 | 612 |
| P1 oracle mapping (control) | **0.7111** | 0.7825 | - | 315 |

R1 reproduces the published C2 metrics exactly (0.035485, 0.227793), so the
pipeline is deterministic.

## Reading against the pre-registered decision table

- **R2 and R5 are negative, and R3 and R4 are negative.** By the pre-registered
  rule, neither bigger budgets nor a perfect lexicon overcome the bottleneck.
  Q64's listed text-side resources do not close the calibration.
- The best condition (R2, 6.4x budget) improves token accuracy from 0.0355 to
  0.0620 (1.75x) but remains 9.7x below the 0.60 bar. Character accuracy sits
  on a 0.228-0.240 plateau in every condition: search changes which wrong
  mapping EM settles on, not whether homophones are resolved.
- The oracle LM does **not** help: at the baseline budget it is worse than the
  small Cicero LM (0.0215 vs 0.0355), and combined with the big budget it is
  still below the plain big-budget run (0.0537 vs 0.0620). A "larger historical
  lexicon", even a perfect one, is not the limiting resource.
- A larger atom inventory hurts (R5: 0.0168).
- **LM likelihood is not a usable model-selection criterion.** Ranking by LM
  score gives the opposite of the accuracy ranking in the extremes: R5 has the
  best LM score (-27,171) and the worst accuracy, R2 the second-worst LM score
  and the best accuracy (Spearman across the five conditions: -0.5, n = 5,
  descriptive only). This is exactly why "proper calibration" cannot be
  replaced by tuning until the LM score looks good.
- **P1 power control: the token bar is attainable, the character bar is not.**
  With an oracle majority mapping under the same segmentation, token accuracy
  is 0.711 (>= 0.60) but character accuracy is 0.783 (< 0.80). The pre-registered
  char criterion of 0.80 therefore exceeds the ceiling of this pipeline even
  for a near-perfect mapping (863 atoms span two letters, which caps it). The
  token criterion is the meaningful one; the char 0.80 threshold was
  miscalibrated in C2. This does not change the C2 verdict, which fails the
  token bar by a wide margin.

## What we established instead

1. Resource scaling of the kind Q64 lists (6.4x search budget, 2x atom
   inventory, an oracle in-domain lexicon, and the combination) moves held-out
   token accuracy at most to 0.062, against a 0.60 bar; the plateau in
   character accuracy shows the mapping bottleneck is untouched.
2. The calibration pipeline has power for the token metric (oracle mapping
   0.711) but not for the char metric at 0.80 (ceiling 0.783).
3. Maximising the LM score selects worse decipherments, so "more data / a
   better LM" can make the result look better by likelihood while being worse
   in accuracy.

## What is exactly missing, and why no further progress from text alone

- **A homophony-aware mapping algorithm.** C2 already recommended the concrete
  next test: a latent-class factorisation of token bigram counts mapped onto
  Latin bigram statistics, plus simulated annealing over the atom-to-letter
  key instead of hard EM. That is an algorithmic change; no amount of lexicon
  size or compute tested here substitutes for it. The gap between P1 (0.711,
  oracle mapping) and the best solver (0.062) is mapping search, not data.
- **Abbreviation-adapted models.** No calibration corpus with abbreviations
  exists: the Naibbe control has no abbreviation mechanism. The Voynich
  abbreviation signs belong to the joint segmentation problem of Q63. Without
  a control with known plaintext and abbreviations, this clause cannot be
  calibrated and is recorded as untestable here.
- **Other languages.** For this Latin calibration the oracle LM is a
  best-possible model of the actual plaintext; no other language's LM can have
  a higher expected likelihood on the true plaintext. Since even the oracle
  fails, changing the LM's language cannot help this calibration. For the
  Voynich itself the language is unknown (B1), and a new calibration cipher
  with known plaintext in another language would be needed to test that clause;
  none exists in our data.
- **Larger historical lexicons.** The oracle LM is the upper bound of any
  lexicon for this plaintext, and it failed. Real historical lexicons are far
  weaker models of a specific plaintext than the oracle, so they cannot
  succeed where the oracle fails.

In short: from text alone we can already see that the remaining problem is
identifiability under homophonic substitution by the search algorithm, not
resource quantity. More text, a longer lexicon, another language model or a
bigger budget do not change what is identifiable; an external anchor (known
plaintext, a second copy, an independent palaeographic reading) or a
fundamentally better search is required. Applying any of this to the Voynich
manuscript is blocked by the C2 gate (C3 may only run if C2 passes).

## Controls and limitations

- P1 is an oracle control and a *lower* bound on the achievable ceiling (a
  smarter oracle mapping could score higher); it uses ground truth.
- The ORACLE LM condition is a diagnostic, not a fair solver: it is trained on
  the held-out plaintext.
- EM is non-convex; each condition used one pre-registered seed. Differences
  of 0.02-0.06 token accuracy are within plausible seed variance, but no
  conclusion depends on them: every solver condition is at least 9.7x below
  the bar.
- One calibration plaintext (Gellius), one cipher family (Naibbe), one LM
  family (character 5-gram, Witten-Bell). The negative result covers exactly
  these, as the pre-registration states; it is not a claim that no decipherment
  method can work.
- The pre-registered char 0.80 criterion turned out to be above the pipeline
  ceiling; the token criterion carries the verdict.

## French abstract

Q64 demande des lexiques historiques plus larges, d'autres langues, des
modèles adaptés aux abréviations et des budgets de recherche plus importants,
après calibration. Sur l'étalonnage Naibbe déjà négatif de C2, cinq conditions
pré-enregistrées ont été exécutées: budget 6,4 fois plus grand, lexique oracle
entraîné sur le texte tenu à l'écart, les deux combinés, et un inventaire
d'atomes deux fois plus grand. Aucune ne dépasse 0,062 d'exactitude de jetons
(seuil 0,60); l'exactitude de caractères plafonne entre 0,228 et 0,240. Un
contrôle de puissance avec un mappage oracle atteint 0,711 pour les jetons mais
0,783 pour les caractères, sous le seuil de 0,80: la barre des caractères était
mal calibrée, celle des jetons est atteignable. Le score de vraisemblance du
modèle de langue n'est pas corrélé positivement à l'exactitude. Conclusion:
les ressources listées ne suffisent pas; il manque un algorithme qui traite
l'homophonie, pas plus de données ni de calcul. Les abréviations n'ont aucun
corpus d'étalonnage et restent hors de portée.

## Reproduce

All commands run from `wave2/c2-solver` with outputs in `wave21/q64/data`:

```
python3 src/solver.py --cipher data/eval_cipher.txt --lm-text data/latin_lm.txt \
  --outdir ../../wave21/q64/data/R1 --truth data/eval_truth.txt \
  --truth-tokens data/eval_truth_tokens.json --merges 300 --restarts 3 --rounds 5 --seed 20261216
# R2: --restarts 8 --rounds 12
# R3: --lm-text wave21/q64/data/oracle_lm.txt (copy of data/eval_truth.txt)
# R4: oracle + 8/12
# R5: --merges 600
python3 wave21/q64/src/p1_power_control.py   # from the project root
```

## Files

- `PRE-REGISTRATION.md` - fixed before the runs.
- `src/PISTES.md` - Codex source line (downloaded).
- `src/p1_power_control.py` - power control.
- `data/R1..R5/metrics.json`, `data/R*.log`, `data/oracle_lm.txt`,
  `data/P1_power_control.json`.
