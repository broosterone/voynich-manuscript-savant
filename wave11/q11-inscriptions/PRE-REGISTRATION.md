# Q11 · Pre-registration - inscriptions of f75v / f76r and the text

Written 2026-12-16, before any linkage statistic was computed.  Design informed by
reading the transcriptions and the ZL editorial comments; only descriptive counts
(words per page, initial frequencies, available label pages) and null distributions
were computed beforehand, never the observed inscription-to-text pairing.

## Question and source

Q11 from the Codex repo map (wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md):

> S152: ten double inscriptions and nine isolated signs in 75v/76r suggest a control
> of another nature; can each inscription be linked to a part of the text?

Source trail: `docs/PISTES.md` (line "Apres l'etude 152") -> `research/2026-12-15-entre-les-lignes/`
(RAPPORT.md, METHODS.md, PROTOCOLE.md, sites152.py).  The two structures are named in the
ZL comments of the pages themselves:

- f75v: "Text near nymphs treated as two-word labels. That means 20 labels" -> ten
  two-word labels (`@Ln` + `+Ln`), loci .18-.37.
- f76r: "has 'key-like' sequence, here transcribed as L0 labels; at approximately the
  right place reading: sdqsolkrs" -> nine single-glyph `*L0` loci .4 .7 .10 .14 .18
  .22 .27 .31 .37.

## Data

- ZL3b-n.txt (EVA, Zandbergen, v3b 2025-05-13) - primary.
- IT2a-n.txt (EVA-T, Takahashi, 2a 2023 modified 2025-06-25) - replication.
- Both read with the same strict parser (`src/parse_ivtff.py`).
- GC2a-n.txt is NOT used: its v101 alphabet is not EVA-comparable at glyph level.
- No images, no external semantic information, no phonetic value for any sign.

Tokenisation: word separators are '.', ',' (uncertain space), '-' and IVTFF markup;
`[x:y]` keeps x; `{}` keeps content; `<%> <$> @NNN;` dropped.  A *label* is the
concatenation of all tokens of one `Ln` locus (so that IT `dal.dy` and ZL `daldy`
are the same inscription).  A *text word* is a token of a prose locus (class P*).

## Definitions

Text T(page) = all prose words of the page in file order.
S(w) = length of the longest common substring between w and any word of T.

## Family A - nine isolated signs (f76r)

A1 (primary).  For each sign, take the first word of the next text locus in file
order (the line that physically follows the sign at the left margin; f76r report of
the Codex repo places .37 left of line .38).  Match = the sign equals that word's
initial glyph.  Per-sign null probability = frequency of that initial among the 560
(ZL) / 547 (IT) prose words of f76r.  Statistic K = number of matches out of 9.
Null: Poisson-binomial.  SUCCESS iff K >= 5 in ZL AND K >= 5 in IT
(P(k>=5) = 0.0014 in both under the null).

A2 (secondary confirmatory).  Acrostic: longest common substring between `sdqsolkrs`
and the string of word initials of f76r.  Null: 20,000 random permutations of the sign
multiset {s,s,s,d,q,o,l,k,r}.  SUCCESS iff LCSubstr >= 6 in ZL AND in IT
(null p = 0.008).

A3 (descriptive only).  Same as A1 against the last word of the preceding locus.

## Family B - twenty label words (f75v)

T = 323 (ZL) / 321 (IT) prose words of f75v.  The 20 labels are the words of the ten
`@Ln`/`+Ln` pairs in order.

B1 (primary, family test).  Statistic M = mean over the 20 labels of S(w).  Null:
10,000 foreign-label sets, one foreign word per label drawn (with replacement) from
the pool of `Ln` words of quire M pages f77r f77v f80r f82r f82v f83v f84r, matched
to the label's length when the pool has such a length (else any pool word).
Empirical p = (1 + #null >= M)/(1 + 10000).  SUCCESS iff p <= 0.01 in ZL AND in IT.

B2 (secondary, per inscription).  Per label Markov null: first-order Markov chain
over EVA glyphs trained on T with add-0.5 smoothing, first glyph fixed to the label's
first glyph, length = label length; 2,000 draws; p_i = (1 + #{S* >= S(w)})/2001.
A label is *linked* iff S(w) >= 4 and p_i <= 0.0025 (Bonferroni 0.05/20).
Pre-registered criterion: at least 2 linked labels, and the same underlying labels
linked in both ZL and IT.

B3 (secondary).  Exact whole-word recurrence: number of the 20 labels that occur as
whole words in T, compared with the same 10,000 length-matched foreign sets.
SUCCESS iff p <= 0.01 in ZL and IT.

B4 (secondary).  Local contrast: for each label, best S against the two prose lines
adjacent to the label block (f75v.17 and .38) minus best S against distant prose
lines (.1-.12 and .43-.49); statistic = mean of the differences.  Same foreign null
as B1.  SUCCESS iff p <= 0.01 in ZL and IT.

## Multiplicity, decision and stop rules

- Two confirmatory families (A, B), each with one primary test; family alpha 0.01
  (one-sided), replicated in both transcriptions before any statement of support.
- ZL and IT share editorial history: IT replication is weaker than independence and
  will be reported as such.
- Negative result: a family that fails its primary test is reported NEGATIVE; no
  post-hoc change of statistic, text T, threshold or window.
- Any deviation from this file is listed in REPORT.md with its reason and date.
- Power is low by construction (9 signs, 20 labels).  A negative result bounds the
  effect size; it does not prove absence of every form of linkage.
