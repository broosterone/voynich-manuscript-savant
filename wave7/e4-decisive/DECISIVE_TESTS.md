# DECISIVE_TESTS.md - What would change our mind

Project: Voynich assault. Workstream E4 (decisive tests), wave 7. Date: 2026-12-16.
Folder: wave7/e4-decisive/. Companion: REPORT.md, src/power_e4.py, src/eig.py,
data/power_e4.json, data/eig.json.

No word of Beinecke MS 408 is assigned a meaning anywhere in this document; every
token is an unread form. This is a design document. For each hypothesis family it
states what evidence exists, what observation would change the family's status, and
how much data that observation needs. It pre-registers nothing: the thresholds below
are proposals to be fixed before any future run.

## 0. Summary

| Family | Status after F0 | Observation that would raise it to Leading | Observation that would exclude it |
|---|---|---|---|
| Natural language | Strained | a matched natural corpus, or a demonstrated natural mechanism, reproducing h2 <= 2.5, F4 >= 0.15 and F7b >= 0.020 at once | >= 12 natural corpora across registers and language families, all at F4 <= 0.08 and F7b <= 0.006 |
| Constructed language | Plausible (untested) | a conlang (or conlang class) inside the Voynich region on the fingerprint and on paradigm regularity | all conlang controls far outside on h2, G and regularity while Voynich morphology looks natural |
| Verbose cipher | Strained | resegmentation alone, or position-conditioned homophones, reaching F4 >= 0.15 or F7b >= 0.020 with h2 <= 2.6 | a grid of streams x segmentation rules entirely below F4 0.08 and F7b 0.008, plus the information bound |
| Hoax / meaningless | Strained | a generator with a small parameter budget reproducing the full fingerprint | the best generator needs hundreds of tuned parameters, or loses to the alternatives in MDL |
| Shorthand | Plausible (untested) | shorthand corpora inside the Voynich band, with word-order gain near their underlying language | all shorthand corpora at G >= 0.2 and h2 above 2.6 while Voynich stays at G = 0.046 |
| Glossolalia | Plausible (weak) | glossolalia transcripts matching the triple, and section vocabularies explainable by context | glossolalia far outside on vocabulary size or section structure |

Four findings drive the design:

