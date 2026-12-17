# PRE-REGISTRATION · Q48

**Question Q48 (open-questions map):** S86-88 - "two tables compatible with the same examples still give different lengths for one f68r1 inscription; no word has a verified translation."
**Source:** docs/PISTES.md (Bilan 86-88), alxbouchard/voynich-research, 2026-12-13, repo state open.
**Local study:** research/2026-12-13-coupures-obligatoires (studies 86-88, "what spaces impose on a key").
**Date written:** 2026-12-16, in wave14/q48/.

## Honest status of this pre-registration

A short feasibility prototype was run before this file (to size the search): it enumerated the prefix-free tables of the 43-group star sample under the Codex model and found a small, countable family (order 10^3 tables). No confirmatory comparison (bifix, anchors, per-edition corpora, held-out, assignment counts, controls) had been run when this file was written. The primary enumeration is therefore reported as **exploratory but exhaustive**; H2-H7 and controls C1-C4 below are **confirmatory and pre-registered now**, with the decision rules fixed in advance. All results, including negatives, will be reported.

## Data

- Shared transcriptions (read-only): `/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA) and `IT2a-n.txt` (EVA-T).
- Star-label loci: the 64 Ls loci per edition of f68r1/f68r2/f68r3 recorded in the Codex registry `voynich_phase40/results/all_star_labels.json` (line numbers per edition).
- Verified before this file: all 128 ZL/IT label records match the shared transcription lines exactly (128/128), as recorded in src/verify_labels.py output.
- Exact-agreement sample (ZL string == IT string, markup loci dropped, per `manuscrit/labels.csv`): 45 loci, of which 4 are the phase-40 adjustment anchors (f68r1.15, f68r1.26, f68r2.19, f68r3.11), leaving 41 loci. Two loci carry two groups (f68r2.25, f68r3.18), so the non-anchor sample has **43 groups**. This reproduces the Codex's stated counts.

## Model M0 (the Codex's own constraint set, as in extension.py)

A code is a set of nonempty strings over ASCII EVA characters ("a written character" = one ASCII letter, so `ch` is the 2-character string c·h). M0 requires:

1. code widths 1-3 characters;
2. prefix-free (no codeword is a prefix of another);
3. the nine phase-40 hypothetical codes `a t y l o ch r d p` are codewords;
4. at most 26 codewords;
5. every one of the 43 groups is a concatenation of codewords with no remainder and no silent signs;
6. the table is **minimal**: every codeword occurs in the segmentation of at least one group. (Any extra unused codeword changes no segmentation, so minimal tables represent all distinct parsings.)

A prefix-free code parses each group in at most one way (left to right), so a table determines one segmentation per group.

## Primary metrics (exploratory, exhaustive)

- N: number of minimal tables satisfying M0 on the 43 groups.
- For each group: the set of segmentations and of lengths over all tables; the number of unique-segmentation groups.
- For `octhey` (f68r1.13): the set of segmentations and lengths; the number of tables containing `ct` and `cth`.

## Confirmatory hypotheses (decision rules fixed now)

- **H1 (length ambiguity).** Under M0, `octhey` admits more than one length. *Confirmed* if the length set has size >= 2, *resolved* if exactly 1. (The Codex exhibits lengths 4 and 5.)
- **H2 (bifix restriction).** Re-run M0 with the added requirement that the code is also suffix-free. *Outcome classes:* RESOLVED if the `octhey` length set becomes a singleton; NARROWED if it is a strict nonempty subset of the M0 set; UNCHANGED otherwise. Same rule for the suffix-free-only and prefix-free-only families.
- **H3 (anchors added).** Re-run M0 on all 47 groups (45 loci, anchors included). Same outcome classes as H2, comparing the `octhey` length set.
- **H4 (per-edition full samples).** Re-run M0 separately on the full ZL sample (60 clean groups from 60 loci) and the full IT sample (69 groups from 64 loci, including the 4 markup loci as multi-groups where the edition gives a dotted group). Same outcome classes. Note `octhey` is identical in both editions.
- **H5 (held-out word).** Re-run M0 on the 42 groups other than `octhey`; for every table, parse `octhey` if the table permits it. *Constrained-by-others* if the set of permitted `octhey` segmentations equals the full-sample set; *adds-constraint* if strictly smaller; *underdetermined* if larger (should be impossible by monotonicity; a larger set would flag a bug).
- **H6 (assignment counts).** Reproduce the Codex's 70,572,902,400 = 17 x 16 x ... x 8 for table I (10 new units assigned injectively to 10 of the 17 output letters left by the nine fixed codes). Then report min/median/max of P(17, n-9) over all M0 tables, where n is the table size. This tests whether the quoted number is typical or exceptional; no threshold, fully reported.
- **H7 (sensitivity without the nine fixed codes).** Re-run M0 with requirement 3 removed (the nine codes may occur but are not required), minimal tables, same width/capacity. Report N and the `octhey` length set. This tests dependence on the phase-40 hypothesis.

## Controls

- **C1 (enumerator correctness).** On small synthetic instances (<= 12 candidate codewords, <= 6 words of length <= 8, random, 200 seeds), compare the DFS enumeration with brute-force enumeration of all subsets of candidate codewords up to size 8. *Pass criterion:* identical solution sets on 200/200 seeds. Any mismatch invalidates the affected results.
- **C2 (positive control).** For 100 seeds: draw a random prefix-free table T of 6-10 codewords over a 4-letter alphabet, generate 20 words by concatenating random codewords, run the enumerator; T must appear (as a subset of some minimal solution) and the true segmentation of a fresh held-out word must be among the permitted segmentations. *Pass criterion:* 100/100.
- **C3 (decoy).** Replace the 43 star groups by random strings with the same multiset of lengths, letters drawn i.i.d. from the empirical letter distribution of the star sample (200 decoys). For each decoy, run M0 with a node cap; report the fraction feasible, the median N and the `octhey`-length analogue for the decoy word at position 5. Descriptive: no threshold; it measures whether the star sample constrains more than random strings of the same shape.
- **C4 (leave-one-out stability).** For each of the 43 groups, remove it, re-enumerate, and record the `octhey` length set. *Report:* the number of removals that change the set. No threshold; robustness is reported.
- **C5 (independent witness check).** Tables I and II of the Codex (extensions.csv rows 131 and 135) must both appear in the M0 solution set with the announced segmentations `o ct h e y` and `o cth e y`. *Pass criterion:* both present.

## Not tested (honest scope)

- No linguistic reading, no translation: no word of the manuscript has a verified meaning, and nothing here assigns one.
- Images: the segmentation question is text-only. The Yale IIIF crops (view 1006196; regions e.g. 1440,880,496,304 for f68r1.13) would only confirm that the transcribed group is the inscription beside the star and that spaces separate groups; they cannot decide `ct` vs `cth` inside the group. If image inspection is available, it is reported separately and not used to choose a table.
- The model M0 itself (prefix-free, no silent signs, spaces between whole codes) is an assumption; H7 and the family comparisons measure sensitivity to parts of it, not to all of it.

## Reporting rules

All pre-registered metrics are computed and reported, including failures. No threshold or decision rule is changed after seeing results. Where a family is too large to enumerate, the cap is reported and the result is labelled UNRESOLVED, never "no".
