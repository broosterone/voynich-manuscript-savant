# Pre-registration - historical-corpus null suite (P historical nulls)

Written 2026-12-16, before any statistic of this suite was computed.
Gap source: Codex repo PR #8 / wave9 backlog ("historical-corpus null suite",
extending the Latin/Italian-only controls).

## Question

Where does the Voynich text fall in the distribution of natural historical
European texts for six statistics that earlier waves found unusual (h2, word
entropy, within-line MI, edge coupling, hapax rate, position NMI)?

## Corpora

Reference text: ZL3b-n.txt, full clean text = **34,863 EVA words** in 4,130
lines. Every historical sample is truncated to exactly the first 34,863
normalised words, so all samples have the same token count as the Voynich.
IT2a-n.txt is scored as a transcription sensitivity (not part of the null
distribution).

Twelve historical samples, three per language: continuous prose or narrative
verse, public-domain editions, medieval/early-modern where available.

| id | language | work | author | date | source |
|---|---|---|---|---|---|
| latin_augustine | Latin | Confessiones | Augustine of Hippo | 397-400 | PG 33849 |
| latin_caesar | Latin | De Bello Gallico I-VIII | Julius Caesar | 58-49 BCE | PG 218 + 18837 |
| latin_descartes | Latin | Meditationes de prima philosophia | Rene Descartes | 1641 | PG 23306 |
| italian_dante | Italian | La Divina Commedia | Dante Alighieri | c. 1308-1321 | PG 1000 |
| italian_ariosto | Italian | Orlando Furioso | Ludovico Ariosto | 1516/1532 | PG 3747 |
| italian_boccaccio | Italian | Il Comento alla Divina Commedia, vol. 1 | Giovanni Boccaccio | c. 1373 | PG 21424 |
| german_tucher | German | Baumeisterbuch der Stadt Nurnberg | Endres Tucher | 1464-1470 | PG 48689 |
| german_simplicissimus | German | Der abenteuerliche Simplicissimus | H. J. C. von Grimmelshausen | 1668 | PG 55171 |
| german_schelmuffsky | German | Schelmuffskys Reisebeschreibung | Christian Reuter | 1696 | PG 22355 |
| czech_bible | Czech | Bible kralicka (Genesis-Leviticus) | Kralice translators | 1579-1613 | cs.wikisource |
| czech_labyrint | Czech | Labyrint sveta a raj srdce | Jan Amos Komensky | 1631 | cs.wikisource |
| czech_dalimil | Czech | Dalimilova kronika | anonymous | early 14th c. | cs.wikisource |

Selection rules: one text per author; no dictionaries, grammars, parallel
translations or anthology fragments; each must yield at least 34,863 words
after normalisation; the first qualifying text in a fixed candidate order is
used. If a Czech Wikisource work failed to fetch, the next work of the same
author/period would be substituted and the substitution documented; no text
is chosen or replaced after seeing its statistics.

## Normalisation

- All historical text: NFD, combining marks stripped, lowercase, then
  non-letters become separators. Folding: ss, ae, oe, o, d, d, th, l, i, n
  for the respective special letters. Result: words over a-z.
- Voynich: IVTFF text lines only (P meta lines), apostrophes removed, tokens
  matching [a-z]+ kept. Glyphs are EVA units (greedy longest match over
  cth ckh cph cfh ch sh); for historical text a glyph is one letter.
- Capitals and punctuation are therefore not compared. This is a lexical
  null, not an orthographic one.

## Line structure

- **Primary**: every sample is rewrapped to the Voynich line-length sequence
  (the 4,130 ZL line lengths, cycled). This matches the line-length
  distribution exactly and is the fair comparison for line-dependent
  statistics.
- **Secondary (sensitivity)**: the source's own line breaks (Gutenberg
  typographic lines, Wikisource paragraphs).

## Statistics (definitions fixed now)

1. **h2** = H(g_{i+1} | g_i) over all within-word adjacent glyph pairs
   (plug-in, bits).
2. **Word entropy** = H(word) plug-in plus Miller-Madow correction
   H + (V-1)/(2 N ln 2); the corrected value is primary.
3. **Within-line MI** = MI(last glyph of w_i, first glyph of w_{i+1}) for
   adjacent words inside a line, minus the mean over 199 within-line
   permutations (seed 20261216). p = (1 + #{null >= obs})/200.
4. **Edge coupling** = length-bucket conditional MI(first glyph, last glyph)
   for words with >= 3 glyphs (buckets min(len,8)), minus the mean over 199
   within-bucket permutations.
5. **Hapax rate** = # word types with count 1 / V (type-based; token share
   reported as secondary).
6. **Position NMI** = NMI(position class, suffix class) over lines with >= 5
   words; position classes first/second/middle/penult/last. Primary suffix
   class = final bigram (language-neutral); secondary = the EVA suffix list
   used in waves 3-8 (for continuity only).

## Comparison and decision labels

For each statistic, the 12 historical values form the null distribution. The
Voynich percentile rank is #{historical <= Voynich}/12 (ties: half credit),
reported both as a percentile and as a two-sided tail min(p, 1-p).

- **outside**: Voynich beyond the minimum or maximum of the 12 values.
- **tail**: Voynich among the lowest two or highest two values.
- **inside**: otherwise.
No p-value is claimed from 12 texts; these are descriptive placements.

## Predictions from earlier waves (directional, written before the run)

- h2: Voynich **below** the historical range (EVA h2 is low, c. 2.7 bits,
  against c. 3.5 for Latin/Italian prose in the literature).
- within-line MI Delta: Voynich **above** the historical range (wave2:
  0.180 bits vs 0.032 for Latin).
- edge coupling: Voynich **above** the historical range (wave2/literature:
  edge MI higher than every prose control).
- hapax rate: Voynich **above** the historical range (c. 70% singleton types
  vs 41% and 59-60% quoted for controls in the literature).
- word entropy: Voynich in the **upper half** but not necessarily outside
  (rich inventory, many hapax).
- position NMI: Voynich **above the median**; with the EVA suffix version
  expected outside, with the final-bigram version uncertain.

## What would count as a negative / kill

If the Voynich falls inside the central historical range for within-line MI
or edge coupling, the claim that these are Voynich anomalies rather than
ordinary language properties is weakened for that statistic. A result in the
lower half for hapax rate or the upper half for h2 contradicts the earlier
picture and must be reported as such.

## Limitations anticipated

- Twelve texts, three per language: percentiles have a granularity of 1/12.
- EVA glyph segmentation is not a letter segmentation.
- Gutenberg/Wikisource editions are modernised orthography; normalisation
  removes accents and case, which changes word identity in Czech/German.
- Rewrapped lines do not reproduce manuscript line breaks; position NMI is
  the statistic most exposed to this.
- Genre and edition heterogeneity (chronicle, commentary, cookbook-style
  registers, verse) widen the historical distribution, which makes the test
  conservative for "outside" claims and permissive for "inside" ones.

## Next test

Obtain line-faithful transcriptions of 14th-16th century Latin/Italian/German
manuscripts (not modern editions) and repeat the suite; or match each
historical text to the Voynich's Currier A/B and section proportions.
