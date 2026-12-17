# PRE-REGISTRATION - E3 replication (wave 2)

Written: 2026-12-16 ~13:40 Europe/Ljubljana, before any statistic below was computed on the data.
Author: research subagent (E3 replication workstream), Voynich assault project.

## Target findings

Three claims attributed to the alxbouchard/voynich-research repository are re-tested
independently here, on the shared transcriptions:

1. **Line-final `-dy` excess.** Words ending in EVA `dy` are over-represented as the last
   token of a manuscript line, compared with non-final positions.
2. **Within-line neighbour mutual information exceeds mutual information across line breaks.**
   Consecutive tokens inside a line are more dependent than the last token of one line and
   the first token of the next.
3. **Currier A/B distinction is visible in a simple suffix discriminant.** Pages labelled
   Currier A and Currier B in the transcription headers differ in the relative frequency of
   `-edy` and `-aiin` word endings.

The repository is a large notebook and the exact original implementations were not all
located; the point of this workstream is an independent test with different statistics,
not a bit-exact reproduction. Where a repository report was located it is cited in
REPORT.md.

## Data

Shared read-only files (never modified):
- `/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt` (Zandbergen-Landini, EVA-; primary)
- `/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt` (Takahashi, EVA-T; replication)

Only IVTFF locus lines whose paragraph metadata starts with `P0` (ordinary prose) are used,
except for the Currier labels, which are page-level comments in ZL. Pages keep their order as
in the file.

## Parsing rules (fixed before analysis)

- Word separators: `.` (confident space), `,` (uncertain space), `<->` and `<~>` (space
  interrupted by a drawing). All four end a token.
- `[a:b]` uncertain reading: the first option is used.
- `{...}` ligature: contents are kept inline.
- `@NNN;` high-ascii glyph reference: kept as the single string `@NNN`.
- `?` unreadable character: kept.
- Tokens are lowercased. Paragraph marks `<%>`, `<$>` and free comments are dropped.
- A line is a "text line" if it is a `P0` locus with at least one token after parsing.
- Lines of other paragraph types (labels `L*`, circular text `C*`, etc.) are excluded.
- Page Currier label: the first comment of the form `# Currier...` following a page header
  `<fXr>` in ZL, normalised to A or B. Pages without such a comment are excluded from test 3.
  IT carries no Currier comments, so the ZL page labels are used as the reference for both
  transcriptions (same manuscript pages).

## Test 1 - line-final `-dy`

- Unit: every token of every P0 text line with at least 2 tokens.
- "Final" = last token of its line; "non-final" = all other tokens of P0 lines.
- "dy-word" = token whose string ends with `dy` (the token `dy` itself counts).
- Table: 2x2 [final vs non-final] x [dy-word vs other].
- Statistic: odds ratio (OR) and two-sided Fisher exact p-value.

Decision rule (pre-registered):
- **Replicated** if in ZL OR >= 1.3 with p < 1e-6, AND in IT OR >= 1.2 with p < 0.01,
  same direction.
- **Not replicated** if ZL OR <= 1.0 or p >= 0.01.
- **Inconclusive** otherwise.
- Control A (position specificity): for the same corpus, 10,000 permutations that keep each
  line's token multiset and line length but reassign which token is "final" (one final per
  line), recomputing OR. Require the observed OR above the 99.9th percentile of this null
  for the ZL replication claim.
- Control B (suffix specificity): the same OR is reported for every final suffix in this
  fixed list: `dy`, `edy`, `aiin`, `dain`, `ar`, `or`, `ol`, `al`, `am`, `y`, `ey`, `eey`,
  `kedy`, `chedy`, `shey`. No selection among them; the `-dy` claim stands only on its own
  row, and the report states if other endings are equally elevated.
- Secondary (reported, not gating): the same table separately for Currier A and B pages.

## Test 2 - neighbour mutual information, within line vs across line break

- Token alphabet: tokens occurring >= 20 times in the corpus (P0 lines); all others are
  mapped to the single symbol `RARE`.
- Pair sets:
  - within-line: all consecutive token pairs (i, i+1) on the same P0 line;
  - across-break: last token of a P0 line and first token of the next P0 line, only when
    the next line continues the same paragraph (its metadata starts with `+` or `=`),
    on the same page.