1. **The manuscript is not the sample-size bottleneck.** At 38,718 words, S_dep is
   measured to about +/-0.0006 bits, F7b to +/-0.0011 and h2 to +/-0.007 (this
   workstream's jackknife, section 3). A 5,000-word control corpus is enough to
   detect a 0.006-bit S_dep difference from the Voynich value.
2. **Two negatives often quoted as decisive are not.** Paragraph chaining at N = 533
   is powered only for an NMI excess of about 0.024 at 80% power; Caesar's Latin is
   0.0206 and Augustine's 0.0063 (B9). The PMI-pair negative is limited by per-pair
   power and by pair sets that are not count-matched across corpora (B8).
3. **The valuable work is not more statistics on the manuscript.** It is (a) cheap
   audits that can delete an anomaly from the constraint set, (b) control corpora for
   the three families that never had one (conlang, shorthand, glossolalia), and
   (c) mechanism challenges that try to reproduce the Voynich triple
   F4 ~ 0.17, F7b ~ 0.023, h2 ~ 2.2.
4. **Expected-information ranking** (explicit, subjective likelihoods; section 6):
   per analyst-day the order starts T01, T02, T05, T15, T06, T10; in absolute bits
   it starts T11, T07, T12, T10, T05, T09. The two orders differ because cheap audits
   buy little information very cheaply, while corpus batteries buy more information
   slowly. Both are reported.

## 1. Framework

### 1.1 What counts as decisive

A test is decisive for a family when its outcome can move that family across a
decision line - from Strained or Plausible to Leading, or to Excluded - rather than
adding one more supporting item. Three shapes qualify:

- **Revival:** a positive control built from the family's own material reproduces the
  Voynich fingerprint. Example: a natural-language corpus reaching F4 = 0.15.
- **Closure:** a band of family corpora all fall far outside the fingerprint, so the
  family would have to be an unprecedented member of its own class. Example: every
  shorthand corpus at G >= 0.2 while the Voynich is 0.046.
- **Mechanism with a budget:** an explicit mechanism from the family reproduces the
  fingerprint with few parameters, or provably cannot. Example: a meaningless
  generator with <= 50 parameters reaching F4 and F7b.

A test that cannot produce any of these three is diagnostic, not decisive.

### 1.2 Scoring: expected information gain

For each candidate test T with outcomes o, the expected information gain is

    EIG(T) = H(prior) - E_o[ H(posterior | o) ]

in bits, with P(o | family) stated explicitly for every family. The probabilities
are subjective planning estimates encoding how strongly each family predicts each
outcome, given the wave1-6 record; they are not evidence about the manuscript.
src/eig.py contains the full table and recomputes everything. Two priors are used:

- **uniform:** every family 1/6.
- **status:** NL 0.15, CONLANG 0.20, CIPHER 0.15, HOAX 0.15, SHORTHAND 0.20,
  GLOSSOLALIA 0.15. This reflects the F0 status labels (strained vs plausible) and is
  deliberately soft. H(prior) = 2.571 bits.

Effort is in analyst-days (one subagent-day, including corpus acquisition,
implementation and compute). Two summaries are reported: EIG per day, and the
expected mean absolute shift of the targeted family's posterior (target shift),
which is less diluted by the five families a test does not address. A Dirichlet
perturbation (+/-0.10 on every likelihood, 200 draws) gives a top-5 stability
frequency; tests below 0.2 should be read as rank-unstable.

The EIG values are small (0.02-0.15 bits) because the families are broad and no
single test is a clean experiment. They are useful for ordering, not for claiming
that a test will settle the question. EIG values are not additive across tests
because the tests share evidence; portfolio sums in section 6 are upper bounds.

### 1.3 Rules every proposed test must satisfy

1. **A known-answer control.** Every pipeline runs first on material whose family is
   known (natural prose, a real cipher, a known generator), as the project has done
   since wave 1.
2. **Effect size with a CI,** not only a p-value; permutation floors are reported as
   floors.
3. **A held-out target.** Parameters are tuned on controls, never on the Voynich
   text, or the evaluation is held out by lines or pages.
4. **A second transcription** where the statistic is alphabet-compatible (ZL and IT;
   GC only after a glyph crosswalk).
5. **A stated negative bound.** A null result is reported with the effect size it
   excludes at 80% power.

## 2. The constraint set any family must explain

Quoted from wave1-6 (F0 DECISION_MATRIX.md, section 3), with the source wave.

| # | Constraint | Numbers | Source |
|---|---|---|---|
| K1 | Low h2 with normal H1 | h2 2.225 (ZL) / 2.231 (IT) vs Latin 3.138, Italian 3.084; H1 3.86 matches Naibbe 3.87 | wave1/c1-naibbe; wave3/c4-battery |
| K2 | Uniquely high within-line glyph dependency | S_dep 0.180 (ZL) / 0.166 (IT) vs Latin 0.032, Naibbe 0.004, Timm 0.006 | wave2/e1-bounds |
| K3 | Position grammar at two scales | line Cramer V 0.1127 (ZL) / 0.1214 (IT); paragraph-initial gallows OR 48.5 (82.2% vs 8.7%) | wave2/b6-line-grammar; wave4/b7-paragraphs |
| K4 | Section-linked vocabulary | 205 ZL-significant word-section pairs; 183 of 205 replicate in IT with the same sign | wave3/b5-sections; wave4/c6-robustness |
| K5 | Robust two-register split (Currier A/B) | GMM k=2 ARI 0.857; split-half 0.896; cross-transcription 0.979 | wave4/d4-scribes |
| K6 | Weak word-level order information | Markov gain G 0.046 bits vs Latin 0.443; no lag-2; no paragraph chain; 0/65 formulaic pairs | wave5/b8-neighbors; wave5/b9-paragraph-chain |
| K7 | Labels and diagrams carry no demonstrated key | repeated labels R = 55 vs null 58.88, p = 0.9993; no cross-diagram zodiac token | wave3/b3-labels; wave1/b2-zodiac |
| K8 | No tested production family reproduces the fingerprint | 0 of 7 cipher/generator families on the C7 criteria | wave5/c7-ciphers |

What the set does not do: it does not exclude any family. K1-K8 are jointly
compatible with a designed system, a clever generator, a shorthand of something
unusual, or a language plus a process no one has modelled. K2 and K3 are the two
constraints with no known mechanism, and they are where the decisive tests should
concentrate.

## 3. Power: what 38,718 words can and cannot resolve

### 3.1 S_dep (F4): the anomaly is measured far more precisely than any mechanism is understood

From E1's permutation null (SD 0.00059 at 33,366 adjacent pairs; alpha 0.01,
80% power), scaled to other corpus sizes (src/power_e4.py):

