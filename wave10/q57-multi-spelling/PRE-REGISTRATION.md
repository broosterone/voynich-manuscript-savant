# Q57 Multi-spelling repertoire - PRE-REGISTRATION

Workstream Q57 ("Spelling repertoire"), wave 10, Voynich assault, 2026-12-16.
Written at 2026-12-16T18:25Z (project commit 7a523e7) **before** computing any
target statistic of this study (R on any corpus, transformation results, context
similarities). Design inputs (corpus sizes, section below) were computed before
this document. No word is assigned a meaning.

## Question

The earlier repetition report does not rule out a repertoire with several
spellings per word; study 104 bounds only exact copies of precise texts.

Source: `docs/PISTES.md` (Pistes des 8 et 9 decembre), line: "L'ancien rapport de
repetitions ne suffit pas a ecarter un repertoire avec plusieurs graphies par mot.
Les conditions de l'etude 104 bornent les copies exactes de textes precis."
Supporting reports fetched from the parallel project alxbouchard/voynich-research:
`research/2026-12-16-repertoire/RAPPORT.md` + `PROTOCOLE.md`,
`research/2026-12-14-codes-et-passages/RAPPORT.md`, `AUDIT.md`,
`research/2026-12-12-initiales-masquees/src/repeats.py`,
`.../resultats/14-repetitions/proof-by-example.json`.
All saved read-only under `data/`.

The correction recorded by the parallel project: in a bijective repertoire
(one spelling per word, one word per spelling) the repetition ratio R is
invariant under renaming; with several spellings per word R can move up or
down, so R alone cannot reject such a repertoire.

## Data (read-only inputs)

- Voynich: `tmp/voynich-2026-12-16/ZL3b-n.txt` (ZL, EVA-) and
  `IT2a-n.txt` (IT, EVA-T), IVTFF 2.0, parsed with the wave-1 parser
  (copied to `src/ivtff.py`). Paragraph-type lines only (meta contains P),
  clean tokens `^[a-z]{1,20}$`, lowercased. Pages keep their real boundaries
  and their Currier language from the page header tag `$L`.
- Natural-language references (already in this workspace):
  - LATIN-AUG: `wave4/b7-paragraphs/data/augustine_confessiones_latin.txt`
  - LATIN-CAE: `wave4/b7-paragraphs/data/caesar_gallic_wars_latin.txt`
  - ITALIAN-MANZONI: `wave3/c4-battery/data/pg45334_raw.txt` (I promessi sposi)
- No-message generator control: `wave7/g1-position-dependence/data/timm_selfcitation.txt`
  (Timm & Schinner self-citation text, TIMM).
- Multi-spelling cipher control: `wave1/c1-naibbe/data/naibbe_ciphertext.txt`
  (NAIBBE-C), a cipher output in Voynich-like glyphs.

Preprocessing of plain-text references: lowercase, alphabetic tokens only
(`[^\W\d_]+(?:['-][^\W\d_]+)*`). The Voynich clean-token rule is applied
only to IVTFF tokens.

Design inputs (computed before this pre-registration; tokens/types on the full
available text):

| corpus | tokens | types |
|---|---:|---:|
| ZL (P lines, clean) | 34,780 | 6,983 |
| IT (P lines, clean) | 34,411 | 7,069 |
| NAIBBE-C | 11,554 | 3,320 |
| TIMM | 38,000 | 13,128 |
| LATIN-AUG | 138,655 | 22,662 |
| ITALIAN-MANZONI | 233,180 | 24,558 |

## Measure R (exact Codex protocol)

For a sequence of pages (lists of tokens), with adjacent pairs taken inside
each page in reading order:

    R = sum_pages Obs / sum_pages Exp
    Obs = # adjacent pairs (w_i = w_i+1)
    Exp = sum over words w of v_w(v_w - 1) / n    (n = page length)

This is the expected number of adjacent equal pairs when the page's words are
permuted uniformly (verified against the source's `proof-by-example.json`:
"aabab" gives Obs 1, Exp 1.6, R 0.625; "aabcB" gives Obs 1, Exp 0.4, R 2.5).

Protocol settings, copied from the source protocol:
- Voynich: 9,000 words per Currier language (A, B), real pages, ZL and IT
  separately. Pages of one language are concatenated in page order; the last
  page is truncated. This replicates the source's published values as a check.
- Plain texts, TIMM and NAIBBE-C: first 9,000 tokens, cut into pages of 150
  tokens.
- Primary R uses distance 1 only. Distance 2-3 is not part of this study.

## Study 1 - exact non-invariance (enumeration)

Plain sequences over {a,b} of length 5. A *repertoire* maps each letter to a
non-empty set of spellings in {x,y,z} (size 1 or 2) and assigns each occurrence
to one spelling of its set. Enumerate every repertoire and every occurrence
assignment; keep assignments that use all spellings of each set at least once.
Compute R with the page = the whole sequence. Report the exact multiset of R
values and the counts of R above / equal / below the identity repertoire's R.

