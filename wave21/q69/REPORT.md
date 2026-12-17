# REPORT - Q69 decisive progress

Workstream Q69, wave 21, Voynich assault, 2026-12-17. Folder: `wave21/q69/`.
Pre-registration: `PRE-REGISTRATION.md` (written before any held-out statistic of
this workstream). No word of Beinecke MS 408 is assigned a meaning anywhere.

## Résumé (français)

**Question.** Q69 (`docs/PISTES.md`, « Ce qui constituerait un progrès décisif ») :
une règle courte et stable devrait produire des lectures sur des pages non utilisées
pour la choisir, expliquer variantes et erreurs de copie, garder une grammaire
cohérente sur des passages entiers et obtenir des confirmations externes.
**Méthode.** Audit de toutes les familles de règles du projet contre les quatre
clauses, plus un test pré-enregistré de généralisation hors-page d'une grammaire de
suffixes (13 classes, blocs contigus de 50 lignes, deux sens, contrôles latin,
italien, Naibbe, Timm, mots mélangés). **Résultats.** Aucune famille ne produit une
lecture ; le test HSG est invalide selon ses propres critères (contrôle positif
0,035-0,037 bit/jeton < seuil 0,10 ; témoin mélangé +0,0125 ± 0,0024). Descriptivement le
Voynich (0,0394) généralise autant que le latin (0,0367) et l'italien (0,0351), mais
le générateur Timm (0,1411) fait 3,6 fois mieux, et la pénalité MDL (0,0625)
dépasse le gain. Les variantes ZL/IT (10,1 % des jetons alignés) n'ont pas de
direction identifiable sans images. **Conclusion.** Rien ne peut clore Q69
positivement depuis le texte seul ; les pièces manquantes sont nommées.

## Question and source

Q69, from `docs/PISTES.md` (read-only copy in `data/codex/PISTES.md`), section
"Ce qui constituerait un progrès décisif":

> "Une règle courte et stable devrait produire des lectures sur des pages qui n'ont
> pas servi à la choisir, expliquer les variantes et les erreurs de copie, conserver
> une grammaire cohérente sur des passages entiers et obtenir des confirmations
> externes. Un exemple isolé ou un taux de mots reconnus ne suffit pas."

The same page states the resumption condition: before each experiment, write
(a) what result would make one abandon the hypothesis, (b) what result would make it
preferred to its best competitor, (c) whether the available data, positive controls
and witnesses can actually produce those two results - and if (c) is negative, do not
run the experiment, name the missing piece
(`data/codex/DECISIONS.md`, "Les trois questions à remplir avant de mesurer").

