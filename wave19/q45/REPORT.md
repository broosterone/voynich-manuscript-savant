# REPORT - Q45 independent reading

Workstream Q45, project *Voynich assault*, 2026-12-17. Folder: `wave19/q45/`.
Companions: `PRE-REGISTRATION.md`, `src/routes.csv` (22-route inventory), `src/audit.py`,
`data/audit.json`, `data/coverage.csv`, `data/repeat_profile.csv`, and the fetched sources
`src/PISTES.md`, `src/S101_RAPPORT.md`, `src/S101_BILAN_FINAL.md`, `src/S102-108_BILAN.md`.

**Résumé (français).** *Question :* après l'étude 101, l'objectif d'une lecture indépendante reste-t-il
ouvert ? *Sources :* docs/PISTES.md, les études 101 à 108 du dépôt alxbouchard/voynich-research, et nos
vagues B1, G2, F0, E4, C2. *Méthode :* définition pré-enregistrée d'une lecture indépendante I* (règle
fixée d'avance, passage tenu à l'écart, contenu vérifiable prédit, succès, abstention sur témoins
adverses), inventaire reproductible de 22 routes possibles et de leur statut, plus une mesure du fardeau
d'extrapolation sur les transcriptions ZL/IT et sur des contrôles latins et italiens. *Résultats :* aucune
route validée (0/22) ; 10 routes pourraient en principe produire I*, mais 2 sont arrêtées aux témoins,
2 bornées par preuve, 5 exigent des données extérieures absentes et 1 ne borne que les statistiques. Le fardeau d'extrapolation ne
distingue pas le Voynich des langues naturelles de même taille (couverture des types tenus à l'écart
33-40 % en ZL, 39-46 % en latin). *Limites :* l'inventaire borne les routes connues, pas toutes les
méthodes possibles. *Prochain test :* le protocole Y2 pré-enregistré, applicable seulement si une lecture
candidate est proposée.

## Question

Q45 of `alxbouchard/voynich-research` (`docs/PISTES.md`, section "Reprise après l'étude 101"):

> After S101: the objective of an independent reading remains open.

The surrounding text: historical witnesses allowed extra predictions to be tested on the drawings
and on the "doubles chiffrés"; studies 102-108 also bound families of tables and literal copies of a single
source; "l'objectif d'une lecture indépendante reste ouvert." The repo's restart condition after study
101 is explicit: a reading must "fixer sa règle puis annoncer le contenu vérifiable d'un passage qui n'a
pas servi à la choisir", or a reader must "récupérer des clés cachées et s'abstenir sur des témoins
adverses". This report asks whether that objective can be met with the data at hand, and if not, what is
missing.

## Source

- `docs/PISTES.md` (Q45 entry; fetched full text in `src/PISTES.md`).
- `research/2026-12-14-alphabet-de-ligne/RAPPORT.md` (study 101) and `BILAN_FINAL.md` (studies 90-101).
- `research/2026-12-14-blancs-au-hasard/BILAN.md` (studies 102-108).
- Our waves: `wave1/b1-corpus`, `wave7/g2-suffix-grammar`, `wave6/f0-matrix` (the map's listed
  sources), plus `wave7/e4-decisive`, `wave2/c2-solver`, `wave2/e1-bounds`, `wave5/c7-ciphers`,
  `wave1/a1-anchors`, `wave15/q07-contemporary-witness` where the inventory needs them.
- Read-only shared data: `wave3/c4-battery/data/corpora_full.json` (the cleaned token lines used by G2).

## Data

No word of Beinecke MS 408 has a verified meaning; every token is an unread form. The corpus used for
the coverage exhibit is the cleaned paragraph-token corpus of G2: ZL 34,863 tokens / 4,130 lines, IT
34,411 / 4,117, Latin 20,524 / 2,152, Italian 239,304 / 21,968. The route inventory is `src/routes.csv`
(22 rows, 7 fields), assembled only from the reports listed above.

## Method

1. **I* fixed in advance** (PRE-REGISTRATION.md): a procedure yields an independent reading iff
   (a) it states a rule R on data D0 before examining passage P; (b) P is disjoint from D0 and was not
   used to choose R; (c) R predicts specific, verifiable *content* of P - interpreted units, not only
   distributional statistics; (d) the prediction holds; (e) it abstains on adversarial witnesses that
   share the statistics but carry no content.
2. **Route inventory.** Every route known to us that could lead to I* is one row with a status:
   VAL (validated reader), STP (stopped at controls), BND (bounded/excluded by proof), NAR (narrows
   statistics only, cannot produce a reading), NEG (tested negative), MIS (missing external data),
   UNT (untested). Counting rules R1-R5 fix one row per route, VAL-only availability, cited statuses,
   ambiguity against the conclusion, and "not available from text" for external inputs.
3. **Decision rule fixed before counting:** Q45 closes POSITIVELY if any route is VAL; NEGATIVELY as
   blocked if no route is VAL, no I*-capable route is available and no UNT route could run with the data
   at hand; otherwise it stays OPEN with the UNT routes named.
