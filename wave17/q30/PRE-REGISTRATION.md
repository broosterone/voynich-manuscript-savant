# Q30 - Pre-registration

**Question (OPEN_QUESTIONS_MAP, Q30, from PISTES "Apres l'etude 133"):**
"S133: the test does not evaluate more complex programs; a control program is
only worth something if the method recognises it."

**Source read first:** Codex project `research/2026-12-15-sens-de-copie/`
`RAPPORT.md`, `PROTOCOLE.md`, `METHODS.md` (fetched read-only from
raw.githubusercontent.com/alxbouchard/voynich-research). In study 133 the
directed two-source assembly test recovered the planted direction 50/50 on a
Naibbe ciphertext injection but recognised Torsten Timm's published
self-citation generator only 2/50 times (40 required), so no elimination of
that process was possible.

**Our relevant waves:** wave2/e1-bounds (Timm/Schinner-style caricature),
wave3/c5-schwartz (Schwartz generator), wave5/c7-ciphers (seven cipher and
generator families), wave8/h1-line-filling (packing generators). Their reports
state that generator batteries include positive controls and calibration; none
of them measured the study-133 directed-assembly detector.

## What this study can and cannot close

A "control program is only worth something if the method recognises it": to
evaluate more complex programs, the detector must be calibrated on a program of
the same class and its sensitivity boundary must be measured. We test whether
the study-133 directed-assembly footprint survives increasing program
complexity (edits, non-adjacent donors, donors in different rows, single-source
copy) and whether it recognises our complex generator corpora. If it does not,
we will not claim that those programs are absent from the manuscript; we will
state the measured boundary and what would be needed.

## Data (read-only inputs)

- Base text for injections: `wave5/c7-ciphers/data/corpora/NAIBBE.txt`
  (Naibbe verbose homophonic ciphertext of Latin, 2,659 lines, 81,418 words).
- `wave1/b1-corpus/data/tokens_zl.jsonl` (ZL tokens and line lengths) for the
  generators.
- `wave2/e1-bounds/src/timm_schinner.py` (documented caricature, not the
  authors' code), `wave3/c5-schwartz/src/schwartz.py` + `vstats.py`,
  `wave8/h1-line-filling/src/h1lib.py` are copied/imported read-only; all
  outputs are written under `wave17/q30/data/`.

## Measurement (fixed before the final runs)

For a text of lines, following the study-133 protocol:
- target = any word of 4-8 characters at any rank;
- split a|b with >=2 characters on each side;
- distance d in {1,2,3}: row above = line i-d, row below = line i+d; both
  must have >=3 consecutive pairs; the opportunity is rejected if either row
  already contains the whole target (implemented as substring of the
  space-joined row - a documented strengthening);
- for a row: m consecutive pairs, a = pairs whose first word starts with a,
  b = pairs whose second word ends with b, c = pairs with both;
  contribution = c - a*b/m;
- residual of an opportunity = mean over splits of
  (contribution above - contribution below); line ends are never rejoined;
- blocks of 29 lines: Z = sum(block D) / sqrt(sum(block D^2)), Z threshold
  2.326 (the protocol's fixed value); net rate = 1000*sum(D)/opportunities.
- 41 blocks (1,189 lines) per measurement, the study-133 Timm calibration
  size. For each replicate r (0..19) the window is lines [0:1189] for even r
  and [1189:2378] for odd r (two disjoint windows, alternating).

Documented deviations: no page geometry / missing fields (synthetic texts are
one continuous page); fragment index up to length 6 (protocol injection uses
2-4); no IVTFF parsing for the synthetic corpora; the Timm-style condition
uses our caricature, not the authors' Java program (the real program is listed
below as missing).

## Conditions (20 replicates each, seeds 20261217+r)

Injection into NAIBBE unless stated; rate = probability per eligible target.
`edit` = per-character substitution probability of the copied fragments.

| # | Condition | Program |
|---|---|---|
| A | NEG | none (base text) |
| B | SPLICE-10 | two-source, same row, adjacent donors, exact |
| C | SPLICE-2 | as B, rate 0.02 |
| D | SPLICE-0.5 | as B, rate 0.005 |
| E | SPLICE-EDIT20 | as B, edit 0.20 |
| F | SPLICE-EDIT50 | as B, edit 0.50 |
| G | SPLICE-FARPAIR | as B, second donor 2-4 words away |
| H | SPLICE-TWOLINE | left donor from line i-1, right donor from line i-2 |
| I | WHOLEWORD-10 | single donor copied whole |
| J | TIMM | 20 corpora, timm_schinner caricature |
| K | SCHWARTZ | 20 corpora, Schwartz procedure (calibrated params of wave3: p_reuse=0.375, p_copy=0.15, e=0.20) |
| L | LF-CUT | 20 corpora, line-filling packing (lexicon and width of ZL lines) |
| J+ | TIMM + SPLICE-10 | injection into the TIMM text (measurement check) |
| K+ | SCHWARTZ + SPLICE-10 | injection into the SCHWARTZ text |
| L+ | LF-CUT + SPLICE-10 | injection into the LF-CUT text |

Implementation check: reversing the line order of a SPLICE-10 corpus must
change the sign of Z exactly (|Z_rev + Z_orig| < 1e-9).

## Decision rules (fixed before results)

1. **Calibration gate.** NEG and WHOLEWORD must each give <=2/20 detections;
   SPLICE-10 must give >=15/20. If SPLICE-10 fails, the study is inconclusive
   and nothing is concluded about any complex program.
2. **Recognition.** A condition is "recognised" if >=15/20 measurements have
   Z >= 2.326.
3. **Q30 outcome.**
   - If at least one of E, F, G, H, J, K, L is recognised while gate 1 holds,
     Q30 is answered affirmatively for that class: the method does evaluate a
     more complex program than the pure splice.
   - If none is recognised, Q30 is not closed: the report gives the measured
     sensitivity boundary and lists exactly what is missing (a program with the
     detector's own footprint topology and enough surviving exact fragments, or
     a detector matched to single-source / multi-source copying).
4. Every negative is reported with its count; no condition is dropped.

## Feasibility check (not a final result)

One 580-line window of NAIBBE: NEG Z = 0.03; SPLICE-10 Z = 3.98; SPLICE-2
Z = 2.59. This fixed the 41-block size and the rate grid; no final outcome was
computed before this registration.
