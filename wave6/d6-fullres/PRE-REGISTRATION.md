# PRE-REGISTRATION - D6 full-resolution audit of D2

Workstream D6, folder `wave6/d6-fullres/`. Written 2026-12-16 **before any full-resolution pixel statistic was computed**. Only Yale IIIF manifest metadata (labels, pixel dimensions) and the earlier D2 results (wave5/d2-ink) have been read. The D2 report and its two pre-registrations are the baseline being audited.

## Question

D2 analysed 40 pages at width 1600 px and concluded: no ink anomaly survives its controls, the stroke-radius proxy is degenerate (1.0 px), and two retouch detectors are insensitive. D6 asks: **at native full resolution, does resolution change any D2 verdict?** Secondary: how do illumination gradients affect the fixed-contrast metrics, and is the retouch detector sensitive at full resolution?

## Sample (fixed in advance)

12 pages, 2 per section, drawn from the D2 sample so every page has a 1600 px counterpart:

- herbal: 3r (canvas 6), 40v (79)
- astronomical: 67r (120), 68r (122)
- zodiac: 71r (128), 73v (133)
- balneological: 75v (135), 82v (149)
- pharmaceutical: 93v (167), 95v (171)
- recipes: 104r (184), 116r (204)

This sample deliberately includes 3r (D2 synthetic-control page), 40v (D2 A3 hit and coverage outlier), 95v (coverage outlier) and 68r (the only page with a non-degenerate stroke radius at 1600). Native sizes are 2691-2893 x 3697-3797 px (~10-11 MP). Derivative: IIIF Image API 2 JPEG `/full/full/0/default.jpg` (native size, no resampling).

## Stages (same definitions as D2, restated)

**Stage 1 (exact D2 stage 1).** L = CIE L* (D65). Otsu threshold T on 256-bin L histogram. Paper P: L >= T. Ink I: L < T. Metrics: bg_L, bg_rgb, ink_L5, ink_Lmed, contrast C = bg_L - ink_L5, coverage A, stroke radius R (median Euclidean distance on distance-transform ridges), ink_a, ink_b, paper_a, paper_b, chroma_gap, bimodality BC, dark tail F, 8x8 tile contrasts, left/right half contrasts. Calls A1-A4 exactly as in D2 PRE-REGISTRATION.md, same thresholds (A1 |z|>3.5 and 3x noise floor on {ink_L5, C, R, A, ink_b}; A2 section pigment |z|>2.5; A3 dark tail + BC>0.555 + valley; A4 tile |z|>4 in >=5 tiles).

**Stage 2 (exact D2 stage 2).** bg_L from the Otsu paper mask. ink25: L < bg_L-25; wash: bg_L-45 <= L < bg_L-25; deep: L < bg_L-45. Metrics: cov25, deep_frac, wash_a/b, wash_da/db, stroke_radius25, BC25, valley25, dBIC (two-Gaussian EM, 100k subsample, seed 42), bg_tile_sd, bg_grad. Calls S2-A1..A4 exactly as in D2 PRE-REGISTRATION-2.md, same thresholds.

**A2 note (fixed now):** with 2 pages per section, the D2 A2 rule (sections with >= 4 pages) cannot produce calls. A2 is therefore reported descriptively only, as a paired comparison of section medians at 1600 vs full resolution on the same 12 pages. No A2 call is made in D6.

## D6 audit additions (secondary, pre-registered)

**R1 metric drift.** For each A1 metric and each S2-A1 metric: delta = x_full - x_1600, expressed as z_delta = delta / MAD_1600 where MAD_1600 is the median absolute deviation of that metric over the D2 40-page set at 1600 (scale-invariant metrics: ink_L5, contrast, coverage, ink_b, dark_tail, BC, wash_b, deep_frac, cov25, bg_tile_sd). For stroke_radius (scale-dependent) report the ratio x_full / x_1600 instead. A metric is called **resolution-sensitive** if any page has |z_delta| > 3.5 or the median |z_delta| > 1.