4. **Coverage exhibit** (descriptive, cannot decide Q45): on each corpus, split lines into train/test
   (S-A interleaved, S-B contiguous halves) and measure token, type, bigram and character 4-gram
   coverage of the test half by the train half, plus a repeatability profile. Italian is also size-matched
   to ZL. The metric code is sanity-checked on a test stream whose types are renamed to unseen labels
   (must give zero coverage).

## Results (numbers)

### 1. Route audit (`data/audit.json`)

22 routes: **VAL 0, STP 2, BND 2, NAR 9, NEG 4, MIS 5**. Ten routes could in principle produce I*
(T1, T2, T3, T9, X1, X3, X4, X5, X6, X7); **0 of them is available**. No I*-capable route is untested
and runnable with the data at hand.

**Verdict under the pre-registered rule: Q45 is NEGATIVE_BLOCKED** - no independent reading is
obtainable from the known route record, and every remaining route needs something outside the text.
This closes, negatively, the `partial` status the open-questions map currently gives Q45.

### 2. What the stopped and bounded routes establish

- **T1 hidden-key reader / solver - STOPPED.** Study 101 calibrated two hidden-key readers on Latin and
  Italian passages in a known correspondence: they identify the hidden permutation on **24/40** (Latin)
  and **27/40** (Italian) positions, against a required **32/40**, and on cross-language pairs they give
  0/40 recoveries (40/40 score improvements, none sufficient). Our own unsupervised solver (C2) on a
  Naibbe homophonic encipherment of Latin reaches **0.035 token accuracy / 0.228 character accuracy**
  against pre-registered bars of 0.60 / 0.80; per its own pre-registration it was **not applied** to the
  manuscript. No reader in this class is validated.
- **T9 alphabet permutation between line sets - BOUNDED.** Study 101 proves that for 70 IT line pairs
  of hand 1 (1,349 signs per side), any fixed-point-free permutation scores at most **26,669** meetings
  against **32,537** for the identity; 32 of 36 groupings give the same inequality. A strict rotation is
  also impossible for forms covering **26,543 of 29,814** grouped signs. This excludes a class of
  "the first sign changes the line alphabet" readings; it does not exclude every cipher.
- **T3 faithful literal copy of a single source - BOUNDED.** Studies 102-108 find **0** possible
  segmentations on 3,975 lines in each Currier class for a same-group-same-word source text (913 lines
  even after removing four contested lines), and no studied book works as the source.
- **T2 table reconstruction - NAR.** For a common script across the two Currier classes exactly
  **600** entries are needed (a 200+200 solution exists); at 138 per role at least **265** separations
  are required and 266 suffice. This bounds the cost of a cipher hypothesis and demonstrates no
  reading value for any table.
- **X3 published claims - STOPPED.** E2 reviewed the 2024-2026 literature; E3 replicated three findings
  of the parallel repo (two replicated, one - the line-final `-dy` claim - not as stated). No published
  key survives known-key controls.

### 3. What the statistics-only routes establish

- **T4 language identification / T5 grammar (our B1, B5, B6, G2, F0).** The text has real structure:
  position grammar (line Cramer V 0.11, paragraph-initial gallows OR 48.5), section vocabularies that
  replicate across transcriptions (205 ZL-significant words, 183 replicated in IT), and a suffix-class
  transition matrix whose asymmetry excess sits in the natural-language band (ZL +0.023, Latin +0.027,
  Italian +0.033; TIMM generator -0.006, shuffled control +0.002, Naibbe cipher +0.013). But G2's own conclusion is that the
  evidence is weak: two of four measures are saturated and the fourth is overfitting-dominated; and F0
  finds **no family established or refuted** among natural language, conlang, verbose cipher, hoax,
  shorthand and glossolalia. None of this supplies interpreted units.
- **T6 cipher/generator families (C7, E1).** Seven families tested; none reproduces the anomaly
  profile (position NMI best 0.0019 vs 0.0226; within-line dependency Naibbe 0.004 vs 0.180 bits).
- **T7 segmentation (B1, Q63).** Even the input is not stable: ZL and IT agree exactly on only
  **47.5%** of 5,214 paired lines (52.6% lenient; permutation control 2.05%), and 52.5% of
  token-count differences are pure regrouping.
- **Internal anchors I1-I6.** Labels repeat at or below chance (R = 55 vs null 58.88, p = 0.9993), no
  cross-diagram key token and no month-name encoding (B2, B3, B4); section registers and the Currier
  A/B split are structure without meanings (B5, D4: k=2 ARI 0.857 but the BIC-best k=6 solution has ARI
  0.294, 47th percentile of a structureless null, and tracks sections, not hands); ink, marginalia and
  page order give production facts only (D2, A3, D3).

### 4. Coverage exhibit (`data/coverage.csv`, `data/repeat_profile.csv`)

Train half -> test half, token/type/bigram/char-4gram coverage:

| corpus | split | token cov | type cov | bigram cov | char4 cov |
|---|---|---:|---:|---:|---:|
| ZL | S-A interleaved | 0.829 | 0.396 | 0.179 | 0.979 |
| ZL | S-B contiguous | 0.800 | 0.329 | 0.146 | 0.977 |
| IT | S-A interleaved | 0.824 | 0.398 | 0.172 | 0.979 |
| IT | S-B contiguous | 0.794 | 0.329 | 0.135 | 0.978 |
| Latin | S-A interleaved | 0.769 | 0.455 | 0.158 | 0.960 |
| Latin | S-B contiguous | 0.720 | 0.394 | 0.135 | 0.947 |
| Italian (size-matched to ZL) | S-A interleaved | 0.798 | 0.404 | 0.249 | 0.960 |
| Italian (size-matched to ZL) | S-B contiguous | 0.749 | 0.298 | 0.176 | 0.957 |

Repeatability profile (full corpora): ZL has 7,022 types, 68.0% singletons, 86.3% of occurrences in
types repeated >= 2 times and 68.9% in types repeated >= 10 times; Latin 5,687 types, 60.8% singletons,
83.2% / 52.1%. Italian size-matched is 65.9% singletons, 84.6% / 62.4%.

**Honest reading: this is a negative result for any "Voynich is specially sparse" argument.** At
comparable size the manuscript's word-level extrapolation burden is ordinary - slightly worse than
Latin on type coverage, within the Italian range - and only the character level is well covered (98%).
The exhibit supports a general point, not a Voynich-specific one: a rule fixed on half of any
language-like text cannot even be stated for about 60-70% of the held-out types, so held-out
verification concentrates on a frequent core. Any candidate reading must extend far beyond its evidence
exactly where its semantics are least constrained.

## What is missing, exactly

Under I*, one of the following is required, and none exists in the known record:

- **A validated reader (T1).** Its validation needs known-key witnesses; the two readers of S101 and
  our C2 solver both fail there. A reader that cannot pass known-key controls cannot certify a Voynich
  reading, and one that can has not been built.
- **An external source of known content aligned with the text:** a second copy (X6), an unambiguous
  attached gloss (X7), or a documented historical method/key (X5) - all MISSING. The documentary chain
  offers nothing: 0 of 3 named inventories found, a 247-year silence 1665-1912, first document 1637-39
  (A1); 0 first-hand contemporary witnesses, Marci second-hand (Q07).
- **Physical/forensic data (X4):** UV/multispectral imaging and ink analysis of the original. These can
  date and provenance the object and recover erased marks; they can read *content* only if a gloss is
  among them.

## Why no further progress is possible from text alone

1. **Independence is relational, not statistical.** I*(b) requires a passage not used to choose the
   rule. Any text-only source is a sample of the same unknown process; after seeing any passage a rule
   can be adjusted to it. Cross-validation can measure distributional generalisation, but it cannot tell
   which of two equally likely rules assigns the right meaning - F0 and G2 show exactly such ties
   between families and measures.
2. **There is no validated text-only reader.** The operational substitute for an external key - a
   reader validated on known-key witnesses - fails in both projects (S101: 24/40 and 27/40 vs 32;
   C2: 0.035 vs 0.60). Any Voynich output of an unvalidated reader would be unfalsifiable, which is
   precisely the repo's stop decision after S101.
3. **Internal anchors are exhausted.** Drawings, labels, sections, hands, ink, marginalia and page order
   have all been measured; none yields interpreted units (B2-B5, D2-D4, A3).
4. **Statistics cannot create meanings.** More tests on the same corpus can rank hypothesis
   families, but clause (c) needs units with interpretations. No further computation on the existing
   text adds a semantic anchor; it would only refine probabilities over families that F0 already finds
   unresolved.

## Limitations

- The inventory bounds the routes known to this project and to the Codex repo on 2026-12-17, not every
  conceivable method; a future VAL route is possible.
- Statuses are read from the cited reports, whose own limitations carry over (no original inspected;
  two of three transcriptions of one manuscript; controls are caricatures).
- The coverage metrics are descriptive and do not decide Q45; they also show no Voynich specificity.
- The I* definition is a reconstruction of the repo's criterion, not a quotation; the abstention clause
  is operational only in the prospective Y2 protocol.
- Absence of a validated reader is not proof that no reading exists; it is proof that none is
  currently obtainable.

## Next test

The pre-registered **Y2 protocol** (`PRE-REGISTRATION.md`), not runnable here: it requires a candidate
reading. If one is proposed, freeze its rule on D0, predict a named passage, score it, and check
abstention on decoys; the S101 anonymous-alphabet passages are the positive control and shuffled text
the negative one. The external routes X1/X4-X7 are not replaced by more statistics on the Voynich text:
the decisive information is archival or physical.

## Files

- `PRE-REGISTRATION.md` - I* definition, status scale, counting and decision rules, coverage metrics.
- `src/routes.csv` - the 22-route inventory with status and evidence.
- `src/audit.py` - reproduces `data/audit.json`, `data/coverage.csv`, `data/repeat_profile.csv`
  (`python3 src/audit.py` from the project root).
- `src/PISTES.md`, `src/S101_RAPPORT.md`, `src/S101_BILAN_FINAL.md`, `src/S102-108_BILAN.md` -
  fetched sources.
- `data/audit.json`, `data/coverage.csv`, `data/repeat_profile.csv` - computed outputs.