| Adjacent pairs | Approx. words | Null SD | MDE single corpus | MDE two corpora (alpha 0.05) |
|---|---|---|---|---|
| 2,000 | 2,320 | 0.00241 | 0.0060 | 0.0096 |
| 5,000 | 5,800 | 0.00152 | 0.0038 | 0.0060 |
| 10,000 | 11,600 | 0.00108 | 0.0027 | 0.0043 |
| 20,000 | 23,200 | 0.00076 | 0.0019 | 0.0030 |
| 38,000 | 44,100 | 0.00055 | 0.0014 | 0.0022 |

The observed gaps are enormous: ZL minus Latin is 0.148 bits, about 250 null SDs.
The practical scale for a difference is larger (E1 quotes 0.01 bits because
bootstrap CIs on MI are inflated), but even at 0.01 a 5,000-word control is
overpowered. **Conclusion: for S_dep, corpus acquisition is the only bottleneck.**

### 3.2 F7b and h2

Jackknife over the 3,642 ZL paragraph lines with at least five tokens
(33,180 tokens, this workstream):

| Statistic | Voynich estimate | Jackknife SE | MDE two corpora (80%) | Comparison gap |
|---|---|---|---|---|
| F7b position NMI | 0.0264 | 0.0011 | 0.0045 | vs Latin 0.0012: 0.025, about 22 SE |
| h2 conditional entropy | 2.194 | 0.0067 | 0.027 | vs Latin 3.138: 0.944, about 140 SE |

The F7b value here (0.0264) is computed on the B6 line set with last-glyph classes;
C7 reports 0.0226 on the C4 sample. The difference is sampling, not a contradiction.
Both are an order of magnitude above every control. **Conclusion: F7b and h2 need
no more data; they need more controls.**

### 3.3 Word-level Markov gain G

B8 gives G = 0.046 bits with p = 1.3e-5, which implies SE about 0.011 bits. A
difference of 0.03 bits (Voynich vs a corpus at 0.08) is detectable; a difference of
0.01 would need roughly ten times the text. **Conclusion: G can separate the
Voynich from a language, but not from a near neighbour like Naibbe.**

### 3.4 Paragraph chaining

B9's detection rates (N = 533 chain pairs: 0.0206 NMI excess -> 68%,
0.0063 -> 22%) give a noncentrality fit (src/power_e4.py):

| True NMI excess | Chain pairs for 80% power |
|---|---|
| 0.005 | about 11,800 |
| 0.010 | about 2,950 |
| 0.020 | about 740 |

At N = 533 the test detects only effects >= 0.0235 at 80%. A language with
Augustine-sized chaining (0.0063) would be missed four times out of five.
**Conclusion: the chaining negative is a bound, not a refutation of language.**

### 3.5 PMI formulaicity

With 65 surviving pairs, a binomial calculation gives 80% power to see at least
one surviving pair only if the per-pair survival rate is >= 5% (31 pairs needed
for 5%, 15 for 10%, 5 for 30%). If the Voynich had Latin's survival rate (17/20),
the chance of zero survivors is about 3e-54. So the comparison is decisive *if*
pair sets are comparable - and they are not: counts, frequency profiles and
burstiness differ. **Conclusion: the test needs count-matched pair sets, not more
pairs.**

### 3.6 What is underpowered no matter what

- Anything needing more paragraphs than the 740 in the manuscript (chaining).
- Anything needing more than about 38k words of this one text (fine G differences).
- Anything needing semantic annotation or the lost key.
- Material questions (ink, date, provenance) do not decide family membership.

## 4. Family by family

For each family: evidence with numbers, decisive test design, sample and power,
and the EIG entry.

### 4.1 Natural language

**What exists.** Supports: position grammar replicates (K3); section vocabularies
(K4); A/B split (K5); hapax 0.693 close to Italian 0.685 and normalised word entropy
0.813 vs 0.814; paragraph length CV 0.745 between Caesar 0.438 and Augustine 0.797.
Contradicts: h2 2.22 vs 3.08-3.14; G 0.046 vs 0.443; no lag-2 (-0.001, p = 0.588)
while Latin has 0.056 (p = 0.002); 0/65 formulaic pairs vs 17/20; no paragraph chain
(0.0047, p = 0.230) vs Caesar 0.0206; S_dep 5.7x Latin; F7b 22x Latin. A matched
natural-language control was never run: only classical Caesar prose and
19th-century Italian narrative.

