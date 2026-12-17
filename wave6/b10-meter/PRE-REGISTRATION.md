# PRE-REGISTRATION - B10 meter

Workstream B10, Voynich assault, 2026-12-16. Written before any line-length,
syllable or line-final statistic was computed. Folder: wave6/b10-meter/.

## Question

Do Voynich lines behave metrically? That is: are line lengths more regular
and more "quantized" (preferred lengths) than prose laid out as lines, and are
line-final words positionally constrained the way verse finals are? No word is
assigned a meaning.

## Corpora

1. Voynich, ZL3b-n.txt (primary) and IT2a-n.txt (replication), plus GC2a-n.txt
   as an exploratory replication.
   - Only paragraph-type loci (meta field contains "P"); labels, radial and
     circular text excluded.
   - Token countable if it matches ^[a-z]+$ after lowercasing.
   - Line included if it has >= 2 countable tokens and countable tokens are
     >= 80% of all tokens on the line.
2. Latin prose (Project Gutenberg): Caesar, De Bello Gallico I-IV (ebook 218);
   Cicero, De Officiis (ebook 47001). Prose is joined into one word stream per
   text and re-wrapped at word boundaries at a character width W chosen so that
   the mean characters per line equals the Voynich mean (per transcription;
   W is an integer, greedy wrap). Sensitivity: W-5 and W+5.
3. Latin hexameter (Project Gutenberg): Virgil, Aeneidos (ebook 227, primary);
   Virgil, Georgicon (ebook 231, second). Actual verse lines are used.

## Syllable proxy

Vowel-group count = number of maximal runs of vowels in a token.
- Voynich EVA: vowels a,e,i,o,u (primary); sensitivity adds y.
- Latin: vowels a,e,i,o,u,y; "qu" is reduced to "q" before counting (the u is
  consonantal); j is normalized to i. Other letters are consonants.
This is a proxy, not a phonological syllable count. Validation: on hexameter
the median line count must be in [13,17] with IQR <= 3; otherwise every
syllable-based conclusion is marked tentative.

## Line metrics

Per corpus: n lines; mean, SD and coefficient of variation (CV) of words,
characters and syllables per line; Shannon entropy H of the integer
syllable-count distribution and effective number of lengths N_eff = exp(H);
mode; fraction of lines at the three most common syllable counts.

## Primary signatures and decision rules

S1 Regularity: CV of syllables per line.
    r = (CV_prose - CV_voy) / (CV_prose - CV_verse), requiring
    CV_prose >= CV_verse + 0.01 to be informative.
    Verse-like if r >= 0.5; prose-like if r <= 0.2; else intermediate.
    A 95% bootstrap CI (10,000 resamples of lines) of CV_voy must also lie
    below CV_prose for a verse-like call.
S2 Preferred lengths: N_eff ratio p = N_eff(Voynich) / N_eff(layout null),
    where the layout null wraps the Voynich word stream itself (words in
    order, original line breaks ignored) at the matched width W.
    Verse-like if p <= 0.85; prose-like if p >= 0.95; else intermediate.
    Also require N_eff(Voynich) <= 1.25 * N_eff(hexameter) for verse-like.
S3 Line-final constraint: Cramer's V of a 2 x k table, rows final vs middle
    position, columns syllable count (k = 1..7+, pooled).
    r = (V_voy - V_prose) / (V_verse - V_prose), requiring
    V_verse >= V_prose + 0.02.
    Verse-like if r >= 0.5; prose-like if r <= 0.2; else intermediate.
    The Voynich final-vs-middle chi-square must also pass Bonferroni
    alpha = 0.05/3 = 0.0167.

Composite verdict: verse-like if >= 2 of S1-S3 are verse-like; prose-like if
>= 2 are prose-like; otherwise mixed/intermediate. Each signature is also
reported separately, and the verdict is repeated for IT and GC.

## Secondary (reported, no verdict)

- Words and characters per line distributions; top-3 fraction; mode.
- Position profile of mean syllables at first, second, middle, penultimate
  and last position.
- Compensation: Pearson r between final-word syllables and the syllables of
  the rest of the line, and between final syllables and the line total.
- Concentration of line-final word types (normalized entropy, share of the
  top 10 final types).
- Chi-square standardized residuals of Voynich syllable counts against the
  layout null.
- Split by Currier language (A/B, from page header $L) as exploratory.

## Controls and honesty rules

- The prose control is the key null: a manuscript is also written in
  justified lines, so regularity alone does not imply meter.
- The hexameter control is the positive control: it must show the expected
  properties (narrow syllable range, strong final constraint), otherwise the
  metric is not measuring meter.
- All pre-registered rules are applied as written, including negative
  results. Deviations are listed as exploratory and labelled post hoc.
- Multiple comparisons: three primary tests per corpus, Bonferroni 0.0167.
- Length in Latin verse can be inflated by elision (not modelled); this is a
  known bias toward fewer syllables than the metrical count and is a
  limitation, not a result.
