# PRE-REGISTRATION 2 - fixed-contrast ink metrics (D2, stage 2)

Written 2026-12-16 after stage-1 results but **before any stage-2 metric was computed**. Stage 1 (PRE-REGISTRATION.md) used whole-page Otsu to define ink. Its results showed that Otsu varies from 36.5 to 51.8 L* across pages, so the "ink" mask means different things on different pages, and the median chroma over ink is degenerate (near-black saturated pixels, MAD ~ 0.007). Stage 2 fixes the ink definition to a fixed contrast below each page's paper level. Everything below is fixed now; no threshold will change afterwards.

## Definitions

- `bg_L`: median L* over the paper mask P (L >= Otsu), as in stage 1. It is stable (69.0-77.6).
- `ink25`: pixels with L < bg_L - 25.
- `wash`: pixels with bg_L - 45 <= L < bg_L - 25 (faint script, washes, antialiased stroke edges).
- `deep`: pixels with L < bg_L - 45 (dark stroke cores).
- `paper_b`, `paper_a`: median b*, a* over P.

## Metrics (per page)

- `cov25` = |ink25| / N.
- `deep_frac` = |deep| / |ink25|.
- `wash_a`, `wash_b` = median a*, b* over wash pixels; `wash_da` = wash_a - paper_a; `wash_db` = wash_b - paper_b.
- `stroke_radius25`: as stage 1 but on ink25.
- `BC25`, `valley25`: bimodality coefficient and two-peak valley criterion (as in stage 1) of L over ink25, range (0, bg_L-25).
- `dBIC`: BIC(1 Gaussian) - BIC(2 Gaussians) fitted by EM to L over ink25, on a random subsample of 100,000 pixels, seed 42. Positive = two components preferred. BIC = -2 logL + k ln n; k=2 for one component, k=5 for two.
- `bg_tile_sd`: 1.4826 x MAD of tile paper median L across 8x8 tiles (tiles with >= 200 paper pixels).
- `bg_grad`: paper median L of the top third minus the bottom third of tiles.

## Pre-registered calls

- **S2-A1 page outlier**: robust z against other pages for {wash_b, deep_frac, stroke_radius25, cov25, bg_tile_sd}; call if |z| > 3.5 AND |deviation| > 3x noise floor (C1). Five metrics x 40 pages = 200 tests; expected false positives ~0.1 at |z|>3.5 under a normal null.
- **S2-A2 section pigment**: section median `wash_db` or `wash_da` vs all-page median, robust z > 2.5, sections with >= 4 pages (zodiac descriptive only).
- **S2-A3 two-layer evidence**: dBIC > 10 (strong evidence, Kass & Raftery) AND valley25 true AND deep_frac > median + 3 MAD. The synthetic positive control must satisfy this; if it does not, A3 is insensitive and reported as such.
- **S2-A4 background anomaly**: `bg_tile_sd` robust z > 3.5.

## Controls

- **C1 repeatability**: the same four derivative controls as stage 1 (3 pages at height 1600, 1 page at width 1200); noise floor = max |difference| over the height-1600 repeats for the S2-A1 metrics.
- **C2 positive control**: the same synthetic retouch construction as stage 1 (central band 30-60% height, ink mask darkened by 25% L) on 3r. S2-A3 must flag it.
- **C3 negative control**: the two-Gaussian fit is run on paper-mask L of each page; dBIC_paper is expected to be <= 10 (paper is one population). A page where the paper looks bimodal indicates a capture artifact, not ink layering.
- **C4 illumination check**: Pearson correlation of deep_frac with bg_L across pages; |r| > 0.5 means the metric is confounded with illumination and calls are reported as uncertain.

## Limitations (in addition to stage 1)

- Fixed thresholds assume the same effective contrast across pages; a page with faded ink would look "faint" without being retouched.
- The wash band contains illustrations and stains, not only script.
- dBIC on stroke antialiasing can favour two components even without two inks; hence only the combination with valley depth and deep_frac, plus the positive control, is used.
