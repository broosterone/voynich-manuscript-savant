# Q52 · f106r.45 initials, the key-free sheet, and what a new key must state

**Study Q52** - wave15/q52 - 2026-12-16 - Project *Voynich assault*.

## Résumé (français)

**Question.** Q52 : les initiales de f106r.45 restent en suspens ; une fiche sans corrigé permet une évaluation humaine extérieure ; une nouvelle clé doit préciser ses exceptions et prédire un passage sans ajuster ses règles. **Source.** docs/PISTES.md (bullet Lecture, 2026-12-12), dépôt alxbouchard/voynich-research. **Données.** ZL3b-n.txt, IT2a-n.txt, GC2a-n.txt ; les documents et tableaux publics du dépôt (RAPPORT, ESSAI, LECTEURS, V.csv, decisions.csv, doubles.csv, impact.json). **Méthode.** Relecture des sources, audit de la fiche, décompte des conséquences dans tout ZL, test préenregistré d'attestation des jumeaux o/a, comparaison ZL/IT sur les 89 doublets. **Résultats.** ZL et IT lisent okain.okain, GC ohan.ahan ; remplacer la seconde initiale par a fait passer okain de 141 à 140 et les doublets de 301 à 300 dans tout ZL (registre : 77→76 et 89→88) ; okain.okain est le seul doublet okain des deux éditions EVA, et akain (ZL, IT) comme ahan (GC) sont des hapax ; 268 des 2 126 types o/a ont un jumeau attesté (12,6 % par type, 52 % pondéré par fréquence) ; les 89 doublets gardent la même initiale dans ZL et IT ; la fiche V est complète (34 cartes : 16 appariées, 6 locales, 12 sondes) et sans réponses, mais la clé est publique dans le même dépôt et aucune évaluation extérieure n'existe. **Limites.** Aucune image lue ; les éditions partagent leurs conventions. **Prochain test.** Une lecture paléographique indépendante de f106r.45.w3 sur les images Yale, avec le critère D préenregistré.

## 1. Question and source

Q52 in the open-questions map (`wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`):

> Reading: initials of f106r.45 remain pending; a key-free sheet allows external human evaluation; a new key must state exceptions and predict a passage without adjusting rules.

Source: `docs/PISTES.md`, bullet **Lecture** (dated 2026-12-12, state *open*), pointing to `research/2026-12-12-unites-de-lecture/lectures/`. The map marked Q52 as *not addressed* by waves 1-8. The bullet bundles three statements, and we treat them separately:

1. the two initial signs of the adjacent groups at f106r.45 have no settled transcription;
2. the public response sheet (`ESSAI.md`) is key-free and can be given to external human readers;
3. a new "key" must state its exceptions and predict a passage without adjusting its rules.

No word of the manuscript has a verified meaning; this study assigns no sound or meaning to any sign. It tests a graphic distinction and the conditions under which a reading key can be evaluated.

## 2. Data

