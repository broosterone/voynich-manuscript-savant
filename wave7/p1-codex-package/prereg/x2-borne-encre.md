# Pre-registration - X2: independent replication of the ink bound

Workstream X2, folder `wave6/x2-ink-bound/`. Date 2026-12-16.

Source under replication: `alxbouchard/voynich-research`, `research/2026-12-16-physique-de-la-plume/`
(`BORNE.md`, `QUESTIONS.md`, `bounds.js`, `METHODS.md`), main tree at commit
`816e49d80f5451d258511b551060feb070ea9d41`, fetched read-only on 2026-12-16.

This file was written before running my own checks (`src/*.mjs`). I had already read the source
documents and their `bounds.js` when writing it; the items below are my checks, thresholds and
controls, not the source's claims.

## Notation

- `C > 0`: maximum usable charge of the tool, i.e. all ink it can hold at a stop, meniscus included.
- `M >= 0`: total deposit of one ordered stroke, in the same unit as `C`.
- `n`: number of net additions ("refills") during the stroke. `n` is an integer.

## Statements under test

- **H1**: `n_min(M,C) = max(0, ceil(M/C) - 1)`.
- **H2**: if exactly one addition occurs, its position `p` in cumulative deposit satisfies
  `max(0, M-C) <= p <= min(M, C)`; for `M = 40`, `C = 30`: `p in [10, 30]`.
- **H3**: with equal relative errors `e` on `M` and `C` (`M(1-e)`, `C(1+e)`), a refill is forced
  iff `40(1-e) > 30(1+e)`, i.e. `e < 1/7`; the printed sensitivities `e = 0, 10, 14, 15, 20 %`
  give `1, 1, 1, 0, 0`.
- **H4 (extension a, variable speed)**: variable speed changes neither H1 nor the window in
  cumulative-ink coordinates; it changes only the distance window. If speed is only bounded by
  `v_max`, then `M >= q(v_max) L`. The distance-average speed `v_bar = (1/L) int v ds`
  under-estimates `M`: `M >= q(v_bar) L` (Jensen, `q` convex), with equality only at constant speed.
- **H5 (extension b, evaporation)**: the volume form `M_v <= (n+1) C` survives evaporation, and the
  localization window in volume coordinates shrinks to `[max(0, M-C+E2), min(M, C-E1)]`
  (`E1`, `E2`: evaporated volume before / after the refill). In pigment mass,
  `M_p <= P0 + n c0 C`; `M_p <= (n+1) c0 C` only if the initial pigment `P0 <= c0 C` (fresh single dip).
  A charge pre-concentrated by evaporation between two dips can have `P0 > c0 C`.
- **H6 (extension c, meniscus)**: with interior capacity `C_int` and a meniscus `m` replenished at
  each dip, the valid capacity is `C_int + m`. Using `C_int` alone can falsely force a refill.

## Pre-registered checks and pass criteria

| id | check | range | pass criterion |
|---|---|---|---|
| C1 | exact rational bound vs exhaustive integer DP | `C = 1..60`, `M = 0..4C+2` | 0 mismatches (exact equality) |
| C2 | one-refill window by brute force over all `(p, init, extra)` | `C = 1..40`, `M = 1..3C` | feasible set equals `[max(0,M-C), min(M,C)]` as integers; 0 mismatches |
| C3 | edge cases: `M = 0`; `M = C`; `M = C+1`; `M = (n+1)C` and `(n+1)C+1` for `n = 0..5`; `C = 1`; rational `M = 40/3`, `C = 10` | as listed | exact equality with H1 |
| C4 | robustness reproduces `[1,1,1,0,0]` and threshold `1/7` | `e = 0..1` grid at `1e-6` | exact agreement |
| C5 | variable speed: constant profile reduces to the uniform window; ink window invariant across 3 profiles; Jensen gap | 3 profiles, `L = 20` mm | deviation `< 1e-12`; Jensen gap `>= -1e-12`, equality only for constant speed |
| C6 | evaporation: volume invariant `D_v + V + E = V0 + sum(dV)`; mass invariant; pre-concentration counterexample | simulated trajectories | 0 violations (`1e-9` tolerance); counterexample violates the naive mass bound by `>= 1e-9` and satisfies the all-dips bound |
| C7 | meniscus: effective capacity `C_int+m`; interior-only counterexample | `C_int in {10,20,30}`, `m in {0,5,10}`, `M = 1..2(C_int+m)` | 0 violations with `C_int+m`; at least one explicit violation with `C_int` alone (`M = 35`, `C_int = 30`, `m = 10`) |

## Controls

- **Power of the DP test**: run the same DP against the wrong formula `ceil(M/C)`; it must produce
  at least one mismatch (`M = 30`, `C = 30` is expected to fail).
- **Constant-speed limit** for H4 must reproduce the uniform window exactly.
- **Zero-evaporation limit** for H5 must reproduce the no-evaporation accounting exactly.
- **Zero-meniscus limit** for H6 must reproduce H1 exactly.

## Expected outcome

H1-H3 use integer or exact rational arithmetic, so I expect exact agreement with the source with no
tolerance. H4-H6 are extensions: I expect the same inequality to survive under the stated
assumptions, with the localization changing. Any disagreement with H1-H3 will be reported as a
finding, not patched silently.
