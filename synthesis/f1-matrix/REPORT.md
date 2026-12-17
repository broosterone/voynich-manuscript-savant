# REPORT.md - F1 decision matrix (final)

Workstream F1, wave 21 (synthesis), Voynich assault, 2026-12-17. Folder: synthesis/f1-matrix/.
Companion deliverable: `DECISION_MATRIX_FINAL.md` (full per-family matrix, constraint set, surprising facts, non-findings, decision rules).
No word of Beinecke MS 408 is assigned a meaning; every token is an unread form.

## Résumé (français)

**Question.** Après 21 vagues, quelles familles d'hypothèses restent viables pour le texte du Voynich, sur quelles preuves chiffrées, et quel test unique ferait le plus bouger chaque verdict ?

**Données.** Les 116 rapports distincts des vagues 1 à 21, les trois transcriptions ZL, IT et GC (v101), et les contrôles du projet : latin de César, italien de Manzoni, 11 textes européens historiques, chiffre verbose de Naibbe, générateur Timm/Schinner, procédure Schwartz.

**Méthode.** Synthèse sans nouvelle expérience. Chaque indice est classé pour ou contre six familles, avec sa taille d'effet et son dossier d'origine, puis condensé en 22 contraintes dures ou souples.

**Résultats.** Aucune famille n'est établie ni réfutée. Langue naturelle, chiffre verbose et canular restent contraints : la dépendance intra-ligne (0,180 bit contre 0,032 pour le latin et 0,004 pour Naibbe) et la grammaire de position (OR 48,5 en début de paragraphe) ne sont reproduites par aucun mécanisme connu, tandis que h2 (2,207) est la plus basse et l'IM intra-ligne la plus haute des 12 textes historiques. Langue construite, sténographie et glossolalie restent plausibles faute de tout corpus de contrôle. Au niveau des glyphes, le gain HMM (1,647 bit/lettre) est à 0,05 de Naibbe (1,699) et à 0,9 des langues naturelles (0,715-0,720).

**Limites.** Pas d'accès aux originaux ; trois transcriptions d'un même manuscrit ; contrôles souvent caricaturaux ; aucune preuve externe (glose, seconde copie, méthode documentée).

**Prochain test.** Trouver un mécanisme explicite qui reproduise simultanément F4 ~ 0,17 et F7 ~ 0,022 ; côté langue, un latin versifié de taille appariée sur S_dep.

## Question

After all 21 waves, which hypothesis families remain viable for the Voynich text, with what numbers, and what single test would most move each verdict? This final matrix supersedes the wave-6 draft.

## Data

116 distinct REPORT.md files across wave1/ to wave21/ (120 counting three duplicates inside wave7/p1-codex-package), plus the shared transcriptions ZL3b-n.txt, IT2a-n.txt and GC2a-n.txt and the project's control corpora. All numbers are second-hand from those reports; no shared input was modified.

## Method

1. Read (fully or through structured digest) every report; no new statistic was computed.
2. For each family, collect supporting evidence, contradicting evidence, missing evidence and the single most decisive test, citing the wave folder for each item.
3. Extend the F0 constraint set K1-K8 to K1-K22 with the post-wave-6 hard constraints.
4. Refresh the five most surprising established facts, rank only those reproduced in a second transcription or proven order-invariant.
5. Restate kill criteria so future evidence is judged against thresholds fixed in advance.

## Results (numbers)

- **Six families, no verdict.** Natural language, verbose cipher and hoax/meaningless writing are **Strained**; constructed language, shorthand and glossolalia are **Plausible (untested)** - no control corpus has ever been run for the last three. None is established, none refuted.
- **The two unexplained anomalies are separate and mechanism-free.** Within-line glyph-boundary dependence S_dep = 0.180 bits (ZL; 0.166 IT, 0.206 GC mapped) against Latin 0.032, Naibbe 0.004, Timm 0.006; it survives position (share 1.05), length (14%), line packing (none), glyph inventory and ZL/IT disagreement. Position grammar: line V 0.1127/0.1214, paragraph-initial gallows OR 48.5 (82.2% vs 8.7%).
- **Historical extremes.** h2 2.207 is the lowest of 12 historical European texts (range 2.830-3.286) and within-line MI 0.184 the highest (max other 0.141); edge coupling 0.249 is the lowest (min other 0.513), a reversal of the expected anomaly.
- **No production family reproduces the profile.** Seven cipher/generator families: none passes the joint criteria; position NMI fails for all (best 0.0019 vs 0.0226). A message-free word-bigram matches F4 (0.179 vs 0.184) but not F7 (0.0004 vs 0.0147).
- **Surface statistics lean cipher, not language.** Glyph-level HMM gain +1.647 (ZL) vs Naibbe +1.699, Latin +0.715, Italian +0.720; word-level Markov gain 0.046 = Naibbe's 0.046 (p 0.87), 10x below Latin's 0.443, with no lag-2 and no paragraph chaining.
- **Not a transcription artefact.** GC (v101) replicates the boundary dependence (0.206 mapped) and the position verdict (share 0.86-0.97); agreeing ZL/IT lines give 0.172.

## Limitations

- Synthesis only: every number carries the limitations of its source report.
- The three transcriptions are of one manuscript, not independent evidence.
- Controls are often caricatures (Timm/Schinner, Rugg, Schwartz) rather than the authors' own code.
- Several statistics are model-dependent (position NMI on the line model; Hebrew affinity on the unit convention; word-level HMM unvalidated).
- Status labels are qualitative judgments, not probabilities; the families overlap (shorthand is an encoding, a conlang may resemble glossolalia, a hoax may contain structured pseudo-language).
- No external witness exists: no gloss, no second copy, no documented contemporary method.

## Next test

The project-level priority is unchanged from F0 and is now sharper: find or build an explicit mechanism - position-aware generator, resegmented cipher stream, or verse Latin - that reproduces F4 ~ 0.17 and F7 ~ 0.022 simultaneously. The three cheapest unexecuted tests: verse/liturgical Latin on S_dep (language), resegmentation + position-conditioned homophones (cipher), and conlang/shorthand/glossolalia control corpora (the three untested families). Until one of them lands, the anomaly list discriminates nothing between the surviving families.

## Files

- `DECISION_MATRIX_FINAL.md` - the full final matrix.
- `REPORT.md` - this summary.
- `data/digest*.md` - extraction logs used to read all 116 reports compactly.