**Sub-hypotheses.** (a) plain language in a known family; (b) language lightly
disguised by nulls or acrostics; (c) language written in an unknown orthography or
abjad; (d) language plus line-level verse grammar.

**Decisive test T07 - natural register and language band.**
- Statistic: the triple (h2, F4, F7b) plus G, lag-2, hapax, PMI survivors.
- Corpora: at least 12, each >= 10,000 clean words: Caesar prose (have), Latin
  hexameter (Vergil, Aeneid), liturgical Latin (Vulgate Psalms), medieval Latin
  (Aquinas or Gesta), 15th-c. Italian (Boccaccio), 15th-c. German (Nibelungenlied
  or prose), Middle English (Chaucer), Hebrew Bible, Turkish (agglutinative),
  Finnish (agglutinative), Greek (New Testament), and one Semitic or polysynthetic
  language. Rewrap each to ZL line lengths for line-dependent statistics and keep
  the original lines as a second analysis.
- N and power: 10k words per corpus gives a two-corpus S_dep MDE of 0.0043, ten
  times smaller than any plausible language gap. Power is not the issue; corpus
  selection is.
- Proposed decision rule: NL-Leading if any corpus is within 2 SE on all three of
  h2, F4, F7b; NL-Excluded if every corpus is at F4 <= 0.08 and F7b <= 0.006 (the
  current control maxima are 0.071 for F4, Italian, and 0.0052 for F7, Naibbe).
- Why decisive: it converts a two-corpus comparison into a band and can, for the
  first time, produce a positive control for the Voynich triple.

**Supporting cheap test T15 - ZL/IT disagreement concentration.** ZL and IT agree on
only 47.5% of line token lists. If the anomaly (S_dep, F7b) is concentrated on lines
where the two experts disagree, it is transcription-fragile; if it is equal on
agreeing lines, it is a property of the script, not of one reading. Effort 1 day.

**EIG.** T07: 0.133 bits (top absolute rank), target shift 0.128, top-5 stability
0.97.

### 4.2 Constructed language

**What exists.** Supports: sharp position slots are what a designed grammar could
produce (K3); section registers could be deliberate semantic organisation (K4);
A/B could be two registers of one design (K5); and no cipher or generator reproduces
the profile (K8), so some structured generation remains. Contradicts: h2 2.22 is far
below any naturalistic phonology (Latin 3.14), which a conlang would only reach with
an unusually tiny phonotactic repertoire; word-order gain is weaker than every
tested language (G 0.046), which a designed grammar with fixed order would not
predict; the marginalia are ordinary German and northern French (context only).
**No conlang control was ever run.**

**Sub-hypotheses.** (a) a priori philosophical language (Lojban, Ithkuil); (b)
naturalistic artlang (Quenya, Esperanto); (c) a posteriori designed register; (d)
cipher-like constructed system (overlaps the cipher family).

**Decisive test T08 - conlang battery plus paradigm regularity.**
- Corpora: at least six, each >= 10,000 tokens where possible: Esperanto (Wikipedia
  or Gutenberg), Lojban (Wikipedia dump), Quenya (Tolkien corpus), Klingon
  (Bible translation), Toki Pona (Bible), Ithkuil or Volapuk or Interlingua. Add a
  designed control generator with an explicit morphology.
- New statistic (this is the part that does not exist yet): paradigm regularity
  R_p = 1 - H(suffix | stem) / H(suffix), or an MDL stem-plus-paradigm segmentation
  gain. Natural languages should sit lower than designed ones if the design is
  morphological; the Voynich's suffix-class capture (C = 2.66 / 3.25, B8) is a
  hint in the designed direction.
- N and power: the fingerprint features have ample power at 10k tokens (section
  3); R_p needs enough affix tokens, about 5,000 words per corpus.
- Proposed decision rule: CONLANG-Leading if a conlang is within 2 SE on h2, F4,
  F7b and R_p; CONLANG-Excluded if all conlangs are >= 3 SE away on h2 or G and the
  Voynich R_p matches natural language.
- Why decisive: it is the only family with no control at all, and the h2 prediction
  is genuinely uncertain for small-inventory conlangs such as Toki Pona.

**EIG.** T08: 0.074 bits, target shift 0.101, top-5 stability 0.28.

### 4.3 Verbose cipher

