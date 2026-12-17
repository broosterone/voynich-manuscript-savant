# DECISION_MATRIX_FINAL.md - F1 decision matrix (final)

Project: Voynich assault (Beinecke MS 408). Date: 2026-12-17. Workstream F1.
Folder: synthesis/f1-matrix/. Owner: Matevž Gačnik. Executed by Brooster One + SubQ Savant 1.4 subagents.
**Supersedes** the draft `wave6/f0-matrix/DECISION_MATRIX.md` (wave 6, after 28 reports). This version synthesises the whole run: 116 distinct REPORT.md files across all 21 waves (120 files counting the three duplicate copies inside wave7/p1-codex-package).
No word of the manuscript has a verified meaning; every token is an unread form. This document assigns no meaning and offers no decipherment.

## 0. How to read this matrix

- **Status** is qualitative: Leading / Plausible / Strained / Disfavoured, with "(untested)" where no control corpus exists. It is **not** a probability. No family is established; no family is formally refuted.
- **Supporting** = evidence consistent with the family (not necessarily unique to it). **Contradicting** = evidence the family does not naturally explain. **Missing** = what the record does not contain. **Single test** = the observation that would most move the verdict, with its decision rule.
- Numbers are quoted from the wave reports, which contain their own limitations (no access to the originals; three transcriptions of one manuscript; control corpora that are often caricatures). Every item cites its wave folder.
- Robustness levels: **[H]** hard = replicated in at least two transcriptions, or proven order-invariant, or both; **[S]** soft = single transcription, single control, or model-dependent.
- Corpora named throughout: ZL (Zandbergen-Landini EVA), IT (Takahashi EVA-T), GC (v101), Latin (Caesar, Gutenberg #218), Italian (Manzoni, #45334), Naibbe ciphertext of the Latin, Timm/Schinner-style self-citation generator, Schwartz procedure.

## 1. What changed since the F0 draft

The F0 draft was built on waves 1-5. Since then, waves 7-21 ran 88 more reports. The changes that matter to the matrix:

| F0 open item | What later waves did | Result |
|---|---|---|
| "Audit the two anomalies" (E4 ranks T01, T02, T15 first) | wave8/t-audits | S_dep survives glyph-inventory, position, disagreement and register audits; it is modulated by register/section (A 0.121 vs B 0.241) |
| "Cheap robustness of position" | wave7/g1, wave8/h3 | Position is not the source of the dependence: share left after conditioning 0.95 (word), 1.05 (glyph); replicated on GC |
| "Natural-language band" | wave12/p-historical-nulls | 11 historical European texts, same size: the Voynich is the lowest of 12 on h2 and the highest of 12 on within-line MI |
| "Length / line packing as explanation" | wave8/h2, h1 | Length explains 14%; line packing explains 0.8-10% of the register and none of S_dep |
| "Strongest meaningless generator" | wave20/q58, wave21/q62 | A message-free word-bigram matches F4 (0.179 vs 0.184) but not F7 (0.0004 vs 0.0147); gesture chains on the no-message model do not converge |
| "Position-conditioned homophones / resegmentation" | not run | Still the top unexecuted cipher test |
| "Verse Latin control" | not run | Still missing; the historical suite uses prose/verse in modern editions |
| "Conlang, shorthand, glossolalia controls" | not run | Still no control corpus for any of the three |
| HMM, MZ, super-unicity, 17-signature, position-key | wave10, wave11, wave12 | HMM glyph-level gain matches Naibbe, not languages; I_MZ is high but a language-free topic model reaches 0.208; the Naibbe family is not super-unic; only 3/17 signatures are discriminative; position-key negative |
| Sign identity, multi-spelling, anagram, inflection | wave10/q38, q41, q57; wave18/q34 | Stable sign identity is high and lands in the plain-Hebrew range; key-free free rearrangement predicts nothing; multi-spelling is not excluded; no independently verifiable inflection grouping |

No number of the F0 draft was found to be wrong. Its qualitative summary ("six families, six statuses, none settled") stands; the effect sizes behind it are now larger, and two of its "most surprising" entries are replaced (section 5).

## 2. Summary

| Family | Status | Strongest pro | Strongest con |
|---|---|---|---|
| **Natural language** | **Strained** | Position grammar and section structure replicate in ZL/IT/GC (V 0.11; OR 48.5); stable sign identity sits in the plain-Hebrew band (Q38) | h2 2.207 is the lowest of 12 historical corpora and within-line MI 0.184 the highest; word-level gain 0.046 vs Latin 0.443, no lag-2 (B8, P-hist) |
| **Constructed language** | **Plausible (untested)** | Sharp position slots and section registers are what a design could produce (B6, B7, B5); no cipher/generator reproduces the profile (C7) | h2 far below any naturalistic phonology; word order information below every natural language tested (C4, B8); no conlang control ever run |
| **Verbose cipher** | **Strained** | Naibbe matches H1, h2, mean length, word gain and the glyph-level HMM gain almost exactly (C1, C4, B8, P-HMM) | No cipher reproduces position NMI (best 0.0019 vs 0.0226) or within-line S_dep (Naibbe 0.004 vs 0.180); substitution cannot create dependency (C7, E1) |
| **Hoax / meaningless** | **Strained** | No discourse structure, no formulaic pairs, no label key; message-free generators match all order-free statistics and F4 (B8, B9, B3, Q58) | S_dep ~30x generators, position grammar 5x, paragraph slot OR 48.5, section registers replicated, stable sign identity (E1, B6, B7, C6, Q38) |
| **Shorthand** | **Plausible (untested)** | Short words, low h2, strong line-final morphology fit an abbreviatory system (C4, B6, B10); spaces are well determined (Q63) | No shorthand corpus ever compared; A/B split and section registers would need two systems; Davis's expansions not supported (D4, B5, Q19) |
| **Glossolalia** | **Plausible (weak, untested)** | Low h2 and syllable repetition fit automatic production; no paragraph chain or formulas (C4, B8, B9) | 240 pages of stable section vocabulary and a robust A/B split are far more organised than typical samples (B5, D4); no corpus ever compared |

One-line reading: **the manuscript behaves like a verbose cipher at the character and word level (entropy, HMM gain, Markov gain) and like nothing on record at the boundary and position level (S_dep, F7, paragraph slot).** The second fact is what keeps every family alive.

## 3. Family by family

### 3.1 Natural language (plain, or lightly disguised by nulls/acrostics)

**Status: Strained.** Not refuted: several language-specific structures are real and replicated.

**Supporting evidence**
- Line position grammar is real and replicates: suffix x position Cramer V = 0.1127 (ZL), 0.1214 (IT), 0.1039 (GC mapped), about 5x the highest neutral generator (0.0224); NMI 0.0117-0.0134 (wave2/b6-line-grammar; wave4/c6-robustness).
- Paragraph-initial position is a sharp slot: 82.2% gallows-initial words vs 8.7% of continuation line starts, OR 48.5 [38.7-59.9], null mean 3.03; IT OR 45.9; paragraph-final slot also real (TVD 0.704 vs null 0.615, p 0.001) and initial/final vocabularies nearly disjoint (wave4/b7-paragraphs).
- Section vocabularies differ strongly and replicate: 205 ZL-significant word-section pairs; independently 183/734 significant in ZL, 189/705 in IT, 199/705 in GC native; Spearman 0.878-0.989 across sections; a page-order permutation never produces more than 16-33 against 183-199 observed (wave3/b5-sections; wave4/c6-robustness).
- Currier A/B is a robust two-register split, as genre/hand/language mixtures produce: GMM k=2 ARI 0.857 vs Currier, split-half 0.896, cross-transcription 0.979; suffix discriminant accuracy 0.843, AUC 0.992 (wave4/d4-scribes; wave2/e3-replication).
- Stable sign identity: +0.396 (ZL), +0.401 (IT), +0.267 (GC) in EVA characters; +0.126/+0.108 in composed units, i.e. the plain unpointed-Hebrew range (+0.130/+0.125), above the text's own n-gram controls by +0.09 to +0.18 (wave10/q38-stable-sign).
- Suffix-class transition grammar is indistinguishable from Latin and Italian prose at matched size (the one measure that separates natural texts from the generator); ZL/IT joint matrices overlap 97.1% (wave7/g2-suffix-grammar).
- A held-out suffix-class grammar generalises to unseen pages about as well as for Latin and Italian: ZL +0.0394 bits/token vs Latin +0.0367, Italian +0.0351 (descriptive; the test is formally invalid by its own gates) (wave21/q69).
- Space layer behaves like a linguistic boundary layer: 93.4% of ZL boundaries confirmed by IT; space recovery F1 0.776 (ZL) and 0.752 (IT) vs Latin 0.652 and Italian 0.646 from each corpus's own lexicon; within-vs-across boundary entropy difference +0.931 bits, between Latin (+0.901) and Italian (+0.952) (wave21/q63).
- Paragraph length CV 0.745 sits between Caesar 0.438 and Augustine 0.797 (wave4/b7-paragraphs).

**Contradicting evidence**
- Character conditional entropy h2 = 2.225 (ZL) / 2.231 (IT) is far below prose (Latin 3.138, Italian 3.084), and **2.207 is the lowest of all 12 texts** in the historical suite (next lowest 2.830 Tucher; 0.62 bits below), across Latin, Italian, German and Czech (wave3/c4-battery; wave12/p-historical-nulls).
- Within-line boundary MI = 0.184 is the **highest of the same 12 texts** (historical max 0.141, Dante; Latin 0.018-0.048; 3.8-7.7x the Latin values): the text is far too locally dependent for prose, not too little (wave12/p-historical-nulls; wave2/e1-bounds).
- Word-level adjacent information is an order of magnitude below prose: Markov gain G = 0.046 bits (ZL), 0.032 (IT) vs Latin 0.443; lag-2 is absent (ZL -0.001, p 0.588) while Latin shows 0.056 (p 0.002); 0/65 top PMI pairs survive multiple testing vs 17/20 for Latin (wave5/b8-neighbors).
- No paragraph chaining: NMI excess 0.0047, p 0.230, vs Caesar 0.0206 (68% detection at this N) (wave5/b9-paragraph-chain; wave7/e4-decisive).
- Suffix classes capture more of the Markov gain than word identity (C = 2.66 ZL, 3.25 IT; Latin 0.71): the dependence is morphological-template-like, not lexical (wave5/b8-neighbors).
- The validated glyph-level HMM gain is cipher-like: +1.647 bits/letter vs Naibbe +1.699 and vs Latin +0.715 / Italian +0.720 (wave10/p-hmm-gain).
- I_MZ word clustering is above prose (ZL +0.257, IT +0.290 vs Latin +0.140, Italian +0.109) but **a language-free topic model reaches +0.208**: the metric measures lexical aggregation, not language (wave10/p-mz-test).
- Repetition-profile affinity with Hebrew is length-dominated and transcription-sensitive: Hebrew is rank 1 at character level but rank 36-39 when composite EVA units are merged, and several unrelated languages cluster as close (wave18/q39).
- Inflection-based readings are not independently verifiable: no grouping rule is specific, predictive and stable at once (stem2 is in-sample specific but fails held-out prediction p >= 0.71 and the frequency-stratified null p 0.085/0.68) (wave18/q34).

**Evidence still missing**
- A matched medieval natural-language control on S_dep and F7: the historical suite uses modern editions, and no verse/liturgical Latin has been run. E1's and E4's top language test is still open (wave2/e1-bounds; wave7/e4-decisive; wave12/p-historical-nulls).
- Language-appropriate position classes (EVA suffix classes degenerate for Latin) (wave3/c4-battery).
- A mechanism by which a natural language produces S_dep 0.18 and F7 0.022 while keeping normal word-level order.

**Single test that would most move the verdict**
Run the S_dep + F7b pipeline on matched-size verse Latin (hexameter) and on a line-faithful 15th-century manuscript corpus. Decision rule: if any natural corpus reaches S_dep >= 0.15 bits with F7b >= 0.020, the strongest contradiction is removed and the family moves up; if all stay <= 0.05, it stays Strained. Power is ample: the two-corpus MDE at 5,000 words is 0.006 bits (wave7/e4-decisive).

### 3.2 Constructed language (designed a priori or a posteriori)

**Status: Plausible (untested).** No conlang corpus has ever been run in this project.

**Supporting evidence**
- A designed system could produce the sharp position slots: line V 0.11 and paragraph-initial OR 48.5 (wave2/b6-line-grammar; wave4/b7-paragraphs).
- Section-specific vocabularies could be deliberate semantic organisation, replicated in three transcriptions (wave3/b5-sections; wave4/c6-robustness).
- Currier A/B could be two registers or two stages of one design, with ARI 0.857 (wave4/d4-scribes).
- No cipher or generator tested reproduces the profile, so some structured generative process remains; a conlang is one (wave5/c7-ciphers).
- Low h2 could come from a deliberately tiny phonotactic inventory (wave3/c4-battery).
- Stable sign identity (+0.126 in units, Hebrew-range) is what a designed sign system with consistent values would give (wave10/q38-stable-sign).
- Context interchangeability of near-variant pairs (0.050 ZL, 0.055 IT) is compatible with deliberate allography (wave10/q57-multi-spelling).

**Contradicting evidence**
- h2 2.22 is below every natural language measured (Latin 3.14; historical minimum 2.83): a conlang would need an unusually tiny repertoire (wave3/c4-battery; wave12/p-historical-nulls).
- Word-level order information is weaker than in every natural language tested (G 0.046 vs Latin 0.443), which a designed grammar with fixed order would not predict (wave5/b8-neighbors).
- No lag-2 and no paragraph chaining (wave5/b8-neighbors; wave5/b9-paragraph-chain).
- The A/B two-register split and six section registers would have to be maintained deliberately across 240 pages - possible, but a demanding design (wave4/d4-scribes; wave3/b5-sections).
- Contextual only: no 15th-century conlang tradition is documented, and the marginalia are ordinary German (f66r, f116v) and northern French (zodiac months, later hand) (wave3/a3-marginalia).

**Evidence still missing**
- Any constructed-language control in the battery.
- A morphology model: is the affix system small, closed and regular (designed) or messy (natural)? No MDL paradigm analysis has been run.

**Single test that would most move the verdict**
Add 2-3 conlang controls (Esperanto, Lojban, Quenya samples) to the C4/C7 battery and an MDL stem/affix segmentation measuring paradigm regularity. Decision rule: the family moves up if the Voynich falls inside the conlang band on h2, F4 and F7b while its morphology looks regular and closed; it moves down if conlangs stay far from it on h2 or G.
### 3.3 Verbose cipher (homophonic, nomenclator, Naibbe-type, grille)

**Status: Strained.** The surface numbers fit a verbose cipher better than any other family; the boundary and position numbers do not fit any cipher tested.

**Supporting evidence**
- Naibbe verbose homophonic cipher matches the gross statistics: EVA H1 3.8594 (manuscript) vs 3.8702, mean token length 5.28 in both (wave1/c1-naibbe); h2 2.105 vs 2.225 - the only family inside the h2 criterion (wave5/c7-ciphers).
- Word-level adjacent information equals Naibbe almost exactly: G = 0.046 vs 0.046 (ZL; p 0.87) and 0.032 vs 0.046 (IT, difference 0.014 below the 0.02 materiality threshold) (wave5/b8-neighbors).
- Glyph-level held-out HMM gain: +1.647 (ZL) vs +1.699 (Naibbe), 0.052 bits apart, against +0.715/+0.720 for Latin/Italian (wave10/p-hmm-gain).
- I_MZ is significantly anti-clustered for Naibbe (-0.032) and high for the manuscript - the MZ metric does not favour a cipher, it only shows the manuscript is not cipher-like on lexical aggregation (wave10/p-mz-test). This cuts both ways and is listed here only because Naibbe is the closest profile in C4.
- A homophonic model over the 25 EVA signs with 2+ homophones per letter is necessarily ambiguous at plaintext length 1 (P23_H2 and P26_H1 both L* = 1, as predicted): the Naibbe family is intrinsically non-super-unic (wave12/p-super-unicity).
- The 17-signature bench blocks Naibbe on 9 of 17 signatures and Timm on 1-2 (wave11/p-17-signature).

**Contradicting evidence**
- No cipher or generator family reproduces the anomaly profile: none reaches even three of the four criteria; position NMI fails for every family (best Naibbe 0.0019 vs ZL 0.0226), and within-line dependence is 0.004 for Naibbe vs 0.180 (wave5/c7-ciphers; wave2/e1-bounds).
- A substitution layer cannot create more mutual information than its plaintext has: reaching 0.18 bits would require a plaintext already at 0.18, an order of magnitude above Latin (wave5/c7-ciphers).
- Lag-2 dependence exists in Naibbe (0.014, p 0.002) but not in the manuscript (wave5/b8-neighbors).
- The Vigenere family's only M1 pass is a short-key periodicity artefact (F4 falls 0.196 -> 0.007 as the key grows 3 -> 200; h2 rises to 4.27) (wave5/c7-ciphers).
- The position-key solver is negative on its pre-registered primary mapping: G 34.87 vs shuffle-null median 58.58 (p 0.851), held-out gain 1.18e-4 bits/letter; the alphabetical mapping's "positive" is not mapping-invariant (wave12/p-position-key-retry).
- At ciphertext level the Naibbe family is underdetermined: 0% unique windows at w = 6 (median 200 decodings, capped), 43.3% of tokens ambiguous at token level - consistent plaintexts are everywhere, so the cipher family cannot be pinned by consistency alone (wave12/p-super-unicity).
- The 17-signature bench: only 3 of 17 signatures are discriminative across layouts, and on character entropy the manuscript is statistically indistinguishable from Naibbe (2.1128 vs 2.0985-2.1073) - i.e. the cipher match is real but shallow (wave11/p-17-signature).
- Within-word rearrangement families: the S127 hypothesis (1-2 spellings per letter, order destroyed within words) is refuted decisively - its bag channel would need the plaintext's dependence (>= 0.44 bits for every language tested) but the manuscript's bag has 0.038 (ZL) / 0.025 (IT), 12-20x below the smallest language control (wave18/q36).
- Key-free free-rearrangement readings predict nothing: ZL p 0.105, GC p 0.958, IT p 0.033 with a small effect (wave10/q41-rearrangement).
- No cipher reproduces the paragraph-initial gallows slot or the line-final register (wave5/c7-ciphers; wave2/b6-line-grammar; wave4/b7-paragraphs).

**Evidence still missing**
- The resegmentation experiment: cut a continuous cipher stream into Voynich-like words with the manuscript's length process and measure F4/F7 (wave5/c7-ciphers next test 2; E4 T06).
- Position-conditioned homophone variants (choice conditioned on line position) (E4 T05).
- More cipher families and a second homophonic control; a cipher on verse Latin.
- A mechanism by which encryption creates position structure at all.

**Single test that would most move the verdict**
Resegmentation (plus position-conditioned homophones): encode Latin, resegment into Voynich-like words, measure F4/F7b. Decision rule: if F4 >= 0.10 and F7b >= 0.0113 appear from segmentation or position-conditioned homophones, the family is back in play; if every stream x segmentation cell stays below F4 0.08 and F7b 0.008, a pure substitution layer is effectively excluded and only a generation process remains (wave7/e4-decisive; wave5/c7-ciphers).

### 3.4 Hoax / meaningless writing

**Status: Strained.** The family is logically unrefutable from text (Q58), yet no concrete meaningless generator comes close to the joint fingerprint.

**Supporting evidence**
- No discourse structure: no paragraph chaining (NMI excess 0.0047, p 0.230), no formulaic pairs (0/65 survive), weak word-order gain (wave5/b8-neighbors; wave5/b9-paragraph-chain).
- Labels repeat at or below chance (R = 55 vs null 58.88, p 0.9993); no cross-diagram key token; no label-object link beyond page style (wave3/b3-labels; wave1/b2-zodiac; wave21/q60; wave21/q61).
- Low h2 is easy for a syllable-based gibberish generator to produce (wave3/c4-battery).
- No ink, pigment or material anomaly indicates retouching or multi-stage production at the available scan sensitivity (wave5/d2-ink; wave6/d6-fullres).
- **Formal:** for every finite text a message-free lookup generator matches every statistic, so "no message" cannot be refuted without a complexity bound; the bag generator reproduces every order-free statistic exactly (Q58 Propositions 1-2) (wave20/q58).
- **Empirical:** a message-free word-bigram generator reproduces the flagship F4 (0.179 vs 0.184) while producing no position structure (F7 0.0004 vs 0.0147); the unigram word control sits at zero (wave20/q58).
- The Schwartz writing procedure (a documented hoax-style procedure) does not reproduce the residual anomalies: S_dep -0.0030 (vs 0.180), hapax 0.532 (vs 0.693) (wave3/c5-schwartz).
- A no-message gesture chain does not converge to the manuscript: 11 measures closed for 13 opened, final version 11 gaps vs 9 at v3 on group B, no version beats v3 on A; the copy gesture cannot create S_dep (0.011 at p 0.4) without destroying type economy, and boundary agreement creates S_dep (0.22 at q = 1) only by destroying the vocabulary (existing forms 0.600) (wave21/q62).

**Contradicting evidence**
- Position grammar exceeds all three neutral generators about 5x (V 0.1127 vs max 0.0224) and replicates in IT and GC; the paragraph-initial gallows slot (OR 48.5) is a sharp rule the Timm generator did not produce (wave2/b6-line-grammar; wave4/b7-paragraphs).
- S_dep 0.180 is ~33x the Timm generator (0.0055) and ~60x the Schwartz procedure (-0.003), and it is not position-, length-, packing- or transcription-mediated (wave2/e1-bounds; wave8/t-audits; wave7/g1; wave8/h2; wave8/h1).
- Section vocabularies are strongly structured and replicate in three transcriptions (wave3/b5-sections; wave4/c6-robustness).
- Currier A/B is a robust two-system split (ARI 0.857) that careless pseudo-writing would not maintain (wave4/d4-scribes).
- Stable sign identity is high (+0.396 EVA; +0.126 units): a random hoax would not keep consistent sign identities across 10,970 cases (wave10/q38-stable-sign).
- h2 is the lowest and within-line MI the highest of 12 historical texts: extreme, though a determined hoaxer could imitate extremes (wave12/p-historical-nulls).

**Evidence still missing**
- A bounded-parameter meaningless generator that reproduces the full joint fingerprint; none exists (E4 T12; wave5/c7-ciphers).
- Any test separating deliberate design from emergent structure.
- A page group large enough to validate a generator (group A is ~11k words with unusable measures) (wave21/q62).

**Single test that would most move the verdict**
Build the strongest plausible meaningless generator with an explicit parameter budget (position-conditioned syllable grammar + section registers + copy process, <= 50 parameters) and test it jointly on F4 >= 0.15, F7b >= 0.020, h2 <= 2.5 and register V >= 0.10. Decision rule: if it reaches them, the hoax family stays fully alive; if it needs >= 200 parameters or misses the joint target, it is strongly disfavoured (wave7/e4-decisive T12; wave3/c5-schwartz next test 4).

### 3.5 Shorthand

**Status: Plausible (untested).** No shorthand or abbreviature corpus has been run.

**Supporting evidence**
- Short mean word length 4.29-4.37 EVA glyphs and terse tokens fit abbreviatory writing (wave3/c4-battery).
- Low h2 fits a reduced, conventional symbol set (wave3/c4-battery).
- Strong position classes could be shorthand conventions: -am is 4.5x enriched at line end; the line-final slot is morphological (V 0.34 on the last two characters) - a strong final-position constraint is what an abbreviation system would produce (wave2/b6-line-grammar; wave6/b10-meter).
- High hapax (0.693) and a page-dense vocabulary fit practical notes (wave3/c4-battery).
- The marginal notes are German/pseudo-Latin, so a German-language shorthand context is not impossible (wave3/a3-marginalia).
- The space layer is well determined (93.4% witness agreement; q63), so words are real units to abbreviate.

**Contradicting evidence**
- No abbreviation system has been identified, and no shorthand marks are known (wave3/c4-battery; wave18/q35).
- The A/B two-system split and six section registers would require two shorthand systems or a very rich register system (wave4/d4-scribes; wave3/b5-sections).
- Word-level order gain is lower than prose (0.046 vs 0.443), while shorthand of a language should retain some syntax (wave5/b8-neighbors).
- No documented 15th-century shorthand matches the alphabet (wave3/c4-battery; wave1/e2-lit).
- Davis's specific sign expansions are not supported: f behaves like t and p like k under out-of-neighbourhood prediction, and only te/ke are positive (wave13/q19-abstention-f115r).
- Context-dependent abbreviation up to order 2 is closed: written order wins in every condition, order-2 gain 0.195 bits is below Latin's 0.420 (wave20/q56).

**Evidence still missing**
- Any shorthand/abbreviature control corpus (Tironian notes, medieval Latin abbreviation).
- A rank-profile test: do the most frequent Voynich tokens behave like function words of a known language?
- An abbreviation model with held-out prediction (wave20/q56 section 6 leaves beyond order 2 open).

**Single test that would most move the verdict**
Run the C4 battery on a shorthand control corpus of comparable size and compare the rank profile of the top-50 Voynich words with Latin and German function-word profiles. Decision rule: the family moves up only if the manuscript falls inside the shorthand band on h2, F4 and G; otherwise it stays speculative (wave6/f0-matrix 2.5, unchanged).

### 3.6 Glossolalia

**Status: Plausible (weak, untested).** Qualitative only; no glossolalia corpus has ever been compared.

**Supporting evidence**
- Low h2 and repetitive syllables fit automatic, speech-like production (wave3/c4-battery).
- No paragraph chaining and no formulaic phrases fit non-referential production (wave5/b8-neighbors; wave5/b9-paragraph-chain).
- A ritual or devotional context is plausible; f116v is prayer-like (German instruction wrapped around pseudo-Latin vocables) (wave3/a3-marginalia; wave8/d7-f116v-retry).

**Contradicting evidence**
- Recorded glossolalia samples are short and highly repetitive; 240 pages with stable section vocabularies and a robust A/B split are far more organised (wave3/b5-sections; wave4/d4-scribes).
- Labels and illustrations suggest referential intent, though no key has been demonstrated (wave1/b2-zodiac; wave3/b3-labels).
- The high stable sign identity (+0.396; Hebrew range in units) is not typical of free vocal production as described in the literature - but no glossolalia corpus was measured, so this is a qualitative expectation, not a result (wave10/q38-stable-sign).

**Evidence still missing**
- Any quantitative comparison with recorded glossolalia transcripts (several speakers).

**Single test that would most move the verdict**
Run the C4 fingerprint on a published glossolalia corpus (several speakers, transcribed). Decision rule: far outside on vocabulary size, section structure and position grammar -> Disfavoured; close on h2 and repetition -> serious candidate (wave6/f0-matrix 2.6, unchanged).
## 4. The constraint set any future hypothesis must satisfy

Hard constraints [H] are replicated in at least two transcriptions, or proven order-invariant, or both. Soft [S] are single-transcription, single-control or model-dependent. Every family must explain all of K1-K9 at minimum; K10-K22 further narrow the mechanism.

| # | Constraint | Effect size (numbers) | Source | Level |
|---|---|---|---|---|
| K1 | Low h2 with normal H1 | h2 2.225 ZL / 2.231 IT; **lowest of 12** historical texts (2.830-3.286); H1 3.859 vs Naibbe 3.870 | wave3/c4-battery; wave1/c1-naibbe; wave12/p-historical-nulls | [H] |
| K2 | Uniquely high within-line glyph-boundary dependence | S_dep 0.180 ZL / 0.166 IT / 0.206 GC mapped; Latin 0.032, Naibbe 0.004, Timm 0.006; survives position (share 1.05), length (14%), packing (0%), inventory (0.178-0.200), disputed lines (0.172) | wave2/e1-bounds; wave8/t-audits; wave7/g1; wave8/h1-h2; wave8/h3-gc | [H] |
| K3 | Position grammar at two scales | line V 0.1127/0.1214/0.1039 (5x generators); paragraph-initial gallows OR 48.5 (82.2% vs 8.7%); reverse I(position; word identity) Delta 0.172 vs Latin 0.016 | wave2/b6-line-grammar; wave4/b7-paragraphs; wave7/g1 | [H] |
| K4 | Section-linked vocabulary | 205 ZL-significant; 183/734 ZL, 189/705 IT, 199/705 GC native; Spearman 0.878-0.989; page-permutation max 16-33 | wave3/b5-sections; wave4/c6-robustness | [H] |
| K5 | Robust two-register split (Currier A/B) with different statistics | GMM k=2 ARI 0.857, split-half 0.896, cross-transcription 0.979; AUC 0.992; B S_dep 0.241 vs A 0.121; B h2 2.03 vs A 2.30 | wave4/d4-scribes; wave2/e3-replication; wave8/t-audits | [H] |
| K6 | Weak word-level order information | G 0.046 vs Latin 0.443; no lag-2 (-0.001, p 0.588); no paragraph chain (0.0047, p 0.230); 0/65 PMI pairs (Latin 17/20); suffix capture C 2.66/3.25 | wave5/b8-neighbors; wave5/b9-paragraph-chain | [H] |
| K7 | Labels and diagrams carry no demonstrated key | R 55 vs null 58.88, p 0.9993; no cross-diagram token; no label-object link beyond page style; no word-colour/size link | wave3/b3-labels; wave1/b2-zodiac; wave21/q60; wave20/q59 | [H] |
| K8 | No tested production family reproduces the fingerprint | 7 cipher/generator families, 0 pass the joint criteria; Schwartz S_dep -0.003; line-packing generators ~0; positional generator -0.003 vs 0.173 observed | wave5/c7-ciphers; wave3/c5-schwartz; wave8/h1; wave7/g3 | [H] |
| K9 | The dependence is not mediated by position, length, packing or transcription | shares 0.95-1.07; length 14.1%; packing 0.8-10% of register, none of S_dep; GC and agreeing lines replicate | wave7/g1; wave8/t-audits; wave8/h1-h2; wave8/h3-gc | [H] |
| K10 | Within-word order is not exchangeable | S127 family refuted: bag channel G 0.038 ZL / 0.025 IT vs >= 0.44 for every language tested; uniform shuffle rejected (X2/df 74 vs 1.03 calibration) | wave18/q36 | [H] |
| K11 | Stable sign identity | skill +0.396 ZL / +0.401 IT / +0.267 GC (EVA); +0.126/+0.108 in units; Hebrew plain +0.130/+0.125; homophones k=2 +0.044..+0.072; per-word permutation ~0 | wave10/q38-stable-sign | [H] |
| K12 | Message-free generators match F4 but not F7 | word-bigram F4 0.179 vs 0.184, F7 0.0004 vs 0.0147; bag generator matches all order-free statistics exactly | wave20/q58 | [H] |
| K13 | "No message" is unrefutable from text without a complexity bound | formal propositions (lookup generator; bag generator; model-class dependence) | wave20/q58 | [H] |
| K14 | Glyph-level HMM gain is cipher-like | +1.647 ZL vs Naibbe +1.699 (0.052 apart), Latin +0.715, Italian +0.720 (about 0.9 apart); word level unvalidated (controls fail) | wave10/p-hmm-gain | [H] |
| K15 | Lexical clustering (I_MZ) is high but topic-explainable | ZL +0.257, IT +0.290 vs Latin +0.140, Italian +0.109, Naibbe -0.032; language-free topic model +0.208 | wave10/p-mz-test | [S] |
| K16 | Edge-glyph coupling is generic and weakest here | ZL 0.240 vs Latin 0.580; historical min 0.513 vs Voynich 0.249 (lowest of 12) | wave2/e1-bounds; wave12/p-historical-nulls | [H] |
| K17 | Line-final -dy is register-dependent | pooled OR 0.838 (ZL, p 1.3e-4); Currier A 2.186 vs B 0.695 | wave2/e3-replication | [H] |
| K18 | Line end is a morphological, not metrical, slot | syllables V 0.079; last-two-chars V 0.341 (prose 0.045, hexameter 0.209); N_eff 17.6 vs 4.7 hexameter | wave6/b10-meter | [H] |
| K19 | The space layer is well determined | 93.4% boundary agreement ZL/IT; recovery F1 0.776/0.752 vs Latin 0.652/Italian 0.646; boundary entropy +0.931 bits | wave21/q63 | [H] |
| K20 | No object or colour key in labels or words | label-object association at page-style level only; no word linked to colour or drawing size | wave21/q60; wave20/q59; wave3/b3-labels | [H] |
| K21 | Homophonic ambiguity is intrinsic to the Naibbe family | any 2+ homophones/letter over 25 EVA signs is ambiguous at plaintext length 1; 57.8% of ZL word types ambiguous (median 2 decodings) | wave12/p-super-unicity | [S] |
| K22 | Multi-spelling repertoire is not excluded | R not invariant; edit-1 merge of Latin reaches R 0.984 vs Voynich 1.042-1.163; context interchangeability Delta 0.050 ZL / 0.055 IT vs Latin 0.006 / Italian 0.013 | wave10/q57-multi-spelling | [S] |

Caveats that must travel with the table: K3's position NMI is line-model dependent (percentile 72.7-90.9 with source lines instead of 100 under matched line lengths) (wave12/p-historical-nulls); K11's Hebrew affinity is unit-convention dependent (rank 36-39 in merged units) (wave18/q39); K2 is a property of whole-glyph identities (a stroke-minimal inventory collapses it to 0.071) (wave8/t-audits).

## 5. Five most surprising established facts

Judgment call of the matrix author; effect sizes as in the cited reports.

1. **The within-line glyph-boundary dependence is uniquely high and unexplained.** S_dep = 0.1800 bits (ZL; 0.1658 IT, 0.2063 GC mapped): 5.7x Latin prose (0.0318), 42x the Naibbe cipher (0.0043), 33x the Timm generator (0.0055). It survives conditioning on position classes (residual share 1.05), exact lengths (14% explained), line packing (none), glyph inventory and ZL/IT disagreement. No cipher or generator comes within 12x on position NMI (best 0.0019 vs 0.0226) (wave2/e1-bounds; wave8/t-audits; wave5/c7-ciphers).
2. **Paragraphs open with gallows words.** 82.2% of paragraph-initial words are gallows-initial (p 331, t 169, k 77, f 31) vs 8.7% of continuation line starts: OR = 48.5 (95% CI 38.7-59.9) against a null mean of 3.03; IT replicates at OR 45.9 (wave4/b7-paragraphs).
3. **The text sits at two opposite extremes of the historical distribution at once.** h2 = 2.207 is the lowest of 12 European historical texts (range 2.830-3.286) while within-line boundary MI = 0.184 is the highest (max other 0.141): no natural text is simultaneously this compressible and this locally dependent (wave12/p-historical-nulls).
4. **The expected edge-coupling anomaly is reversed.** The Voynich's edge-glyph coupling (0.249) is the lowest of the 12 texts, below the historical minimum (0.513) and half of it, while Latin prose reaches 0.580 - so edge coupling is a generic property of natural language and the manuscript is unusually weak in it (wave2/e1-bounds; wave12/p-historical-nulls).
5. **At glyph level the sequential gain equals a verbose cipher, not a language.** The validated HMM gain is +1.647 bits/letter (ZL), 0.052 bits from Naibbe (+1.699) and about 0.9 bits above both Latin (+0.715) and Italian (+0.720) (wave10/p-hmm-gain).

Runners-up: stable sign identity in the plain-Hebrew band (+0.126 in units vs +0.130 Hebrew) (wave10/q38-stable-sign); word-level Markov gain exactly Naibbe's (0.046 vs 0.046, p 0.87) (wave5/b8-neighbors); a message-free word-bigram reproducing F4 (0.179 vs 0.184) (wave20/q58); the line-final -dy effect flipping sign between Currier A and B (2.186 vs 0.695) (wave2/e3-replication); the space layer being recovered better than in Latin or Italian (F1 0.776 vs 0.652) (wave21/q63).

## 6. What this project did NOT establish

Stated plainly, because the negatives are deliverables:

1. **No decipherment, no meaning, no identified language, cipher or generator.** Not one word of MS 408 has a verified meaning after this run.
2. **No hypothesis family established or refuted**, and no probability assigned to any. The statuses are qualitative.
3. **No mechanism reproduces K2 and K3 simultaneously.** The two unexplained anomalies have no candidate mechanism that produces both.
4. **No control corpus for constructed language, shorthand or glossolalia.** Those three rows rest on qualitative reasoning only.
5. **No matched medieval natural-language control for S_dep/F7.** The historical suite uses modern editions; verse and liturgical Latin were never run.
6. **No bounded-parameter meaningless generator matching the joint fingerprint.** Q58 proves this cannot be settled by text alone in principle.
7. **No proof that the manuscript is meaningful or meaningless.** Q58 shows "no message" is observationally compatible with any finite statistic battery; the reverse is equally true without a generator class.
8. **No reliable five-hand structure from text.** Only Currier A/B is recovered (ARI 0.857); the BIC-best k=6 solution is at the 47th percentile of a structureless null and tracks sections. This does not refute Davis's five hands; it says text statistics do not recover them (wave4/d4-scribes).
9. **No physical production findings.** Ink, pigment and retouching tests are at their sensitivity limit in the Yale scans; the pen/refill questions need a real bench (waves 5-6, 13-15).
10. **No label or diagram key, no word-object link, no word-colour or word-size link** (waves 1, 3, 4, 20, 21).
11. **No external witness, gloss, second copy or documented method.** The documentary record contains none; several questions close as "not decidable from text alone" for that reason (Q46, Q47, Q49, Q58, Q63, Q69).
12. **No validated solver.** C2 never cracked the Naibbe control (3.5% token accuracy vs 60% required); the word-level HMM estimator fails its known-answer controls; super-unicity is bounded only; resource scaling reaches at most 6.2% token accuracy (wave2/c2-solver; wave10/p-hmm-gain; wave12/p-super-unicity; wave21/q64).
13. **No independent evidence beyond three transcriptions of one manuscript.** ZL, IT and GC agree more than chance but share source and script; they are robustness checks, not independent samples.
14. **No physical page-order confirmation.** The Layfield-Davis reordering is not supported by our order-sensitive statistics (the statistics are order-invariant or the reordering effect is ~0.01-0.02 SD) (wave4/d3-page-order).
15. **No industry-standard caveat removal:** the "position NMI 6x natural language" figure must not be quoted without its line-model caveat (percentile 73-91 with source lines) (wave12/p-historical-nulls).

## 7. Decision rules for any future evidence

Updated pre-registered kill criteria, applied before new evidence is collected:

- **Natural language**: if a matched verse/liturgical Latin (or line-faithful medieval prose) control reaches S_dep >= 0.15 bits with F7b >= 0.020, strike the strongest contradiction; if all natural corpora stay <= 0.05, keep the family strained.
- **Verbose cipher**: if resegmentation or position-conditioned homophones reach F4 >= 0.10 and F7b >= 0.0113, the family survives; if every stream x segmentation cell stays below F4 0.08 and F7b 0.008, pure substitution is effectively excluded.
- **Hoax / generator**: if a <= 50-parameter meaningless generator reaches F4 >= 0.10 and F7b >= 0.0113 simultaneously, hoax survives; if it needs >= 200 parameters, it is strongly disfavoured.
- **Conlang / shorthand / glossolalia**: no verdict above Plausible is justified without a control corpus; with one, the family must land inside its band on h2, F4, F7b and G.
- **Any family** that cannot explain the paragraph-initial slot (OR 48.5), the section registers (K4) and the A/B modulation of S_dep (0.121 vs 0.241) is incomplete, whatever its other merits.
- **Any proposed reading** must first pass the Q69 gate: held-out pages, then variants, then passage grammar, then external confirmation - in that order, with decoy rejection and abstention (wave21/q69).

## 8. Provenance: what each wave contributed

All 21 waves are represented in this matrix. Folder names are abbreviated to the workstream level.

| Wave | Workstreams | Contribution to the matrix |
|---|---|---|
| 1 | A1 anchors, B1 corpus, B2 zodiac, C1 Naibbe, D1 imaging, E2 literature | Documentary chain; ZL/IT 47.5% agreement; zodiac has no cross-diagram key; verified Naibbe implementation (H1, length); imaging inventory; literature state |
| 2 | B6 line grammar, C2 solver, E1 bounds, E3 replication | Position grammar V 0.11 (5x generators); solver fails its Naibbe calibration; S_dep 0.180 vs Latin 0.032; -dy A/B reversal; A/B discriminant replicated |
| 3 | A2 Kircher, A3 marginalia, B3 labels, B5 sections, C4 battery, C5 Schwartz | Marginalia German/northern French; labels no key (R 55 vs 58.88); section registers (205); 10-feature battery (undecided, 6/10 outside control range); Schwartz procedure fails S_dep |
| 4 | A4 people, B4 label registers, B7 paragraphs, C6 robustness, D3 page order, D4 scribes | Paragraph-initial gallows OR 48.5; three strongest findings robust in ZL/IT/GC; order-sensitive stats unaffected ~0.01-0.02 SD by the proposed reordering; A/B recovered (ARI 0.857), five hands not |
| 5 | A5 archive packets, B8 neighbours, B9 chaining, C7 ciphers, D2 ink, D5 pen pilot | Word gain 0.046 = Naibbe, no lag-2, no formulas; no paragraph chain; 7 cipher/generator families none matching; no ink anomaly; pen pilot power analysis |
| 6 | B10 meter, D6 full-res, F0 matrix, X1-X3 ink identifiability | Prose-like, not metrical, line-final morphology V 0.34; full-res changes no ink verdict; F0 draft; refill invisibility and ink bound M <= (n+1)C |
| 7 | E4 decisive tests, G1 position, G2 suffix grammar, G3 positional null, P1 codex package | Test ranking and power; position explains none of S_dep (share 1.05); suffix grammar language-like; position-only generator produces zero MI |
| 8 | A6 other manuscript, D7 f116v, H1 line filling, H2 length, H3 GC, T audits | "Other Voynich" = Rohonc Codex; f116v cautious readings; packing explains ~0 of S_dep; length 14%; GC replicates G1/G3; S_dep survives four audits |
| 9 | Q1 open questions, Q2 issues | Full backlog inventory: 84 distinct open questions, 9 PRs; the map that later waves drained |
| 10 | P HMM gain, P MZ test, Q24 f56r, Q38 stable sign, Q41 rearrangement, Q57 multi-spelling | HMM glyph gain = Naibbe; I_MZ high but topic-model-explainable; stable sign identity high; free rearrangement negative; multi-spelling not excluded |
| 11 | P 17-signature, Q10 block regularity, Q11 inscriptions, Q27 candidate rows, TH80 pen threshold | Only 3/17 signatures discriminative; block regularity unit-dependent; inscriptions show no acrostic or label linkage; row selection unverifiable; 80% pen bar not achievable/calibrated |
| 12 | P historical nulls, P position-key retry, P super-unicity, Q17 optional substitution, Q22 repeated dose, Q65 palaeography | h2 lowest / MI highest / edge weakest of 12; position key negative; homophonic models intrinsically ambiguous; f/p do not expand as Davis proposed; 10.1% ZL/IT token disagreement mapped |
| 13 | Q13 contact indices, Q14 stacking marks, Q15 quire strokes, Q16 reclame pair, Q19 f115r, Q23 fragment table | Physical/archival questions mostly not closable from current images; f115r hand abstention stands; dictation-style recovery from fragment tables is non-invertible |
| 14 | Q05 ring order, Q28 anticipation, Q29 descenders, Q32 glyph spotting, Q48 f68r tables, Q51 spaces | No ring-order rule passes decoy rejection; anticipation bounded (k90 = 4 ZL); descender anchors partially valid; table/space questions bounded |
| 15 | Q01 quill trial, Q02 pause without ink, Q06 general requirement, Q07 contemporary witness, Q52 f106r initials, Q54 other word cuts | Bench requirements quantified for pen questions; decoy-freedom impossible for any finite statistic set; no contemporary witness in the record; the okain/akain contest remains image-bound |
| 16 | Q08 line-final power, Q09 restart criterion, Q12 reserved space, Q18 space above first line, Q20 circle presence | Line-final window underpowered; only held-out frozen predictions count as a restart; no tall-letter registration; the p f choice follows the previous paragraph's moving end (OR 3.6); circle-presence association closed non-selectively |
| 17 | Q21 zodiac numerals, Q25 figure vocabulary, Q26 designation pairs, Q30 assembly test, Q31 ee/dy, Q33 line-end reading | No numeral dose link; vocabulary not identifiable from label data; assembly detector only for same-topology moderate noise; the ee/dy association is real and form-specific; no sign-value rule can be built |
| 18 | Q34 inflections, Q35 stroke grouping, Q36 S127 family, Q37 known values, Q39 length vs repetition, Q40 marks | No independently verifiable inflection grouping; stroke grouping not decidable; within-word rearrangement refuted; ~half the alphabet must be known externally before verification works; Hebrew affinity length-dominated; mark mechanism negative |
| 19 | Q42 Hebrew entry, Q43 lengths-only, Q44 calendar, Q45 independent reading, Q46 restart conditions, Q47 restart audit | Hebrew 2016 entry is a one-letter correction; lengths-only leads cannot become readings; f103r calendar has a 1/19 power ceiling; restart conditions reduce to an external-information gate |
| 20 | Q49 reopening gate, Q50 okchdy, Q53 message-or-generator (Italian), Q56 free paths, Q58 content without order, Q59 colour/size | Reopening gate closed as a criterion; okchdy blocked; Italian matched control reaches 51.5% vs 80% power (not a model-size problem); written order wins over free paths; message-free generators match F4 but not F7; no colour/size link |
| 21 | Q60 labels, Q61 zodiac, Q62 fabrication, Q63 segmentation, Q64 resource scaling, Q69 decisive progress | No label-object link beyond style; zodiac clause A negative, stance data-blocked; no-message gesture chain does not converge; spaces well determined but signs/abbreviations not identifiable; resource scaling plateaus at 6.2% token accuracy; no rule family has produced a candidate reading |

## 9. Files

- `DECISION_MATRIX_FINAL.md` - this document (final matrix, constraints, surprising facts, non-findings, decision rules).
- `REPORT.md` - short summary with the French abstract.
- `data/digest_all.md`, `data/digest2.md`, `data/digest_selected.md`, `data/digest_outcomes.md` - extraction logs used to read all 116 reports compactly (not evidence themselves).

No new statistic was computed for F1. Every number above is quoted from a wave report; where two waves give slightly different values for the same quantity (different token filters or samples), both are cited or the more conservative one is used.
