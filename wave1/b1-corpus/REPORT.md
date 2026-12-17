# B1 corpus: normalized ZL/IT token dataset and transcription disagreement analysis

## Question

How do the two main EVA transliterations of the Voynich manuscript (ZL, Zandbergen-Landini; IT, Takahashi EVA-T) disagree when normalized to per-page, per-line token lists, and which pages disagree most? No decipherment is attempted: every token is treated as an unread form.

## Data

Shared read-only sources in `tmp/voynich-2026-12-16/` (never modified):

| file | alphabet | pages | numbered loci | text lines | tokens | mean tokens/line |
|---|---|---|---|---|---|---|
| ZL3b-n.txt | EVA- | 227 | 5,385 | 5,385 | 39,026 | 7.25 |
| IT2a-n.txt | EVA-T | 225 | 5,215 | 5,215 | 37,919 | 7.27 |
| GC2a-n.txt | v101 | 226 | 5,367 | 5,367 | 40,701 | 7.58 |

Pages present in only one file: ZL has `f116v` and `fRos`, IT does not (IT has no page that ZL lacks). GC also has `fRos`. GC is parsed for inventory only: its v101 alphabet is not interchangeable with EVA, so it is not compared token-by-token.

## Method

Parser (`src/ivtff.py`) implements IVTFF 2.0 rules (spec recovered from an archived copy of the Zandbergen format description):

- Word spaces: `.` confident space, `,` uncertain space, `<->`/`<~>` space interrupted by a drawing element (all four are word spaces).
- `[a:b]` uncertain reading: first option (most likely) enters the token; the other options are kept as full-token alternatives.
- `{...}` ligature: contents kept inline, flagged.
- `@NNN;` high-ascii glyph reference: kept as `@NNN`, flagged.
- `?` unreadable character: kept as `?`.

Normalization: tokens lowercased for ZL/IT (GC keeps case), comments `<! ...>` and paragraph marks `<%> <$>` dropped. No source file is opened for writing.

**Pre-registered analysis plan** (fixed in `src/analyze.py` before computing results):

- Align ZL and IT on the exact (page, line number) key; unpaired lines are reported separately and excluded from rates.
- Page disagreement rate = fraction of paired text lines whose token lists differ.
- Top-10 ranking: pages with >= 10 paired text lines, ranked by rate, tie-broken by token-level disagreement (1 - 2*matches/(len_ZL+len_IT)), then page id.
- `?` matching rule: one `?` matches exactly one character, a run of >= 2 `?` matches any run (spec: `???` = unknown number).
- Control: IT lines are permuted across paired line numbers within each page (20 permutations, seed 20261216) and agreement is recomputed.

## Results

### Alignment

225 shared pages; 5,214 paired lines. 10 lines exist only in ZL and 1 only in IT (`f89v2.26`). Eight pages have differing line sets; the extra loci are isolated labels or fragments, and neighbouring line numbers still match token-for-token, so line numbers correspond 1:1.

### Agreement

- Exact token-list agreement: **2,479 / 5,214 = 47.5%**.
- Lenient agreement (differences explained by markup or `?`): **52.6%**.
- Token-level Dice disagreement: **14.0%**.
- Control: permuted agreement **2.05% +/- 0.16%** (min 1.7%, max 2.4%) vs observed 47.5%, **z ~ 292**. Line-number alignment carries real signal; Voynich repetition alone cannot explain the agreement.

### Line status (5,214 paired lines)

| status | n | share |
|---|---|---|
| identical | 2,053 | 39.4% |
| separator variant only (same tokens) | 426 | 8.2% |
| `?`-only difference | 20 | 0.4% |
| markup-only difference (alt/ligature/high-ascii) | 241 | 4.6% |
| substitution (same count, unexplained) | 1,192 | 22.9% |
| token-count difference | 1,282 | 24.6% |

### Token-count differences

