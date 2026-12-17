# D2 - Ink, pigment and page anomalies in the Yale scans of MS 408

Workstream D2, folder `wave5/d2-ink/`. Date 2026-12-16. Computational image analysis only (PIL, numpy, scipy), no vision model.

## Question

Do the public Yale IIIF scans of the Voynich manuscript show measurable page- or section-level anomalies in ink darkness, stroke-width proxy, colour or background that indicate retouching (darker ink over fainter script), different pigments between sections, or two ink layers? No word has a verified meaning; this is a materials question independent of decipherment.

## Data

- Yale IIIF Presentation 3 manifest of Beinecke MS 408 (213 canvases) from the shared read-only folder `tmp/voynich-2026-12-16/manifest.json`.
- **40 pages sampled across sections** (39 single folios by a deterministic midpoint rule + the Rosettes foldout, flagged): herbal 13 (3r, 7v, 13r, 17v, 22r, 26v, 31v, 36r, 40v, 45r, 49v, 54r, 58v), astronomical 5 (67r, 67v, 68r, 68v, 69r), zodiac 3 (71r, 73r, 73v), balneological 6 (75v, 77v, 79r, 80v, 82v, 84r), pharmaceutical 6 (87v, 90r, 93v, 95v, 96v, 99v), recipes/text 6 (104r, 106r, 108r, 112r, 114r, 116r), Rosettes foldout 1 (85v+86r).
- Derivatives: IIIF Image API 2 JPEG at width 1600 px (`/full/1600,/0/default.jpg`). 44 downloaded files (40 pages + 4 control derivatives), 33.9 MB, all verified decodable; one additional synthetic-retouch JPEG was generated locally. Full-size originals are 2691 - 9078 px wide.
- Controls: 3 pages refetched at height 1600 (different resampling), 1 page at width 1200, and a synthetic retouch of 3r (central band ink darkened by 25% L).

## Method

Two pre-registered stages, each with fixed metric definitions and call thresholds written before its results:

1. **Stage 1** (`PRE-REGISTRATION.md`): whole-page Otsu threshold defines ink; metrics are ink L percentiles, contrast, coverage, stroke-radius proxy (median ridge distance of the Euclidean distance transform), median ink CIELAB chroma, bimodality coefficient and dark-tail fraction; 8x8 tile contrasts; calls A1 (page outlier, |robust z| > 3.5 and 3x noise floor), A2 (section pigment, |z| > 2.5), A3 (retouching: dark tail + bimodality + valley), A4 (tile |z| > 4 in >= 5 tiles).
2. **Stage 2** (`PRE-REGISTRATION-2.md`), because stage 1 showed the Otsu threshold itself varies 36.5-51.8 L* between pages (so "ink" meant different things): ink is redefined at a fixed contrast below paper, `L < bg_L - 25`, with a wash band `bg_L-45 .. bg_L-25` and deep ink `L < bg_L-45`. Metrics: wash chroma relative to paper, deep fraction, fixed-threshold stroke radius, coverage, two-Gaussian BIC on ink L (EM, 100k-pixel subsample, seed 42), tile background SD. Same call families (S2-A1..A4) with the same thresholds.

Controls in both stages: repeat-derivative noise floor, synthetic-retouch positive control, paper-region negative control for the two-layer test, and an illumination-confound check.

## Results

### 1. Scan-level statistics (40 pages)

| quantity | min | median | max |
|---|---|---|---|
| paper L* (bg_L) | 68.7 | 73.0 | 77.6 |
| Otsu ink threshold | 36.5 | 40.4 | 51.8 |
| ink 5th percentile L* | 1.5 | 2.6 | 3.7 |
| contrast (bg_L - ink L5) | 66.2 | 70.6 | 75.8 |
| ink coverage | 0.071 | 0.104 | 0.222 |
| stroke radius proxy (px) | 1.0 | 1.0 | 16.0 |

- **Dark cores are saturated near-black** (L5 = 1.5-3.7) on every page. Their median chroma is therefore not a pigment measure: `ink_b` lies within 0.001 of -0.951 on 25 of 40 pages (a JPEG near-black plateau) and its cross-page MAD is 4.7e-8.
- **Stroke-width proxy is degenerate at 1600 px width**: median ridge distance is exactly 1.0 px on 39/40 pages (strokes are ~2 px wide at this scale); only 68r, a dark astronomical diagram with large filled discs, gives 16.0 px. This metric needs full-resolution derivatives to be informative.
- Background L* spans 9 L* units between pages and the top-minus-bottom paper gradient spans -18.2 (58v) to +14.9 L* (73r). Illumination/capture differences are large and must be assumed in every between-page comparison.

### 2. Stage-1 pre-registered calls

