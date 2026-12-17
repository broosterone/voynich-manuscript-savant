# PRE-REGISTRATION - D2 ink and pigment anomalies

Workstream: D2 (computational image analysis of public scans). Folder: `wave5/d2-ink/`.
Written: 2026-12-16, before any pixel statistic was computed. The only manifest data used so far are labels and pixel dimensions (metadata), never image content.

## Question

Do the public Yale IIIF scans show measurable page- or section-level anomalies in ink darkness, stroke-width proxy, colour or background that would indicate retouching, different pigments between sections, or two ink layers? No word has a verified meaning; this is a materials question, independent of decipherment.

## Sample (fixed in advance)

40 canvases: 39 single-folio pages chosen by a deterministic midpoint rule within each section plus the Rosettes foldout (flagged, excluded from section distributions). Eligibility for the single-page sample: label matches `^\d+[rv]$` (excludes multi-part and cover canvases). For k pages from n eligible, pick index `floor((j+0.5)*n/k)`, j=0..k-1.

- herbal (13): 3r, 7v, 13r, 17v, 22r, 26v, 31v, 36r, 40v, 45r, 49v, 54r, 58v
- astronomical (5): 67r, 67v, 68r, 68v, 69r
- zodiac (3): 71r, 73r, 73v
- balneological (6): 75v, 77v, 79r, 80v, 82v, 84r
- pharmaceutical (6): 87v, 90r, 93v, 95v, 96v, 99v
- recipes (6): 104r, 106r, 108r, 112r, 114r, 116r
- rosettes foldout (1, flagged): "85v and 86r" (canvas index 157)

Derivatives: IIIF Image API 2 JPEG at width 1600 px (`/full/1600,/0/default.jpg`), one per canvas. Repeatability control: 3 of these pages are additionally fetched at height 1600 (different resampling) and 1 page at width 1200.

## Metric definitions (per page, computed on the whole image)

L = CIE L* of sRGB (D65). Paper mask P: pixels with L >= T, T = Otsu threshold of the 256-bin L histogram. Ink mask I: L < T. All medians are plain medians; MAD = median absolute deviation of ink L.

- `bg_L`: median L over P.
- `bg_rgb`: per-channel median RGB over P.
- `ink_L5`: 5th percentile of L over the whole image (darkest strokes).
- `ink_Lmed`: median L over I.
- `contrast C`: bg_L - ink_L5.
- `coverage A`: |I| / |all pixels|.
- `stroke_radius R`: Euclidean distance transform of I; ridge pixels are ink pixels where D equals the 3x3 maximum and D >= 1; R = median D over ridge pixels.
- `ink_a`, `ink_b`: median a* and b* over I (CIELAB from sRGB).
- `paper_a`, `paper_b`: median a*, b* over P.
- `chroma_gap`: Euclidean distance between (ink_a, ink_b) and (paper_a, paper_b).
- `bimodality BC`: (g1^2 + 1) / g2 over L of I, g1 = skewness, g2 = Pearson kurtosis (not excess). BC > 0.555 is the conventional bimodality hint.
- `dark_tail F`: fraction of I with L < ink_Lmed - 2.5 * MAD.
- Tiles: 8x8 grid; for each tile with >= 500 ink pixels: tile ink median L and tile paper median L; tile contrast = paper median - ink median.

## Pre-registered anomaly calls

Multiplicity: 5 page metrics x 40 pages = 200 tests; a two-sided |z| > 3.5 under a normal null has p ~ 0.0005, expected false positives ~ 0.1. Calls additionally require the deviation to exceed 3x the repeatability noise floor.

- **A1 page-level outlier.** For each metric in {ink_L5, C, R, A, ink_b}: robust z against all other pages (median/MAD). Call if |z| > 3.5 AND |x - median| > 3 x noise floor (from the repeat-derivative control). Sections with fewer than 4 pages are pooled as "others" for z computation but reported by section.
- **A2 section pigment difference.** For ink_a and ink_b: section median vs all-page median, robust z > 2.5. Only sections with >= 4 pages are tested (herbal, astronomical, balneological, pharmaceutical, recipes). Zodiac (3) is reported descriptively only.
- **A3 retouching signature.** Call a page if F > median(F) + 3*MAD(F) across pages AND BC > 0.555 with a two-peak valley criterion (histogram of L over I, 64 bins: a local minimum between two peaks each >= 15% of the histogram maximum, valley depth >= 5% of the maximum).
- **A4 regional anomaly.** Within a page: robust z of tile contrast across its tiles; call a tile if |z| > 4, at least 5 tiles qualify, and the tile deviation exceeds 3x the median absolute tile deviation of that page.

## Controls (pre-registered)

- **C1 repeat derivative**: metrics from width-1600 vs height-1600 resampling of the same page; noise floor = max absolute difference over the five A1 metrics.
- **C2 resolution**: one page at width 1200 vs 1600; reported, not used for calls.
- **C3 positive control (synthetic retouch)**: on one herbal page, darken the ink mask of the central text band by 25% L and add a light halo. A3 must flag the modified page; if it does not, A3 is declared insensitive and no A3 calls are trusted.
- **C4 negative control (internal)**: the left vs right half of each page compared like tiles; fraction of halves flagged at |z| > 4 is reported against the expected normal rate.
- **C5 background covariate**: all page metrics are reported alongside bg_L so illumination differences can be inspected; A1 calls must be checked against bg_L (a call explained by background is reported as illumination, not ink).

## Limitations acknowledged in advance

- One capture per page; illumination differs between captures and cannot be fully separated from ink differences without flat-field calibration targets (none in these scans).
- JPEG at width 1600 is a derivative: resampling blurs strokes and may change stroke-width proxies; only relative comparisons are made.
- No multispectral data (only 10 pages have MSI, not in this sample); "two ink layers" can only be inferred from darkness/colour bimodality, never proven.
- The Voynich pages include illustrations and washes, so "ink" includes drawing; text-only effects are diluted.
- Section boundaries are conventional (herbal 1-66, astronomical 67-69, zodiac 70-73, balneological 75-84, pharmaceutical 87-102, recipes/text 103-116).

## Reporting rules

All 40 pages and all metrics are reported, including negatives. No threshold is changed after seeing results. If a control fails, the corresponding call family is reported as inconclusive.
