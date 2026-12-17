# REPORT.md - Q06 general requirement

Workstream Q06, wave 15, Voynich assault, 2026-12-16. Folder: `wave15/q06-general-requirement/`.
Pre-registration: `PRE-REGISTRATION.md`, written before any statistic of this wave was
computed (one amendment added before the run, on the F4 Monte-Carlo tolerance).
No word of Beinecke MS 408 is assigned a meaning in this report.

## Résumé (français)

**Question.** Q06 (`docs/PISTES.md`, bloc après les études 158-160) : une règle nouvelle
doit départager des lectures concurrentes sur une information indépendante et refuser
des leurres construits avec les mêmes raccords ; une seconde copie, une glose sans
ambiguïté ou une méthode historiquement documentée pourraient fournir une prédiction
externe. **Source.** alxbouchard/voynich-research, plus nos vagues 7 (E4, G3).
**Données.** ZL3b-n.txt (20 002 jetons, 2 589 lignes) et IT2a-n.txt (20 004 jetons,
2 607 lignes), plus le certificat `proofs.json` du dépôt pour f70v1.12.
**Méthode.** Échelle de six leurres préservant de plus en plus de structure
(mélange global, mélange par ligne, trajet eulérien des bigrammes de mots, renommage
bijectif de l'alphabet, échanges préservant les bigrammes de glyphes, échanges de mots
à bords identiques) contre sept statistiques, 20 répliques par niveau ; vérification
exacte du cas f70v1.12. **Résultats.** Toute statistique est aveugle à au moins un
niveau ; h2 l'est aux six niveaux ; le renommage bijectif n'est refusé par aucune
(écarts <= 4,4e-16) ; 27 des 29 prédictions préenregistrées se vérifient (2 réfutations :
h2 sous mélange global et par ligne) ; 2^433,7 arrangements gardent exactement les
bords, les longueurs et les lignes du texte ZL ; pour f70v1.12, dx = dy = [3/4, 5/7,
6/7, 6/7], somme 89/28, et 100 000 pondérations tirées donnent un écart maximal nul.
**Limites.** Les leurres sont synthétiques, non historiquement plausibles ; F4 porte
une erreur de Monte-Carlo ; une seule graine ; le panneau de statistiques n'est pas
exhaustif. **Prochain test.** Seulement externe : annotation indépendante des frontières
sur les images de Yale, essai physique encre-plume, ou découverte documentaire (seconde
copie, glose datée) - aucun test textuel ne peut plus faire progresser Q06.

## Question

Q06, from `docs/PISTES.md` (repo state: open; our map status: partial, wave7/e4-decisive):

> "A new rule should discriminate competing readings on independent information and
> refuse decoys built with the same connections. A second copy, an unambiguous gloss
> or a historically documented method could supply an external prediction. Modifying
> the weights of the four distances of f70v1.12 cannot break their equality."

Three clauses are packed in it:
- **C1 independence** - the rule is chosen on information independent of its evaluation;
- **C2 decoy refusal** - the rule refuses decoys built with the same connections ("raccords");
- **C3 external prediction** - a second copy, a gloss, or a documented method could supply it.

## Sources

External, read-only (saved copies in `data/codex/`):
- `docs/PISTES.md` (Q06 block; full file in `data/PISTES.md`),
- `.github/ISSUE_TEMPLATE/discriminating-test.md` - the repo's own template for a
  discriminating test, which already asks for "the unit of independence", a "blind
  labels or untouched evaluation split" and "a check that another team can carry out
  without the answer",
- `research/2026-12-15-le-debut-du-cercle/RAPPORT.md` (studies 158-160) and
  `resultats/proofs.json` (the exact-fraction certificate for the ring ties),
- `research/2026-12-15-deux-couronnes/DECISIONS.md` (the three pre-measurement questions).

Internal: `wave7/e4-decisive/REPORT.md` (decisive-test design and EIG ranking) and
`wave7/g3-positional-null/REPORT.md` (nulls and calibration), which are the waves the
open-questions map attaches to Q06.

## Data

- ZL3b-n.txt (EVA-) and IT2a-n.txt (EVA-T), shared read-only,
  `tmp/voynich-2026-12-16/`. Prose lines only, tokens matching `^[a-z]{1,20}$`,
  lowercased, lines taken in order up to 20,000 clean tokens (the G3 convention):
  - ZL: 20 002 tokens, 2 589 lines;
  - IT: 20 004 tokens, 2 607 lines.
- The repo's `proofs.json`: f70v1.12 distances, verified there on 41 tours.

## Method

### 1. Formal core

Let S be a rule and C the connections it uses. If a decoy D preserves C, then
S(D) = S(x) by construction. So **C2 read literally is unsatisfiable**: for any rule,
"the connections it uses" defines a decoy class that it cannot refuse. C2 is
meaningful only relative to a *declared* decoy class, and then it becomes: the rule's
connections must be independently justified, and the evaluation must be held out
(C1). C3 is not a text property at all.

