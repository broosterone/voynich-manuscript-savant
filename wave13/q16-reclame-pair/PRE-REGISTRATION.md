# PRE-REGISTRATION - Q16: the reclame pair

**Written before any similarity between quire ends and quire starts was computed**
(data availability, token counts and metadata only were inspected). Frozen 2026-12-16,
Europe/Ljubljana. Deviations, if any, are logged at the end of this file with their
justification.

## Question

Q16, from `docs/PISTES.md` ("Après l'étude 147") of alxbouchard/voynich-research:

> Une répétition imposée par la fabrication matérielle du livre, par exemple une réclame,
> donnerait deux écritures d'un même passage choisies sans leur ressemblance.
> Peut-on trouver une telle paire ?

In English: a repetition imposed by the material manufacture of the book - a reclame
(catchword) is the example - would give two writings of the same passage, chosen without
regard to their resemblance. Can such a pair be found?

A reclame is a short copy of the first word(s) of the next quire written at the bottom of
the last verso of a quire to guide the binder (IRHT, "Réclames"; Leiden glossary
"Catchwords and Signatures"). If one exists in MS 408 and was copied into the running
text, the end of quire N and the start of quire N+1 contain the same passage twice. The
pair is "chosen without resemblance" because the position, not the graphic similarity,
selects it.

## Data

- Transcriptions (shared, read-only): `ZL3b-n.txt` (EVA, primary), `IT2a-n.txt`
  (EVA-T, robustness), `GC2a-n.txt` (v101 glyph codes, supportive only), all IVTFF 2.0.
- Quire boundaries: `research/2026-12-15-reclames/resultats/gatherings.csv` of the
  Codex repo (fetched 2026-12-16), built from Davis/Zandbergen's descriptions
  (voynich.nu). Quire ranges are listed in `src/quire_map.py`.
- 14 quire transitions have both sides surviving (bridge = 1):
  (1→2) f8v/f9r, (2→3) f16v/f17r, (3→4) f24v/f25r, (4→5) f32v/f33r,
  (5→6) f40v/f41r, (6→7) f48v/f49r, (7→8) f56v/f57r, (8→9) f66v/f67r,
  (9→10) f68v/f69r, (10→11) f70v/f71r, (11→12) f72v/f73r, (13→14) f84v/f85r,
  (14→15) f86v/f87r, (19→20) f102v/f103r.
  Transitions 12→13 (end of quire 12 lost), 15→16 and 17→18 (quires 16 and 18 lost)
  cannot be tested; the end of quire 20 has no successor.

## Fixed preprocessing

`src/parse_ivtff.py`: words are separated by `.`, `,` or `<->`; `<!...>`, `<%>`,
`<$>` and `{...}` removed; `[a:b]` keeps `a`; `? ! * ' "` removed. No other
normalisation. Each quire's token stream is the concatenation, in transcription order,
of all pages whose folio number falls in the quire range.

## T1 (PRIMARY): exact suffix/prefix repeat at quire transitions

For a transition b = (quire i → quire j):

- m(b) = the largest m ≤ 10 such that the last m tokens of quire i equal, token for
  token, the first m tokens of quire j (0 if none).
- Null N1: every ordered pair (i, j) of quires with i ≠ j, excluding the 14 true
  adjacent transitions → 18×17 − 14 = 292 control pairs, each giving m.
- Empirical p(b) = (1 + #{controls with m ≥ m(b)}) / (1 + 292).
- Null N2 (stricter): only control pairs whose two quires have the same majority
  Currier language (A/A or B/B); p2(b) computed the same way.

**Pre-registered candidate rule.** A transition is a reclame candidate only if, in ZL:
m(b) ≥ 3 AND p(b) ≤ 0.01 AND p2(b) ≤ 0.05, and in IT2a the same transition reaches
p_IT(b) ≤ 0.05 under the corresponding IT null. GC2a is reported as support only
(different alphabet, p_GC ≤ 0.05 noted).

**Global test.** S = sum of m over the 14 true transitions, compared with 10 000 random
14-subsets of the 292 control pairs; one-sided p, alpha = 0.05.

## T2 (secondary): one-mismatch fuzzy match

m1(b) = largest m ≤ 10 such that the last m tokens of quire i and the first m tokens of
quire j differ in at most one position (same alignment). Same nulls. Candidate rule:
m1(b) ≥ 4 AND p(b) ≤ 0.01 AND p2(b) ≤ 0.05. This covers the case where the two writings
of the passage differ by one spelling variant - the very case the contrepartie study
(147) could not validate.

## T3 (secondary): page-level catchwords

For every pair of consecutive pages (p, p+1) in transcription order, m_page(p) = largest
m ≤ 5 with the last m tokens of p equal to the first m tokens of p+1. Null: all ordered
page pairs (p, q) with q not the immediate successor of p and both pages ≥ 5 tokens.
Rule of interest: report every consecutive pair with m ≥ 3 and its empirical p; a hit
counts only if p ≤ 0.05/224 (Bonferroni over the 224 consecutive pairs). Multiplicity is
reported honestly: the expected number of p ≤ 0.01 hits under the null is ~2.2.

## T4 (descriptive catalog): long repeated passages

All maximal exact repeats of ≥ 8 tokens in ZL (pair of positions i < j, non-overlapping,
extendable neither left nor right). For each pair: length, start/end page-line, token
distance, and class: same line / same page / adjacent pages / same quire /
different quires. Report the length histogram and the 10 longest pairs.

- Reclame configuration: a pair with one occurrence ending within the last 10 tokens
  of a quire and the other starting within the first 10 tokens of the next quire.
- Manufacture-suspicious class: a pair longer than 100 tokens, or a pair whose two
  occurrences are on non-adjacent pages of the same quire (bifolium duplication), or
  any pair spanning a quire transition in the reclame configuration.
- Null: 200 shuffles of token order within each line (line lengths preserved),
  recomputing the count of repeats ≥ 8 and the maximum length; the observed values
  are compared with the 95th percentile.

## Decision and reporting

- Positive answer to Q16 ("such a pair can be found") only if a T1 or T2 candidate
  passes, or T4 finds a manufacture-suspicious pair.
- Otherwise the answer is negative, stated with the numbers: no quire transition
  exceeds the control distribution, the longest repeats are ordinary formulaic
  sequences, etc. Negatives are reported fully; no threshold is changed after seeing
  the results.
- Image side: the text-only part cannot verify erased or untranscribed catchwords.
  The Codex S148 study already examined the visible lower margins of 111 lower bands
  and found none. What would still be needed is documented in the report (UV/IR
  imaging of quire-end versos, foldout bottoms, missing quires 16 and 18, and the two
  recto marks).

## Deviations log

(none yet)
