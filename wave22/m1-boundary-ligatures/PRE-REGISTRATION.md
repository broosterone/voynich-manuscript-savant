# M1 pre-registration - boundary ligatures (sandhi) as a cause of S_dep

Workstream M1, wave 22, "Voynich assault", 2026-12-17. Folder `wave22/m1-boundary-ligatures/`.
Written **before** any boundary statistic on the manuscript was computed. The file is
hashed (sha256) and the hash recorded at the bottom before the analysis code is run.

No word is assigned a meaning. Every token is an unread form.

## 1. Question

The within-line boundary dependency `S_dep` is 0.180 bits in ZL (Latin prose 0.032,
Naibbe 0.004, Timm-style 0.005; wave2/e1-bounds). Can glyph-shape merging at word
boundaries (sandhi / ligature) *produce* that dependency?

Logic: if the scribe merges, elides or assimilates the last shape of a word with the
first shape of the next, the boundary glyph pair (A = last glyph of w_i, B = first of
w_{i+1}) is not a free product of marginals. The dependency would then be carried by
*pairs whose shapes can merge* and be absent from pairs that cannot. If instead the
dependency is spread over pairs regardless of shape compatibility, sandhi cannot be
its cause.

## 2. Data (frozen, read-only)

- `tmp/voynich-2026-12-16/ZL3b-n.txt` (Zandbergen-Landini, IVTFF Eva- 2.0, v3b) - primary.
- `tmp/voynich-2026-12-16/IT2a-n.txt` (Takahashi, IVTFF EvaT 2.0, v2a) - replication.
- Latin control: `wave2/e1-bounds/data/latin_pg218.txt` (Caesar, Gutenberg #218,
  lower-case letters, whitespace tokens), copied read-only into `data/latin_pg218.txt`.
- GC2a (v101) is **not** used: under the E1 glyph filter it is not comparable (E1 report).
- Cross-check file: `wave1/b1-corpus/data/tokens_zl.jsonl`, `tokens_it.jsonl` (b1's own parse
  of the same IVTFF), used only as a known-answer control for my parser.

## 3. Tokenisation (identical to wave2/e1-bounds)

