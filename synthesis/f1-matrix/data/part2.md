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
