# Methods - technical annex (English)

**Contribution:** three extensions to `alxbouchard/voynich-research`,
`research/2026-12-16-physique-de-la-plume/`, main at commit
`816e49d80f5451d258511b551060feb070ea9d41` (fetched read-only 2026-12-16).
**Author of the extension work:** Matevž Gačnik, with Brooster One (OpenClaw agent,
SubQ Savant 1.4), 2026-12-16. The base model, constants, published examples and
open-question documents belong to the host project; see `CONTRIBUTION.md`.

No Voynich page, scribe, hand or pilot threshold is used, classified or changed
anywhere in this package.

## Layout

- `src/x1/` - refill visibility (`model.js`, `check.js`), Node.js, no packages.
- `src/x2/` - ink bound replication and extensions (`rational.mjs`, `bound.mjs`,
  `check-bound.mjs`, `ext-speed.mjs`, `ext-evaporation.mjs`, `ext-meniscus.mjs`,
  `run-all.mjs`), Node.js, no packages.
- `src/x3/` - pause versus refill (`inkmodel.py`, `classify.py`, `run_all.py`,
  `explore.py`), Python 3 with NumPy.
- `data/x1`, `data/x2`, `data/x3` - the exact tables quoted in the reports.
- `prereg/` - the three dated pre-registrations, copied unchanged.

## X1 - refill visibility

Model: two state variables, total usable ink `M` and tip-available ink `V`,
`0 <= V <= M`; nominal demand per mm `q(v) = 2h(a/v + b)` with the host project's
Kim et al. (2011) constants; three supply laws (constant `L0`, knee at 15 % `L15`,
proportional `L1`); pause events with capillary recovery
`V <- V + lambda (M - V)`, `lambda = 1 - exp(-T/tau)`, optionally with a refill
`Delta` added to both `M` and `V`. The observable is the deposited volume per mm
binned at 0.1 mm. Identifiability is defined by explicit pairs of histories with
equal profiles (threshold `1e-9 q0`), with an independent RK4 solver (8 substeps
per bin) as numerical control. `check.js` verifies the twelve pre-registered
predictions and writes `data/x1/`.

```sh
(cd src/x1 && node check.js)
```

## X2 - ink bound

Statement: with capacity `C`, total deposit `M` and `n` net additions,
`M <= (n+1) C`, hence `n >= max(0, ceil(M/C) - 1)`. The re-derivation is one
conservation line. Verification uses exact rational arithmetic (BigInt fractions)
against an exhaustive integer dynamic program (initial charge free in `0..C`,
optional top-up before each unit), brute-force enumeration of single-refill
positions, edge cases, and multiplicative-uncertainty sensitivity. Extensions:
(a) variable speed (window in cumulative ink is invariant; distance window maps
through `D(s) = int q(v) ds`; Jensen gap for convex `q`); (b) evaporation with
conserved pigment mass and explicit dip accounting; (c) a dipped pen with an
exterior meniscus counted in the capacity. The host project's `bounds.js` was
also executed unchanged as a comparison (its output is quoted in the X2 report,
not redistributed here).

```sh
(cd src/x2 && node check-bound.mjs > ../../data/x2/x2-bound-results.json)
(cd src/x2 && node run-all.mjs     > ../../data/x2/x2-extensions.json)
```

## X3 - pause versus refill

Two-compartment quill model ported unchanged from the host project
(`ink.js`, `suite/rest.js`: tip share `p = 1/3`, exchange `lambda = ln2/5` per s,
speed 5 mm/s, capacity `C = 60 mm * q0`). The port is asserted against twelve
published values to `2e-9` before any experiment. Observation: darkness linear in
deposit with additive Gaussian noise; primary model `O2` with free gain and
offset, secondary `O1` with known gain and zero offset. Classifier: generalized
likelihood ratio with nuisance parameters fitted by least squares, dip family
profiled at 0.001 steps, BIC decision at equal priors (`n ln(RSS_B/RSS_A) < -ln n`,
`n = 25` bins), 2000 Monte Carlo replicates per cell, fixed seeds. Verdict scale,
window ablations and controls were pre-registered. `explore.py` repeats three
post-hoc checks (model parameters unknown, AR(1) noise, no pre-event segment).

```sh
(cd src/x3 && python3 run_all.py)   # all sections; writes data/x3/
(cd src/x3 && python3 explore.py)   # exploratory checks; writes data/x3/
```

## Environment and reproducibility

Node.js v26.15.0; Python 3.14.4 with NumPy 2.4.2; Linux x86-64. Fixed seeds
throughout. The cleaned copies in this package were re-run on 2026-12-16: every
table reproduced byte-identically to the originals, except `data/x1/results.json`
where a non-deterministic `generated` timestamp was removed (all other fields
identical). Code changes with respect to the working copies are limited to
data-output paths, removal of that timestamp, unused imports, and comments.

## Declaration of code use

- **X1:** the host model equations were read from `METHODS.md`/`ink.js` and
  independently re-implemented in JavaScript; no host code is copied.
- **X2:** independent reimplementation in `src/x2`; the host `bounds.js` was also
  executed unchanged as a cross-check.
- **X3:** `inkmodel.py` is a declared direct port of the host model (physics and
  constants unchanged); the classifier, experiments and exploratory checks are new.

AI tools: all code and text in this package were produced by Brooster One
(OpenClaw agent, SubQ Savant 1.4) under the direction of Matevž Gačnik.