IVTFF 2.0 subset parser as in `wave1/b1-corpus/src/ivtff.py`: locus lines only; comments
`<! ...>` dropped; `<%>`/`<$>` paragraph marks dropped; `.` and `,` are word separators;
`[a:b]` takes the first option; `{...}` ligature contents kept inline; `@NNN;` becomes
`@NNN`; `?` kept. Tokens are lower-cased. A token is **dropped** if it contains any of
`@ ? < > 0-9` (E1's `BAD_CHARS`). Glyphs are cut by greedy longest match over
`cth ckh cph cfh ch sh`, else single characters. Consequence, kept for comparability with
E1: an apostrophe is a glyph of its own, and Latin `ch` is one glyph.

## 4. Statistic S_dep (exactly E1's)

For every adjacent word pair inside a line: A = last glyph of w_i, B = first glyph of
w_{i+1}. `I(A;B)` plug-in in bits. `Delta = I_obs - mean(I_perm)` over 999 permutations
that shuffle B within each line (line word multisets preserved). RNG seed 20261217.
This is E1's S_dep; my first run must reproduce E1's published values (control K1).

## 5. Mergeable sets M (defined before looking at any pair table)

Rationale: A and B can merge if their shapes are identical or if one is the other plus
or minus a stroke, as drawn in EVA. All definitions are generic over the inventory
observed in a corpus (a pair is used only if both glyphs occur).

- **M1 (identical)**: every `(g,g)`.
- **M2 (primary = documented merge pairs)**: M1 plus `(y,i), (i,y), (m,n), (n,m)`.
  EVA `y` is the `i` shape with a descender tail; `m` is two arches where `n` is one.
- **M3 (broad shape families, sensitivity)**: M1 plus every ordered pair inside one family:
  - LOOP = {o, a, e, d, q, p, g}
  - ARCH = {n, m, r, s}
  - STROKE = {i, y, l, t, k, f, h}
  - CURVE = {c, ch, sh}

For Latin (different alphabet, same principle):
- **L1**: every identical letter pair.
- **L2 (primary)**: L1 plus `(i,j), (j,i), (u,v), (v,u), (m,n), (n,m), (c,e), (e,c), (i,r), (r,i), (i,l), (l,i)`
  (i/j and u/v are the same Roman letters; m/n differ by one arch; c/e, i/r, i/l are
  one-stroke variants).
- **L3 (broad)**: L1 plus all ordered pairs within {i, j, l, r, t, n, m, u, v} and within {c, e, o, a}.

## 6. Decomposition of S_dep over pairs

Observed boundary table `N_ab`, n boundaries, `p_ab`, marginals `p_a`, `p_b`.
- `I_obs = sum_ab p_ab log2(p_ab / (p_a p_b))`.
- Per-cell contribution `c_ab = p_ab log2(p_ab/(p_a p_b))`.
- Per-cell null `cbar_ab = mean over the 999 permutations of p_ab^(r) log2(p_ab^(r)/(p_a p_b))`.
- `delta_ab = c_ab - cbar_ab`, and `sum_ab delta_ab = Delta` exactly.
- **share_M = sum_{ab in M} delta_ab / Delta** (signed).
- **share_M_abs = sum_M |delta_ab| / sum_all |delta_ab|** (secondary).
- **mass_M = sum_M p_ab** (fraction of boundaries in M; descriptive).

Secondary, pre-registered:
- Top-pair profile: pairs ranked by `delta_ab`; cumulative share; number of pairs for
  50% and 80% of Delta; the single largest pair and its M status.
- Sub-table Delta: restrict boundaries to (A,B) in M, recompute Delta with its own
  within-line permutation null; same for the complement. `Delta_M` vs `Delta_nonM`.
- Within-word control: the same decomposition for adjacent glyph pairs *inside* words
  (no space). Descriptive calibration of how shape-compatible pairs behave when the
  writer really is drawing them joined.

## 7. Known-answer controls (must be reported before the main verdict)

- **K1 - reproduction of E1**: ZL Delta in [0.178, 0.182], IT in [0.164, 0.168], Latin in
  [0.030, 0.034], with n = 33,366 / 32,566 / 18,395 (+/- 5).
- **K2 - parser agreement**: my ZL/IT word lists equal b1's `tokens_{zl,it}.jsonl`
  (after the same validity filter) for every line.
- **K3 - synthetic sandhi control**: from the real ZL lines, for boundaries in M2 inject
  `B := A` with probability lambda calibrated so Delta is in [0.10, 0.20]; the
  decomposition must give share_M2 >= 0.80. (Pass threshold; if it fails, the
  decomposition cannot detect concentration and no verdict on the manuscript is issued.)
- **K4 - synthetic uniform controls** (calibration band, no pass/fail): (a) copy
  `B := A` for *all* boundaries, lambda to Delta in [0.10, 0.20]; (b) random-kernel
  `B := f(A)` for a fixed random bijection f, same Delta range. These show what a
  non-shape-specific mechanism yields for share_M2.
- **K5 - permutation negative**: pure within-line shuffle of B; |Delta| must be < 5 null
  sd, and the share values are reported only to show their noise.

## 8. Decision rules (fixed now)

Using M2 in ZL and IT (Latin as reference):

- **R1 - sandhi viable**: share_M2 >= 0.50 in BOTH ZL and IT, AND the M2 sub-table Delta_M
  is positive and >= 5 null sd, AND share_M2 is above the 99th percentile of both K4
  calibration controls. Then shape merging can account for the majority of S_dep.
- **R2 - sandhi insufficient**: share_M2 <= 0.20 in either transcription, OR the largest
  single delta_ab pair is not in M2 and carries >= 25% of Delta, OR share_M2 lies inside
  the central 95% of a K4 control. Then the 0.18 bits cannot be attributed to shape
  merging.
- **R3 - partial / shape-specific but minority**: anything else. Reported as such, with
  the fraction and the direction (enrichment or depletion in M2).

Prior expectation (registered): the task's kill criterion is R2 - "if the dependency is
uniformly spread over pairs, sandhi is insufficient". A positive M2 enrichment on
identical pairs is *not* sufficient for R1 by itself, because a plain copy-like
mechanism also concentrates on the diagonal (K4a).

Multiplicity: three M sets (M1, M2, M3) x two transcriptions x several secondary
statistics are reported; only M2 in ZL/IT enters R1-R3. Everything else is sensitivity.

## 9. Honest limits registered in advance

- The M sets are judgments about drawn shapes; M3 is deliberately generous so that the
  sandhi hypothesis gets the broadest plausible target.
- A sandhi that *deletes the space* would remove the boundary from the table entirely;
  this design measures only boundaries that survive as spaces.
- EVA glyphs are transliteration units, not pen strokes; `ch`/`sh` are already compounds.
- A positive result would only show that shape-compatible pairs carry dependency; it
  could not distinguish merging from a grammatical preference for those glyph pairs.

## 8bis. Amendment 1 (written before any statistic was computed; supersedes section 8)

Reason: M1 (identical pairs) is contained in every mergeable set, so a plain copy or
word-repetition mechanism also concentrates its dependency on the diagonal (K4a would
give share_M2 near 1). Shape merging must therefore be judged on pairs that are
mergeable *without being identical*.

- **Shape-specific core S = M2 \\ M1 = {(y,i), (i,y), (m,n), (n,m)}**.
- **delta_S = sum_{(a,b) in S} delta_ab**, and **share_S = delta_S / Delta**.
- Practical floor: an effect is only interpreted if **|delta_S| >= 0.005 bits** (E1's
  detectable effect size).

Final decision rules (M2, evaluated in ZL and IT; Latin as reference):

- **R1 - sandhi viable**: share_M2 >= 0.50 in BOTH ZL and IT; Delta_M2 >= 5 null sd;
  |delta_S| >= 0.005 bits AND outside the central 99% interval of the K4 null for
  delta_S.
- **R2 - sandhi insufficient**: share_M2 <= 0.20 in either transcription; OR the largest
  single delta_ab pair is not in M2 and carries >= 25% of Delta; OR |delta_S| < 0.005
  bits.
- **R3a - not discriminable**: share_M2 >= 0.50 but |delta_S| < 0.005 bits: merging and
  copy/repetition cannot be told apart. Reported as such, never as sandhi support.
- **R3b - partial**: anything else.

Order of application: R1, then R2, then R3a, then R3b. S is additionally declared
**underpowered** if any S pair has expected count < 5 or the total S mass is < 0.5% of
boundaries; then R3a is the default outcome and any R1 claim would be downgraded.

Additional known-answer control **K3b**: synthetic sandhi where, for M2 boundaries,
B := merge_target(A,B) with probability lambda (merge_target(y,i) = merge_target(i,y) = y,
merge_target(m,n) = merge_target(n,m) = m, merge_target(g,g) = g), calibrated to Delta in
[0.10, 0.20]. The S statistic must then be positive and >= 0.005 bits; otherwise the
S test itself is broken and no verdict on the manuscript is issued.

## 8ter. Amendment 2 (written before the corrected controls were run)

Reason: the first implementation of K3/K4 injected the mechanism *on top of* the
existing 0.18-bit dependency of ZL. At feasible injection rates the change was smaller
than the existing effect, so the calibration could not discriminate lambda values (run
of 2026-12-17 04:0x, log kept in data/run_first.log). Controls are therefore generated
from a **dependency-free base**: B is first shuffled within lines of ZL (K5-style), then
the mechanism is injected. Decision rules R1-R3 of section 8 and 8bis are unchanged.

Additional pre-registered test - **maximal-merge upper bound**:

- On the dependency-free base, apply the merging mechanism to **all** boundaries in the
  target set (lambda = 1) under four outcome models:
  (i) copy: B := A;
  (ii) resolve: B := merge_target(A, B);
  (iii) shift: B := a fresh merged symbol (not otherwise in the alphabet);
  (iv) delete: word i+1 loses its first glyph (the boundary pair becomes (A, second
  glyph), or disappears if the word had one glyph).
- Target sets: M2 (primary) and M3 (generous).
- **Threshold, fixed now**: the bound is the maximum Delta over the four models. If the
  bound is < 0.09 bits (< half of 0.18), merging cannot be the main cause of S_dep. If it
  is >= 0.18 bits, merging cannot be excluded. In between: at most partial.
- This bound answers the one loophole of the main analysis: a merge that deletes B moves
  the dependency to pairs (A, next glyph), outside M by construction.

Corrected K3 pass criterion: on the shuffled base, the copy-M2 control calibrated to
Delta in [0.10, 0.20] must give share_M2 >= 0.80; the shift-M2 control must give
delta_S <= -0.005 bits (the S set is depleted when mergeable boundaries are consumed).

## 8quater. Amendment 3 (written before the corrected positive controls were run)

Reason: K3 as written (`B := A` on M2 boundaries) is a **no-op on identical pairs**, which
are ~99% of M2 mass; the corrected run confirms it injects ~0 dependency (Delta -0.001).
The control failed, which is exactly what controls are for. It is replaced by:

- **P1 (family-confined dependency)**: on the dependency-free base, for boundaries with
  (A,B) in M3 \\ M1, with probability lambda set B to the next glyph of A's family
  (cyclic order of the sorted family). Pass: at Delta in [0.10, 0.20], share_M3 >= 0.80.
- **P2 (diagonal dependency)**: `B := A` for all boundaries, lambda calibrated to Delta in
  [0.10, 0.20]. Pass: share_M1 >= 0.80.
- **P3 (S detector)**: for boundaries with (A,B) in S, `B := A` (resolves (y,i)->(y,y),
  (m,n)->(m,m)). Because S mass is ~0.01%, this only shows the direction of the detector;
  no power claim. The S test is declared structurally underpowered in advance.
- **K5b (kernel calibration)**: random-bijection kernel, lambda to Delta in [0.10, 0.20];
  expected share_M2 near 0. This is the reference for "a dependency with no shape basis".

Sub-table secondary correction: within-line permutation on a sparse filtered subset is
degenerate (most lines keep 0 or 1 pairs, so the null keeps the dependency). The
M-restricted Delta is therefore reported with a **global** shuffle of B as well, and the
within-line version is labelled degenerate.
