# DECISION_MATRIX.md - F0 decision matrix (draft for the final report)

Project: Voynich assault. Date: 2026-12-16. Workstream: F0 (wave6/f0-matrix).
Evidence base: the 28 REPORT.md files of wave1/ to wave5/, plus STATE.md and PROGRESS.md.
No word of Beinecke MS 408 has a verified meaning; every token is an unread form. This
document assigns no meaning.

## 0. How to read this matrix

- **Supporting** = evidence consistent with the family. It is not unique support unless stated.
- **Contradicting** = evidence the family does not naturally explain.
- Numbers are quoted as in the source report; each item cites its wave folder.
- Status scale: **Leading / Plausible / Strained / Disfavoured**. At this stage every family
  is unresolved: none is established, and none is strictly refuted.

## 1. Summary table

| Family | Status | Strongest pro | Strongest con |
|---|---|---|---|
| Natural language | **Strained** | Position grammar and section structure replicate across transcriptions (B5, B6, B7) | h2 2.22 vs 3.08-3.14 for prose; word-order gain 0.046 vs Latin 0.443; no paragraph chaining (C4, B8, B9) |
| Constructed language | **Plausible (untested)** | A designed system could produce the sharp position slots and section registers (B6, B7) | h2 far below any naturalistic phonology; no conlang control ever run (C4) |
| Verbose cipher | **Strained** | Naibbe matches H1, h2, mean word length and word-level gain almost exactly (C1, C4, B8) | No cipher reproduces position NMI (best 0.0019 vs 0.0226) or within-line dependency (0.004 vs 0.180) (C7, E1) |
| Hoax / meaningless writing | **Strained** | No discourse structure, no formulaic pairs, no label repetition above chance (B2, B3, B8, B9) | Position grammar 5x neutral generators; dependency ~30x generators; section vocabularies structured (B6, E1, C5, B5) |
| Shorthand | **Plausible (untested)** | Short words, low h2, line-final abbreviations fit (C4, B6) | No shorthand corpus ever compared; A/B split and section registers would need two systems (D4, B5) |
| Glossolalia | **Plausible (weak)** | Low h2, repetitive syllables, no discourse structure (C4, B8, B9) | 240 pages of stable section vocabulary and a robust A/B split are far more organised than typical samples (B5, D4) |

## 2. Family-by-family matrix

### 2.1 Natural language (plain, or lightly disguised by nulls/acrostics)

**Supporting evidence**
- Line position grammar is real and replicates: suffix x position Cramer V = 0.1127 (ZL) and 0.1214 (IT), rho = 0.988 on line-final odds ratios (wave2/b6-line-grammar; wave4/c6-robustness).
- Paragraph-initial words form a sharp slot: 82.2% gallows-initial, OR 48.5 vs continuation line starts (wave4/b7-paragraphs).
- Section vocabularies differ strongly and replicate: B5 reports 205 ZL-significant words, 183 of them replicated in IT with the same sign; Spearman 0.879-0.989 across sections (wave3/b5-sections; wave4/c6-robustness).
- Currier A/B is a robust two-register split, as genres/hands/languages would produce: GMM k=2 ARI 0.857, split-half 0.896, cross-transcription 0.979 (wave4/d4-scribes).
- Some lexical statistics overlap with prose: hapax 0.693 (Italian 0.685), word entropy normalised by log2 V 0.813 (Italian 0.814), Zipf slope 1.06 (wave3/c4-battery).
- Paragraph length CV 0.745 sits between Caesar 0.438 and Augustine 0.797 (wave4/b7-paragraphs).
- Latin prose shows the same qualitative paragraph-initial effect: S1 TVD Caesar 0.882 vs Voynich 0.903 (wave4/b7-paragraphs).

**Contradicting evidence**
- Character conditional entropy h2 = 2.225 (ZL) / 2.231 (IT) vs Latin 3.138 and Italian 3.084; only Naibbe ciphertext is close (2.105) (wave3/c4-battery).
- Word-level adjacent information is an order of magnitude below prose: Markov gain G = 0.046 bits (ZL) vs Latin 0.443; lag-2 is absent (ZL -0.001, p = 0.588) while Latin shows 0.056 (p = 0.002); 0/65 top PMI pairs survive multiple testing vs 17/20 for Latin (wave5/b8-neighbors).
- No paragraph chaining: NMI excess 0.0047, p = 0.230, vs Caesar 0.0206 (wave5/b9-paragraph-chain).
- Within-line glyph dependency is 5.7x Latin (0.180 vs 0.032 bits): the text is too locally dependent for prose, not too little (wave2/e1-bounds).
- Position NMI with a script-neutral class is far above Latin: F7b 0.0226 vs 0.0012 (wave5/c7-ciphers).
- Suffix classes capture more of the Markov gain than word identity (C = 2.66 / 3.25), the opposite of the lexical specificity expected in a language (wave5/b8-neighbors).

