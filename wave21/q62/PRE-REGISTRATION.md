# PRE-REGISTRATION - Q62

Workstream Q62, folder `wave21/q62/`, date 2026-12-17. Written after reading the Q62
entry (OPEN_QUESTIONS_MAP.md), `docs/PISTES.md` (section *Procede de fabrication*), the
Codex fabrication `RAPPORT.md` / `PROTOCOLE.md`, and our `wave3/c5-schwartz` and
`wave8/h1-line-filling` reports - these define the question - but **before any
computation on the fetched evaluation JSONs** and before running any generator.

## Question

Q62: *Fabrication procedure: have the whole set re-read before adding another gesture
to the no-message model.* Source: `docs/PISTES.md` (*Procede de fabrication*), whose
last line is: "Suite conseillee : faire relire l'ensemble avant d'ajouter un geste."

The question is method, not manuscript: before extending the Codex no-message
fabrication procedure with one more gesture, should the whole battery of measures be
re-read jointly? And, if yes, what does that re-read show?

## Material

Codex repo `alxbouchard/voynich-research`, folder
`research/2026-12-19-fabrication/` (main tree, fetched 2026-12-17):

- 30-draw evaluations: `BRUIT.json` (v3, groups B and A, seeds 101-130),
  `EVALUATION3_bruit.json` (v3 re-tuned on noise, seeds 201-230),
  `EVALUATION4.json` (v4, first scoring, seeds 301-330),
  `EVALUATION4b.json` (v4, corrected scoring, seeds 401-430),
  `EVALUATION4_A_sans_retouche.json` (seeds 501-530),
  `EVALUATION4_A_reglee.json` (seeds 601-630), and `EVALUATION5_A`,
  `EVALUATION5_B_sans_retouche`, `EVALUATION6_A`, `EVALUATION6_B_sans_retouche`,
  `EVALUATION7_A`, `EVALUATION7_B_sans_retouche` (30 draws each).
- 3-seed evaluations: `EVALUATION.json` (v1, 11 measures), `EVALUATION2.json` (v2),
  `EVALUATION3.json` (v3).
- `REFERENCES.json` (manuscript reference values, ZL and IT, groups A and B),
  `INTERVALLES2.json`, `FORMES.json`, `batterie.py`, `fabriquer4.py`, `PROTOCOLE.md`.

Our own material: `wave2/e1-bounds/src/vstats.py` (copied in
`wave8/h1-line-filling/src/vstats.py`), `wave8/h1-line-filling/src/h1lib.py`,
`wave8/h1-line-filling/src/ivtff.py`, and the shared transcription
`tmp/voynich-2026-12-16/ZL3b-n.txt`.

## Part I - whole-set re-read of the Codex version sequence

### Definitions (fixed now)

- **Gap**: the manuscript ZL value of a measure is outside [min, max] of the 30 draws
  of that version and group (the Codex rule of 24 December). For 3-seed versions the
  range is over 3 draws and the gap is reported separately as weak.
- **Battery**: the 13 measures of the 30-draw files.
- **Order family** (7): `repetition_immediate_rapport`, `ressemblance_voisins_ecart`,
  `debut_de_ligne_bits`, `fin_de_ligne_bits`, `alignement_vertical_rapport`,
  `suites_repetees_rapport`, `sens_ordre_des_mots_ecart`.
- **Vocabulary family** (6): `types_par_mot`, `part_mots_uniques`, `longueur_moyenne`,
  `entropie_signe_suivant_bits`, `mots_existants`, `formes_existantes`.
- **Standardized residual** d_m = (median of draws - ZL value) / max(SD of draws,
  0.05 * |ZL value|) (the corrected-scoring idea of 28 December, applied to the
  published draws). Negative = the procedure is below the manuscript.
- **Flip**: between two consecutive 30-draw versions of the same group, a measure
  *closes* (gap -> in range) or *opens* (in range -> gap).
- **B chain** (temporal order): v3 (BRUIT B) -> v3t (EVALUATION3_bruit) -> v4
  (EVALUATION4) -> v4b (EVALUATION4b) -> v5B -> v6B -> v7B.