### 2. Ring case, closed by proof

For f70v1.12 the two candidate words have the same multiset of distances to their four
neighbours. Any weighted score is a function of that multiset, so no weighting can
separate them. `src/ring_invariance.py` reads the repo's certificate with exact
fractions and samples weightings.

### 3. Decoy ladder (pre-registered)

Six decoy levels, all keeping line lengths and token counts, applied to ZL and IT,
20 replicates each, seed 20261216:

| Level | What it preserves |
|---|---|
| D0 UNI | global token multiset only (global shuffle, re-sliced into the lines) |
| D1 LINE | each line's token multiset |
| D2 WBIG | every adjacent word pair (per-line Eulerian trail, endpoints fixed) |
| D3 GRELAB | all glyph structure up to a bijective renaming of the alphabet |
| D4 GBIG | the within-word glyph bigram multiset (context-matched swaps) |
| D5 XCHG | every word-boundary glyph, word length and line membership (f70v1.12 move) |

Seven statistics, defined as in our waves: S_dep = I(last glyph; first glyph of the
next word); F4 = S_dep minus its 499-permutation within-line mean; F7b = position NMI
of the last glyph; h2 = H(next glyph | current glyph) within words; MIw = I(word; next
word); LFP = line-final length preference; TTR = type/token ratio. Code:
`src/decoy_battery.py`, summary `src/summarize.py`.

## Results

### 1. The ring exchange: exact invariance (closes the f70v1.12 part)

From the repo's certificate, in all four preparations (ZL joined/split, IT joined/split):

- dx = dy = [3/4, 5/7, 6/7, 6/7], sum 89/28 for both words;
- 100 000 weightings drawn from a Dirichlet distribution: **max |weighted score difference| = 0.0** exactly (`data/ring_invariance.json`).

The invariance holds for every vector in R^4 by algebra, not just for the sample. The
repo's own photograph check (32 arcs with a clear clockwise turn) shows that the image,
not the text, distinguishes the two placements. That part of Q06 is **closed**: no
text-derived weighting can break the tie; only an imaging/manual observation can.

### 2. The decoy ladder: no statistic refuses all decoys

Verdicts (B = blind, |mean - real| <= max(3 SD, 1e-9); S = sensitive), ZL, 20 replicates
(IT identical in every verdict; full table in `data/summary.json`):

| stat | real | D0 | D1 | D2 | D3 | D4 | D5 | blind |
|---|---|---|---|---|---|---|---|---|
| S_dep | 0.1922 | S | S | **B** | **B** | S | **B** | 3/6 |
| F4 | 0.1702 | S | S | **B** | **B** | S | **B** | 3/6 |
| F7b | 0.0279 | S | S | **B** | **B** | S | **B** | 3/6 |
| h2 | 2.0770 | **B** | **B** | **B** | **B** | **B** | **B** | 6/6 |
| MIw | 5.6469 | S | S | **B** | **B** | S | S | 2/6 |
| LFP | -0.3595 | S | **B** | **B** | **B** | **B** | **B** | 4/6 |
| TTR | 0.2254 | **B** | **B** | **B** | **B** | S | **B** | 5/6 |

Key numbers:
- On every blind cell the deviation is at machine precision: max |diff| 2.8e-17 to
  4.4e-16 for the exact statistics; F4 1.4e-5 (ZL) and 4.1e-5 (IT), inside 3
  Monte-Carlo SE of its 499-draw permutation mean.
- **h2 is blind to all six levels.** It is a function of the within-word bigram
  multiset, which every reordering preserves; 20/20 replicates differ by < 1e-15.
- **D3 GRELAB is refused by none of the seven statistics** (all label-agnostic). A
  consistent renaming keeps every connection and changes every glyph name.
- Every statistic is blind to at least two levels; the mean is 3.7/6.
- Pre-registered prediction score: 27 of 29 scored cells confirmed (93.1%). The two
  failures are h2 under D0 and D1, predicted sensitive and measured exactly
  invariant; the analytic reason is the one above, and the failure is the most
  informative single result of the battery. One further sentence of the
  pre-registration (MIw under D5) was internally inconsistent and is excluded; the
  measured change is -0.0043 bits (S).

### 3. How many texts share the same connections

For D5 (same boundary glyphs, lengths and lines), the number of distinct arrangements
per line is k! / prod(m_t!). Summed over the corpus:
- ZL: **2^433.7** arrangements (395 groups), about 10^130.6;
- IT: 2^455.3 arrangements (414 groups).

All of them have identical S_dep, F7b, LFP and word lengths. The repo's ring bound is
the same phenomenon: at least 14 376 960 circular orders of f67r1.5 keep both scores.

### 4. What the repo's own ring study already shows about Q06