**What exists.** Supports: Naibbe matches H1 (3.8594 vs 3.8702), mean token length
(5.28 both), h2 (2.225 vs 2.105) and word-level G (0.046 vs 0.046, p = 0.87);
edge coupling is the same order (0.240 vs 0.279); the nearest independent C4
profile is Naibbe (z-distance 3.91, undecided). Contradicts: no family reproduces
the anomaly profile - best position NMI 0.0019 vs 0.0226, Naibbe F4 0.004 vs 0.173;
under any substitution layer mutual information cannot exceed the plaintext's, and
0.18 bits would require a plaintext already at 0.18 (Latin is 0.032); lag-2 exists
in Naibbe (0.014, p = 0.002) but not in the Voynich; no formulaic pairs and no
paragraph chaining. One cipher control only; no position-dependent variant and no
resegmentation test.

**Sub-hypotheses.** (a) pure homophonic substitution with word spaces preserved;
(b) verbose cipher where words are chunks of a continuous stream (resegmentation);
(c) position-dependent homophone choice; (d) nomenclator with nulls; (e) grille.

**Decisive test T04 - resegmentation grid.**
- Streams: Naibbe ciphertext of Latin (81k tokens), Latin letters themselves, and
  the Timm generator (38k tokens).
- Segmentation rules, applied to every stream: (i) i.i.d. draws from the ZL word
  length distribution; (ii) ZL lengths plus ZL line lengths; (iii) plus a line-end
  shortening bias; (iv) plus a local rule where the next word's first glyph copies
  the previous word's last glyph with probability p, swept over p.
- Measure F4, F7b, h2, G on each output; compare with ZL 0.173 / 0.0226 / 2.225 /
  0.046.
- N and power: no new data needed; F4 SE at 33k pairs is 0.0006.
- Proposed decision rule: CIPHER survives if any rule gives F4 >= 0.10 and
  F7b >= 0.0113; it is decisively revived if F4 >= 0.15 and F7b >= 0.020.
- Why decisive: it tests the one objection to C7's information bound - that the
  bound applies to the plaintext but not to the segmentation process.

**Decisive test T05 - position-conditioned homophones.**
- Encode Latin with homophone choice conditioned on position class (first, middle,
  last word of line) with strength beta; calibrate beta on a control so that F7b =
  0.0226, then measure F4, h2, G and F5.
- N: the existing 20.5k-word Latin corpus; F7b SE 0.001.
- Proposed decision rule: CIPHER-Leading if a beta within a plausible range (say,
  fewer than half of homophone choices conditioned) reaches F7b >= 0.020 and
  F4 >= 0.10 while h2 remains <= 2.6; otherwise the position anomaly is not a
  cipher artefact.
- Why decisive: it is the only cipher mechanism that can create position structure
  from a natural plaintext.

**Secondary T14 - second homophonic control and more families.** Add Copiale (a
real solved homophonic cipher with German/Latin plaintext) and one nomenclator.
Effort 3 days. It mainly guards against Naibbe being a lucky caricature.

**EIG.** T04: 0.023 bits (rank 13 of 15; low global EIG because a success would
also be compatible with language and hoax), target shift 0.035. T05: 0.074 bits
(rank 3 per day), target shift 0.089, top-5 stability 0.41. T14: 0.026 bits.

### 4.4 Hoax / meaningless writing

**What exists.** Supports: no discourse structure (no chaining 0.0047, p = 0.230;
0/65 formulaic pairs; weak G 0.046); labels repeat at or below chance (R = 55 vs
58.88, p = 0.9993); no cross-diagram zodiac token; low h2 is easy for a syllable
gibberish generator; no ink anomaly proves multi-stage production. Contradicts:
position grammar exceeds all three neutral generators about 5x (V 0.1127 vs max
0.0224) and the paragraph-initial gallows slot (OR 48.5) was not produced by the
Timm generator; S_dep is about 30x the Timm generator (0.0055) and absent in the
Schwartz procedure (-0.003); section vocabularies are structured across three
transcriptions; A/B is a robust two-system split. No meaningless generator
reproduces the fingerprint.

**Sub-hypotheses.** (a) pure random syllables; (b) self-citation generator (Timm/
Schinner); (c) writing-procedure generator (Schwartz); (d) position-conditioned
syllable grammar with registers; (e) deliberate artistic pseudo-language.

**Decisive test T12 - strongest meaningless generator with a parameter budget.**
- Build a generator with four components: position-conditioned syllable grammar
  (paragraph-initial, line-initial, middle, line-final states), two registers A/B,
  section-specific syllable pools, and a local copy process.
- Fit each component's parameters to ZL moments on a training half of the pages,
  evaluate on the held-out half with the full 10-feature vector and the EIG triple.