Prediction (from the source's correction): both increases and decreases occur.
No threshold; this study is exact and reproduces the mechanism.

## Study 2 - which repertoires reach the Voynich's R?

Applied to LATIN-AUG (primary), LATIN-CAE and ITALIAN-MANZONI (sensitivity),
each truncated to 9,000 tokens in 150-token pages. Transformations:

- ID: identity.
- SPLIT-RAND-k (k = 2, 3, 5): every occurrence of a word independently draws
  one of k spellings `w~j` (j = 1..k), uniformly.
- SPLIT-ZIPF (kmax = 5): word w gets k_w = 1 + floor((kmax-1) * rank_w) spellings,
  where rank_w in [0,1) is the descending frequency rank normalised to [0,1);
  occurrences draw uniformly among them.
- SPLIT-CONTEXT-2: two spellings; the spelling is chosen by a hash of the
  preceding word (deterministic, context-dependent).
- MERGE-EDIT1: types joined by edit distance 1 are merged into one spelling
  (connected components of the distance-1 graph).
- MERGE-RANDOM: random merges of type pairs, same number of merges and same
  component-size distribution as MERGE-EDIT1 (1,000 replicates).
- MERGE-STEM4: types sharing their first 4 characters are merged.
- COMBINED: SPLIT-ZIPF then MERGE-EDIT1.

Each transformation is a repertoire applied to the token sequence; R is then
computed with the same pages.

Pre-registered readout: k* = the smallest k in SPLIT-ZIPF's family (re-parameterised
as kmax = k) for which LATIN-AUG's R reaches 1.04 (the Voynich A minimum) and
1.16 (the Voynich B maximum); and the type count T of each transformed text at
9,000 tokens, compared with the Voynich's T at 9,000 words.

Decision rule: R is called "weakly constraining" if k* <= 3, "moderately
constraining" if 3 < k* <= 10, "strongly constraining" if k* > 10 or unreachable
within kmax <= 10. Independently of k*, if a transformation matches the
Voynich's R **and** its 9,000-word type count within +/-20%, the multi-spelling
repertoire is called "fully compatible with the Voynich's word-identity profile".

## Study 3 - near-variant context interchangeability

Corpora: ZL, IT, LATIN-AUG, ITALIAN-MANZONI, TIMM, NAIBBE-C (full text).
Synthetic calibration corpora, generated from LATIN-AUG 9,000 words:
HOM-2, HOM-3, HOM-5 = each word occurrence respelled by replacing its final
character with a variant symbol (k variants, independent draw), so that
variants of one word are at edit distance 1.

For a corpus, the *variant pairs* are unordered type pairs (u,v) with Levenshtein
distance exactly 1 and min(freq(u), freq(v)) >= 10. For each type t, the context
profile C_t is the count of its neighbours (left and right occurrences pooled).
Similarity cos(u,v) = <C_u, C_v> / (|C_u| |C_v|).

- Observed statistic: median cos over variant pairs.
- Null: 2,000 random type pairs among types with freq >= 10, frequency-matched
  on the min-frequency decile of the observed pair.
- Delta = median cos(observed) - median cos(null); 95% CI by bootstrapping the
  observed and null pairs (2,000 resamples).

Pre-registered verdict for the Voynich (ZL primary, IT sensitivity), using
Delta_LAT = max over the two Latin references, Delta_ITA, Delta_TIMM,
Delta_HOM-2:
- "multi-spelling-like" if Delta_Voy > max(Delta_LAT, Delta_ITA) and
  Delta_Voy >= 0.5 * Delta_HOM-2;
- "natural-like" if Delta_Voy lies within [min, max] of
  {Delta_LAT-AUG, Delta_LAT-CAE, Delta_ITA};
- "generator-like" if Delta_Voy <= max(Delta_TIMM, 0) and below the natural range;
- "intermediate / inconclusive" otherwise.
Secondary, exploratory: compare Delta_Voy with the HOM-k curve to read off an
implied k (reported with explicit model caveats, not as a decision).

Sanity control: after shuffling all tokens of a corpus, Delta must collapse to
about 0 (checked for ZL and LATIN-AUG).

## Study 4 - two real spellings per word: ZL vs IT

The same manuscript read twice is a real many-to-many spelling map. Align ZL and
IT tokens by locus (page + line + token slot) for paragraph lines; report the
fraction of aligned clean pairs that are identical after EVA-to-EVA-T
normalisation (mapping of IT-specific glyphs recorded in the report), and R of
each transcription under the 9,000-word protocol (already computed in Study 2's
ID row for the Voynich). Descriptive only, no threshold.

## What would falsify what

- If no repertoire transformation of Latin reaches R = 1.04, then the
  multi-spelling escape hatch does not explain the Voynich's R advantage over
  natural text, and the earlier report's conclusion stands a fortiori.
- If many simple transformations reach it while preserving the type count, R is
  uninformative about repertoire multiplicity, and only Study 3's context
  structure can carry the question.
- If Delta_Voy is natural-like, the Voynich's near-variant structure is no more
  "multi-spelling" than ordinary morphology; if multi-spelling-like, the
  repertoire hypothesis gains direct support.

## Known limitations before computation

- Edit distance 1 in EVA is not a phonological distance; ZL and IT are different
  alphabets.
- Context similarity cannot distinguish "same word, several spellings" from
  "morphologically related words" in a natural language.
- The references are two Latin authors and one Italian novel; the panel is not
  balanced by genre.
- The Voynich language split uses the page header tag; some pages may be
  mislabelled.
- The Timm text is a self-citation generated text, not the original
  table-based generator of the 2020 paper.

## Reporting

All readouts above will be reported in REPORT.md whatever their outcome,
with negatives stated as negatives. Scripts in `src/`, raw outputs in `data/`.