- Shared transcriptions, read-only: `tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA, 39 026 tokens), `IT2a-n.txt` (EVA-T, 37 919 tokens), `GC2a-n.txt` (v101, 40 701 tokens).
- Codex documents and tables, fetched from `alxbouchard/voynich-research@main` and stored in `data/codex-src/`: `docs/PISTES.md`; `research/2026-12-12-unites-de-lecture/lectures/{RAPPORT,ESSAI,LECTEURS,METHODS,PLAN}.md`; `protocoles/69-deux-initiales.md`; `resultats/68-initiales/register.csv`; `resultats/69-stabilite/impact.json`; `lectures/cartes/{V,regions}.csv`; `lectures/avis/{decisions,calibration,summary}`; `lectures/mesures/{doubles,rare,audit}`.
- Our relevant wave: `wave1/b1-corpus/REPORT.md` (ZL/IT token comparison: **a→o 341** and **o→a 149** are the two most frequent substitution pairs, 13 % of 3 799 substitutions), and the open-questions map `wave9/q1-open-questions`.
- Edition states at f106r.45 are saved in `data/f106r45_editions.txt` (ZL line 7200, IT line 4653, GC line 5015, register rows).

## 3. Method

All tests were pre-registered in `PRE-REGISTRATION.md` (written before computation, after reading the Codex sources; prior exposure is declared there). Corpus work uses the wave1 IVTFF parser, copied unchanged into `src/ivtff.py`.

- **A1 - corpus consequence (descriptive).** Count `okain`/`akain` tokens, pages and adjacent equal token pairs in all of ZL; recount after setting f106r.45 w3 to `akain`. Compare with the Codex register numbers.
- **A2 - twin attestation (new test).** For every ZL word type `w` starting with o or a, check whether flip(w) (first letter swapped) is attested as a token. Share by type and token-weighted; same for the words of adjacent equal pairs. Pre-registered bands: ≥ 50 % ambiguous, ≤ 10 % robust, in between no general verdict.
- **A3 - edition contest at the 89 surveyed doublets.** Join `mesures/doubles.csv` to ZL lines by `page.line` and slot, align ZL/IT with `difflib`, classify IT at the slot as same / flipped / other / unalignable. Pre-registered bands: ≥ 25 % flipped contested, < 5 % stable.
- **A4 - key-free sheet audit (pass/fail).** 34 cards V01-V34; groups 16 paired + 6 local + 12 probes; `answers.csv` 34 rows, all answer fields blank; `atelier.html` contains none of `okain`, `akain`, `ahan`, `ohan`. Record separately where reference answers are publicly reachable.
- **A5 - prediction table.** Commit now to both branches of the f106r.45 w3 reading, with the decision rule already fixed by the Codex protocol (descending right stroke seen → `a`, not seen → `o`, uncertainty counts as no success, both readers must pass controls).

The new analyses: `src/q52_analysis.py` (A1-A4), `src/q52_posthoc.py` (post-hoc A3 fix). Outputs: `data/a1_corpus_consequence.json`, `data/a2_twin_attestation.json`, `data/a3_edition_contest_summary.json`, `data/a3_edition_contest.csv`, `data/a3_posthoc_it_reference.csv`, `data/a4_sheet_audit.json`.

## 4. Results

### 4.1 What each witness says at f106r.45 (w2, w3)

| Witness | w2 | w3 | Nature |
|---|---|---|---|
| ZL 3b, line 7200 | `okain` | `okain` | EVA edition |
| IT 2a, line 4653 | `okain` | `okain` | EVA-T edition |
| GC 2a, line 5015 | `ohan` | `ahan` | v101 edition (different alphabet) |
| Tiltman 1951, 25D line 112 | `ODAIL` | `ODAIL` | old transcription; LSI renders both as `okain` (same testimony) |
| FG comparison | `ODAN` | `ODAN` | local comparison |
| AI-MUSE OCR, line 4204 | `okain` | `akain` | line recogniser trained on ZL, page held out |
| Project contour, step 69 | `o` | `a` | 17 settings each; w2 changes with the first frame origin |
| Two internal AI readers (B, D) | `o`, `o` | free reading `a`, `a`; D criterion yes/uncertain → **abstention** | graphic criterion pre-registered in LECTEURS.md |

The Codex register records w2 as `gc=ohan` (initial o) and w3 as `gc=ahan` (initial a). GC therefore distinguishes the two groups with two different glyph codes. AI-MUSE, trained on ZL without this page, reads the second group with `a` against ZL's `o`. The two AI readers passed the control thresholds (B: 8/8 for `a`, 7/8 for `o`, 5/6 local; D: 7/8, 8/8, 5/6; required 7/8 and 5/6) but did not agree on the decisive stroke at w3.

### 4.2 Consequence in the corpus (A1)

Full ZL corpus (all 39 026 tokens):

| quantity | as transcribed | if w3 = `akain` | Codex register (their scope) |
|---|---:|---:|---:|
| `okain` tokens | **141** (53 pages) | **140** | 77 → 76 (15 sheets) |
| `akain` tokens | **1** (f79v.27 only) | **2** | 0 → 1 |
| adjacent equal pairs | **301** | **300** | 89 → 88 doublets |

The register numbers and the full-corpus numbers have different scopes (the register is a 1 820-position sample) but the same direction and the same size of change (-1/+1/-1). Two structural facts are new: **`okain.okain` occurs exactly once in ZL and exactly once in IT, both at f106r.45**; and `akain` in ZL (f79v.27), `akain` in IT (f104v.39) and `ahan` in GC (f106r.45) are each a hapax of their edition. In GC, `ohan` occurs 129 times but `ahan` only once. A repetition-based key therefore has no independent `okain` doublet witness at all, and the `a` reading would create a second `akain` in ZL.

Exploratory bigram check: `okain` is followed by `otar` once in ZL and once in IT (the line itself); after the change the sequence would contain `okain.akain` and `akain.otar`, both unattested elsewhere. This is self-referential and has no discriminative value.

### 4.3 Twin attestation (A2)

In ZL, 8 002 types (alphabetic only), of which **2 126** begin with o or a; **268** have an attested twin (12.61 % by type, **52.04 %** weighted by token frequency). Examples: `okain/akain`, `ar/or`, `aiin/oiin`, `al/ol`. Among the 34 distinct o/a-initial words that occur in adjacent equal pairs, **20 (58.82 %)** have an attested twin - `okain` is one of them.

Under the pre-registered bands: the type share (12.6 %) falls in the 10-50 % band, so no general verdict is drawn; the adjacent-pair share (58.8 %) is ≥ 50 %, i.e. for words seen in doublets, exact repetition is ambiguous evidence and a repetition-based key must list its exceptions. Caveat: 20/34 has a wide binomial interval (roughly 40-75 % at 95 %), so the ≥ 50 % call is fragile; and an attested twin only makes the alternative reading *plausible*, it does not show that an error occurred.

### 4.4 Edition contest at the surveyed doublets (A3)

The pre-registered join is invalid: the register's word numbering follows the IT tokenization. At f106r.45 the register has w2 = first `okain`, while ZL splits the opening `y,sheedal` into two tokens. Result of the registered run: 89 rows, 79 `same`, 8 `other` (all artifacts of the slot shift), 2 `unalignable` (including the focal row), **0 flipped**. We report this as a negative for the naive join.

**Post-hoc sensitivity (not pre-registered):** using IT as the slot reference, all **89/89** register words are found at the expected IT slot, and ZL reads the **same initial 89/89** times. So between the two EVA editions, none of the 89 doublets has a contested initial. GC initials were available for only 3 of the 89 rows (o 1, a 1, A 1), too few to test.

This is consistent with the Codex survey: 26 of the 89 doublets had an admissible initial and length, 14 allowed an initial comparison, and only f106r.45 changed (pair `oa`). The editions are stable; the contest appears only in image-derived calls and in GC.

### 4.5 The key-free sheet (A4) - pass

| check | result |
|---|---|
| 34 cards V01-V34 in ESSAI.md | yes (exactly the set) |
| groups | 16 paired, 6 local, 12 probes |
| answers.csv | 34 rows, every answer field blank |
| atelier.html | 0 occurrences of `okain`, `akain`, `ahan`, `ohan` |
| 34 published image URLs | 34/34 match `regions.csv` |

The sheet is key-free and complete. Blinding caveat, recorded separately: the reference answers are public in the same repository the sheet links to (`cartes/V.csv` transcription column filled 34/34; `avis/decisions.csv` `ref` column 34/34). A reader who follows the links can see the key. No external answer exists: `answers.csv` is blank and the only recorded readers are the two internal AI agents B and D. External human evaluation is still missing.

### 4.6 Committed predictions (A5)

| branch | okain (register) | akain | doublets | ZL full corpus okain |
|---|---:|---:|---:|---:|
| w3 = `o` | 77 (15 sheets) | 0 | 89 | 141 |
| w3 = `a` | 76 (15 sheets) | 1 | 88 | 140 |

Both branches are committed now. The decision rule is the one already fixed in LECTEURS.md (descending right stroke seen → `a`; not seen → `o`; uncertainty is no success; both readers must pass the 7/8 and 5/6 controls). No rule will be adjusted after the future reading.

## 5. What is missing, and why text alone cannot close it

The pending object is the shape of one stroke on parchment: whether the second group at f106r.45 begins with a closed loop (`o`) or with a descending right stroke (`a`). Text files contain only decisions already made by transcribers. Every statistic computed over them is a function of the very choice being disputed, so no text-only test can break the tie without circularity. The editions split exactly where it matters (GC says `a`, ZL and IT say `o`), and the other witnesses are either conversions of the same testimony (Tiltman/LSI, FG) or image-derived calls (AI-MUSE, contour, AI readers), which already disagree among themselves.

What is missing, exactly:

1. **An independent human reading of the stroke**, by a paleographer who has not seen the editions or the AI calls, on the high-resolution Yale image (IIIF object 1006260; region 855,3092,82,76 or the context 526,3010,735,205), using the pre-registered D criterion. At least two readers; the V-sheet controls (thresholds 7/8 and 5/6) are already fixed.
2. **Or a new physical image** (multispectral, or another photograph) that separates the end of the stroke from neighbouring ink - the Codex's own stated best hope.
3. **For the sheet**: external readers recruited and distributed a copy that is not linked to the repository that contains the key. This is a logistics gap, not a data gap.

What we established instead: the exact witness state, the full consequence set (both scopes), the uniqueness of the disputed doublet, the twin-attestation rate, the edition stability of the 89 surveyed doublets, the key-free/complete status of the sheet, and a committed two-branch prediction table. That is the complete text-side closure available.

## 6. Limitations

- No images were read in this study; nothing here adjudicates the stroke. The author had read the Codex key before any analysis, so no blinded reading was possible.
- ZL and IT share transcription conventions (a/o is systematic between them: 341 + 149 substitutions in wave1/b1-corpus), so their agreement is not independent evidence.
- GC uses a different alphabet (v101); only 3 of the 89 doublet rows had GC initials in the register. GC's `a`/`o` glyph codes are not proven equivalent to EVA `a`/`o`.
- The twin test measures plausibility of the alternative reading, not its occurrence.
- The post-hoc A3 fix is not pre-registered; it is a sensitivity analysis.
- Small samples: 34 doublet word types, 14 comparable image doublets, 2 AI readers.
- The Codex numbers (77→76, 89→88, 26/14) are quoted from their public files, not recomputed on their register.

## 7. Next test

1. Get two external readers (human, or AI with declared training sources and a bifolio split) to fill the V sheet without browsing the repository; score with `score.py` (`--submitted`). This closes the "external evaluation" clause as far as a single sheet can.
2. For f106r.45 itself: a paleographic reading of w3 on the Yale IIIF crop, blind to editions, with the D criterion; report F, D, G separately and keep abstentions. This is the only test that can close the initials question.
3. If both readers cannot resolve it, the remaining route is a new physical image; no further text analysis is expected to add information.