- Count free parameters and compute MDL: -log2 P(text | model) + (k/2) log2 N.
- N: full text; held-out by pages (189 pages with Currier labels).
- Proposed decision rule: HOAX-Leading if a <= 50-parameter generator is within
  2 SE on >= 8 of 10 features including F4 and F7b; HOAX-Disfavoured if >= 200
  parameters are needed or its MDL exceeds both a language model and a
  cipher-plus-plaintext model.
- Why decisive: hoax is a family of generators, so it cannot be excluded by one
  more failed caricature; it must be excluded (or admitted) by a parameter budget.

**EIG.** T12: 0.100 bits (rank 3 absolute), target shift 0.122, top-5 stability
0.88.

### 4.5 Shorthand

**What exists.** Supports: short mean word length (4.29-4.37 EVA glyphs); low h2 fits
a reduced symbol set; line-final abbreviation-like -am (OR 23.5, the only massive
line-final excess); high hapax 0.693 fits practical notes; German/pseudo-Latin
marginalia make a German shorthand context conceivable. Contradicts: no abbreviation
system has been identified; A/B and section registers would require two systems;
word-level order is lower than prose (G 0.046), while shorthand of a language should
retain some syntax; no 15th-century shorthand matches the alphabet. **No shorthand
corpus was ever run.**

**Sub-hypotheses.** (a) Latin abbreviature; (b) vernacular shorthand of the 15th c.;
(c) a personal cipher-like abbreviation; (d) tachygraphy (Tironian notes); (e) early
modern shorthand (Bright, Willis).

**Decisive test T09 - shorthand battery.**
- Corpora (>= 5, 10-20k tokens each where machine-readable): Tironian notes / Latin
  abbreviature from diplomatic editions; a medieval charters corpus with
  suspensions and contractions; Bright 1588 Characterie samples; Willis 1602
  shorthand; Pepys's shorthand diary if a transcription exists; Greek tachygraphy.
- Statistics: the full battery, with special attention to G and its ratio to the
  underlying language's G, h2, word length, and position classes.
- N and power: G's SE at 38k words is 0.011, so at 10-20k per shorthand corpus a
  language-like G (0.2-0.5) is separated from 0.046 with wide margin.
- Proposed decision rule: SHORTHAND-Leading if a shorthand corpus is within 2 SE
  on the triple and has G within 0.05 of the Voynich; SHORTHAND-Excluded as
  "abbreviated known language" if every shorthand corpus has G >= 0.2 (since
  shorthand abbreviates words without destroying their order).
- Why decisive: it is the only family where a low G is a *contradiction* rather
  than a neutral fact, and it has never been measured.

**EIG.** T09: 0.074 bits, target shift 0.108; EIG per day is
the lowest (0.007) because digitisation is expensive; top-5 stability 0.41.

### 4.6 Glossolalia

**What exists.** Supports: low h2 and repetitive syllables fit automatic,
speech-like production; no chaining and no formulaic pairs fit non-referential
production; a ritual context is plausible and f116v is prayer-like (d7 workstream
covers f116v). Contradicts: 240 pages with stable section vocabularies and a robust
A/B split are far more organised than typical glossolalia samples; labels and
illustrations suggest referential intent. **No glossolalia corpus was ever
compared.**

**Sub-hypotheses.** (a) ritual glossolalia recorded as writing; (b) a glossolalia-
like trance process plus a copying tradition; (c) glossolalia with topic-driven
register shifts (which could mimic sections).

