# PRE-REGISTRATION - Q33: a rule that treats line ends and predicts elsewhere

Workstream Q33, wave 17, Voynich assault, 2026-12-17. Written **before** any new
statistic of this workstream was computed. Folder: `wave17/q33/`.

## Question and source

Open question Q33 (S130), from `docs/PISTES.md` (Après l'étude 130), which rests on
`research/2026-12-15-lecture-orak/RAPPORT.md` in `alxbouchard/voynich-research`:

> A rule that treats line ends and predicts elsewhere the reading of ambiguous signs
> is still needed; an internal rhyme and a last word are not a key.

Study 130 tested the Turkic proposal that a word containing *orak* means July. Its
own summary says what would advance the reading: **a graphical rule fixed before
seeing new passages, indicating where to expect K and how to handle line ends, and
predicting grammatical forms in an independent passage without choosing the sound
from the expected meaning.** The question is therefore not a property of the
manuscript that one statistic can settle; it asks for a *reading rule* with three
explicit obligations:

- **R1 (line ends)** - the rule must say what happens at line ends, where the
  manuscript's forms are known to be positionally special (B6: suffix x position
  Cramer V = 0.1127 ZL / 0.1214 IT, last-vs-middle 0.228; H1: line-filling
  mechanics reproduces 0.8% of this register).
- **R2 (elsewhere)** - the rule must predict the reading of ambiguous signs away
  from line ends, not only fit line-final forms.
- **R3 (not a key)** - an internal rhyme or a single last word is not sufficient
  evidence.

No word of the manuscript has a verified meaning, and no sign-value rule exists in
this project or in the source repository. This workstream therefore tests the
**prerequisites** that any such rule must satisfy with the text data we have, and
closes the question only if the data can decide it.

## Data

Shared read-only files in `tmp/voynich-2026-12-16/`:

- `ZL3b-n.txt` (EVA-, md5 1b9c653b4194b6841cb2f010558de1c8) - **primary**.
- `IT2a-n.txt` (EVA-T, md5 0e7b3a6a3053c7d35a52feed8ff103de) - **replication**.

Parsed with the IVTFF parser of wave2/b6-line-grammar (copied into `src/`, never
modifying the shared file). Paragraph-type lines only (`P` in the IVTFF meta code),
as in B6/H1. Tokens: first bracket option, ligatures inline, lowercased; a token is
*clean* if it matches `^[a-z]{1,20}$`. Position analyses use lines with n >= 5 tokens
(B6 convention). Paragraph spans are the `<%>` ... `<$>` pairs of the raw files
(same rule as B7); a P line is *paragraph-final* if it is the last P line of its
span. Lines outside any span are excluded from C1 only.

Reused published results (not recomputed as new evidence): B6 line grammar, B7
paragraph slots, H1 line-filling.

## Confirmatory tests

All permutation tests use 999 permutations, seed 20261217, one-sided where stated,
and are run on ZL first, then IT (replication must agree in direction).

### C1 - is the line-end register a line-end or a paragraph-end effect?