The open-questions map (`wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, row Q69)
records repo state *open*, our status *partial*, our wave `wave7/e4-decisive`.
E4 designed decisive tests per hypothesis family and ranked them by expected
information gain, but executed none of them. Q69 is the criterion that says what a
decisive result would be; Q06 (`wave15/q06-general-requirement/`) is its
neighbouring clause about independent information and decoy refusal.

## The gate, clause by clause

I operationalize the four clauses before measuring (full text in
`PRE-REGISTRATION.md`):

| clause | literal requirement | what is testable from text |
|---|---|---|
| 1 held-out | a short, stable rule produces *readings* on pages not used to choose it | only the weak form: a short model chosen on some pages predicts held-out pages; "produces readings" has no operational definition without a candidate reading |
| 2 variants | explains variants and copy errors | only the inventory of what a rule would have to explain; the *direction* of a variant (original vs corruption) is not identifiable from two transcriptions of the same strokes |
| 3 passages | coherent grammar over whole passages | held-out predictive gain per passage |
| 4 external | obtains external confirmations | not a text property: needs a second copy, a gloss or a documented method |

The strong form of clause 1 is the real criterion. Everything below tests at most
its weak form and documents why the strong form cannot be reached by text.

## Data

- `wave3/c4-battery/data/corpora_full.json` (read-only): cleaned token lines for ZL
  (4,130 lines), IT (4,117), LATIN (Caesar, 2,152), ITALIAN (Manzoni, 21,968),
  NAIBBE (305), TIMM (5,282), SHUF_V (4,130, ZL words shuffled within each line).
- `wave12/q65-palaeography/data/` (read-only): `substitutions.csv`,
  `priority_confusions.csv`, `loci_summary.json` - the ZL/IT alignment numbers
  cited in section 3.
- Our own reports, cited in the audit table: `wave7/g1`, `g2`, `g3`,
  `wave8/h1`, `h2`, `wave10/p-hmm-gain`, `p-mz-test`, `wave12/p-position-key-retry`,
  `p-super-unicity`, `p-historical-nulls`, `wave12/q65-palaeography`,
  `wave2/c2-solver`, `wave7/e4-decisive`, `wave15/q06-general-requirement`.
- Codex sources: `docs/PISTES.md` and `research/2026-12-15-deux-couronnes/DECISIONS.md`
  (clean copies in `data/codex/`).

## Method

1. **Audit.** For every rule family this project has produced, check the four
   clauses against its own REPORT.md verdict. A family passes clause 1 only if it
   yields a *reading* validated out of sample, clause 2 if it accounts for the
   observed ZL/IT/GC variants, clause 3 if its grammar is validated across passages,
   clause 4 if it has external confirmation.
2. **HSG** (new, pre-registered). Suffix class = last two characters; K = 13
   classes (top 12 of the training half + OTHER); unigram vs first-order bigram;
   contiguous 50-line blocks split into halves A and B, trained on one and tested on
   the other in both directions. Statistic: held-out loss difference
   Delta = L(unigram) - L(bigram) in bits/token, SE from the per-block deltas.
   Controls: LATIN and ITALIAN (positive), SHUF_V (null witness), NAIBBE and TIMM
   (generator/cipher comparators). Pre-registered decision rules in
   `PRE-REGISTRATION.md`; code in `src/heldout_grammar.py`; results in
   `data/hsg_results.json`.

## Results

### 1. Audit of the project's rule families

| rule family | where | held-out reading? | variants/copy errors? | grammar over passages? | external confirmation? | verdict |
|---|---|---|---|---|---|---|
| Suffix-class transition grammar | G2 (wave7) | no: in-corpus matrix only | no | partial: structure measured in sample; HSG adds the held-out test | no | not a reading |
| Position-class grammar | G1, G3, H1, H2 (wave7-8) | no: position is refuted as the explanation (residual 0.196 bits, share 1.05; observed 0.1728 vs positional generator -0.0030); packing and length also refuted | no | no | no | no rule |
| HMM sequential gain | p-hmm-gain (wave10) | held-out yes, but the word-level estimator fails its known-answer controls; at glyph level the Voynich (+1.65 bits/letter) matches Naibbe (+1.70), not Latin/Italian | no | partial | no | no reading |
| Position-key solver | p-position-key-retry (wave12) | held-out yes: G = 34.87 vs null median 58.58 (p = 0.851), held-out gain 1.18e-4 bits/letter | no | no | no | no key |
| Super-unicity transducer | p-super-unicity (wave12) | bounded only: no validated candidate; 57.8 % of ZL types ambiguous under the Naibbe family (median 2 decodings) | no | no | no | no reading |
| MZ semantic information | p-mz-test (wave10) | no | no | no | no | not meaning: a synthetic topic model with no language reaches 0.208 vs Voynich 0.257 |
| Unsupervised solver | c2-solver (wave2) | no: NOT VALIDATED against its pre-registered criteria; C3 never ran | no | no | no | no reading |
| Ring direction rule (study 159) | re-examined in Q06 (wave15) | yes: learned on prose, applied to 41 rings, 32/41-38/41 | no | partial | images only | fails decoy refusal: 1,000/1,000 no-message decoys accepted |
| Historical corpus nulls | p-historical-nulls (wave12) | no | no | no | no | constraints only: h2 lowest of 12 historical corpora; within-line MI above all |

**No workstream of this project has produced a candidate reading.** The rules we
have are statistical detectors of structure; the two that were tested out of sample
(HMM gain, position key) either fail their controls or give a negative gain; the
solver that would have to crack a known cipher first was never validated. Clause 1's
strong form is therefore not merely unmet - it has no candidate to test.

### 2. HSG: does a short grammar read held-out pages?

| corpus | Delta (bits/token) | SE | passages with Delta > 0 | MDL penalty |
|---|---:|---:|---:|---:|
| LATIN | +0.0367 | 0.0029 | 173/215 = 0.805 | 0.0990 |
| ITALIAN | +0.0351 | 0.0007 | 1872/2194 = 0.853 | 0.0110 |
| NAIBBE | -0.0157 | 0.0062 | 4/31 = 0.129 | 0.1652 |
| TIMM | +0.1411 | 0.0047 | 455/493 = 0.923 | 0.0579 |
| SHUF_V | +0.0125 | 0.0024 | 259/413 = 0.627 | 0.0625 |
| **ZL** | **+0.0394** | **0.0036** | **318/413 = 0.770** | **0.0625** |
| **IT** | **+0.0356** | **0.0036** | **312/412 = 0.757** | **0.0633** |

Pre-registered verdicts, read literally:

- **Validity: FAILED.** The positive controls were required to reach 0.10
  bits/token; LATIN and ITALIAN reach 0.037 and 0.035. At 13 coarse classes the
  test is too weak for the threshold I fixed.
- **Null witness: FAILED.** SHUF_V gives +0.0125, 5.2 SE from zero, where I
  required |Delta| <= 2 SE. A within-line shuffle keeps each line's word multiset,
  so the bigram can learn the finite-population depletion of classes inside a line -
  a real predictive effect that is not grammar.
- **Q69-G (short stable grammar): NOT SUPPORTED.** ZL's 0.0394 is below the
  pre-registered 0.05, below its MDL penalty 0.0625, and the half-to-half matrix
  distance TV = 0.078 exceeds the stability bound 0.019. (TV also exceeds the bound
  for LATIN 0.077 vs 0.019 and ITALIAN 0.025 vs 0.003: the bootstrap bound measures
  sampling error around a fixed half, not the genuine heterogeneity between halves,
  so this sub-criterion is non-discriminating.)
- **Q69-D (discriminates a reading from a generator): NOT SUPPORTED.** TIMM, a
  self-citation generator with no message, reaches 0.1411 - 3.6x ZL. Held-out
  grammar gain is a property of generated text too, and a meaningless generator can
  beat every natural language on it.
- **Q69-L (language-like): descriptively just outside.** ZL 0.0394 lies marginally
  above the [0.0351, 0.0367] interval of the two natural languages.

Because the validity gate failed, the run cannot deliver a Q69 verdict under my own
rules; the numbers are descriptive. What survives any reading of them:

1. Net of the SHUF_V artifact, ZL's sequential gain is 0.027 bits/token, close to
   LATIN's 0.024 and ITALIAN's 0.023 - the Voynich has language-level short-range
   predictability - while TIMM is 0.129, five times higher.
2. The MDL penalty of a 156-parameter bigram exceeds its held-out gain on ZL and on
   LATIN: at this granularity the grammar is not *short enough* to pay for itself.
3. The prefix-class sensitivity (exploratory) goes further: first-two-character
   grammar gives ZL +0.0392 vs LATIN +0.0034, SHUF_V +0.0036, TIMM +0.1108. On
   word onsets the manuscript is far more constrained than Latin prose and closer
   to the generator.

So a held-out class grammar does not separate a reading from a constrained
generator; it only shows that the Voynich's local combinatorics are real and
generator-reproducible. This is exactly Q69-D in the negative.

### 3. Variants and copy errors: what a rule would have to explain

From `wave12/q65-palaeography` (read-only): 4,572 matched ZL/IT lines, 34,129
aligned word tokens, 30,679 identical (89.9 %) and 3,450 different (10.1 %);
5,964 candidate loci (17.5 %); 1,881 substitution events in the supported set; six
glyphs cover 80 % of substitutions. The dominant pairs are almost symmetric:
a:o 334 vs o:a 156, s:r 119 vs r:s 116, k:t 53 vs t:k 47, e:ch 78 vs ch:e 50,
g:m 45 (one direction only in the top list). GC adds a third
reading: 76 v101 symbols for 31 EVA glyphs (median 3 variants per glyph).

A copy-error model must assign a direction to each disagreement (the manuscript
has one original; the transcription has a mistake). Both directions of the same
glyph pair are frequent, so the text record alone cannot tell "the scribe wrote a
for o" from "the reader normalised o to a" - or from two conventional spellings of
one shape. q65 also showed the register A/B difference is below its pre-registered
threshold and no image was examined (locus-pixel coordinates are missing). Clause 2
is therefore blocked on the images, not on more text statistics.

### 4. External confirmations

The documentary record reviewed in waves A1/A4 and in Q06 gives: no second copy
known; no word with a verified meaning (therefore no gloss); no historically
documented method tied to this volume. The Yale IIIF facsimile exists, and a
photograph distinguishes f70v1.12 where the text cannot (Q06), but using it needs
blind manual annotation of boundaries and readings - the pilot q65 designs (100
loci, two palaeographers, Fisher score) has not been run.

## Answer to Q69

**What is established.**

1. The criterion decomposes into four clauses; only clauses 1 (weak form) and 3 are
   text-testable at all, and only if a candidate rule exists.
2. No workstream of this project has produced a candidate reading (audit, 9 rule
   families). Every rule either fails its known-answer control, gives a negative
   held-out gain, or measures structure that generators reproduce.
3. A short suffix grammar generalizes to held-out pages for the Voynich about as
   well as for Latin and Italian, but a meaningless generator generalizes far
   better, the MDL penalty is not paid, and the pre-registered test is formally
   invalid (positive-control strength, shuffle witness). Held-out gain cannot
   certify a reading.
4. The ZL/IT variants (10.1 % of aligned tokens, dominated by six glyph pairs with
   both directions frequent) cannot be classified as copy errors from text alone.
5. External confirmation is absent by documentary record, not by lack of effort.

**What is missing.**

- A *candidate reading*: an explicit short rule that maps forms to interpretations
  and can be evaluated blind on reserved pages. Without one, clause 1's strong form
  cannot even be posed.
- *Images*: independent palaeographic annotation of the discriminating loci to
  assign variant directions (q65's blind pilot), and the ring boundaries of the
  circular pages.
- *External witnesses*: a second copy, a datable unambiguous gloss, or a documented
  contemporary method. None is known; each would be a new document, not a new
  computation.

**Why no further progress is possible from text alone.** Every clause reduces to
one of these three. More statistics on the same pages cannot create a reading, can
never give a variant its direction, and cannot manufacture an external witness; and
we have measured that the remaining structural signal is exactly the kind that
constrained generators reproduce without a message. This is a closure of the
text-addressable programme, not a proof that the manuscript is meaningless: an
external witness could still reopen it, and the decipherment stop of the Codex
project (`DECISIONS.md`) remains in force for the same reason.

## Limitations

- The audit relies on each workstream's own REPORT.md verdict, not on re-running
  them; only HSG is new here.
- HSG's positive-control threshold was set too high for a 13-class grammar, and the
  shuffle witness shows the null is contaminated by a finite-population effect; the
  run is invalid by its own rules and its numbers are descriptive only.
- The block SE treats contiguous blocks as independent; the stability bound
  ignores genuine heterogeneity between halves; one seed for the bootstrap.
- The variant inventory is q65's alignment, one hand, no images.
- "Reading" itself is philosophically loaded; I used the operational sense of the
  Codex project: an explicit rule checked on reserved material.

## Next test

None on the text for Q69. The three missing pieces are external: (1) run q65's
blind 100-locus palaeographic pilot on the Yale images; (2) annotate ring
boundaries of the circular pages blindly; (3) continue the documentary search for a
second copy or a dated gloss. If a candidate reading ever appears, the gate of this
report is the checklist to evaluate it - held-out pages first, then variants, then
passages, then external confirmation.

## Files

- `PRE-REGISTRATION.md` - the gate and HSG design fixed before measurement.
- `src/heldout_grammar.py` - HSG implementation (suffix/prefix classes, block
  split, held-out loss, stability bootstrap).
- `data/hsg_results.json` - all HSG numbers (per direction, pooled, coherence,
  stability, MDL).
- `data/codex/PISTES.md`, `data/codex/DECISIONS.md` - read-only copies of the
  Codex sources.
- `REPORT.md` - this report.
