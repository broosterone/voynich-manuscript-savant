# Q59 pre-registration - green share and drawing size against words

Date: 2026-12-17. Question Q59 (Codex open-questions map): *Words and drawings: measure other pixel traits (green share, drawing size) with the same method that found no word-colour link.*

This file is written after the pixel traits were measured (pixel-only calibration, no text involved) and **before any test linking text to a trait**. The thresholds and decision rules below are fixed from this point on.

## Question

The Codex study `research/2026-12-09-mots-et-couleurs` tested whether the words of a herbal page announce the blue or red paint of its plant: no word, word start or word end was attached to blue or red beyond chance. Q59 asks whether two other pixel traits of the drawing - **green share** and **drawing size** - are announced by words, with the same method.

## Sample and text (identical to the Codex study)

- Herbal pages (`$I=H` in the ZL header) that have their own Yale IIIF image and at least one paragraph in the transcription: **119 pages**, the same list as the Codex study (fold-outs f90, f94v, f95 and f65r excluded).
- Text: words of the paragraphs, ZL3b-n.txt (EVA), read with the Codex reader (`commun.py`, prose loci only, variant readings resolved to the first reading, words with unreadable signs dropped). IT2a-n.txt is used for verification only.
- Images: Yale IIIF derivatives at 900 px width, `/full/900,/0/default.jpg`, cropped to 8-92 % width and 5-95 % height as in `couleurs.py`. The crop reproduces the Codex blue/red/green values exactly (checked page by page against `COULEURS.json`: max abs difference 0 on all 119 pages).

## Traits (pixel-only measurement)

| trait | definition | threshold (fixed now) | pages with trait |
|---|---|---|---|
| GREEN | green pixel share `vert` (H 70-175 deg, S > 0.25, V > 0.35), Codex detector | `vert >= 0.026833127967124726` (median) | 60 / 119 |
| DRAWING | share of page pixels in connected painted components of at least 2000 px (paint = S > 0.30 and V > 0.40, 8-neighbour labelling) | `dessin_grand >= 0.06300075585789872` (median) | 60 / 119 |

Both traits are binary above/below the sample median (balanced groups, maximal power). `dessin_grand` counts only large painted regions: small specks, text strokes and stains fall below 2000 px, so the metric tracks the plant drawing area. Its Spearman correlation with green is 0.26, so the two traits are related but different tests.

Secondary descriptive variants (not part of the decision): green share as a continuous value, all-paint share (`S>0.30, V>0.40`, no component filter), robust bounding-box share.

## Tests (copied from the Codex study)

1. **Global classifier** (`lien.py`): naive Bayes on word presence (words on >= 5 fitting pages), bifolios always left out together; statistic = mean gain in bits per page over the trait frequency. 2000 permutations of the trait within (a) quire x Currier language and (b) bifolio.
2. **Word by word** (`lien_mot.py`): for every word present on >= 5 pages, one-sided Fisher/hypergeometric test between 'word on page' and 'trait on page'; statistic = smallest p; 2000 permutations of the trait within the same two strata.
3. **Starts and ends of words** (`lien_affixe.py`): EVA starts and ends of 1-3 signs present on >= 10 pages; statistic = max |z| of the difference of word shares between pages with and without the trait; 2000 permutations within the same two strata.

## Decision rule (same as the Codex study)

A trait is **linked** to the text only if, in ZL, p < 0.025 in **both** permutation families (two traits tested, global 5 %), **and** IT gives the same sign of gain (global test) or the same top word / top affix (word and affix tests). Otherwise the result is **no link found**, with the power reported below. p-values are (1 + #{null >= observed}) / (2001).

## Controls

- **Replication control**: the original Codex scripts (`lien.py`, `lien_mot.py`, `lien_affixe.py`, unchanged except the transcription path) are re-run on the same `COULEURS.json` with their own seeds. Their blue and red outputs must match the published RAPPORT numbers (top word `dy` 76/41, p 0.57/0.64 for blue ZL; `kchy` 26/15, p 0.55/0.58 for red ZL; etc.). If they do not, the pipeline is not comparable and no Q59 verdict is issued.
- **Positive control**: the same classifier must find the Currier language from the text (it depends on the text by definition).
- **Power**: a fictitious word added with probability p1 on pages with the trait and p0 on the others, 100 trials per level (0.6/0.1, 0.4/0.1, 0.3/0.05); a fictitious affix carried by a share q of the words on trait pages and q0 elsewhere (0.05/0.01, 0.03/0.01, 0.02/0.005), 100 trials. Detection rate = share of trials with p < 0.025 in the quire x language permutation.
- **Calibration**: 10 random binary traits with the same prevalence (60/119) through the word-level test; their p-values should look uniform on both strata.

## What a null result would mean

With the same method and sample, a null result extends the Codex finding (no word-colour link for blue/red) to green share and drawing size: no word, start or end of a word signals these drawing traits beyond chance. It does not test root, leaf or flower shapes, which need judgement on the image, nor meanings of words. A positive result would show a dependence between text and drawing, not the meaning of any word.

## Known limitations (before results)

- Paint may have been applied by another hand, later than the text.
- A text may describe a plant without naming its colour or size.
- Green at 900 px includes greenish parchment stains; drawing size is a painted-area proxy, not a geometric extent.
- Two traits only: 1-3 sign starts/ends and whole words; a trait might be noted by several different words or inside a word.
- The word-by-word test was designed after seeing the first blue result in the Codex study; here its protocol is fixed from the start.