- **A1 page outliers: 17 calls, of which 15 are retracted.** 15 were on `ink_b` with z between 2.8e6 and 1.9e8 - numerically meaningless because the reference MAD is 4.7e-8 (see above). The 2 remaining calls are `coverage` on 40v (0.222, z=3.98) and 95v (0.221, z=3.97) against a median of 0.104 with a noise floor of 0.006. Their stage-2 deep fraction is the lowest of all pages (0.38 and 0.36), i.e. their ink mask is dominated by mid-tone wash/illustration rather than deep strokes; high coverage there is expected and is not evidence of retouching.
- **A2 section pigment: 2 sections called (balneological, recipes) on `ink_a` and `ink_b`, both retracted** for the same near-zero-MAD degeneracy. Section medians of median ink chroma are not interpretable.
- **A3 retouching: 1 hit (40v: dark tail 0.275, BC 0.845, valley depth 0.557), but the synthetic positive control was NOT flagged** (BC 0.926 but no valley). Per the pre-registration A3 is insensitive and the 40v hit is not trusted.
- **A4 tile anomalies: 13/40 pages flagged** (3r, 75v, 77v, 79r, 80v, 82v, 84r, 95v, 104r, 106r, 108r, 114r, 116r; 6-22 tiles each). The internal half-page control flagged **13/80 halves at |z| > 4** against ~0 expected under a normal model, so the tile-contrast distribution inside a page is not unimodal (text vs drawing regions differ systematically). A4 is not specific and its flags are not interpreted as ink anomalies.

### 3. Stage-2 pre-registered calls (fixed contrast, L < bg_L - 25)

- **S2-A1 page outliers: none.** Noise floor from repeat derivatives: wash_b 0.60, deep_frac 0.006, stroke radius 0.0, coverage 0.002, bg tile SD 0.16.
- **S2-A2 section pigment: none.** Robust z of `wash_db` (wash b* minus paper b*) was 0.13 herbal, -0.68 astronomical, -0.76 balneological, 0.35 pharmaceutical, -0.28 recipes; all |z| < 2.5. Descriptive medians (not significant): pharmaceutical +3.13, herbal +2.76, zodiac +2.54, recipes +2.08, astronomical +1.42, balneological +1.29, Rosettes -0.34. The repeat noise floor (0.60) is of the same order as these differences, so no pigment claim is made.
- **S2-A3 two-layer evidence: none, and the test is non-diagnostic.** The synthetic retouch gave dBIC = 3.0e5 but valley25 = False and deep fraction 0.684 below the 0.777 threshold, so it was not flagged (insensitive, as in stage 1). Worse, the paper-region negative control failed: `dBIC_paper` is 2.8e4 in median (1.6e4 - 7.9e4) and > 10 on all 40 pages, i.e. the BIC prefers two Gaussians even for blank parchment. The BIC test therefore cannot distinguish two inks from ordinary non-Gaussian intensity structure.
- **S2-A4 background anomalies: none** (tile paper SD 1.6-5.7, all robust |z| < 3.5).
- Illumination check: corr(deep_frac, bg_L) = -0.24, no strong confounding of that metric; but paper gradients of +-18 L* across a page remain.

### 4. Retouching, pigment by section, two ink layers - summary

- **Retouching**: no page shows a signature that survives its control. The two candidate pages (40v, 95v) are explained by dense illustrations, and every pre-registered retouch test failed its positive control, so the honest statement is *no evidence, with low sensitivity*, not *no retouching*.
- **Pigment by section**: no significant difference (stage 2); descriptive wash hue differences are within the repeatability noise.
- **Two ink layers**: no evidence, and the only pre-registered detector (BIC) is invalidated by its paper negative control.

## Limitations

- One capture per page. Illumination varies between captures (paper L* 68.7-77.6, top-bottom gradient -18 to +15 L*) and there are no flat-field targets in these scans, so ink darkness and background cannot be fully separated from capture differences.
- The width-1600 JPEG is a derivative: resampling makes strokes ~2 px wide, so the stroke-width proxy has no discrimination; JPEG near-black saturation destroys core ink chroma.
- No multispectral data: only 10 pages were ever imaged with MSI (2014 Lazarus Project; not in this sample), so "two ink layers" can only be inferred indirectly, never proven, from ordinary photographs.
- Whole-page statistics mix script, drawings and washes; text-only segmentation was not attempted.
- Section boundaries are conventional (herbal 1-66, astronomical 67-69, zodiac 70-73, balneological 75-84, pharmaceutical 87-102, recipes 103-116).
- Two pre-registered retouch detectors were insensitive and one BIC detector was invalidated by its negative control; these are negative results about the tests as much as about the manuscript.

## Next test

1. Fetch full-resolution derivatives for a subsample (e.g. 10 pages) and repeat the stroke-radius and per-stroke metrics there, where strokes are 4-8 px wide.
2. Use the 2014 Lazarus multispectral set for the 10 pages that have it (1r, 8r, 17r, 26r, 47r, 70v1, 71r, 93r, 102v1, 116v): PCA/MNF band selection and ink-spectra unmixing are the only way to test two ink layers properly.
3. Request multispectral imaging of the sampled pages from the Beinecke (see D1 report for the contact path), or at least flat-field calibration targets with any future capture.
4. Per-stroke segmentation (connected components of the deep-ink mask) to test whether stroke darkness is spatially clustered along text lines - the retouch signature - instead of whole-page histograms.

## Files

