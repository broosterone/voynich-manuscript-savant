# Q63 - Joint segmentation of signs, spaces, abbreviations and phonetic units

Workstream Q63, wave 21, Voynich assault, 2026-12-17. Folder: `wave21/q63/`.
Written before any statistic of this workstream was computed. No word is assigned a meaning.

## The question (Codex repo)

`docs/PISTES.md` (Autres pistes): "Segmentation conjointe des signes, espaces,
abreviations et unites phonetiques. Les BPE et variantes des phases precedentes ne
resolvent pas ce probleme complet."

Four layers must be decided jointly: (i) signs (what is one graphic unit), (ii) spaces
(word boundaries), (iii) abbreviations (brevigraphs / multi-character codes), (iv)
phonetic units (sound values). Prior Codex work: BPE structural probe on delimited
words (Tauber data checked), segmentation families tested with a solver
(composite signs excluded; whole-word and three-piece underpowered), fixed-table
reading bounded at 113 distinct outputs for 826 forms, null signs and two-letter
abbreviations excluded with powerful tests. Our waves: wave1/b1-corpus (transcription
segmentation disagreement), wave7/g2-suffix-grammar (suffix classes).

## Data

- Shared read-only `tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA-), `IT2a-n.txt` (EVA-T),
  `GC2a-n.txt` (v101), parsed with the wave1/b1 IVTFF parser (copied to `src/ivtff.py`).
- Control token lists from `wave3/c4-battery/data/corpora_full.json` (LATIN = Caesar,
  ITALIAN = Manzoni, ZL, IT, SHUF_V).
- Codex repo docs cached at `wave9/q1-open-questions/data/repo/` (read only).

## Experiments, metrics and decision rules

### E1 - Witness segmentation atlas (ZL vs IT)

Align ZL and IT lines on exact (page, line number). Strip spaces; align characters with
difflib (\`?\` run rule as in b1). A boundary is a gap position carrying a separator
(`.` confident, `,` uncertain, `<->`/`<~>` intrusive). Map ZL boundaries through the
alignment: confirmed (IT boundary at same aligned gap), contested (exactly one witness
has a boundary), strength-mismatch (both boundary, different separator class).

Report: counts and rates; strength cross-table; per-page contested rate distribution.
No threshold; expected outcome registered as `contested >= 10%` of ZL boundaries.

### E2 - Can the space layer be recovered from a corpus's own word lexicon?

For each corpus (ZL, IT, LATIN, ITALIAN; primary N = 10,000 tokens, prefix; Italian
repeated on 5 random subsamples; secondary N = 20,000): train a unigram word lexicon on
the first half of tokens; concatenate the second half without spaces; Viterbi-segment it
(semi-Markov: known-word unigram probabilities, OOV spans scored by a character unigram
with geometric length penalty). Metric: boundary F1 against the true spaces of the test
half, plus exact-token match rate.

Controls: (a) shuffled-boundary control - true boundary positions permuted within the
test stream keeping the count and min word length 1, F1 recomputed; (b) random-rate
baseline. Variant: merge EVA digraphs `ch`, `sh`, `ee` into single signs before
training/segmenting (VMS only).

Decision rule (pre-registered):
- "space layer recoverable": F1_VMS >= min(F1_LATIN, F1_ITALIAN) - 0.10.
- "not recoverable": F1_VMS <= F1_shuffled + 0.10.
- otherwise "intermediate".

### E3 - BPE against signs and spaces

Train byte-pair encoding on the space-free character stream (N = 10,000 tokens per
corpus), merge grid V in {25, 50, 100, 200, 400, 800}. At each V measure boundary
precision/recall/F1 against the true spaces. Report the first V where each corpus
reaches F1 >= 0.80 (or "never").

Sign alignment (VMS): at the V whose token inventory size equals the number of distinct
EVA character types of ZL (V*), report the fraction of BPE tokens that exactly equal a
standard EVA glyph (`ch`, `sh`, `ee` counted as glyphs).

Witness stability: BPE learned on ZL word types, applied to word types shared with IT;
report the fraction of shared types whose subword boundary set agrees.

Decision rule: "BPE solves spaces" if F1 >= 0.80 at V <= 800 for VMS; the comparison
curve against Latin/Italian is reported as is.

### E4 - Abbreviation atomicity

For all character bigrams xy with inside-token count >= 50 in ZL: n_in (inside tokens)
and n_split (x at end of token, y at start of next token on the same line). A unit is
"atomic under both witnesses" if n_split = 0 in ZL and in IT. Report the list; compare
inside-word MI(x,y) with across-boundary MI. Control: bigram-frequency-matched random
pairs drawn from the observed marginal character distributions (200 draws).

Decision rule: no threshold; the atomic set is a data-driven sign-inventory constraint.

### E5 - Boundary signature: within-word vs across-space transitions

Per corpus, H(next char | prev char) for bigrams inside words and across spaces,
computed on matched bigram counts (10,000 bigram events each, 200 bootstrap resamples).
Pre-registered direction for natural language: H_across > H_within.
Control: SHUF_V and a token-order shuffle. Decision: VMS shows the natural direction
if H_across - H_within > 0 with a bootstrap interval excluding 0.

### E6 - Phonetic units

Not testable from text alone: no sign-sound correspondence can be verified without an
external anchor (known passage, known language with out-of-sample prediction). This is
reported as a reasoned negative, with the necessary conditions covered by E4/E5 and by
the Codex bounds above.

## Multiplicity note

Five exploratory tests share one question; each is reported with its interval and no
result is promoted to "closure" unless it follows from the pre-registered decision rule.