**Evidence still missing**
- A natural-language control matched on genre, date and vocabulary size (only classical Caesar and 19th-century Italian exist) (wave3/c4-battery; wave5/b8-neighbors).
- A verse or liturgical Latin run of S_dep: if verse reaches 0.18 bits the central anomaly dissolves (wave2/e1-bounds, next test 4).
- Position classes appropriate to Latin, since EVA suffix classes degenerate there (wave3/c4-battery, next test 2).

**Single test that would most move the verdict**
Run the S_dep and lag-structure pipeline on matched-size verse Latin (hexameter) and liturgical prose. A natural-language corpus reaching the observed 0.15-0.18 bits would remove the strongest single contradiction; if none does, the family stays strained.

### 2.2 Constructed language (designed a priori or a posteriori system)

**Supporting evidence**
- A designed system could in principle produce the very sharp position slots (OR 48.5 paragraph-initial; V = 0.11 line grammar) (wave2/b6-line-grammar; wave4/b7-paragraphs).
- Section-specific vocabularies could be deliberate semantic organisation (wave3/b5-sections).
- Currier A/B could be two registers or two stages of one design (wave4/d4-scribes).
- C7 shows no cipher or generator reproduces the profile, so some structured generation process remains - a conlang is one such process (wave5/c7-ciphers).

**Contradicting evidence**
- h2 = 2.22 is far below what any naturalistic phonology produces (Latin 3.14); a conlang would need an unusually tiny phonotactic repertoire (wave3/c4-battery).
- Word-level order information is weaker than in every natural language tested (wave5/b8-neighbors), which a designed grammar with fixed order would not predict.
- Contextual only: no 15th-century conlang tradition, and the marginalia are ordinary German/northern French (wave3/a3-marginalia).

**Evidence still missing**
- Any constructed-language control corpus in the battery - none was ever run.
- A morphology model: is the affix system small, closed and regular (designed) or messy (natural)?

**Single test that would most move the verdict**
Add 2-3 conlang controls (e.g. Esperanto, Lojban, Quenya samples) to the C4/C7 battery and test whether the Voynich fingerprint falls in the conlang band, especially on h2, F4 and F7; pair it with an MDL stem/affix segmentation that measures paradigm regularity.

### 2.3 Verbose cipher (homophonic, nomenclator, Naibbe-type, grille)

**Supporting evidence**
- Gross statistics match the Naibbe verbose homophonic cipher: EVA H1 3.8594 (VM) vs 3.8702 (Naibbe), mean token length 5.28 in both; the Naibbe implementation round-trips 305/305 lines (wave1/c1-naibbe; wave3/c4-battery).
- h2 2.225 (VM) vs 2.105 (Naibbe) - the only family inside the h2 criterion in C7 (wave5/c7-ciphers).
- Word-level adjacent information equals Naibbe almost exactly: G = 0.046 vs 0.046, p = 0.87 (wave5/b8-neighbors).
- Edge-glyph coupling is of the same order: 0.240 vs 0.279 bits (wave2/e1-bounds).
- C4's nearest independent profile among controls is NAIBBE (z-distance 3.91, verdict still undecided) (wave3/c4-battery).

**Contradicting evidence**
- No cipher family, Naibbe included, reproduces the anomaly profile: position NMI best family 0.0019 vs 0.0226 (12x), within-line dependency Naibbe 0.004 vs 0.180 (42x) (wave5/c7-ciphers; wave2/e1-bounds).
- Under a substitution layer mutual information cannot exceed the plaintext's; reaching 0.18 bits would require a plaintext already at 0.18, an order of magnitude above Latin (wave5/c7-ciphers).
- Lag-2 dependence exists in Naibbe (0.014, p = 0.002) but not in the Voynich text (wave5/b8-neighbors).
- No pair-level formulaicity and no paragraph chaining (wave5/b8-neighbors; wave5/b9-paragraph-chain).
- The unsupervised solver could not read the Naibbe control (token accuracy 0.035 vs 0.60 required) - a limit of the method, not evidence about the family (wave2/c2-solver).

**Evidence still missing**
- Position-dependent cipher variants (homophone choice conditioned on line position).
- The resegmentation test: does cutting a cipher stream into Voynich-like words create F4 ~ 0.18?
- More cipher families and a second homophonic control (wave3/c4-battery, next test 1; wave5/c7-ciphers).

**Single test that would most move the verdict**
The resegmentation experiment (wave5/c7-ciphers, next test 2): encode a Latin stream, cut it into Voynich-like words with the manuscript length process, and measure F4/F7. If segmentation alone produces F4 ~ 0.18 the cipher family is back in play; if not, a pure substitution layer is effectively excluded.

