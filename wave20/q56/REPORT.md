# Q56 · Free paths between pages and context-dependent abbreviations

**Workstream Q56, wave 20, 2026-12-17. No decipherment, no translation.**
This report answers an open question left by the Codex-built project
[alxbouchard/voynich-research](https://github.com/alxbouchard/voynich-research)
after its within-line grid study (2026-12-12). Pre-registration:
[PRE-REGISTRATION.md](PRE-REGISTRATION.md), written before any Q56 statistic was computed.

## Résumé (français)

La question Q56 laisse trois points ouverts après l'étude de grille du projet Codex : d'autres unités que
le signe groupé, des abréviations dépendant du contexte, et des parcours libres entre pages. Je rejoue le
test sur nos deux transcriptions : l'ordre écrit gagne dans les deux sens pour les caractères EVA, pour
les graphèmes standards (`ch`, `sh`, `ee`, `ii`, `iin`) et pour un modèle d'ordre 2 ; le lecteur récupère
22/22 grilles imposées sur le latin, et aucune grille n'est acceptée sur le témoin Timm. Le gain d'ordre 2
du Voynich (0,195 bit) est inférieur à celui du latin (0,420) : rien n'indique une dépendance de contexte
anormale. Pour les pages, le fait décisif est structurel : 205 pages sur 207 commencent un paragraphe et un
seul saut de page interrompt un paragraphe, donc il n'existe aucun fil textuel entre pages qu'un parcours
pourrait réordonner. Le test d'entrelacement aligné par lignes ne détecte rien, mais un contrôle synthétique
montre qu'il ne peut même pas détecter un entrelacement connu sur du texte de type Voynich. Conclusion :
Q56 est fermée pour l'unité et le contexte jusqu'à l'ordre 2, et non décidable à partir du texte seul pour
les parcours entre pages.

## 1. Question and sources

Q56 of `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from `docs/PISTES.md` of the Codex repo:

> Line grids 2-12 columns: written order wins in both directions, but free paths between pages and
> context-dependent abbreviations are not covered.

Sources read: the PISTES.md line (study of 2026-12-12), the Codex study report
`research/2026-12-12-unites-de-lecture/grille/RAPPORT.md` (written order wins on ZL A/B and IT A/B after
recovering 528/528 imposed grids on Latin and Italian passages, zero alarms on 73 negative witnesses), and
our `wave2/b6-line-grammar/REPORT.md` and `wave7/g1-position-dependence/REPORT.md`. The Codex study's own
scope note leaves open "paths over whole pages, rules that change from line to line, and writings where the
unit to move differs from the grouped sign".

## 2. Data

| Source | Content | Lines used | Size |
|---|---|---|---|
| ZL3b-n.txt (md5 1b9c653b4194b6841cb2f010558de1c8) | EVA-, P0 lines | 4,103 | 173,333 units |
| IT2a-n.txt (md5 0e7b3a6a3053c7d35a52feed8ff103de) | EVA-T, P0 lines | 4,090 | 174,150 units |
| latin_pg218.txt (md5 1d5c6ec1bba888df4ac940377dc9d765) | Caesar, Latin prose | 2,152 lines (wave2 recut) | 20,547 words |
| timm_selfcitation.txt (md5 494fe25e52fbad2c0b365157d99f1678) | Timm/Schinner-style generator | 38,000 words | wave2/e1-bounds |

Cleaning follows B6: paragraph-type lines only, clean tokens `^[a-z]{1,20}$`, markers kept
(`@`/`*` = paragraph start, `+` = continuation, `=` = paragraph end). GC2a is excluded (v101 alphabet,
not EVA-comparable).

## 3. Method

Everything is fixed in [PRE-REGISTRATION.md](PRE-REGISTRATION.md). Summary:

- **Part A, within-line grids.** Lines with at least 16 units; TRAIN/TEST split by quire (alternate
  quires). Interpolated Markov models, order 1 and order 2, smoothing fixed a priori (alpha = 10, half-count
  unigram base, UNK for unseen test units). For every line and grid width C = 2..12, the forward columnar
  permutation and its inverse are scored against written order in bits per transition; 99% bootstrap CI
  over lines (1,999 resamples, seed 20261217). A grid is **accepted** iff gain >= 0.10 bits and CI lower
  bound > 0. Conditions: A1 = EVA chars x order-1, A2 = standard graphemes x order-1, A3 = EVA chars x
  order-2, on ZL and IT.
- **Calibration.** Latin re-cut to the ZL line lengths: each grid is *imposed* on held-out lines and must
  be recovered via its inverse (22/22 required for power). Natural Latin and natural Timm lines: no grid
  may be accepted.
- **Part B, page paths.** Written pairs W (page i last line -> page i+1 first line, when the next page
  starts mid-paragraph) and row-aligned interleave pairs I (line j of page i -> line j of page i+1).
  Score = log2 P(start | end) under an order-1 model trained on within-line transitions; null = same end,
  start drawn from continuation line starts (200 draws); 99% bootstrap CI over pairs. Controls: Latin
  wrapped into the ZL page structure (written must be positive), the same Latin written row-major into the
  page slots (interleave must be positive and beat written), shuffled pages (both ~0).
- **Part D, line-varying rules.** Post-hoc best-of-23 order per line on ZL and Timm.

## 4. Results

### 4.1 Part A - written order wins under every unit and model order

| Condition | TRAIN / TEST lines | Grids accepted (of 22) | Best grid gain (bits/transition) [99% CI] |
|---|---|---|---|
| ZL-U1-M1 | 1,930 / 2,042 | **0** | -4.191 [-4.228, -4.149] |
| ZL-U1-M2 | 1,930 / 2,042 | **0** | -5.427 [-5.468, -5.385] |
| ZL-U2-M1 | 1,842 / 1,984 | **0** | -3.773 [-3.819, -3.729] |
| IT-U1-M1 | 1,933 / 2,034 | **0** | -4.143 [-4.181, -4.101] |
| IT-U1-M2 | 1,933 / 2,034 | **0** | -5.354 [-5.392, -5.314] |
| IT-U2-M1 | 1,849 / 1,981 | **0** | -3.719 [-3.764, -3.673] |

Calibration: **22/22 imposed grids recovered** on Latin for both unitizations (U1 and U2), and **0 grids
accepted** on natural Latin and on natural Timm lines (U1 and U2). The reader has full power at these line
lengths; no grid comes within 3.7 bits of written order on the manuscript.

This replicates the Codex conclusion with independent code and extends it to the two open caveats that
are testable in text: the standard grapheme unit (A2) and a context-dependent order-2 predictor (A3).
Written order wins in ZL and IT in all three conditions.

### 4.2 Context gain - no sign of unusually context-dependent expansion

Order-2 minus order-1 held-out log-loss on the same positions (bits/transition, 99% CI over lines):

| Corpus | gain of order-2 | 99% CI | lines |
|---|---|---|---|
| ZL | **0.195** | [0.187, 0.202] | 2,042 |
| IT | **0.193** | [0.186, 0.202] | 2,034 |
| Latin (Caesar) | **0.420** | [0.407, 0.434] | 1,576 |
| Timm generator | 0.110 | [0.097, 0.121] | 2,641 |

The Voynich text is *less* dependent on a second predecessor than Latin prose, and more than the Timm
generator. A mechanism of context-dependent abbreviation would predict an unusually large context gain;
the measured gain is ordinary. This cannot distinguish an abbreviation from a language either way, but
it removes the anomaly: the context-dependence of the Voynich text at order 2 is within the range of
ordinary sequential texts, and the grid verdict does not change under an order-2 model.

### 4.3 Part B - page paths: no thread to test

Page-boundary structure (ZL, 207 pages; IT identical): **205 pages start with a new paragraph** (`@`),
1 with a continuation (`+`), 1 with a paragraph end (`=`); the last lines are 203 `+`, 4 `=`.
Boundary types: 200 (`+` -> `@`), 4 (`=` -> `@`), **1 (`+` -> `+`)**, 1 (`+` -> `=`). Exactly one page
boundary in the whole manuscript interrupts a paragraph (same in IT). The written-page pair test
therefore has **n = 1**.

| Corpus / control | W pairs | W delta | I pairs | I delta [99% CI] | I delta, local null |
|---|---|---|---|---|---|
| ZL | 1 | -3.94 | 2,940 | -0.097 [-0.196, -0.002] | -0.057 [-0.150, 0.030] |
| IT | 1 | -4.08 | 2,941 | -0.080 [-0.175, 0.013] | -0.052 [-0.145, 0.034] |
| Latin, written (control) | 186 | **+1.27 [0.92, 1.64]** | 2,269 | -0.020 [-0.139, 0.088] | - |
| Latin, synthetic interleave K=4 | 184 | +0.21 [-0.11, 0.55] | 2,279 | **+0.83 [0.71, 0.95]** | - |
| Latin, synthetic interleave K=2 | 186 | +0.25 [-0.12, 0.59] | 2,269 | **+0.52 [0.40, 0.63]** | - |
| Latin, shuffled pages | 183 | -0.29 [-0.71, 0.17] | 1,329 | -0.080 [-0.216, 0.056] | - |
| ZL, synthetic interleave K=4 (exploratory) | 1 | +2.41 | 2,940 | -0.026 [-0.137, 0.074] | +0.011 [-0.093, 0.109] |

The method works on Latin (written +1.27 bits; a known interleave +0.83 and +0.52 bits; shuffled ~0).
But the **exploratory Voynich-based positive control fails**: when the ZL text itself is written
row-major so that the interleave is the true path, the estimator returns ~0 (-0.026 global, +0.011 local).
The reason is visible in B6/G1: line-initial and line-final signs are strongly specialised in this text,
so a model trained on within-line transitions cannot recognise a true line-boundary continuation. The
pre-registered Latin power gate passes, but that power does not transfer to Voynich-like text.

Pre-registered verdict: **INCONCLUSIVE** (W CI lower bound is not positive; I CI lower bound is not
positive). No free path is supported, and no written path is supported either: the test has no power on
this text.

### 4.4 Part D - line-varying rules and post-hoc inflation

Per line, the best of the 23 columnar orders (chosen after seeing the data) gains on average
**2.1e-06 bits/transition** on ZL (90th percentile 0) versus 0.0068 on Timm. The average columnar grid is
-4.60 bits on ZL (Timm -1.09). Within the columnar family, choosing the rule per line buys nothing. A
general rule that may apply an arbitrary permutation per line has n! choices per line and can reproduce
any text: it is unfalsifiable from text alone, by construction.

## 5. Verdict on Q56

| Clause | Verdict | Basis |
|---|---|---|
| Unit ("the unit to move differs from the grouped sign") | **Closed** | A2: written order wins for standard graphemes in ZL and IT, with 22/22 calibration. |
| Context-dependent abbreviations ("rules that change from line to line" / context expansion) | **Closed up to order 2** | A3: written order wins under an order-2 model; order-2 gain 0.195 bits, below Latin's 0.420. Context dependence beyond order 2 is not excluded (Section 6). |
| Free paths between pages | **Not decidable from text alone** | Paragraphs are page-bounded (1 mid-paragraph page boundary in 207 pages); the interleave estimator has no power on Voynich-like text (demonstrated by a synthetic control). |
| Line-varying rules | **Not decidable in principle from text alone** | Post-hoc inflation measured; arbitrary per-line permutations are unfalsifiable. |

Q56 is therefore **closed for the unit clause and for context up to order 2**, and **closed as not
decidable from text alone** for page paths and line-varying rules. It is not closed in the sense of a
positive answer about a free path; no data available in text can give one.

## 6. What is missing, and why no further progress is possible from text alone

- **Page paths.** A page path is a claim about the order in which pages were written or read. The text is
  organised in self-contained page-sized paragraphs: every page starts a paragraph, and only one page in
  207 continues one. Any permutation of pages therefore leaves the same set of internally valid page
  texts. Ordering them would require knowing what they say (content) or an external witness of the
  physical order (quire structure, stains, page numbers, a source manuscript). None of this is in the
  text. Local n-gram statistics cannot fill the gap: the Voynich-based positive control shows that even a
  known interleave is invisible to them, because line edges are positionally specialised.
- **Context-dependent abbreviations.** Deciding whether a sign abbreviates different things in
  different contexts requires at least one known expansion to anchor the sign (a gloss, a manual, a
  parallel text). Without it, any context dependence can be redescribed as language, cipher or
  generator. Order-2 tests bound the strength of short-range context but cannot identify its cause.
- **Line-varying rules.** A rule allowed to change per line can map any line to any other; no statistic
  can reject it without a prior on the rule family. We quantified the columnar family instead.

## 7. Limitations

- Part A uses a fixed grapheme list (`ch, sh, ee, ii, iin`); an unknown segmentation (Q63's territory)
  could define different units. Order-2 is the only context order tested; higher orders are data-limited.
- The quire split keeps TRAIN and TEST disjoint by quire, but quires differ in section and hand; this is
  conservative for a positive grid claim, not for a negative one.
- EVA is a transcription convention; ZL and IT agree on only 47.5% of line token lists (B1), though both
  give the same verdict here.
- Part B's row-aligned interleave is one path family; other free paths (diagonal, non-aligned, reversed)
  are not individually tested. The W sample is n = 1.
- The local null and the Voynich-based synthetic interleave are exploratory, added after the
  pre-registered runs; they do not change the pre-registered verdict.
- Bootstrap CIs treat lines (Part A) or pairs (Part B) as exchangeable; dependencies across lines are
  not modelled.

## 8. Next test

1. **Reopen only with an external anchor:** a page-ordered witness (quire/bifolio structure from the
   material record, or a source text), which would let page paths be tested against something other than
   the text itself.
2. A **word-level or paragraph-level** model of page boundaries, trained on paragraph starts, to test
   whether page-first paragraphs differ from mid-page paragraphs (a layout question, not a path question).
3. For abbreviations: calibrate order-2/3 gains on a Latin manuscript **with scribal abbreviations and a
   known expansion**, then compare - this needs an external corpus, not more Voynich text.

## 9. Reproduction

```bash
cd wave20/q56
python3 src/build_data.py     # data/lines.jsonl, data/pages.json
python3 src/part_a.py         # data/part_a.json, data/part_a_grids.csv   (~1 min)
python3 src/part_b.py         # data/part_b.json                          (~2 min)
python3 src/explore.py       # data/exploratory.json                      (~5 min)
```

Seed 20261217 everywhere; deterministic. `src/ivtff.py` is the B6 parser (copied).
Files: `src/gridlib.py` (models, permutations, bootstrap), `src/part_a.py`, `src/part_b.py`,
`src/explore.py`.

### Deviations from the pre-registration

- The calibration results are stored inside `data/part_a.json` (key `calibration`) instead of a separate
  `part_a_calibration.json`.
- `src/explore.py` replaces the planned `src/inflation.py` and also contains the (exploratory) Voynich
  synthetic interleave.
- Recovery bootstrap uses 999 resamples (pre-registered 1,999 was for the main aggregates).