- Statistic: plug-in mutual information in bits between the two tokens of a pair,
  MI = sum p(x,y) log2( p(x,y) / (p(x)p(y)) ), computed separately for each pair set.
- Primary statistic: D = MI_within - MI_across.
- Null model: 10,000 permutations shuffling all tokens within each page while keeping line
  lengths fixed (so the positions of within/across pairs are unchanged and the token
  marginal is preserved). D and each MI are recomputed for every permutation.

Decision rule (pre-registered):
- **Replicated** if D_obs exceeds the 99th percentile of the null D in ZL AND in IT,
  with permutation p <= 0.01 in each (p = (1 + #{D_null >= D_obs}) / (n + 1)).
- **Not replicated** if D_obs <= median of the null D in ZL.
- **Inconclusive** otherwise.
- Reported without gating: MI_across percentile in its null; the same D restricted to
  Currier A and to Currier B pages; a distance-2 within-line control (pairs (i, i+2)) to
  show how MI decays with distance.

## Test 3 - Currier A/B suffix discriminant

- Page inclusion: ZL page has a Currier A/B comment and at least one P0 text token.
- Per page: n_edy = number of tokens ending in `edy`; n_aiin = number ending in `aiin`.
  Both count `edy` and `aiin` themselves.
- Score: s = (n_edy - n_aiin) / (n_edy + n_aiin + 1). Predicted class: B if s > 0, else A.
- Evaluation: accuracy against the ZL header labels; AUC of s for separating A (negative)
  from B (positive); two-sided permutation p from 10,000 random label permutations of the
  page labels (AUC recomputed each time).
- Secondary evaluation: pages with n_edy + n_aiin >= 20 only; and the same discriminant on
  IT tokens with ZL page labels.

Decision rule (pre-registered):
- **Replicated** if in ZL accuracy >= 0.75 AND AUC >= 0.85 AND permutation p < 0.001.
- **Not replicated** if AUC <= 0.6 or accuracy <= 0.6.
- **Inconclusive** otherwise.
- Control: the same pipeline with a non-suffix feature fixed now - the fraction of tokens
  starting with `qo` - to show whether Currier separation is generic to any page-level
  frequency feature. No gate on this control; it is reported.

## Multiplicity and reporting

Each test has its own pre-registered gate, so the three verdicts are reported
independently. No p-value other than the ones above is used to claim replication.
All results - positive, negative or inconclusive - are written to REPORT.md with the
numbers, including null distributions' medians and 99th percentiles.


## Addendum A - 2026-12-16 14:10, written after the primary run

The three primary tests above have been computed (results in data/results.json).
The checks below are **secondary/exploratory**, added after the primary results; their
thresholds are fixed here before their own computation. They do not change the primary
verdicts.

- **A1 - spec-corrected lines.** The IVTFF specification (Table 8) says locator `=` means
  "same line as the previous item". Primary lines treated every locus as a line. Rerun
  test 1 and the across-pair set after merging `=` loci into the previous line. Gate:
  the same decision rule as test 1, reported as robustness only.
- **A2 - junction suffix matching (Suf2-style).** Independent reimplementation of the
  line-junction diagnostic of PR 7 as summarised in the repository's study 155. For each
  junction (last token of line j, first token of line j+1, same page and same paragraph):
  a match if both tokens are distinct, contain no `?` or `@`, have length >= 3 and share
  their last two characters. Statistic: number of matches. Null: 1,000 permutations
  shuffling tokens within each page (as test 2), keeping the junction positions. Report
  ratio = observed / mean(null), one-sided p. Gate: ratio >= 1.10 in ZL and >= 1.05 in IT
  with p <= 0.01. Also reported on Currier B pages only, because the repository reported
  1.2082 (ZL) and 1.1646 (IT) for B.
- **A3 - character-level neighbour MI.** To reduce the plug-in bias of the full-token MI,
  compute pairs where x = last character of token i and y = first character of token i+1,
  alphabet = characters observed in these positions. Same within/across sets, same
  10,000-permutation null and the same gate as test 2 (D_obs > q99 in ZL and IT,
  p_perm <= 0.01).
- **A4 - position profile (no gate, descriptive).** Odds ratios (2x2, Fisher) of ending in
  `dy` for: line-start tokens vs others, paragraph-final lines' last tokens vs other
  line-final tokens, and penultimate tokens vs others.