- **A chain**: v3 (BRUIT A) -> v4A-untouched -> v4A-tuned -> v5A -> v6A -> v7A.
- **Admissibility of a new gesture version V' after V** (our formalization of
  "re-read the whole set"): (a) gaps(V') < gaps(V); (b) no measure in range in V is a
  gap in V'; (c) when V' is also evaluated on the other page group, gaps_other(V')
  <= gaps_other(V) + 1.

### Predictions (Part I)

- **P1 (reproduction control)**: our gap counts equal the counts printed in the Codex
  RAPPORT for all 9 printed 30-draw values: v3 B 9; v3t B 8; v4 B 10; v4b B 7;
  v4 on A 10; v4 on A tuned 9; v3 A 7; v7 A 8; v7 B 11. Success: at least 8/9 exact;
  any miss must be explained by the scoring table used.
- **P2 (churn)**: in the B chain, at least 3 of the 6 transitions have at least one
  opened measure, and the total number of opens is at least 4.
- **P3 (no net progress)**: gaps(v7B) >= gaps(v3B) (= 9).
- **P4 (residual direction)**: in every 30-draw B version after v3, the vocabulary
  family carries at least 0.5 of ||d||^2; and cos(d_v4b, d_v6B) >= 0.5.
- **P5 (persistence)**: `part_mots_uniques` is a gap in every version of group B
  where it is measured (v2, v3, v3t, v4, v4b, v5, v6, v7; v1 lacks the measure); and
  at least 4 of the 6 vocabulary measures are gaps in at least 5 of the 6 30-draw B
  versions, against at most 3 of the 7 order measures.
- **P6 (A/B transfer)**: gaps(v4 with B settings on A) >= gaps(v3 on A) + 2; and
  gaps(v4 with B settings on A) > gaps(v4 tuned on A).
- **P7 (admissibility)**: at most 1 of the 6 B-chain transitions satisfies (a), (b)
  and (c) together.

## Part II - one gesture, one tradeoff: adjacent copy on the ZL lexicon

Motivation: C5's next test 2 ("reaching S_dep = 0.18 requires most adjacent pairs
to be near-exact copies, which would collapse the type count").

### Design (fixed now)

- Corpus: ZL prose (P) lines, clean tokens `^[a-z]{1,20}$`, as in H1.
- Base generator: unigram draw from the ZL lexicon, observed number of slots per
  line (H1 `UNI` mode).
- Gesture: with probability p, a non-initial token is a copy of the previous clean
token with edits - per glyph substitution 0.2 (uniform over the glyph alphabet of
the corpus), insertion 0.05, deletion 0.05; otherwise a fresh unigram draw. Line
  initial tokens are always fresh.
- Grid: p in {0, 0.02, 0.05, 0.08, 0.12, 0.20, 0.40}; 5 seeds (20261217 + r).
- Measures per corpus: S_dep (bits, 999 within-line permutations, same code as C5/H1),
  hapax rate, tokens/types, immediate-repetition ratio (observed equal adjacent
  pairs / mean over 30 within-page shuffles, pages = blocks of 30 lines, Codex
  definition), register Cramer V (B6 classes, `register_stats` of H1).
- Reference values: ZL S_dep 0.1800 (C5) / 0.1862 (H1), hapax 0.6927, TTR 4.7865,
  register V 0.1127. ZL repetition ratio 1.35 with accepted range 1.08-1.62
  (Codex REFERENCES.json / RAPPORT).

### Predictions (Part II)

- **P8 (controls)**: S_dep(p=0) in [-0.01, 0.01]; S_dep(p=0.4) >= 0.3.
- **P9 (closable)**: the smallest p with S_dep >= 0.17 is <= 0.12.
- **P10 (tradeoff)**: at that p*, hapax <= 0.60, tokens/types >= 5.10, register V
  <= 0.05, and repetition ratio >= 1.62 (above the manuscript's accepted maximum).
- **P11 (no joint solution)**: no p in the grid has S_dep in [0.17, 0.19] AND
  hapax >= 0.66 AND tokens/types <= 4.89 AND repetition ratio <= 1.62.

## What would close Q62

Q62 is **closed** if the whole-set re-read shows that no gesture after v3 gives a
strict joint improvement (P3/P7 direction) and the residual is dominated by one
measure family (P4/P5 direction): the recommendation is then confirmed as a rule,
and the missing piece - a model of word formation that produces many rare but
well-formed forms - is named and is not a tuning question. Q62 stays **open** if
some gesture yields a strict improvement on all measures in both page groups.

## Deviations

1. **P5 counting.** The text says "5 of the 6 30-draw B versions"; there are 7
   (the v3 noise file plus six evaluations). Evaluated as "at least 5 of 7"; no
   threshold change in substance.
2. **P5 and v1.** The text says v1 lacks `part_mots_uniques`; v1 does measure it.
   The prediction holds a fortiori (the measure is a gap in v1 too).
3. **P4 falsified.** Only 1 of 6 post-v3 versions has a vocabulary share >= 0.5
   (v4 corrected, 0.72), and cosine(v4 corrected, v6) = 0.36 < 0.5. Reported as a
   negative, not re-interpreted.
4. **Part IIa first run.** The first implementation of S_dep paired first(w_i) with
   last(w_{i+1}); the pairing is corrected to last(w_i)-first(w_{i+1}) and the ZL
   reference re-checked against H1 (0.1853 here, 0.1862 in H1). The first run's
   S_dep values are discarded; its other measures are unchanged by the fix. All
   IIa numbers in REPORT.md come from the corrected run.
5. **Part IIb added** after the IIa results, by Addendum 1 (written before the IIb
   run).
6. **Repetition ratio page unit.** For ZL, real manuscript pages are used
   (1.2929); for generated text, blocks of 30 lines (the Codex convention for its
   Timm control). The Codex ZL value under its own definition is 1.35. P10's
   threshold (>= 1.62) is the published Codex interval bound, unchanged.
7. **Part II ZL references** are computed on prose lines only (35,075 tokens), so
   tokens/types is 4.83 (canonical 4.79) and hapax 0.690 (canonical 0.693).
8. The Codex RAPPORT and PISTES prose were read before this document was written;
   that is inherent to the question definition. No draw-level outcome was computed
   before it.

## Addendum 1 (2026-12-17) - Part IIb: the gesture that targets the edge coupling

Written after the Part IIa run (adjacent copy) and before running Part IIb. What was
seen in IIa: adjacent copying does not move S_dep (0.011 at p = 0.4), it lowers the
immediate-repetition ratio and the token/type ratio; the copy gesture acts on whole-word
similarity, not on the last-to-first edge. In the first run my S_dep code paired
first(w_i) with last(w_{i+1}); the pairing is corrected to last(w_i) with first(w_{i+1})
and the ZL reference is re-checked against H1's 0.1862 before any IIb result is read.

**Reason for the extension**: test the gesture that does target the edge coupling,
the Codex's gesture 4 ("accorder le debut du mot avec la fin du precedent").

**Design.** Same base generator and measures as Part IIa. Gesture: with probability q,
replace the first glyph of the token by a glyph drawn from the empirical ZL
distribution P(first glyph of a word | last glyph of the previous word), add-0.5
smoothed over the corpus glyph alphabet. q in {0, 0.1, 0.25, 0.5, 1.0}; 5 seeds
(20261217 + r); line-initial tokens are not touched (no previous word in the line).
Additional descriptive measure: share of tokens whose form exists in the ZL clean
vocabulary.

**Predictions.**
- **P12 (controls)**: S_dep(q=0) in [-0.01, 0.01]; S_dep(q=1.0) >= 0.12.
- **P13 (dose)**: S_dep increases with q (Spearman >= 0.8 over the 5 means).
- **P14 (cost)**: at q = 1.0, tokens/types <= 4.60 (below the ZL reference 4.83 by
  more than 0.2) and the share of tokens whose form exists in ZL falls below 0.75.
- **P15 (no joint solution)**: no q has S_dep in [0.17, 0.19] AND hapax <= 0.72 AND
  tokens/types >= 4.69.

As before: every departure from this document is logged in the Deviations section.