- `PRE-REGISTRATION.md`, `PRE-REGISTRATION-2.md` - fixed definitions and thresholds.
- `src/download.py` (IIIF fetch), `src/analyze.py` (stage-1 metrics), `src/calls.py` (stage-1 calls/controls), `src/stage2.py` (stage-2 metrics), `src/calls2.py` (stage-2 calls/controls).
- `data/` - 40 page JPEGs + 4 control derivatives + synthetic retouch, `metrics.csv`, `metrics2.csv`, `tiles.csv`, `controls.json`, `calls.json`, `calls2.json`, `sample_plan.json`, `download_index.json`.

## Appendix - page-level stage-2 values (key metrics)

dBIC is listed for completeness but is not diagnostic (see S2-A3).

| page | section | bg_L | wash_db | deep_frac | cov25 | dBIC |
|---|---|---|---|---|---|---|
| 3r | herbal | 70.7 | 3.8 | 0.68 | 0.14 | 3.1e5 |
| 7v | herbal | 75.8 | 2.6 | 0.66 | 0.10 | 2.9e5 |
| 13r | herbal | 71.7 | 5.7 | 0.51 | 0.14 | 2.4e5 |
| 17v | herbal | 72.8 | 5.7 | 0.71 | 0.09 | 2.9e5 |
| 22r | herbal | 74.1 | 2.3 | 0.61 | 0.15 | 2.8e5 |
| 26v | herbal | 75.2 | 2.7 | 0.43 | 0.15 | 2.3e5 |
| 31v | herbal | 75.4 | 6.0 | 0.43 | 0.15 | 2.2e5 |
| 36r | herbal | 73.9 | 1.2 | 0.50 | 0.18 | 2.4e5 |
| 40v | herbal | 73.9 | 2.8 | 0.38 | 0.18 | 1.8e5 |
| 45r | herbal | 72.3 | 0.9 | 0.58 | 0.13 | 2.5e5 |
| 49v | herbal | 72.8 | 2.1 | 0.48 | 0.14 | 2.3e5 |
| 54r | herbal | 77.6 | 2.8 | 0.55 | 0.13 | 3.1e5 |
| 58v | herbal | 76.8 | 6.1 | 0.59 | 0.12 | 2.3e5 |
| 67r | astronomical | 71.1 | -1.9 | 0.63 | 0.12 | 2.6e5 |
| 67v | astronomical | 72.3 | 4.8 | 0.82 | 0.09 | 3.4e5 |
| 68r | astronomical | 73.0 | 1.4 | 0.88 | 0.12 | 4.1e5 |
| 68v | astronomical | 71.0 | -0.5 | 0.74 | 0.14 | 3.2e5 |
| 69r | astronomical | 74.1 | 1.6 | 0.62 | 0.12 | 2.6e5 |
| 71r | zodiac | 72.2 | 1.9 | 0.72 | 0.10 | 2.8e5 |
| 73r | zodiac | 75.3 | 4.2 | 0.78 | 0.11 | 3.2e5 |
| 73v | zodiac | 70.0 | 2.5 | 0.66 | 0.11 | 2.9e5 |
| 75v | balneological | 73.9 | 2.5 | 0.51 | 0.17 | 2.2e5 |
| 77v | balneological | 73.1 | 1.4 | 0.51 | 0.15 | 2.4e5 |
| 79r | balneological | 72.9 | -0.6 | 0.56 | 0.16 | 2.1e5 |
| 80v | balneological | 72.0 | 1.3 | 0.55 | 0.15 | 2.5e5 |
| 82v | balneological | 72.6 | 1.3 | 0.51 | 0.16 | 2.3e5 |
| 84r | balneological | 73.0 | 1.1 | 0.53 | 0.17 | 2.2e5 |
| 85v+86r | rosettes | 73.2 | -0.3 | 0.74 | 0.17 | 3.4e5 |
| 87v | pharmaceutical | 68.7 | 4.2 | 0.64 | 0.11 | 2.8e5 |
| 90r | pharmaceutical | 73.1 | 2.7 | 0.66 | 0.11 | 2.8e5 |
| 93v | pharmaceutical | 72.6 | 3.0 | 0.50 | 0.14 | 2.4e5 |
| 95v | pharmaceutical | 74.5 | 3.6 | 0.36 | 0.21 | 1.8e5 |
| 96v | pharmaceutical | 70.2 | 3.3 | 0.66 | 0.10 | 2.9e5 |
| 99v | pharmaceutical | 70.5 | 3.0 | 0.55 | 0.14 | 2.7e5 |
| 104r | recipes | 76.1 | 1.6 | 0.52 | 0.15 | 2.2e5 |
| 106r | recipes | 75.7 | 3.0 | 0.59 | 0.12 | 2.7e5 |
| 108r | recipes | 77.5 | 1.6 | 0.53 | 0.16 | 2.3e5 |
| 112r | recipes | 76.0 | 2.7 | 0.61 | 0.13 | 2.8e5 |
| 114r | recipes | 75.2 | 2.5 | 0.57 | 0.15 | 2.7e5 |
| 116r | recipes | 69.0 | -0.8 | 0.57 | 0.13 | 2.5e5 |