**R2 verdict comparison.** The full-res call sets (12-page reference distribution) are compared with the D2 call sets restricted to the same 12 pages. A call family has a **changed verdict** if the call sets differ. The reference population differs (12 vs 40 pages); this is a stated confounder, so R1 (values) is the primary resolution measure and R2 is descriptive.

## Illumination-gradient handling (explicit)

1. **Reported:** bg_grad (top-third minus bottom-third tile paper median) and bg_tile_sd on every page; bg_L as covariate for every call (as D2 C5).
2. **Local background field:** 16x16 tile grid of paper-mask median L (tiles with >= 200 paper pixels; empty tiles filled by the page median), bilinearly interpolated to full resolution = B(x,y).
3. **Local-contrast stage-2 variant (secondary):** ink25_loc: L < B-25; deep_loc: L < B-45; wash_loc: B-45 <= L < B-25. Metrics cov25_loc, deep_frac_loc, wash_db_loc. A D2 call is labelled **illumination-explained** if it disappears when the local field replaces bg_L.
4. **Flat-field Otsu variant (secondary):** L_flat = L - B + median(B over paper); Otsu on L_flat, then stage-1 metrics {coverage, ink_L5, contrast, stroke_radius}. If the Otsu stage-1 call on 40v or 95v disappears on L_flat, it is illumination-explained.

## Controls

- **C1 repeatability / noise floor.** Fetch 3r twice via two IIIF request forms (`/full/full/0/default.jpg` and `/full/max/0/default.jpg`); if byte-identical, the repeat noise floor is 0, plus a **codec control**: the same page re-encoded as JPEG quality 90, whose metric differences define a non-zero noise floor for the A1/S2-A1 3x-noise-floor criterion. Pre-registered: the noise floor used in calls is the codec control (a stricter, non-zero floor than a repeat fetch).
- **C2 positive control (synthetic retouch, full resolution).** On 3r at full resolution: (a) plain: ink mask (Otsu) in the central band 30-60% height darkened by 25% L (exactly the D2 construction); (b) halo: additionally paper pixels in that band lightened by 5 L. A3 and S2-A3 must flag at least (a); if neither variant is flagged, A3/S2-A3 is declared insensitive at full resolution.
- **C3 negative control.** dBIC_paper on the paper mask; expected <= 10 (D2 showed 1.6e4-7.9e4, i.e. this control already failed at 1600; if it fails again, the BIC test is reported non-diagnostic, as in D2).
- **C4 internal tile control.** Left vs right half contrast z against tile distribution; fraction flagged at |z|>4 reported against the normal expectation.
- **C5 resolution control.** The same page at width 1600 (already in wave5/d2-ink/data/img) is the reference for R1; additionally one page at half of native width is fetched to check monotonicity of stroke radius with scale.

## Verdict rules (fixed)

- A D2 verdict is **confirmed** if the full-res call set for the 12 pages is empty where D2 was empty, or contains the same calls where D2 made calls, and R1 shows no resolution-sensitive metric that drives that call.
- It is **changed** if R1 flags a driving metric or R2 differs after excluding the reference-set confounder.
- If a control fails (C2 insensitive, C3 paper dBIC > 10), the corresponding call family is **inconclusive**, exactly as in D2 - never "negative".

## Limitations acknowledged in advance

- One capture per page; illumination and paper texture are confounded with ink, no flat-field targets.
- Full-res JPEG is the original capture encoding (not a resampled derivative), but it is still a lossy compression: near-black saturation may persist.
- 12 pages: A1/A4 reference distributions are thin (11 other pages); A2 cannot be tested by its D2 rule.
- Whole-page statistics mix script, drawings and washes; no text-only segmentation.
- Section boundaries are conventional.
- The synthetic retouch is a model of retouching (uniform darkening), not a measurement of it.

## Reporting rules

All 12 pages and all metrics are reported, including negatives. No threshold is changed after seeing results. Results tables in REPORT.md; large arrays stored compressed (npz) in data/.