- **C1 passes**: the direction rule is learned on prose of 24 supports and applied to
  41 rings of hand 4, with no training on the rings; it predicts the edited direction
  32/41 (ZL joined), 38/41 (ZL split), 36/41 (IT), and none of 4 999 shuffles reaches
  these counts.
- **C2 fails**: 1 000/1 000 generated no-message sequences with oriented connections
  are accepted by the same rule. A decoy built with the same connections is not refused.
- **C3 is what remains**: the photograph distinguishes f70v1.12 where the four
  distances cannot. Study 160's neighbour-similarity rule also chose the right place
  in only 28/51, 27/53, 33/63 pairs against the 75% a copying workshop would give
  (p = 0.0014, 0.00014, 0.00009).

### 5. Independence in practice (C1)

The repo's own test template already asks for the unit of independence and a blind
evaluation split. In our project, 68 of the 78 workstream folders of waves 1-14
contain a PRE-REGISTRATION.md (87%), and 79 REPORT.md files record what was done. C1 is
therefore a process requirement that is operational, not an empirical unknown.

## Answer to Q06

**What is established.** (i) C2 in its literal form cannot be satisfied by any rule:
a decoy that preserves the connections a rule uses is scored identically, and we
measured this for seven statistics over six decoy classes - every statistic is blind
to at least two classes, h2 to all six, and a bijective renaming is refused by none.
(ii) The f70v1.12 tie is closed by algebra: any weighting is invariant, with the
certificate's exact fractions and zero weighted difference on 100 000 sampled
weightings. (iii) C1 is a design property, already required by the repo's template and
practised in our waves (87% pre-registered). (iv) The direction rule of study 159 is
the worked example: it passes C1, fails C2 (1 000/1 000 decoys accepted; 2^433.7
boundary-identical texts in our own corpus count), and is only rescued by the images.

**What is missing.** The only information that can break such ties is external to the
text:
- a **second copy**: none is known in the documentary record reviewed by waves A1/A4;
- an **unambiguous gloss**: none exists - no word of MS 408 has a verified meaning;
- a **historically documented method**: none is tied to this volume; the documented
  cipher families tested in C7 do not reproduce the anomaly profile;
- **images**: the Yale IIIF facsimile exists (manifest in the shared data), and a
  photograph demonstrably separates f70v1.12, but what is missing is an independent
  annotation of ring boundaries and readings - a manual, blind imaging task, not a
  text computation;
- a **physical experiment**: ink and quill trials (X1/X3 modelled them, the filmed trial
  was never run) require the object.

**Why no further progress is possible from text alone.** Every text-internal rule is a
function of text features; for any such feature set one can build a text that keeps it
(we did, with exact numbers), so the tie cannot be broken by more text statistics. More
pages, more thresholds or more weights on the same rings cannot supply the missing
independent information - which is exactly what the repo's own decision note says.

**Status.** Q06 moves from *partial* to *addressed as a criterion*: the decoy clause is
answered in the negative (with proof and measurement), the independence clause is a
known design requirement, and the external-prediction clause is blocked on data that
does not exist in the text.

## Limitations

- The decoys are synthetic reorderings, not plausible alternative scribal productions:
  they test logical blindness, not historical plausibility.
- D2's randomized Eulerian trails are not uniformly distributed; D4 accepts swaps that
  yield unscribal sequences by design.
- F4 carries a 499-draw Monte-Carlo error; only its observed part is exactly invariant.
- One seed and one 20 000-token cut per corpus; the whole battery is a finite panel of
  seven statistics, chosen from our earlier waves, not an exhaustive family.
- The exact-invariance verdicts are theorems for the panel's definitions; the
  sensitivity verdicts are empirical at this sample size.
- The ring certificate is the repo's data, re-read exactly but not re-derived from the
  images here.

## Next test

None on the text. The only tests that could advance Q06 are external: (1) blind,
independent annotation of the 41 ring boundaries and readings on the Yale images, with
the direction rule frozen; (2) the filmed quill/ink trial of X1/X3 on comparable
material; (3) a documentary search for a second copy or a dated, aligned gloss. Each
needs images, the physical object, or an archive - not another statistic on the same
pages.

## Files

- `REPORT.md` - this report; `PRE-REGISTRATION.md` - pre-registration and its one amendment.
- `src/decoy_battery.py` - decoy ladder and statistics; `src/ivtff.py` - shared parser (copied).
- `src/summarize.py` - verdict table; `src/ring_invariance.py` - exact f70v1.12 check;
  `src/tie_counts.py` - number of boundary-identical arrangements.
- `data/decoy_results.json` (242 records), `data/summary.json`, `data/ring_invariance.json`,
  `data/tie_counts.json`, `data/decoy_run.log`.
- `data/PISTES.md`, `data/codex/` - read-only copies of the external sources.
