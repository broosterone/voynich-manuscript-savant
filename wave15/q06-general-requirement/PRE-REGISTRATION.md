# PRE-REGISTRATION - Q06 general requirement

Written 2026-12-16 23:08 Europe/Ljubljana, before any statistic of this wave was computed.
Folder: wave15/q06-general-requirement/. No file outside this folder is modified.
All Voynich numbers are produced from the shared read-only transcriptions
tmp/voynich-2026-12-16/ZL3b-n.txt and IT2a-n.txt.

## Question (source)

Q06, docs/PISTES.md (block after studies 158-160): "A new rule should discriminate
competing readings on independent information and refuse decoys built with the same
connections; a second copy, an unambiguous gloss or a historically documented method
could supply an external prediction."

## What is being tested

Q06 has three clauses:
- C1 independence: the rule is chosen/tuned on information independent of the evaluation;
- C2 decoy refusal: the rule refuses decoys built with the same connections ("raccords");
- C3 external prediction: a second copy, a gloss or a documented method could supply it.

C3 is a statement about the availability of external data, not a text statistic.
C1 is a property of a protocol, checkable by inspection. C2 is the only clause with
empirical content for us, and this wave tests it as a decoy ladder.

## Formal core (stated before computation)

Let S be a rule and let C be the connections (structure) that S uses. If a decoy D is
built to preserve C, then S(D) = S(x) by construction: S cannot refuse D. Thus the
literal C2 is unsatisfiable for any rule: for every computable S there exists a decoy
that preserves everything S sees (take C = the information S uses). C2 is meaningful
only relative to a *declared decoy class*, and the real requirement becomes: S must
use connections that are independently justified, and must be evaluated on data not
used to build it.

f70v1.12 case: the four neighbour distances are boundary-derived; the exchange keeps
them identical; any weighting of them is a function of them, hence cannot break the tie.
This is a proof, not a measurement (verify with the repo's proofs.json if reachable).

## Decoy ladder (new test)

Corpus: ZL prose lines, tokens matching ^[a-z]{1,20}$ after IVTFF parsing, lowercased,
lines taken in order until >= 20,000 clean tokens (G3 convention). Replication: IT.
Each decoy keeps the line lengths and the token counts of the real corpus.

Levels, from weakest to strongest connection preservation:
- D0 UNI: global token shuffle, re-sliced into the original line lengths.
- D1 LINE: independent shuffle of the tokens inside each line.
- D2 WBIG: per line, a randomized Eulerian trail of the word bigram multigraph,
  keeping the first and last word of the line fixed. Preserves every adjacent word
  pair exactly (the word-level "connections").
- D3 GRELAB: one random bijection of the glyph alphabet applied to the whole corpus.
  Preserves every glyph relation up to relabeling.
- D4 GBIG: repeated within-corpus swaps of two glyph occurrences whose predecessor
  glyph is identical. Preserves the within-word glyph bigram multiset exactly.
- D5 XCHG: repeated exchanges of two same-length word tokens with identical first and
  last glyph, inside the same line and neither first nor last in the line
  (the f70v1.12 move generalized). Preserves every word-boundary glyph and every
  line's word multiset.

20 decoy replicates per level, seed 20261216. For D3-D5, 5 replicates are enough
because invariance is exact; still 20 are run for uniformity.

## Statistics (definitions fixed now, as in our waves)

- S_dep: I(last glyph of w_i ; first glyph of w_{i+1}) over within-line adjacent pairs, plug-in bits (E1/G3).
- F4: S_dep minus the mean of 499 within-line word permutations (C4).
- F7b: I(last glyph ; position class first/middle/last) / sqrt(H(last glyph) H(position)), bits (C4).
- h2: H(g_{i+1} | g_i) over within-word glyph adjacent pairs, plug-in bits (C4/C7).
- MIw: I(w_i ; w_{i+1}) over within-line pairs, pooled vocabulary, plug-in bits.
- LFP: mean length in glyphs of the last word of a line minus the mean length of the other words.
- TTR: word types / tokens.

## Predictions (before results)

Exact invariance (|decoy - real| <= 1e-12 expected):
- h2 under D2, D3, D4 (within-word bigrams untouched or preserved).
- S_dep under D2, D3, D5 (boundary pair multiset preserved).
- F4 under D2, D3, D5 (same multiset and same within-line permutation null).
- F7b under D2, D3, D5 (first/last words fixed; middle multiset preserved; exchange excludes first/last).
- MIw under D2 (bigram multiset preserved).
- LFP under D1, D2, D5 (line membership preserved).
- TTR under D0, D1, D2, D3 (same token multiset; D4 may create or remove types, not predicted exactly).

Sensitivity (|decoy - real| > 3 Monte-Carlo SD expected):
- h2, S_dep, F4, MIw under D0 and D1.
- S_dep, MIw, F4 under D5? No - pre-registered as invariant (see above).
- LFP under D0.

## Decision rule

- A statistic "refuses" a decoy level if |mean_decoy - real| > max(3 SD_decoy, 1e-9).
- A statistic "passes C2" only if it refuses every level that preserves the connections
  it is defined on. By the formal core no statistic can pass all levels; the reported
  outcome is the invariance profile (which levels each statistic is blind to).
- The pre-registered prediction matrix above is scored cell by cell (exact invariance,
  sensitivity, or open). A cell predicted invariant that moves, or the reverse,
  is a falsification of the analysis, to be reported as such.

## What would count as a positive result for Q06

The demonstration that (i) some statistics are exactly blind to decoys that preserve
the very structure they measure, and (ii) the blindness levels differ across
statistics, so that the choice of decoy class - not the statistic alone - decides
what C2 means. No claim about the meaning of the manuscript follows.

## Limits

The decoys are synthetic reorderings, not plausible alternative scribal productions.
They test logical blindness, not historical plausibility. D2's Eulerian trail is
randomized but not uniform over trails. D4 and D5 accept any swap that preserves the
stated invariant, so they may produce text-like sequences that no scribe would write;
that is intended (they are decoys).


## Amendment 1 (2026-12-16 23:14, before any run)

F4 is observed S_dep minus a 499-draw permutation mean. The observed part is exactly
invariant under D2, D3 and D5, but the permutation mean is only estimated: it is a
function of the per-line word multisets (preserved by D2/D3/D5), so it is equal in
expectation, not exactly in one finite sample. F4 invariance is therefore judged
against 3 Monte-Carlo standard errors (reported per record), not 1e-12. All other
exact-invariance predictions keep the 1e-12 tolerance.