1,282 lines differ in token count: ZL has more tokens on 841 lines, IT on 441. **673 of them (52.5%) are pure segmentation**: joining the tokens gives the identical string, i.e. the same characters are grouped differently. ZL's uncertain-space commas are the main driver: at aligned separator positions, ZL `,` vs IT `.` accounts for **489** cases (next: `<->` vs `.` 10, `.` vs `<->` 8, `<~>` vs `<->` 1). Merging ZL across all commas lowers agreement to 39.9%, so commas are not simply over-splitting - the two transcribers split in both directions.

### Token-level operations (difflib alignment)

equal 32,855; replace 4,441; ZL-only tokens 1,165; IT-only tokens 622.

Replace subtypes: plain substitution 3,799 (85.5%), ZL alternative reading matches IT 215, ZL ligature 213, ZL high-ascii glyph 99, `?`-compatible 91, ZL apostrophe 24.

Most frequent character confusions inside substitutions: a->o 341, o->a 149, r->s 110, s->r 99, ee->ch 92, i deletion 84, k->t 69, e insertion 61, y insertion 60, y->o 58. Most frequent token pairs: ar/or 22, s/saiin 16, o/ol 11, qokaiin/qokain 9, or/ar 9, dar/dor 8.

### Top 10 pages by disagreement rate (pre-registered rule)

| page | text pairs | disagree rate | token disagree rate |
|---|---|---|---|
| f101r | 10 | 1.000 | 0.243 |
| f41r | 11 | 0.909 | 0.221 |
| f90v1 | 11 | 0.909 | 0.219 |
| f57r | 11 | 0.909 | 0.195 |
| f31v | 11 | 0.909 | 0.183 |
| f67v2 | 20 | 0.900 | 0.554 |
| f55r | 13 | 0.846 | 0.169 |
| f68v1 | 10 | 0.800 | 0.223 |
| f116r | 50 | 0.800 | 0.145 |
| f86v6 | 45 | 0.778 | 0.135 |

Median page rate 0.545 (range 0 to 1). The pre-registered top-10 is dominated by short pages (six have 10-13 lines). A clearly labelled post-hoc ranking restricted to pages with >= 30 text pairs puts f116r (0.80), f86v6 (0.78), f58v (0.74), f85r1 (0.71), f105r (0.70), f106v (0.70), f113v (0.67), f103v (0.65), f113r (0.65), f72v3 (0.64) on top. f67v2 (0.55) and f72v3 (0.57) are extreme in token-level disagreement: on these foldout pages the two transcriptions are substantially different texts, not just different spacing.

### Outputs

`data/tokens_zl.jsonl`, `data/tokens_it.jsonl`, `data/tokens_gc.jsonl`, `data/disagreements.csv` (page, line, ZL tokens, IT tokens; only lines where token lists differ, 2,746 rows incl. 11 unpaired), `data/line_status.csv`, `data/page_stats.csv`, `data/top10_pages.csv`, `data/alignment_summary.json`, `data/parse_summary.json`.

Reproduce with `python3 src/build_dataset.py && python3 src/analyze.py`.

## Limitations

- ZL and IT use different transcription systems (EVA- vs EVA-T) and different transcriber conventions; part of the disagreement (a/o, s/r, ee/ch patterns) is systematic convention rather than manuscript uncertainty.
- No scans were consulted (per task), so no disagreement can be adjudicated as an error.
- Metrics depend on normalization choices: comma as word space, first bracket option, `?` wildcard, ligature expansion. They are pre-registered but not the only defensible choices.
- Page rates are noisy for short pages; only three top-10 pages have >= 20 lines.
- Unpaired lines (11) and pages only in one file (2) are excluded from rates.
- The permutation control validates alignment, not transcription accuracy.
- High-ascii glyphs occur in ZL but have no IT equivalent, inflating ZL-only token counts.

## Next test

1. Adjudicate f67v2, f72v3 and the top-10 pages against the high-resolution scans on the NAS to separate transcription noise from genuine uncertainty.
2. Build an EVA-EVA-T glyph equivalence table and rerun agreement on the mapped alphabet; the drop in disagreement would quantify how much is convention.
3. Map the v101 alphabet to EVA and add GC as a third transcription, then report three-way consensus tokens per line.
