# PRE-REGISTRATION - Q51 (Espaces / junction test & multiple stems)

Written before any analysis was run on the local transcriptions (only file hashes had
been checked). Public numbers were already read in the Codex sources; this document
fixes what counts as a successful replication and what would count as a failure.

## Question (Q51, OPEN_QUESTIONS_MAP.md)

> Spaces: the junction test lacks sensitivity; the inventory of multiple stems must
> separate complete series from post-hoc chosen stops.

Source: docs/PISTES.md, bullet "Espaces" (2026-12-12), pointing to
research/2026-12-12-unites-de-lecture/images/TRAVERSEE_RESULTAT.md and
research/2026-12-12-unites-de-lecture/images/MULTIPLES.md (repo alxbouchard/voynich-research).

## Data

- /home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt
  (sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc - matches the
  frozen hash in the Codex labels.py)
- /home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt
  (sha256 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 - matches)
- GC2a-n.txt (v101 alphabet) is used only for a documented sensitivity note; counts are
  never pooled across alphabets.

## Method fixed in advance

I reimplement, in src/, the exact algorithms of the Codex files
research/2026-12-12-unites-de-lecture/images/successor.py (tokens strict), labels.py
(parse, marker), multiple.py (prose, runs, span, spaces, gap_windows, compare, s_rows,
individual_controls, traces) and across.py (strata, evaluate, tail, calibrate).
Reproduction is judged against the assertions the Codex authors themselves put in
multiple.py validate() and against the numbers written in MULTIPLES.md and
LIMITE_JONCTION.md.

## Pre-registered checks and decision thresholds (primary)

### A. Multiple-stems inventory (MULTIPLES.md)

A1. Readable gap windows: exactly 29 triplets and 8 quadruplets (n=3:29, n=4:8).
A2. Complete series (window covers its whole run, no adjoining break even doubtful):
    exactly 11 triplets and 8 quadruplets.
A3. Ordinary-space controls in the same 1,048 H lines: exactly 2,713 triplets and
    1,779 quadruplets.
A4. External attestation (a joined group found on >=2 non-herbarium bifolia) occurs
    for exactly two gap windows: f26r.8 "sokol" (1 bifolium) and f36r.5 "sor"
    (9 bifolia). Both are PARTIAL windows, not complete series.
A5. No ordinary-space window has any external attestation.
A6. Standalone "s" immediately before a drawing break in the herbarium: 14 occurrences;
    outside the herbarium exactly f88r.26 and f99v.10.
A7. Local overlaps between editions: f26r.9 sdydy (0 external bifolia), f101r.2
    rorol (1), f111v.18 olr (2).
A8. Matched comparison (rule "sheet", subset "all"): n=3 gives 3 candidate-attested
    vs 6 control-attested; n=4 gives 0 vs 0.

Decision rule: A replication is CONFIRMED only if A1-A8 all hold exactly. Any mismatch
is reported as a failed or partial reproduction with the observed value.

### B. Junction-test sensitivity (LIMITE_JONCTION.md, across.py calibrate)

Same 500 replicates and seed (4821189), injection rates 0, 0.1, 0.25, 0.5, 1.

B1. Rate 0: in no replicate does the sign-inversion test reach support (>=8
    informative bifolia), so the no-injection error rate is not estimable.
B2. Rate 0.1: at most 50 of 500 replicates pass (published: 16).
B3. Rate 0.5: at least 300 of 500 replicates pass (published: 441).
B4. Rate 1: at least 400 of 500 pass.

Decision rule: B2/B3/B4 confirm "low sensitivity to a 10% signal, high sensitivity to
a 50% signal" if they hold. Exact counts are reported whatever happens; a count that
differs from the paper but stays inside the threshold band is a qualitative
replication with a numeric difference (to be explained).

### C. Complete series vs post-hoc chosen stops (the question's second half)

C1. For every readable gap window in the two named runs (f26r.8, f36r.5), enumerate
    all sub-windows (start..stop) and record joined form, shape and external bifolia.
C2. Pre-registered prediction: every externally attested sub-window has a stop that
    is NOT the end of its run (post-hoc stop); no complete series is externally
    attested.
C3. Count of complete series whose sign length exceeds the longest external lexicon
    type attested on >=2 bifolia (published cap: 9 signs): 15 exceed, 3 equal 9.
C4. Pre-registered control: the same enumeration applied to ordinary-space windows of
    shapes 1+1+1 and 1+2+2 elsewhere must show at least one attested ordinary join
    (the method can find attestations in ordinary text) - NOT expected from the
    Codex assertion (which says no ordinary window has outside attestation at n=3 in
    H); if none is found, the control is declared weak and this is reported.

Note on C4: the Codex validate() asserts no ordinary H-line window of n=3/4 has an
external attestation, so C4 is expected to be WEAK; it is recorded as a limitation of
the method's positive control, not as evidence for the junction hypothesis.

### D. Junction test positive control

The injection mechanism itself (rate 1) is the positive control: it replaces the
simulated response by the true attestation of the injected split word. D1: at rate 1,
the fraction of injected splits that are attested (found/injected) must be > 0.8;
otherwise the injection would not be a usable positive control.

## What would falsify the "lacks sensitivity" reading

If, with 10% of cuts replaced by genuine attested split words, the test passed in a
majority of replicates, the test would be sensitive and the Q51 premise would be
wrong. Conversely, a high pass rate at 50% with a low rate at 10% shows the test only
detects dense signals.

## Scope limits

- Purely text-based: no manuscript image inspection; the image-verified positions
  (verified column in the Codex positions file) are documented as missing.
- The "outside" lexicon is ZL/IT EVA groups on non-H sheets; it inherits all
  transcription conventions.
- 500 replicates, fixed seed; Monte-Carlo error on a rate near 0.03 is about
  +/-0.008 (1 sd).
