# REPORT.md - F0 decision matrix

Workstream F0, wave 6, Voynich assault, 2026-12-16. Folder: wave6/f0-matrix/.
Companion deliverable: DECISION_MATRIX.md (the full per-family matrix).
No word is assigned a meaning; every token is an unread form.

## Résumé (français)

**Question.** Quelles familles d'hypothèses le manuscrit de Voynich laisse-t-il encore en vie après cinq vagues de mesures, et quelles preuves manquent à chacune ?

**Données.** Les 28 rapports des vagues 1 à 5 (projet Voynich assault), les trois transcriptions ZL, IT et GC (v101), et les contrôles produits par le projet : prose latine, italien, chiffre verbose de Naibbe, générateur Timm/Schinner, procédure Schwartz.

**Méthode.** Synthèse sans nouveau calcul : chaque indice est classé pour ou contre six familles (langue naturelle, langue construite, chiffre verbose, canular ou écriture sans sens, sténographie, glossolalie), avec la taille d'effet et le dossier de vague d'origine.

**Résultats.** L'entropie conditionnelle h2 vaut 2,22 contre 3,08-3,14 pour les langues testées ; la dépendance intra-ligne vaut 0,180 bit contre 0,032 pour le latin et 0,004 pour Naibbe ; aucune des sept familles de chiffres ou générateurs ne reproduit le profil des anomalies (position NMI 0,0019 au mieux contre 0,0226) ; au niveau des mots, le gain de Markov (0,046) égale exactement Naibbe et le texte ne montre aucune dépendance à l'ordre 2 ; les mots initiaux de paragraphe sont à 82,2 % de forme gallows (OR 48,5). Aucune famille n'est établie ni réfutée ; le chiffre simple est le plus contraint par ces chiffres.

**Limites.** Pas d'accès aux originaux ; contrôles de langue naturelle, de langues construites, de sténographie et de glossolalie absents ou incomplets ; les familles se recouvrent.

**Prochain test.** Reproduire positivement le couple F4 = 0,17 et position NMI = 0,022 par un mécanisme génératif explicite (resegmentation, générateur à grammaire de position, ou latin versifié pour la référence langue) ; c'est le seul moyen de transformer la liste des anomalies en discrimination entre familles.

## Question

After waves 1-5, which hypothesis families remain viable for the Voynich text, on what evidence, and what single test would most move each verdict? The families named in the task: natural language, constructed language, verbose cipher, hoax/meaningless writing, shorthand, glossolalia.

## Data

The 28 REPORT.md files in wave1/ to wave5/ (listed in STATE.md), plus STATE.md and PROGRESS.md. All numbers cited here were produced by those workstreams; no shared input was re-read or modified. The parallel French project alxbouchard/voynich-research is context only (its README was read; its newest ink-physics work around study 161 is already summarised in wave5/d5-pen-pilot).

## Method

1. Read every wave report end to end.
2. For each family, collect items into four buckets - supporting, contradicting, missing, and the single most decisive test - citing the wave folder for every item.
3. Build the list of constraints that any family must explain: findings replicated in at least two transcriptions or proven order-invariant.
4. Rank the most surprising established facts by effect size, as a judgment call of the matrix author.
5. Fix decision rules (kill criteria) so that later evidence is judged against pre-stated thresholds, not post hoc.

No new statistic was computed in F0. The evidence index is in data/evidence_index.csv.

## Results (numbers)

The full matrix is in DECISION_MATRIX.md. Summary:

- **Six families, six statuses.** Natural language: strained. Verbose cipher: strained. Hoax/meaningless: strained. Constructed language, shorthand, glossolalia: plausible but untested, with no control corpus ever run for any of them.
- **No family is established or refuted.** The one hard constraint that survived every wave: no tested cipher or generator family reproduces the anomaly profile (wave5/c7-ciphers: seven families, none reaching even three of four criteria; position NMI fails for all, best 0.0019 vs 0.0226).
- **The strongest single fact for the "language" side** is the replicated position grammar: line V = 0.1127/0.1214 (ZL/IT), paragraph-initial gallows OR 48.5 (wave2/b6-line-grammar; wave4/b7-paragraphs).
- **The strongest single fact against simple language** is the word-level profile: G = 0.046 bits (Latin 0.443), no lag-2, no paragraph chain, no formulaic pairs (wave5/b8-neighbors; wave5/b9-paragraph-chain).
- **The strongest single fact against a pure cipher** is within-line dependency 0.180 vs Naibbe 0.004 (42x), and the information bound: a substitution layer cannot create more dependency than its plaintext has (wave2/e1-bounds; wave5/c7-ciphers).
- **Five most surprising facts with effect sizes** (DECISION_MATRIX.md section 4): (1) S_dep 0.1800 bits, 5.7x Latin, 42x Naibbe, no family within 12x on position NMI; (2) paragraph-initial gallows OR 48.5 (82.2% vs 8.7%); (3) word-level Markov gain 0.046 = Naibbe exactly, suffix-class capture 2.66-3.25, no lag-2; (4) line-final -dy: pooled OR 0.838 but 2.186 on Currier A vs 0.695 on B; (5) text features recover Currier A/B (ARI 0.857) but the BIC-best k=6 solution is unstable (ARI 0.294, 47th percentile of a structureless null) and tracks sections, not the five hands.

## Limitations

- Synthesis only: every number is second-hand from the wave reports, with their own limitations (no access to the originals, two of three transcriptions of one manuscript, controls that are caricatures rather than the authors' code).
- The family list is the task's, and the families overlap: shorthand is an encoding, a conlang may resemble glossolalia, and a hoax may contain structured pseudo-language.
- Natural-language controls are thin (classical Latin, 19th-century Italian); no conlang, shorthand or glossolalia corpus was ever run.
- The "five most surprising" list is a judgment call; runners-up are given.
- The status labels (strained, plausible) are qualitative summaries, not probabilities.

## Next test

Per family, the decisive test is stated in DECISION_MATRIX.md; the project-level priority is the positive-control problem: find any explicit mechanism (position-aware generator, reshuffled/segmented cipher stream, or verse Latin) that reproduces F4 ~ 0.17 and F7 ~ 0.022 simultaneously. Until one does, the anomaly list discriminates nothing between the remaining families, and the final report should say so.

## Files

- DECISION_MATRIX.md - full matrix, constraints, five surprising facts, decision rules.
- REPORT.md - this summary with the French abstract.
- data/evidence_index.csv - the evidence items with family, direction and wave source.