- Table: 10 B6 suffix classes x {last word of a non-paragraph-final line, middle
  words of the same lines}. Statistic V_excl (Cramer's V, 10 x 2).
- Per-class odds ratios for the last-vs-middle contrast in the same restricted set
  (OR_am_excl for the `am` class, +0.5 correction).
- Second table: {last word of a paragraph-final line, last word of a non-final
  line}, 10 classes; OR_am_pf for `am`.
- Decision rules (fixed): **"line-end"** if V_excl >= 0.15 and OR_am_excl >= 2.0.
  **"paragraph-end"** if OR_am_pf >= 2.0 and V_excl < 0.15. Otherwise **"mixed"**.
  Replication IT: same classification.
- Basis of the 0.15 floor: B6 last-vs-middle V = 0.228; H1's no-paragraph-end
  robustness run gave 0.1198 for the whole 5-class register.

### C2 - is line-final `am` the same inventory as interior `am`?

- ZL: all clean tokens ending in `am` on P lines. Fixed positions: last vs not
  last. f = fraction of last-position `am` tokens whose type also occurs at a
  non-last position.
- Null: permute the types of the `am` tokens among their positions (the count at
  last position and the type multiset are held fixed), 999 times; p_low =
  P(f_null <= f_obs).
- Decision: **"distinct inventory"** if f_obs <= 0.80 and p_low <= 0.01;
  **"shared inventory"** otherwise (in particular if f_obs >= 0.90).
- Replication: same on IT.

### C3 - are line-final words truncated forms of words used elsewhere?

- Corpus type set T = clean tokens of P lines (n >= 5 lines for positions).
  prefix(w) = 1 if some v in T, v != w, starts with w and is longer.
- Stratified difference D = sum_L w_L * (r_last(L) - r_mid(L)) / sum_L w_L over
  word lengths L with >= 10 last tokens and >= 20 middle tokens, w_L = share of
  last tokens of length L, r(L) = prefix rate at that position and length.
- Null: within-line shuffle of token order (each line keeps its length and its
  exact word multiset), 999 times; D recomputed with the same weights.
- Decision: **"line ends are truncated"** if D >= 0.05 and p_upper <= 0.01;
  **"not truncated"** otherwise.
- Replication: same on IT.

### C4 - are the signs of the last word more ambiguous between ZL and IT?

- Lines paired on the exact (page, line) key (B1 alignment). Tokens aligned with
  `difflib.SequenceMatcher` (autojunk off); equal opcodes give pairs of
  similarity 1, replace opcodes pair tokens in order up to the shorter length.
  sim = 1 - Levenshtein(a,b) / max(|a|,|b|).
- A pair is **last** if it involves the final token of the ZL or of the IT line;
  **middle** if both indices are in 1..n-2 (first tokens excluded). D4 = mean
  sim(last) - mean sim(middle).
- Null: within each line, permute the "last" labels among its aligned pairs,
  999 times; p_lower = P(D4_null <= D4_obs).
- Decision: **"line-end ambiguity"** if D4 <= -0.05 and p_lower <= 0.01;
  **"no line-end-specific ambiguity"** otherwise.
- Also reported: exact token match rate, and mean (|IT| - |ZL|) for last vs middle
  pairs.

## Multiplicity

Holm correction at 0.05 across the three permutation p-values (C2, C3, C4);
C1 is a threshold-based classification declared in advance, reported with its
components. Replication (IT) requires the same sign, uncorrected p <= 0.05.

## Controls and honesty rules

- Within-line shuffle keeps every line's length and word multiset, so it isolates
  the word-position association from the lexicon and line lengths.
- The label permutation of C4 keeps each line's pair-similarity multiset.
- Negative outcomes are reported as outcomes. The suffix classes are
  orthographic, not linguistic; no result is a reading of any sign.
- GC2a (v101) is not EVA-comparable and is not used for token statistics.

## What would close Q33

Q33 is **closed** only if the data decide the question. By the source's own
criterion that requires a candidate rule that (a) was fixed before new passages,
(b) indicates where to expect K, (c) treats line ends, (d) predicts grammatical
forms in an independent passage without choosing the sound from the meaning.
Our tests can decide only the sub-questions C1-C4. If they cannot produce such a
rule (they cannot: no sign value exists), the workstream must state exactly what
is missing instead of declaring the question answered.


## Amendment 1 - exploratory test E1 (declared before computation)

Written after the confirmatory run but **before** any rhyme statistic was
computed. E1 is exploratory, does not enter the Holm family, and is reported as
post hoc.

Motivation: Q33 says that "an internal rhyme and a last word are not a key". C2-C4
already bear on the last word; E1 quantifies how cheap an internal rhyme is.

- Lines: P lines with n >= 5 and a clean last word.
- Rhyme-1: the B6 suffix class of the last word also occurs among the first n-1
  clean words of the line. Rhyme-2: the last two characters of the last word also
  end some earlier word of the line.
- Rates over eligible lines. Null: B6-style shuffle of all words across lines
  (line lengths preserved), 200 replicates, seed 20261217. Same statistic
  computed with the penultimate word as target, as an internal control.
- Reading rule: if the observed rate lies inside the central 95% of the null (or
  below), the rhyme is not evidence; only a rate above the 95th percentile would
  be.