**Decisive test T10 - glossolalia battery.**
- Corpora: published transcripts from at least 10 speakers, about 2,000 tokens each
  (the literature's samples are short; this is the acquisition bottleneck).
- Statistics: h2, F4, F7b, G, vocabulary size V, repetition rate, and the section-
  vocabulary test applied to whatever contextual grouping the transcripts have.
- N and power: at 2k tokens the F7b SE is about 0.004; the vocabulary comparison is
  coarse but has large effect sizes to work with.
- Proposed decision rule: GLOSS-Leading if transcripts match the triple within
  2 SE and the section structure can be attributed to context; GLOSS-Excluded if V
  or the section structure is outside by more than 3x.
- Why decisive: it is the only family for which the A/B split and six registers are
  almost impossible, so a match on the triple would not be enough.

**EIG.** T10: 0.097 bits (rank 4 absolute, rank 6 per day), target shift 0.104,
top-5 stability 0.80.

## 5. Cross-family tests

### T11 - MDL model comparison (NL vs cipher vs generator)

The most informative single test in absolute bits (EIG 0.145), and the most
expensive (8 days). Implement three model classes with explicit codes:

1. a language model over words and glyphs (n-gram or a small neural model), with
   its parameter cost;
2. a cipher model: a homophonic/verbose encoder plus a plaintext language model,
   scored jointly (the plaintext is latent but can be approximated by the best
   alignment);
3. a generator model: the T12 parameterised generator family.

Score each by cross-validated log-loss on held-out pages plus (k/2) log2 N. The
model class with the shortest total description wins. Proposed decision rule: a win
by >= 50 bits is decisive; less than 10 bits is inconclusive. N is the full text;
the risk is implementation quality, not data.

### T04 - resegmentation (see 4.3)

Low global EIG but the single best test for the cipher family's central objection.

### T13 - class-level paragraph chaining

Reduce words to positional classes (gallows, q-/ch-/sh-/y- onsets, -aiin/-y/-dy
endings) and repeat B9's chain test. Fewer states means more power at N = 533, but
the gain must be simulated with the observed class marginals before it is promised:
B9's empirical calibration already shows that only effects around 0.02 are
detectable at letter level, and a class-level effect of 0.01 may still be out of
reach. Proposed rule: run it only as a secondary test, and report it as a bound
whatever happens. EIG 0.048, 2 days.

### T02 - conditioning S_dep on position

Fit a positional model P(glyph | position class, previous word edge) and test
whether S_dep survives. If it is explained, the constraint set collapses from two
anomalies (K2 and K3) to one (position grammar), which many families can produce.
If it survives, the anomaly is genuinely local and the mechanism search narrows.
EIG 0.049, 1 day.

### T01 - glyph-inventory robustness

Recompute S_dep under four inventories: EVA greedy (baseline), EVA single
characters (no digraphs), v101 mapped to EVA, and a stroke-minimal split. If it
collapses under two inventories, K2 is transcription-dependent and the strongest
anti-cipher, anti-language constraint weakens. EIG 0.047, 0.5 day. Highest EIG per
day of all tests.

### T03 - register and section decomposition

Compute S_dep, F7b, h2, G separately for Currier A and B and for the six
sections. Outcomes: uniform, register-carried, section-carried. Two systems would
point to A/B as two designs; uniformity points to one global mechanism. EIG 0.020,
1 day.

### T06 - chaining generator sweep

Derive the next word from the previous word's final syllable with strength lambda;
calibrate lambda to F4 = 0.18 and check TTR, hapax, h2, G, F7b. This asks whether a
simple local mechanism can reach the anomaly at all, which is the F0 matrix's
central open question. EIG 0.056, 2 days.

## 6. Ranked portfolio

Full ranking by EIG per analyst-day (status prior; uniform prior gives the same
top group):

| Rank | ID | Test | Families targeted | Effort (days) | EIG (bits) | EIG/day | Target shift | Top-5 stability | Tier |
|---|---|---|---|---|---|---|---|---|---|
| 1 | T01 | S_dep vs glyph inventory | NL, CIPHER | 0.5 | 0.047 | 0.093 | 0.044 | 0.06 | 0 |
| 2 | T02 | S_dep conditioned on position | HOAX, CONLANG, SHORT | 1 | 0.049 | 0.049 | 0.038 | 0.01 | 0 |
| 3 | T05 | Position-conditioned homophones | CIPHER | 2 | 0.074 | 0.037 | 0.089 | 0.41 | 1 |
| 4 | T15 | ZL/IT disagreement concentration | NL, CIPHER | 1 | 0.036 | 0.036 | 0.040 | 0.01 | 0 |
| 5 | T06 | Chaining generator sweep | HOAX, CONLANG | 2 | 0.056 | 0.028 | 0.043 | 0.09 | 1 |
| 6 | T10 | Glossolalia battery | GLOSS | 4 | 0.097 | 0.024 | 0.104 | 0.80 | 2 |
| 7 | T13 | Class-level chaining | NL | 2 | 0.048 | 0.024 | 0.059 | 0.03 | 1 |
| 8 | T07 | NL register/language band | NL | 6 | 0.133 | 0.022 | 0.128 | 0.97 | 2 |
| 9 | T12 | Strongest meaningless generator | HOAX | 5 | 0.100 | 0.020 | 0.122 | 0.88 | 2 |
| 10 | T03 | A/B and section decomposition | HOAX, CONLANG | 1 | 0.020 | 0.020 | 0.026 | 0.00 | 0 |
| 11 | T11 | MDL model comparison | NL, CIPHER, HOAX | 8 | 0.145 | 0.018 | 0.072 | 0.99 | 2 |
| 12 | T08 | Conlang battery | CONLANG | 6 | 0.074 | 0.012 | 0.101 | 0.28 | 3 |
| 13 | T04 | Resegmentation grid | CIPHER, HOAX | 2 | 0.023 | 0.011 | 0.035 | 0.00 | 1 |
| 14 | T14 | Second homophonic control | CIPHER | 3 | 0.026 | 0.009 | 0.049 | 0.04 | 3 |
| 15 | T09 | Shorthand battery | SHORTHAND | 10 | 0.074 | 0.007 | 0.108 | 0.41 | 3 |

Reading the table:

- **Tier 0 (3.5 days, EIG 0.152): T01, T02, T03, T15.** Cheap audits that can
  delete a constraint. Do these first: if K2 is a transcription artefact or a
  position artefact, every family ranking changes at once.
- **Tier 1 (8 days, EIG 0.201): T05, T06, T13, T04.** Mechanism pilots. T04 has the
  lowest global EIG but is the cipher's most decisive test; T05 is the cipher's only
  route to F7.
- **Tier 2 (23 days, EIG 0.475): T07, T12, T10, T11.** The heavy discriminators.
  T07 and T11 are the two with stable top-5 ranks.
- **Tier 3 (19 days, EIG 0.173): T08, T09, T14.** Families with no control yet but
  expensive acquisition; run T08 in parallel with T07 because both are corpus work.

With only 10 analyst-days: T01, T02, T03, T15, T05, T06, T13 (9.5 days, EIG
about 0.33). That buys the full audit and three mechanism pilots.

Caveats: the EIG model is subjective; the top-5 stability shows that T01, T02,
T03, T04, T13 and T15 are rank-unstable (their value is in what they can remove from the
constraint set, which the six-family EIG underweights). The tier plan, not the exact
rank, is the recommendation.

## 7. Tests that would not change our mind

1. **More pure-substitution cipher families.** The information bound already applies:
   a per-symbol substitution cannot raise F4 above its plaintext's 0.03. Only
   mechanisms that change segmentation, position dependence or word formation can.
2. **More transcription comparisons.** ZL and IT already agree on every big effect
   (Spearman 0.915 on the C4 z-vector); GC is alphabet-incompatible. T15 (disagreement
   concentration) is the useful residue.
3. **More label/image tests without a semantic key.** B3 and B2 are at chance; a
   positive would need a key that does not exist.
4. **Ink and material analysis for family membership.** It can authenticate, date or
   localise the manuscript, but a hoax, a cipher and a language all use the same ink.
5. **Re-running the same generators with more seeds.** C7's failure is structural
   (position NMI 12x off), not a seed effect.
6. **Paragraph chaining at N = 533 without a class reduction.** Power is 22% for an
   Augustine-sized effect.

## 8. What no test can decide

- **Whether the text carries meaning,** if a meaningless generator can reproduce
  every statistic. Only a parameter-budget argument (T12), an MDL comparison (T11)
  or an actual decipherment escapes this. This is the honest core of the hoax
  problem.
- **Which family, when several overlap.** Shorthand is an encoding; a conlang may
  look like glossolalia; a hoax may contain structured pseudo-language. The families
  are not mutually exclusive and the matrix treats them separately only by
  convention.
- **The scribe's intention.** A designed system and an emergent process can produce
  the same statistics.
- **Anything requiring the lost key** or a second independent manuscript.

What would settle the most: a mechanism that reaches the Voynich triple with a
small parameter budget and a positive control from one family. That is exactly what
T07, T12, T11 and T05 are for.

## 9. Limitations

- The EIG likelihoods are subjective planning estimates. The ranking is a product of
  them; the sensitivity analysis only shows which ranks are stable to +/-0.10 noise.
- EIG values are not additive and the portfolio sums are upper bounds.
- Power calculations are analytic approximations: the S_dep scaling assumes the
  null SD scales as 1/sqrt(N); the chaining noncentrality is fitted to two points;
  the PMI binomial ignores unequal per-pair power; the F7b and h2 SEs are jackknife
  estimates on one transcription.
- All numbers about the manuscript are quoted from wave1-6 reports or are labelled
  as this workstream's recomputation; no shared input was modified.
- The test list is a judgment call; other workstreams may propose others.
