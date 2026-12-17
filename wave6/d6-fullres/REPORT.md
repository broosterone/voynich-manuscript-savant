# D6 - Full-resolution audit of the D2 ink anomaly analysis

Workstream D6, folder `wave6/d6-fullres/`. Date 2026-12-16. Computational image analysis only (PIL, numpy, scipy), no vision model. This audit repeats the D2 analysis of `wave5/d2-ink` on a 12-page subsample at the native resolution of the Yale IIIF scans instead of width 1600 px, with the same pre-registered definitions and thresholds, a full-resolution synthetic retouch control, and explicit illumination-gradient handling. Thresholds and sample were fixed in `PRE-REGISTRATION.md` before any full-resolution pixel statistic was computed.

## Résumé (français)

Nous répétons l'analyse d'anomalies d'encre du workstream D2 à la résolution native des scans Yale (12 pages, 2 par section), avec les mêmes seuils pré-enregistrés, un contrôle synthétique de retouche injecté à pleine résolution et une gestion explicite des gradients d'éclairage. Aucun verdict interprétable de D2 ne change avec la résolution : les métriques invariantes d'échelle restent stables (|z| médian <= 0,14, à l'exception d'ink_b, déjà non diagnostique), le proxy d'épaisseur de trait reste dégénéré (médiane 1 px), les détecteurs de retouche restent insensibles (le contrôle injecté n'est pas détecté) et le test de deux encres par BIC reste invalidé par son contrôle négatif. Les nouveaux appels à pleine résolution s'expliquent par la population de référence réduite (12 pages), pas par la résolution.

## Question

D2 concluded at 1600 px width that no ink anomaly survives its controls, that the stroke-radius proxy is degenerate, and that its retouch detectors are insensitive. D6 asks: at native full resolution, does resolution change any D2 verdict? Secondary questions: how do illumination gradients affect the fixed-contrast metrics, and is the retouch detector sensitive at full resolution?

## Data

- 12 pages from the Yale IIIF Presentation 3 manifest (Beinecke MS 408), 2 per section, all drawn from the D2 sample so each has a 1600 px counterpart: herbal 3r, 40v; astronomical 67r, 68r; zodiac 71r, 73v; balneological 75v, 82v; pharmaceutical 93v, 95v; recipes 104r, 116r. The sample includes 3r (D2 control page), 40v (D2 A3 hit, coverage outlier), 95v (coverage outlier) and 68r (only non-degenerate stroke radius at 1600).
- Derivative: IIIF Image API 2 JPEG at native size (`/full/full/0/default.jpg`), 12 files, 34 MB total. Actual native sizes: widths 2559-7993 px, heights 3697-3828 px (10-31 MP). The pre-registration's size estimate (2691-2893 wide) was wrong for 67r (4972) and 68r (7993) because only part of the manifest had been inspected; this is a metadata correction, not a change of sample.
- Controls: a repeat fetch of 3r via a second request form (byte-identical, md5 `c3546ff2c601a685fbf0cd886372b36e`), a quality-90 re-encode of 3r (codec noise floor), two full-resolution synthetic retouches of 3r (plain darkening and darkening + halo), and 67r at half native width.
- Hardware/software: Linux x64, Python 3, PIL 12.1.1, numpy 2.4.2, scipy 1.16.3.

## Method

Two pre-registered stages, identical to D2:

1. **Stage 1** (Otsu): L* of sRGB; whole-page Otsu threshold T; paper P = L >= T; ink I = L < T. Metrics: bg_L, ink_L5, contrast, coverage, stroke radius (median Euclidean distance transform on 3x3 ridges), ink/paper CIELAB chroma, bimodality BC, dark tail F, 8x8 tile contrasts, half-page contrasts. Calls A1 (|robust z| > 3.5 and 3x noise floor on {ink_L5, contrast, stroke_radius, coverage, ink_b}), A2 (section pigment |z| > 2.5), A3 (F > median + 3 MAD, BC > 0.555, two-peak valley), A4 (tile |z| > 4 in >= 5 tiles).
2. **Stage 2** (fixed contrast): ink25 = L < bg_L - 25, wash = bg_L-45 .. bg_L-25, deep = L < bg_L-45. Metrics: cov25, deep_frac, wash chroma relative to paper, stroke_radius25, BC25, valley25, dBIC (two-Gaussian EM, 100k subsample, seed 42), bg_tile_sd, bg_grad. Calls S2-A1..A4 with the D2 thresholds.

The audit additions, pre-registered: **R1 metric drift** (full-res vs 1600 value in units of the D2 40-page MAD), **R2 call-set comparison**, the **local background field** B(x,y) (16x16 tile paper medians, bilinear), a **local-contrast stage-2 variant** (L < B-25, etc.), and a **flat-field Otsu variant** (L - B + median B). Because each section has only 2 pages, the D2 A2 rule (>= 4 pages) cannot produce calls; A2 is reported descriptively only.

## Results

### 1. Scan statistics at full resolution (12 pages)

| quantity | min | median | max |
|---|---|---|---|
| paper L* (bg_L) | 69.0 | 72.6 | 76.1 |
| Otsu ink threshold | 36.9 | 42.8 | 51.8 |
| ink 5th percentile L* | 1.5 | 2.6 | 3.2 |
| contrast (bg_L - ink_L5) | 66.4 | 69.9 | 73.1 |
| ink coverage | 0.080 | 0.116 | 0.222 |
| stroke radius proxy (px) | 1.0 | 1.0 | 1.0 |
| local paper field range (L*) | 17.2 | 28.2 | 32.6 |
| local field gradient, top-bottom (L*) | -0.9 | +2.4 | +6.4 |

The Otsu threshold spans the same 15 L* as at 1600, and the dark cores are still saturated near-black (ink_L5 1.5-3.2), so median core chroma remains a JPEG artifact, not a pigment measure. **ink_b is numerically unchanged by resolution**: 40v 12.684 vs 12.684, 95v 12.20 vs 12.03, 3r -0.951 vs -0.951 (all within 0.18). 5/12 pages still sit on the near-black plateau (-0.951).

### 2. Stage-1 calls at full resolution

- **A1 page outliers: 6 calls.** 40v coverage z=5.21 and ink_b z=11.48; 95v coverage z=5.20 and ink_b z=11.05; 75v ink_b z=5.65; 68r ink_L5 z=-4.50. The ink_b calls are not pigment evidence (ink_b tracks illustration/wash content, and its cross-page MAD at 1600 was 4.7e-8); the coverage calls are the same illustration-dense pages as in D2; 68r ink_L5 is z=-2.68 against D2's 40-page reference, i.e. reference-set-driven, not resolution-driven.
- **A2: descriptive only** (n=2 per section). Section medians of ink_a/ink_b differ (balneological ink_a z=4.76 descriptive; herbal and pharmaceutical ink_b z=5.4-5.5 descriptive), but with 2 pages per section these are not calls and are dominated by illustration content.
- **A3 retouching: 1 hit (40v)**, exactly as at 1600 (dark tail 0.275, BC 0.843, valley depth 0.588), **but neither full-resolution synthetic control was flagged** (plain: F=0.000, BC=0.924, valley no; halo: same). A3 is insensitive at full resolution too, so the 40v hit is not trusted.
- **A4 tile anomalies: 6/12 pages** (67r, 75v, 93v, 95v, 104r, 116r). The internal half-page control flags **6/24 halves at |z|>4** (normal expectation ~0), so the tile-contrast distribution is not unimodal and A4 remains non-specific.

### 3. Stage-2 calls at full resolution

- **S2-A1 page outliers: 2 calls.** 68r bg_tile_sd z=4.17 (5.92 vs median 3.5) and 95v cov25 z=3.83 (0.212). Against D2's 40-page reference these are z=2.23 and 2.87, below threshold: the calls come from the 12-page reference MAD, not from resolution (R1 z-drift for both metrics <= 1.43).
- **S2-A2: descriptive only.** wash_db section medians: astronomical 0.38, balneological 2.33, herbal 3.36, pharmaceutical 3.53, recipes 0.54, zodiac 2.25 (global 2.59); no call is possible with n=2.
- **S2-A3 two-layer evidence: none, and again non-diagnostic.** Both synthetic controls give huge dBIC (2.98e5, 3.03e5) but valley25 = False and deep_frac 0.684/0.713 below the 0.777 threshold, so they are not flagged. The paper-region negative control fails on all 12 pages (dBIC_paper 1.0e4-3.2e4, median 2.1e4): the BIC prefers two Gaussians even for blank parchment.
- **S2-A4 background anomaly: 1 call** (68r, same bg_tile_sd as S2-A1; z=2.23 against the D2 40-page reference).

### 4. Controls

| control | result |
|---|---|
| C1 repeat fetch 3r | byte-identical (md5 match); repeat noise floor 0 |
| C1 codec (q90 re-encode) | ink_L5 0, contrast 0.003, stroke_radius 0, coverage 0, ink_b 0; wash_b 0.004, deep_frac 0.0001, cov25 0, bg_tile_sd 0.001 |
| C2 synthetic retouch, full res | **NOT flagged** by A3 or S2-A3 (both variants) |
| C3 paper dBIC <= 10 | **fails on 12/12 pages** (1.0e4-3.2e4) |
| C4 halves | 6/24 flagged at |z|>4 (non-specific) |
| C5 half-width 67r | coverage 0.1161 vs 0.1168, ink_L5 identical (2.647), Otsu identical (41.99), stroke radius 1.0 vs 1.0 |

The codec noise floor is essentially zero for most metrics, so the D2 '3x noise floor' clause is nearly vacuous at full resolution - the calls are governed almost entirely by |z| > 3.5.

Why the synthetic retouch is not detected: the ink it darkens is already near-black (band ink median 1.8 L*, MAD 0.8). Darkening by 25% moves the band median to 1.3 L*, a shift of 0.5 L* - below one MAD - and leaves the global dark-tail fraction at 0. The control construction is a near-no-op on saturated ink, so it cannot establish sensitivity of any percentile-based retouch test. This is a limitation of the control as much as of the detector.

### 5. Does resolution change any verdict? (R1, R2)

**R1 metric drift** (full-res minus 1600, in D2 40-page MAD units):

| stage | metric | max abs(z_delta) | median abs(z_delta) | resolution-sensitive? |
|---|---|---|---|---|
| 1 | ink_L5 | 0.61 | 0.09 | no |
| 1 | contrast | 0.29 | 0.06 | no |
| 1 | coverage | 0.14 | 0.03 | no |
| 1 | ink_b | 3.6e6 | 1.1e3 | flagged, but values are unchanged (<= 0.18); the 1600 MAD is 4.7e-8 |
| 1 | stroke_radius | - | - | ratio 1.0 on 11/12 pages; 68r 16.0 -> 1.0 |
| 2 | wash_b | 0.82 | 0.14 | no |
| 2 | deep_frac | 0.53 | 0.03 | no |
| 2 | cov25 | 0.37 | 0.03 | no |
| 2 | bg_tile_sd | 1.43 | 0.14 | no |
| 2 | stroke_radius25 | - | - | ratio 1.0 on 12/12 pages |

**R2 call sets** (D2 at 1600 restricted to the same 12 pages vs D6 at full res): every family whose raw set differs is explained by a known non-diagnostic metric or by the reference population:

- A1 differs: D2 called ink_b on 7 pages plus coverage on 40v and 95v; D6 calls ink_b on 3 pages plus coverage on 40v and 95v plus 68r ink_L5. The ink_b sets are uninterpretable at both scales; 68r ink_L5 is z=-2.68 against the 40-page reference. The two coverage calls are identical.
- A3 identical (40v only, untrusted at both scales).
- A4 differs in membership (3r and 82v drop, 67r and 93v appear) but is non-specific at both scales (half control 6/24 at full res, 13/80 at 1600).
- S2-A1 differs (2 new calls), both z < 3 against the D2 reference. S2-A4 differs by the same 68r call. S2-A3 identical (empty).

**Verdict: resolution changes no D2 verdict that rests on an interpretable metric.** The only R1-flagged metric (ink_b) is numerically unchanged and was already declared non-diagnostic; stroke radius remains degenerate at full resolution (median 1.0 px on 12/12 pages; on 3r the ridge distance distribution is p50 1, p90 2, p95 5.4, p99 101, max 215 - the 'ridge' set mixes 1-px antialiasing with the interiors of large filled illustration areas, so it is not a stroke-width measure at any scale).

### 6. Illumination-gradient handling (explicit)

- **Between pages:** paper L* spans 7 units (69.0-76.1). **Within a page:** the 16x16 local paper field spans 17-33 L* and its top-bottom gradient runs from -0.9 to +6.4 L*. Illumination variation is of the same order as, or larger than, the ink contrasts being tested; no flat-field targets exist in these scans.
- **Inherited metric bug:** D2's `bg_grad` (and my exact replication) computes the top tile row minus the right tile column, not top minus bottom, because of the index expression `tmed[7::8]`. It is not used by any call; the corrected gradient is `bg_field_grad_topbot` in `metrics2_full.csv`.
- **Effect on calls:** the 40v coverage call is illumination/threshold-driven: z 5.21 falls to 0.76 under flat-field Otsu (coverage 0.222 -> 0.147). 95v is attenuated (z 5.20 -> 1.95, coverage 0.222 -> 0.190). Both disappear, so by the pre-registered rule both are illumination-explained. In the opposite direction, the flat-field variant produces new stage-1 calls on 67r (ink_L5_flat z=-4.58, contrast_flat z=3.88) and 68r (ink_L5_flat z=-3.56), and the local-contrast stage-2 variant produces 67r wash_db_loc z=-5.02, 68r deep_frac_loc z=4.92 and 73v deep_frac_loc z=3.84. The local field also lowers cov25 (by up to 0.048) and raises deep_frac (by up to 0.17) on several pages.
- **Correlation check:** corr(deep_frac, bg_L) = -0.46 across the 12 pages, below the |r| > 0.5 confounding rule but not negligible; deep_frac is not strongly confounded with overall page brightness, yet the within-page gradient effects above remain.
- **Interpretation:** with a strong gradient, the global threshold makes ink masks mean different things in different page regions. Correcting with a local field moves individual pages across the |z|>3.5 line in both directions. There is no external truth in these scans to say which field is right (the paper mask includes tinted parchment and illustration shading), so fixed-contrast calls at the page level remain conditional on the illumination model. The pre-registered primary calls use the global bg_L for comparability with D2; the local variants are reported as sensitivity, not as verdicts.

## Summary - status of each D2 verdict

| D2 family | D2 (1600) | D6 (full res) | Verdict changed? |
|---|---|---|---|
| A1 page outlier | no trusted call | no trusted call (same coverage pages; ink_b non-diagnostic; extra call reference-driven) | no |
| A2 section pigment | calls retracted | not testable (n=2/section), descriptive only | no |
| A3 retouching | hit untrusted, control insensitive | hit untrusted, control insensitive | no |
| A4 tile anomaly | non-specific | non-specific | no |
| S2-A1 | none | 2 calls, reference-driven (z 2.2-2.9 vs D2 ref) | no |
| S2-A2 | none | not testable, descriptive only | no |
| S2-A3 two layers | none, BIC invalidated | none, BIC invalidated again | no |
| S2-A4 | none | 68r, reference-driven | no |

## Limitations

- 12 pages, 2 per section: A1/A4 reference distributions are thin (11 pages), A2 cannot be tested by its D2 rule, and call membership is population-dependent (demonstrated explicitly: 2 of the new calls vanish against the 40-page reference).
- One capture per page, no flat-field targets: illumination and paper texture are confounded with ink; the local-field variants are a sensitivity analysis, not a correction with ground truth.
- Full-resolution JPEG is the native capture encoding but still lossy: near-black saturation persists (ink_b -0.951 on many pages).
- Whole-page statistics mix script, drawings and washes; no text-only segmentation was attempted.
- The synthetic retouch (uniform 25% darkening) is too weak on saturated ink to establish sensitivity; the retouch verdicts remain inconclusive rather than negative.
- Section boundaries are conventional.

## Next test

1. Per-stroke segmentation at full resolution (connected components of the deep-ink mask) with stroke darkness tracked along text lines - the retouch signature - instead of whole-page percentiles.
2. A retouch control that injects a faint layer (mid-tone wash over paper) rather than darkening saturated ink, so the detector's sensitivity can actually be established.
3. Multispectral data (the 10 Lazarus pages: 1r, 8r, 17r, 26r, 47r, 70v1, 71r, 93r, 102v1, 116v) for a real two-ink test; 71r, 93v and 116r of this sample touch that set.
4. Flat-field calibration targets with any future capture, to make page-level ink metrics comparable across pages.

## Files

- `PRE-REGISTRATION.md` - fixed sample, stages, audit additions, illumination rules and verdict rules.
- `src/download.py` - IIIF fetch of the 12 pages and controls; `src/metrics_full.py` - stage-1/2 metrics, local field, flat-field and local variants, synthetic retouch, codec control; `src/calls_full.py` - D2 calls and controls at full resolution; `src/compare.py` - R1/R2 comparison with wave5/d2-ink.
- `data/img/` - 12 native-resolution JPEGs; `data/controls/` - repeat fetch, q90 re-encode, two synthetic retouches, half-width control.
- `data/metrics_full.json`, `data/metrics_full.csv`, `data/metrics2_full.csv`, `data/tiles_full.json` - per-page metrics and tiles; `data/arrays.npz` - compressed L histograms and 16x16 illumination fields; `data/calls_full.json` - all calls and controls; `data/comparison_metrics.csv`, `data/comparison_calls.json` - R1/R2 against D2; `data/download_index.json` - source URLs and native sizes.

## Appendix - per-page values

| page | section | native px | bg_L | Otsu | coverage | deep_frac | bg_tile_sd | field range | field grad |
|---|---|---|---|---|---|---|---|---|---|
| 3r | herbal | 2691x3770 | 70.7 | 36.9 | 0.102 | 0.676 | 4.61 | 31.8 | -0.9 |
| 40v | herbal | 2882x3769 | 73.8 | 51.8 | 0.222 | 0.380 | 3.30 | 26.7 | +1.1 |
| 67r | astronomical | 4972x3738 | 71.0 | 42.0 | 0.117 | 0.623 | 1.92 | 17.2 | +1.2 |
| 68r | astronomical | 7993x3828 | 72.6 | 36.9 | 0.109 | 0.848 | 5.92 | 32.1 | +2.6 |
| 71r | zodiac | 2793x3762 | 72.2 | 38.5 | 0.080 | 0.719 | 3.73 | 26.7 | +3.6 |
| 73v | zodiac | 2979x3724 | 70.0 | 38.1 | 0.087 | 0.656 | 3.63 | 29.2 | +1.8 |
| 75v | balneological | 2868x3735 | 73.9 | 45.5 | 0.148 | 0.512 | 2.67 | 32.6 | +3.6 |
| 82v | balneological | 2821x3709 | 72.6 | 44.3 | 0.137 | 0.505 | 4.11 | 29.8 | +6.4 |
| 93v | pharmaceutical | 2838x3697 | 72.6 | 43.6 | 0.115 | 0.497 | 3.27 | 29.9 | +3.9 |
| 95v | pharmaceutical | 2838x3697 | 74.5 | 50.6 | 0.222 | 0.363 | 3.06 | 27.1 | +3.1 |
| 104r | recipes | 2677x3811 | 76.1 | 46.3 | 0.128 | 0.524 | 2.82 | 24.0 | +1.4 |
| 116r | recipes | 2559x3787 | 69.0 | 40.4 | 0.113 | 0.567 | 3.66 | 27.2 | +2.6 |