### 2.4 Hoax / meaningless writing

**Supporting evidence**
- No discourse structure: no paragraph chaining (NMI excess 0.0047, p = 0.230), no formulaic phrases (0/65 pairs), weak word-order gain (wave5/b8-neighbors; wave5/b9-paragraph-chain).
- Labels repeat across pages at or below chance (R = 55 vs null 58.88, p = 0.9993) and there is no cross-diagram key token (wave3/b3-labels; wave1/b2-zodiac).
- Low h2 is easy for a syllable-based gibberish generator to produce (wave3/c4-battery).
- Section vocabularies could be mimicked by a hoaxer who sees the drawings (wave3/b5-sections).
- No ink or material anomaly proves a multi-stage production (wave5/d2-ink).

**Contradicting evidence**
- Position grammar exceeds all three neutral generators about 5x (V = 0.1127 vs max 0.0224) and replicates in IT and GC (wave2/b6-line-grammar; wave4/c6-robustness).
- The paragraph-initial gallows slot (OR 48.5) is a sharp rule that the Timm generator did not produce (wave2/b6-line-grammar; wave4/b7-paragraphs).
- Within-line dependency 0.180 is ~30x the Timm generator (0.0055) and the Schwartz procedure (S_dep -0.003) (wave2/e1-bounds; wave3/c5-schwartz).
- Section vocabularies are strongly structured and replicate across three transcriptions (wave3/b5-sections; wave4/c6-robustness).
- Currier A/B is a robust two-system split that careless pseudo-writing would not maintain (wave4/d4-scribes).

**Evidence still missing**
- A meaningless generator that reproduces the full fingerprint; none exists (wave5/c7-ciphers).
- Any test separating deliberate design from emergent structure.

**Single test that would most move the verdict**
Build the strongest plausible meaningless generator (position-conditioned syllable grammar, section registers, copy process) and check whether it reaches F4 = 0.17 and F7 = 0.022 at the same time (wave5/c7-ciphers, next test 1; wave3/c5-schwartz, next test 4). If it does, hoax stays fully alive; if it needs implausible tuning, hoax is strongly disfavoured.

### 2.5 Shorthand

**Supporting evidence**
- Short mean word length (4.29-4.37 EVA glyphs) and terse tokens fit abbreviatory writing (wave3/c4-battery).
- Low h2 fits a reduced, conventional symbol set (wave3/c4-battery).
- Strong position classes could be shorthand conventions; -am is 4.5x enriched at line end (wave2/b6-line-grammar; wave2/e3-replication).
- High hapax (0.693) and a page-dense vocabulary fit practical notes (wave3/c4-battery).
- The marginal notes are German/pseudo-Latin, so a German-language shorthand context is not impossible (wave3/a3-marginalia).

**Contradicting evidence**
- No abbreviation system has been identified and no shorthand marks are known.
- The Currier A/B two-system split and the section registers would require two shorthand systems (wave4/d4-scribes; wave3/b5-sections).
- Word-level order gain is lower than in prose (wave5/b8-neighbors), while shorthand of a language should retain some syntax.
- No documented 15th-century shorthand matches the alphabet.

**Evidence still missing**
- Any shorthand or abbreviature control corpus (e.g. Tironian notes, medieval Latin abbreviation).
- A test of whether the most frequent Voynich tokens behave like function words of a known language (rank profile).

**Single test that would most move the verdict**
Run the C4 battery on a shorthand control corpus of comparable size and compare the rank profile of the top-50 Voynich words with Latin and German function-word profiles. If the manuscript falls inside the shorthand band the family moves up; otherwise it stays speculative.

### 2.6 Glossolalia

**Supporting evidence**
- Low h2 and repetitive syllables fit automatic, speech-like production (wave3/c4-battery).
- No paragraph chaining and no formulaic phrases fit non-referential production (wave5/b8-neighbors; wave5/b9-paragraph-chain).
- A ritual or devotional context is plausible; f116v is prayer-like (wave3/a3-marginalia).

**Contradicting evidence**
- Glossolalia samples are short and highly repetitive; 240 pages with stable section vocabularies and a robust A/B split are far more organised (wave3/b5-sections; wave4/d4-scribes).
- Labels and illustrations suggest referential intent (wave1/b2-zodiac; wave3/b3-labels).
- No glossolalia corpus was ever compared: this row is qualitative only.

**Evidence still missing**
- Any quantitative comparison with recorded glossolalia transcripts.

**Single test that would most move the verdict**
Run the C4 fingerprint on a published glossolalia corpus (several speakers, transcribed). If the manuscript is far outside on vocabulary size, section structure and position grammar, the family is disfavoured; if it is close on h2 and repetition, it becomes a serious candidate.

## 3. Constraints any family must explain

Robust findings, each replicated in at least two transcriptions or proven order-invariant:

1. **Low h2 with normal H1.** h2 2.22 vs 3.08-3.14 for prose; H1 3.86 matches a verbose cipher (wave1/c1-naibbe; wave3/c4-battery).
2. **Uniquely high within-line glyph dependency.** S_dep 0.180 (ZL) / 0.166 (IT) vs Latin 0.032, Naibbe 0.004, Timm 0.006; no tested cipher or generator reproduces it (wave2/e1-bounds; wave5/c7-ciphers).
3. **Position grammar at both scales.** Line V = 0.11 (5x generators) and paragraph-initial OR 48.5 (wave2/b6-line-grammar; wave4/b7-paragraphs).
4. **Section-linked vocabulary.** Strong profiles, replicated in IT and GC (wave3/b5-sections; wave4/c6-robustness).
5. **A robust two-register split (Currier A/B).** ARI 0.857 at k=2; no reliable 5-group structure (wave4/d4-scribes; wave2/e3-replication).
6. **Weak word-level order information.** G = 0.046, no lag-2, no paragraph chain, no formulaic pairs (wave5/b8-neighbors; wave5/b9-paragraph-chain).
7. **Labels and diagrams carry no demonstrated key.** No above-chance label repetition, no cross-diagram token, no month-name encoding (wave3/b3-labels; wave1/b2-zodiac).
8. **No known production family reproduces the fingerprint.** Seven cipher/generator families, none matching (wave5/c7-ciphers; wave3/c4-battery).

## 4. Five most surprising facts established by this project

Judgment call of this matrix; effect sizes as in the cited reports.

1. **The within-line glyph coupling is uniquely high and unexplained.** S_dep = 0.1800 bits (ZL), 5.7x Latin prose (0.0318), 42x the Naibbe cipher (0.0043) and 33x the Timm generator (0.0055); no cipher or generator family comes within 12x on position NMI (best family 0.0019 vs 0.0226) (wave2/e1-bounds; wave5/c7-ciphers).
2. **Paragraphs open with gallows words.** 82.2% of paragraph-initial words are gallows-initial (p 331, t 169, k 77, f 31) vs 8.7% of continuation line starts: OR = 48.5 (95% CI 38.7-59.9) against a null mean of 3.03 (wave4/b7-paragraphs).
3. **At word level the text behaves like a homophonic cipher, not a language.** Adjacent-word Markov gain G = 0.046 bits (ZL) equals Naibbe exactly (0.046, p = 0.87) and is 10x below Latin (0.443); suffix classes capture more of the gain than word identity (C = 2.66 / 3.25); lag-2 is absent (wave5/b8-neighbors).
4. **A published line-final effect reverses.** The claimed line-final -dy excess has pooled OR 0.838 (ZL, p = 1.3e-4) and 0.819 (IT, p = 1.4e-5) - a depletion - but OR 2.186 on Currier A pages (p = 4.3e-16) vs 0.695 on B pages (p = 3.1e-11) (wave2/e3-replication).
5. **Text features recover Currier A/B but not the five scribal hands.** GMM k=2: ARI 0.857 vs Currier, split-half 0.896, cross-transcription 0.979; the BIC-best k=6 solution has ARI only 0.294 (47th percentile of a structureless null) and tracks sections, not hands (wave4/d4-scribes).

Runners-up: the 47.5% exact line agreement between the two expert EVA transcriptions (wave1/b1-corpus); Naibbe H1 3.8702 vs manuscript 3.8594 with identical mean word length 5.28 (wave1/c1-naibbe); no cross-diagram zodiac token (upper-tail p 0.986-0.9995) (wave1/b2-zodiac).

## 5. Decision rules for the final report

Pre-registered style kill criteria, to be applied before new evidence is collected:

- **Natural language**: if a matched verse/liturgical Latin control reaches S_dep >= 0.15 bits, strike the strongest contradiction; if it stays <= 0.05, keep the family strained.
- **Verbose cipher**: if resegmentation reaches F4 >= 0.10, the family survives; if no cipher reaches F4 >= 0.10 and F7 >= 0.0113, exclude pure substitution.
- **Hoax / generator**: if a meaningless generator reaches F4 >= 0.10 and F7 >= 0.0113 simultaneously, hoax survives; otherwise it is disfavoured.
- **Conlang / shorthand / glossolalia**: each needs a control corpus; without one, no verdict above Plausible is justified.
- Any family that cannot explain the paragraph-initial slot and the section registers is incomplete, whatever its other merits.

## 6. What this matrix does not settle

- It assigns no meaning and offers no decipherment.
- The families overlap: shorthand is an encoding, a conlang may look like glossolalia, and a hoax may contain structured pseudo-language. The matrix treats them as written, per the task.
- No new computation was run for F0; every number is quoted from wave1-5 reports.
