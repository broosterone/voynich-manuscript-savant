# Pre-registration - Q65: independent palaeography of the discriminating loci

Date: 2026-12-16. Written **before** any locus-level statistic was computed.
Workstream: Q65 palaeography, Voynich assault. Folder: wave12/q65-palaeography/.

## Question and source

Q65 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md` comes from
`docs/PISTES.md` ("Autres pistes non epuisees", 2026-12-16):

> Paleographie independante des loci discriminants, sans fournir a l'evaluateur
> le mot souhaite.

("Independent palaeography of the discriminating loci, without giving the
evaluator the wanted word.") The repository's own README says the notebook
"reste a confronter a une expertise paleographique et a une evaluation
independantes". The repository state is `open`; our status was `not addressed`.

Interpretation used here: (i) identify which loci of the text record are
*discriminating*, i.e. where the sign identity or the word boundary is not
settled by the transcription itself; (ii) quantify the letterform information
that the standard EVA transcription collapses; (iii) specify a blind
palaeographic protocol in which the person judging the letterforms never sees
the wanted word. Actual palaeography of the manuscript is impossible here:
this workstream has no locus-to-pixel coordinates and no human expert.

## Data

Shared read-only transcriptions (`tmp/voynich-2026-12-16/`):

- `ZL3b-n.txt` - ZL 3b, EVA, 2025-05-13 (227 pages, 5,612 text lines).
- `IT2a-n.txt` - EVA-T, 2025-06-25 (225 pages, 5,440 text lines).
- `GC2a-n.txt` - v101 (Glen Claston alphabet), 2025-06-25 (226 pages, 5,593
  text lines).

No image is downloaded or analysed. `manifest.json` (Yale IIIF) is used only
to specify how a future image-based evaluation would be obtained.

## Pre-registered definitions

1. **Line**: an IVTFF text line `<page.line,code> body`. Page headers
   `<page> <! $...>` and `#` comments are metadata.
2. **Markup events** in a line body, counted separately from sign string:
   - `alt`: `[a:b]` alternative (transcriber hesitates between readings);
   - `unc`: `{...}` uncertain reading;
   - `unknown`: `?`;
   - `uncertain-space`: `,` (comma: space whose word status is uncertain);
   - `gap`: `<->`.
3. **Normalisation for string comparison**: inline comments `<!...>`,
   paragraph markers `<%>`/`<$>` and `@...;` codes removed; `[...]`
   reduced to its first reading; braces removed keeping their content;
   apostrophes and hyphens removed; comma and `<->` treated as separators.
   Tokens containing `?` are excluded from string comparison but counted as
   unknown events. Only tokens matching `^[a-z]+$` are compared for ZL/IT.
4. **EVA glyph segmentation**: greedy longest match over composites
   `cth, ckh, cph, cfh, ch, sh`, otherwise one character = one glyph.
5. **Token alignment ZL-IT**: per matched line (same page and line number),
   Needleman-Wunsch over cleaned tokens; match score 1 for identical tokens,
   otherwise `0.5 * (1 - lev/max_len)`; gap -0.4. Ties resolved in order.
6. **Glyph alignment** inside an aligned unequal token pair: Needleman-Wunsch,
   +1 match, -1 mismatch, -1 gap; operations tallied as substitutions,
   insertions and deletions.
7. **Register proxy**: Currier language `$L` from the ZL page headers (A/B),
   used only as a page grouping variable, never to select loci.

## Hypotheses and pre-registered decision rules

- **H1 (disagreement is concentrated).** A small number of EVA glyph classes
  carries most of the cross-transcription disagreement. Metric: minimum number
  of glyphs whose substitution involvement covers >= 80% of all substitution
  events. Rule: supported if that number is <= 10; undecided if the split-half
  rank stability (control 2) is rho < 0.5.
- **H2 (register difference).** The per-token disagreement rate differs
  between Currier A and B pages. Rule: supported if the two-sided permutation
  p <= 0.01 **and** |rate(A) - rate(B)| >= 0.02; otherwise reported as a
  negative result with the observed difference and CI.
- **H3 (EVA collapses letterform detail).** v101 uses more symbol types than
  EVA glyphs and needs more symbols per token. Descriptive: distinct symbols,
  symbol entropy, singleton share, symbols per EVA glyph ratio. No p-value is
  claimed for this comparison (one manuscript, one text); it is an inventory,
  not a test of meaning.
- **H4 (textual ranking is useful).** A risk ranking learned on half the pages
  covers >= 95% of substitution events with <= 50% of the candidate loci on
  the other half. Rule: supported if this holds in both odd/even half swaps;
  otherwise the ranking is declared insufficient.

## Controls

1. **Line-shuffled null.** 200 shuffles: each ZL line paired with a random IT
   line from a different page, same alignment and agreement pipeline. The
   observed identical-token count must exceed the 99th percentile of the null.
2. **Split-half stability.** Pages in file order, odd vs even. Spearman rank
   correlation of per-glyph substitution involvement; threshold rho >= 0.5.
3. **Positive injection control.** 200 substitutions injected into ZL tokens
   (one glyph replaced by a frequent other glyph). Rule: >= 90% of injected
   loci must be recovered as differing aligned pairs, otherwise the pipeline
   is invalid and the run stops (reported as a failed validation).
4. **Register permutation.** 10,000 shuffles of the A/B page labels for H2.
5. **v101 mapping control (exploratory).** Contingency table between v101
   symbols and EVA glyphs from index-paired words in lines with equal token
   counts, compared with a shuffled pairing between different pages. Report
   majority-mapping share with and without the shuffle; if the shuffle is not
   clearly lower, the mapping is not interpreted.

## Stops

- Failed positive control (control 3) -> stop, report the pipeline as invalid.
- Split-half rho < 0.5 -> H1 undecided.
- Fewer than 100 aligned unequal token pairs -> glyph-level statements are
  reported as descriptive only.

## Image-based part: pre-registered protocol outline (not executed)

What is missing and would be needed:

1. **Locus-to-pixel coordinates.** The transcriptions give folio/line/token
   only. Needed: word- or sign-level bounding boxes on each folio, obtained by
   manual annotation or a layout model run on the IIIF images.
2. **Images.** Yale IIIF (all 213 canvases, image API 2, full resolution
   available; see wave1/d1-imaging). Multispectral data exist for ten pages
   only (1r, 8r, 17r, 26r, 47r, 70v1, 71r, 93r, 102v1, 116v).
3. **Blind sheet.** For each candidate locus: a crop of the individual sign(s)
   (not the whole word), plus a matched context crop from a control locus whose
   hypothesised reading is different. Items are randomised and carry only an
   opaque id. No hypothesis word, no transcription and no line text appears on
   the sheet.
4. **Palaeographer's task.** Classify the letterform from a fixed descriptive
   vocabulary (e.g. closed/open loop, minim count, ascender, ligature), and
   state confidence. They may answer "indeterminate".
5. **Sealing and scoring.** The palaeographer's answers are sealed and hashed
   before the hypothesis key is opened. A third party scores them against the
   competing readings with a pre-specified test (Fisher exact on the 2x2 of
   reading x classification), on two independent locus classes.
6. **What would count.** A discrimination would need p <= 0.05 in both locus
   classes with the same direction. A null result stays a null result.

## Deliverables

`REPORT.md` (English, with a short French abstract), `PRE-REGISTRATION.md`
(this file), `src/` (parser, alignment, analyses), `data/` (machine-readable
outputs).
