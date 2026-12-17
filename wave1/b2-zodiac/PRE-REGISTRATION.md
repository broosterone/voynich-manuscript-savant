# Pre-registration - B2 zodiac (written before any token statistics were computed)

Date: 2026-12-16, ~12:55 Europe/Ljubljana. Author: B2 research subagent.

## Question

For the 12 zodiac diagrams (f70v2 ... f73v), do Voynich tokens recur across diagrams,
and does a recurring token's position correspond to the month label of the diagram?

## What was already inspected before this registration (honesty note)

- The ZL and IT zodiac sections were extracted and their page inventory read.
- ZL editorial comments were read: they name the zodiac signs and, for three pages,
  the Latin-script month words (Mars on f70v2, Abril on f70v1, May on f71v).
- Wikipedia's article on the manuscript (shared file wiki-voynich.txt, line 51) says
  ten month names (March-December) are written in Latin script on f70v-f73v.
- Raw token strings were visible in the extraction output, but NO recurrence count,
  overlap statistic, position statistic or p-value has been computed yet.

## Data

- Primary: ZL3b-n.txt (Zandbergen-Landini EVA), zodiac section f70v2-f73v.
- Replication: IT2a-n.txt (Takahashi EVA-T), same folios. IT has no comments and
  no clock-position annotations, so IT can be used for token recurrence but not for
  clock-position tests.
- 12 diagrams in ZL: f70v2 (Pisces), f70v1 (Aries dark), f71r (Aries light),
  f71v (Taurus light), f72r1 (Taurus dark), f72r2 (Gemini), f72r3 (Cancer),
  f72v3 (Leo), f72v2 (Virgo), f72v1 (Libra), f73r (Scorpius), f73v (Sagittarius).
  Capricorn and Aquarius are lost (folio 74 missing).

## Token definition and normalisation (fixed now)

- A token is a run of EVA characters between word separators '.' ',' '-' '<->' and
  whitespace, after removing <! ... > annotations, '<%>', '<$>' and '@nnn;' codes.
- [a:b] -> first alternative a. {xyz} -> xyz (drop the braces; if an @code remains, drop token).
- Drop tokens that still contain '?', '!', '@', digits, or are empty.
- Case-fold to lower case. No further sound/letter changes.
- 'All text' variant: every locus on the page.
- 'Labels' variant: loci whose tag starts with Lz (nymph/star labels only).

## Pre-registered tests

10,000 permutations each, fixed RNG seed 20261216, one-sided alpha = 0.05.
Three tests are registered; a Bonferroni-corrected alpha of 0.05/3 = 0.0167 is also
reported. T1 and T2 are run on ZL and repeated on IT; T3 only on ZL (IT has no clocks).

T1 (recurrence). Statistic R = sum over tokens with d(t) >= 2 of (d(t) - 1), where
d(t) = number of distinct diagrams containing token t (presence/absence per diagram,
labels variant primary, all-text variant reported too).
Null: pool all token occurrences, then reassign them at random to diagrams keeping
each diagram's number of occurrences fixed (permutation over diagram assignment).
p = P(R_perm >= R_obs).

T2 (month/sign pairing - the "position corresponds to month label" test).
Month names are usually unique, so a direct token-month match is impossible. The only
months spanning two diagrams are April (Aries pair: f70v1, f71r) and May (Taurus pair:
f71v, f72r1). Statistic J = mean Jaccard similarity of the two pairs (token sets).
Null: choose two random disjoint diagram pairs from the 12 diagrams and compute the
same mean Jaccard (permutation over diagram assignment).
p = P(J_perm >= J_obs). Control: report the rank of J_obs among all 66 diagram pairs.

T3 (clock-position consistency). For every token present in >= 3 diagrams, with the
clock position (minutes) of each occurrence, compute the circular mean resultant
length R_t (0 = no consistency, 1 = all occurrences at the same clock position).
Statistic C = mean of R_t over those tokens.
Null: within each diagram, shuffle the clock positions among that diagram's loci
(preserving each diagram's token multiset and position multiset).
p = P(C_perm >= C_obs).

## Interpretation rules fixed in advance

- If T1 is significant but T2 and T3 are not, we conclude: recurrence exists but no
  evidence that it tracks the month label or a fixed clock position.
- If T2 is significant, the paired diagrams of the same sign/month share vocabulary
  beyond chance.
- If T3 is significant, recurring labels occupy consistent clock positions.
- Negative results are reported as negative results; no post-hoc statistic changes.
