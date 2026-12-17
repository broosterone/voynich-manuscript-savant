
======================================================
FILE: wave1/a1-anchors/REPORT.md

======================================================
FILE: wave1/d1-imaging/REPORT.md

======================================================
FILE: wave1/e2-lit/REPORT.md

======================================================
FILE: wave3/a2-kircher/REPORT.md

======================================================
FILE: wave4/a4-people/REPORT.md

======================================================
FILE: wave4/d3-page-order/REPORT.md

======================================================
FILE: wave5/a5-archive-packets/REPORT.md

======================================================
FILE: wave5/d5-pen-pilot/REPORT.md

======================================================
FILE: wave6/x2-ink-bound/REPORT.md

======================================================
FILE: wave6/x3-pause/REPORT.md

En reprenant le modele a deux compartiments de voynich-research (p = 1/3, lambda = ln2/5 s-1), une pause de 5 s sans ajout d'encre predit un excedent de depot (maximum 15,6 nL cumules a 35 mm) puis un deficit local (minimum -0,40 nL par tranche de 5 mm), l'excedent cumule valant encore 11,4 nL a 100 mm. Ce renversement n'est pas propre a la pause : un trempage qui equilibre les compartiments sans ajouter d'encre l'accentue (22,9 nL a 100 mm). Avec le bruit de noirceur du pilote D5 (ecart robuste 0,082 sur une profondeur mediane de 0,3926), un classifieur preinscrit separe les deux histoires sous bruit independant et bec equilibre : erreur equilibree 0,2 % a sigma = 0,05 et 6,0 % a 0,082 pour le plus petit trempage. La fenetre tardive qui porte l'inversion est au niveau du hasard (AUC <= 0,68). Si le trempage ne remplit que le bec, l'erreur reste de 50 % jusqu'a 22 % de la famille. **Verdict : l'inversion elle-meme n'est pas identifiable ; la separation des deux histoires n'est possible que sous conditions, selon le modele de trempage, la duree de pause et le type de bruit.**

## 8. Identifiability verdict

1. **The inversion is not identifiable.** It is shared by pauses and by small dips
   (section 4.2), and the late-window signal is below the noise (AUC <= 0.68). Nothing
   in this work supports reading "surplus then deficit" as evidence of a pause, or its
   absence as evidence of a refill.
2. **The two histories are separable only conditionally.** Under the pre-registered
   primary assumptions (equilibrated dip, iid additive noise, known pause duration) the
   pre-registered verdict is *identifiable* at D5 central noise (BER <= 0.2%) and
   *partially identifiable* at the pessimistic bound (BER 6% for the smallest dip).
3. The separation collapses (BER 0.27-0.50) if the dip fills only the tip, if pause
   duration is unknown and long at pessimistic noise (11% false refills), if noise is
   strongly multiplicative, or if there is no pre-event segment.

The honest one-line answer: **the deposit profile alone does not identify the

======================================================
FILE: wave8/a6-other-voynich/REPORT.md

======================================================
FILE: wave8/d7-f116v-retry/REPORT.md
## Cautious verdict

- **Supported.** (a) `oror sheey` is the only Voynich-script segment on
  f116v (2 words, 9 glyph slots); everything else is Latin-script
  "Michitonese" (104 glyph slots). (b) On L3 the skeleton `so nim ... mich o`
  is the best-supported reading of the Latin-script words: `so` and `nim`
  each have four supporting readings and `mich`/`o` three to five. (c) The
  Latin word `valde` (Guy) is lexically attested, and `valsch` (ZL) is an
  attested Middle Low German/Dutch word.
- **Not supported.** No complete reading of any line is supported as a whole.
  For L0 and L2 no alternative has independent support: their apparent
  agreements are Stolfi plus the Ninja wiki, which reproduces Stolfi. For L1,
  `michiton oladabas multos ... portas` is the most repeated reading, but its
  two supports are Newbold and a wiki that lists Newbold; `nuchiton` has the
  same weakness against Stolfi. Neither is established.

======================================================
FILE: wave10/q24-all-cuts/REPORT.md

======================================================
FILE: wave11/q27-candidate-rows/REPORT.md
## 6. Answer to Q27

There is no available internal criterion that chooses the right row. Under the table's own
law the MAP row is the Bayes-optimal single choice (Part B) and is well calibrated, but this
optimality is only as good as the table's prior, and against the one independent reading
available (ZL spaces) the MAP row is not better - it is *worse* than picking a candidate row
at random when several rows compete (Part C). The candidate set is nearly always rich
enough to contain a row whose boundary matches the external reading (96%), so the problem
is not coverage but selection. Attestation and split-first do not help (Parts B, C).

The only mechanism that measurably improves row recovery is recurrence across forms that
share a row (+7 points, Part D), but it requires knowing the grouping in advance: it is a
useful test *if* a concept-based grouping can be established independently, not a way to
establish it. For now the honest output for an ambiguous form is the full row posterior
with an abstention when it is flat, and the statement that any single row is unverified.

======================================================
FILE: wave11/th80-pen-threshold/REPORT.md

======================================================
FILE: wave12/q22-repeated-dose/REPORT.md

======================================================
FILE: wave13/q13-contact-indices/REPORT.md

======================================================
FILE: wave13/q14-stacking-marks/REPORT.md

Question : les marques au bord renseignent-elles sur l'empilement au moment de la
numérotation, et un dessin qui traverse le pli du parchemin peut-il indiquer des pages
travaillees cote a cote ? Source : etude 149 du depot Codex, docs/PISTES.md.
Donnees : collation de Layfield & Davis 2026, manifeste IIIF de Yale, transcriptions
ZL/IT/GC, tables numeriques de l'etude 149.
Methode : modele combinatoire des contacts de pages dans un cahier (familles "livre" et
"tas"), catalogue des plis avec tests de symetrie (lignes, longueur moyenne) pre-enregistres,
audit numerique de l'etude 149.
Resultats : aucune disposition en livre ne produit le contact 24v-23v ; un empilement en
tas le produit dans 1/8 des cas (exactement autant pour 8v-7v, mesure a 10 px et rejete) ;
les cinq traversements de pli cites par l'article sont tous du meme cote (F1, interieur vers

======================================================
FILE: wave13/q15-quire-strokes/REPORT.md

**Question.** Les petits traits vus sous les marques des cahiers 1 et 3 appartiennent-ils a la page qui porte la marque, ou a une feuille visible en dessous ? **Source.** Etude 148 du depot alxbouchard/voynich-research (PISTES.md, apres l'etude 148). **Donnees.** Sept vues IIIF natives de Yale (MS 408) : d02/d03 (marque 1), d07/d08 (marque 3), d05/d06 (controle positif connu), d04. **Methode.** Reimplementation de l'enregistrement par transformation de similitude de l'etude 148 (hautes frequences, correlation de Pearson, fenetre d'ajustement puis fenetre de controle conservee), avec pre-enregistrement et controles. **Resultats.** La methode reproduit le controle publie (0,954 contre 0,962). Pour la marque 3, la correspondance geometrique est etablie (ajustement 0,992, controle 0,929, decalages <= -0,015) : le point et le trait sont partages par les vues f23v et f24v. Pour la marque 1, le resultat est partiel (ajustement 0,841 < 0,90 ; controle 0,935) ; une recherche exploratoire retrouve les deux traits avec 0,97 et 0,96 sous une translation coherente. Le controle negatif echoue (controle -0,08). Aucune repetition de type reclame n'apparait dans les transcriptions. **Limites.** Inspection non visuelle ; la couche physique exacte reste ambigue. **Prochain test.** Photos en lumiere rasante avec feuilles soulevees une a une.


======================================================
FILE: wave13/q16-reclame-pair/REPORT.md

======================================================
FILE: wave14/q29-descender-controls/REPORT.md

======================================================
FILE: wave14/q32/REPORT.md

======================================================
FILE: wave14/q48/REPORT.md

======================================================
FILE: wave14/q51/REPORT.md

======================================================
FILE: wave15/q06-general-requirement/REPORT.md
## Answer to Q06

**What is established.** (i) C2 in its literal form cannot be satisfied by any rule:
a decoy that preserves the connections a rule uses is scored identically, and we
measured this for seven statistics over six decoy classes - every statistic is blind
to at least two classes, h2 to all six, and a bijective renaming is refused by none.
(ii) The f70v1.12 tie is closed by algebra: any weighting is invariant, with the
certificate's exact fractions and zero weighted difference on 100 000 sampled
weightings. (iii) C1 is a design property, already required by the repo's template and
practised in our waves (87% pre-registered). (iv) The direction rule of study 159 is
the worked example: it passes C1, fails C2 (1 000/1 000 decoys accepted; 2^433.7
boundary-identical texts in our own corpus count), and is only rescued by the images.

**What is missing.** The only information that can break such ties is external to the
text:

======================================================
FILE: wave15/q07-contemporary-witness/REPORT.md

======================================================
FILE: wave15/q54/REPORT.md

======================================================
FILE: wave16/q08/REPORT.md
## 5. Verdict on Q08

**Not closed positively; closed as a track.** The pre-registered rule applies: T3 does not
exclude w = 1.25 (bounds 1.29-1.32) and T4 needs k >= 2 (2.6-2.8). The result is sharper
than a generic "underpowered": the excluded region (w > ~1.3) and the 80%-power region
(w > ~1.4-1.5) barely overlap, so the whole remaining window w in (1, 1.3] is invisible to
this test. Exact agreement with S155 rules out implementation error as the cause.

**Exactly what is missing:** 2-3 times more text with the same scribal conventions (a
second comparable manuscript), or an external prediction that fixes the rule in advance.
Neither can be obtained from this manuscript.

**Why no further progress from text alone:** the only remaining moves would be a new
statistic, another final length, another split or another page selection on the same
pages - precisely what the S155 stop rule forbids. Our power analysis shows that any such

======================================================
FILE: wave16/q09/REPORT.md
## Answer to Q09

**The two options are not equivalent alternatives; the second dominates the first.**

1. B implies A on its predicted elements: a frozen rule that predicts hidden elements
   produces a demonstrated alignment of its output on held-out material. A does not imply
   B: an alignment can be exhibited in-sample by fitting the mapping to the data - as our
   nulls show, with 100 % success and with the same score on a shuffled text as on the real
   one.
2. A "demonstrated alignment" is therefore decisive only at the L3 level, i.e. when it is
   already a special case of B. At L2 it is valid evidence of association but not a
   restart criterion, because it predicts nothing new; at L1 it is vacuous.
3. The information that would justify a restart is thus: **a pre-registered set of
   held-out predictions made by a frozen rule, passing a binomial threshold (table
   above), with decoy rejection and abstention**. A datable gloss with the same property

======================================================
FILE: wave16/q12/REPORT.md

======================================================
FILE: wave16/q20/REPORT.md
## Verdict on Q20

- **Circle-presence association: CLOSED.** Independently of the Codex study,
  and with a different extraction, the AT table survives in 84.6 % of all sign
  reallocations - no better than an arbitrary table of the same sizes (median
  93.2 %) - and the exclusive version is impossible. The T_fle role is filled
  by `oteos`, a word present in 9/10 signs. The association carries essentially
  no information about sign meaning. Reopening would require what the source
  study itself names: an **external constraint on the function and placement**
  of the text (a documented correspondence that predicts positions or
  contexts, not mere presence), or a passage whose content is independently
  known.
- **Line-level hand verification: NOT CLOSED from text.** Text lines do carry
  hand-linked signal in this corpus (0.675 vs 0.326 within a language), but the
  specific question - attributing lines of one folio to different hands - is

======================================================
FILE: wave17/q21-retry/REPORT.md

======================================================
FILE: wave17/q25/REPORT.md
## Verdict on Q25

**f41v clause: closed as non-blocking.** The audit shows that keeping f41v
pending is correct but that no rating of f41v can bring study 138 to its
pre-registered minima: the missing item is at least three more subdivided-
leaf faces with readable tops, not f41v's top. A fresh blinded rating is the
only way to score f41v itself and must be pre-registered separately.

**Vocabulary clause: not identifiable with the current label data; Q25
stays open.** The strongest tests on the full label inventory show no
association, and the power analysis bounds what could have been seen. What
is missing, precisely: (i) repeated label forms attached to repeated
instances of the same figure type - the 719 labels are 622 distinct texts,
48 star labels are 48 words, 18 container labels are all different; (ii)
pages where star or zodiac labels co-occur with another figure category, to

======================================================
FILE: wave17/q26/REPORT.md

======================================================
FILE: wave17/q30/REPORT.md
## Answer to Q30

Under the pre-registered rule, Q30 is answered **affirmatively for one class**:
the method does evaluate a more complex program than the pure splice when that
program keeps the same topology with moderate noise (SPLICE-EDIT20, 20/20).

For the control programs that motivated the question, Q30 is **not closed**:
none of TIMM, SCHWARTZ or LFCUT is recognised, and the structural variants
(FARPAIR, TWOLINE, WHOLEWORD) are not either. Exactly what is missing:

1. the authors' real Timm Java program in our harness (we used the wave-2
   caricature; study 133 already reports 2/50 for the real one);
2. a generator with the same two-source footprint but non-character units,
   rejections, recursion and enough exact surviving fragments - that is the
   untested part of "more complex programs";

======================================================
FILE: wave17/q33/REPORT.md
## Verdict on Q33

**Q33 is not closed by the data.** By the source's own criterion a closure needs a
candidate rule that (a) was fixed before new passages, (b) says where to expect K,
(c) treats line ends, (d) predicts grammatical forms in an independent passage
without choosing the sound from the meaning. No such rule exists, and none can be
built from text statistics alone: the manuscript still has no sign value.

What the data now establish about the prerequisites:

1. **R1 is a genuine, non-trivial obligation.** The line-end register is real,
   replicates in IT, and is not a paragraph-end artefact (C1) nor packing mechanics
   (H1). It is not explained by truncation (C3), and line-final `am` is mostly the
   same vocabulary as interior `am` (C2). A rule must therefore specify a
   *position-conditioned reading of the same signs*, not a separate line-end

======================================================
FILE: wave18/q35/REPORT.md
## T5 - Sensitivity of the 128 conclusion to grouping

From study 128's own table (equal-choice model, at most two signs per value):
Reddy B 43 faces: grouped 26; IT grouped P0: 26; ZL grouped P0: 28; IT
character-by-character P0: 20; ZL character-by-character P0: **22**. The
headline "22 values with at most two equiprobable signs per value fails" is
established on Reddy (26) and survives grouping there; on ZL the ungrouped
reading needs exactly 22, the excluded number. Their conclusion is thus
grouping-dependent in exactly the way Q35 says, and they say so themselves.

## Verdict

**Q35 cannot be closed positively from text alone; the text-only part closes
negatively.**

- (a) Escape clauses. *Position*: established as real - the realization of the
  c-family, sh and ee/eee depends on position (p < 1e-4), ii/iii does not.
  *Neighbouring value* and *abbreviation convention*: not decidable from text
  alone, because both presuppose a reading (what a sign is worth, what a word
  abbreviates); no word has a verified meaning. This is not a lack of data but
  a lack of a key.
- (b) Stroke grouping. No text-only statistic can justify it independently:
  (i) for composites whose continuation is forced (`ct`->h 100% in ZL, cp, cf),
  atomic and split representations generate identical strings - observational
  equivalence; (ii) model selection over segmentations is not specific (the

======================================================
FILE: wave18/q40/REPORT.md
## Answer to Q40

- **Trace on the lines (clause 1): fails for every sign.** No sign is present in
  every 8-window; the best needs 297 (ZL) / 289 (IT) extra marks, and its
  coverage is no better than chance given its frequency. The literal fixed-mark
  mechanism is refuted, and no periodic mark signal is detected.
- **Reserved elements (clause 2): nothing to restore.** The reserved-sign set
  is essentially empty (3 signs in ZL, 0 in IT), and it explains 0.12% of
  interior signs. The mechanism's own rates (25.6-40.2%) are two orders of
  magnitude away.
- **Frequency resemblance alone (clause 3): demonstrated insufficient.** A
  frequency-exact decoy destroys the trace; conversely, a text with the same
  frequencies can pass or fail T1 depending only on placement.

**Verdict: Q40 is closed negatively for the round-15 mark mechanism, and its

======================================================
FILE: wave19/q43/REPORT.md
## Verdict

**Q43 is CLOSED as a methodological principle, with a stronger conclusion than S115's own.**

1. The one length-only candidate in the whole manuscript is not statistically special
   (p = 0.11-1.0 against a within-notice null; in the S115 scan the null mean is 0.1-0.3
   matches against 1 observed, and across all variants 0-3.6).
2. Even granting it, no reading exists: over all 1,024 per-line orientation conventions and
   all length-matching segmentations, at least 10 repeated forms must read two different
   Latin words in both transcriptions; zero conventions avoid it.
3. The match itself is convention-dependent in ZL (1 of 8 comma vectors) and evaporates at
   12 lines (0 of 128).

What is missing, and why no further progress is possible from text alone: to turn a
length-only lead into a reading one must fix, independently of the data, which word a

======================================================
FILE: wave19/q44/REPORT.md
## 6. What this establishes

1. **Equivalence theorem (E0).** On 19 positions with 7 marks, the Metonic intercalary set and the
   maximally-even spacing set are the same 19 vectors. "Intercalary cycle" and "regular spacing" are
   not two geometric predictions but two *mechanisms* for choosing one phase out of 19.
2. **A power ceiling.** Any test that leaves the phase free is a test over 19 equally likely
   rotations; its smallest possible p-value is 1/19 = 0.0526 > 0.05. No single-page positional test -
   ours or anyone's - can close Q44 at the 5 % level. This is arithmetic, not an empirical accident.
3. **Every available external anchor is null.** Writing order (p = 0.47), physical spacing (rank 9/19),
   line spacing (rank 13/19), star shape (p = 0.15), paragraph length (p = 0.34), word count
   (p = 0.43). The only successful anchor would have to fix the phase a priori, and none does.
4. **Cross-page continuation is rejected** (144/98 errors against 32 for alternation; 17/22 pages
   alternate exactly). A calendar shared by the quire's star rows does not exist.


======================================================
FILE: wave19/q45/REPORT.md

======================================================
FILE: wave19/q46/REPORT.md
## Answer to Q46

**Can Q46 be closed from the data? Not positively; yes as a criterion.** The three S101 conditions are one gate with six requirements (G1-G6, Part A). Each supplies G1 in a different way, and G1 is the requirement no Voynich statistic can supply:

1. **Externally identified illustrated model** - needs art-historical identification on the images and comparative manuscript corpora. Our side has only the Yale IIIF manifest and label statistics without a verified vocabulary (B2/B3/B4); the Codex S90 proposals failed 64/64. Missing: the model itself, plus a prediction of hidden details.
2. **Datable aligned gloss** - needs a dated document with an established hand. Q09 proved that naive alignment is vacuous (L1 passes on unrelated text in 100 % of replicates) and that only held-out prediction with a frozen mapping (L3) counts; the documentary chain (A1-A4) contains no gloss, bilingual or key, and Q37 established that no letter of known value exists. Missing: the datable gloss.
3. **Reader that recovers hidden keys and abstains on adversarial witnesses** - the only condition with a text-testable half. Recovery: negative everywhere (C2 0.228 char / 0.035 token against 0.80 / 0.60; Q54 powerless; Codex S127 fails its minima; Q37 needs known values for more than half the signs). Abstention: this wave's battery shows the L3 gate abstains correctly on five fake witnesses (0-5 %) while detecting a substitution control in 95 %; it also shows that even a true Naibbe key is not detected (0/100), so the gate class is too weak for the cipher family the manuscript plausibly has.

**What we established instead.** (i) The equivalence of the three conditions and the exact gate G1-G6. (ii) A pre-registered, reproducible abstention battery: the abstention requirement is satisfiable and satisfied by a calibrated held-out gate, and raw held-out match percentages are shown to be non-evidence (76.7 % on a true key with a non-significant p). (iii) The full negative audit of the recovery requirement across both projects.

**Why no further progress is possible from text alone.** G1 requires information independent of the target text. Every text-internal statistic is a function of the same signs, and Q06 proved with exact decoy constructions that for any finite feature set there is a text preserving it - more pages, thresholds or weights cannot break the tie. The manuscript supplies no known keys, no dated gloss and no externally identified model, and neither transcript nor statistic can manufacture them.

**Status.** Q46 moves from *partial* to *addressed as a criterion*: the gate is defined and operationalized, the abstention clause is tested and passes for the gate class, the recovery clause stays negative, and the remaining branch is external by definition (like Q09 and Q06).


======================================================
FILE: wave19/q47/REPORT.md
## 6. Verdict

Q47 is **closed negatively for the current record**: C1, C2 and C3 are all NOT MET, none is
UNDECIDABLE, and each missing piece is named above. The S89 stop remains justified. A
restart would require one of the three conditions to turn MET, which cannot happen through
further analysis of the Voynich text alone.


======================================================
FILE: wave20/q49/REPORT.md
## Verdict

**Q49 is CLOSED as a decision criterion** (the status of Q46 and Q47, "addressed as a
criterion"):

1. The three conditions form a well-defined, minimal gate: the three are pairwise
   independent (A2), and the 12 Dec and 15 Dec formulations are the same gate (A1).
2. On the current record, none of the three leads stopped on 12 Dec satisfies it: all three
   fail R1 and R2, L2 also fails R3. The gate keeps them stopped, and the positive and
   negative controls behave as required (A4).
3. **What is missing, and why no further progress is possible from text alone.** R1 excludes
   by definition any reanalysis of the same pages, which is all a text-only study can produce:
   the missing pieces are a third admissible occurrence (L1), a dense-signal or otherwise
   more sensitive junction design (L2), and a specialist reading or another photograph (L3).
   R3 can only be satisfied where a positive control of the relevant effect class exists - for

======================================================
FILE: wave20/q50/REPORT.md
## Answer to Q50

**What is missing.** A third occurrence of `okchdy` (or of the family
`o·X·ch·d·y`) that is simultaneously: a real label next to a drawing,
read the same way by a second transcription, localized on the scan, and
in a drawing register where "conduit / opening" has a defined
counterfactual. The manuscript contains none. The only extra label
occurrences are two `L0` labels of the Rosette foldout, which fail the
type criterion, have no IT counterpart (IT omits the whole page) and no
verified position.

**What we established instead.** (1) The complete inventory: `okchdy`
is mostly running-text vocabulary (23 of 27 ZL tokens are outside L
loci); exactly two occurrences are simple Ln/Lt labels, and they are
the two known windows. (2) The family `o·X·ch·d·y` has exactly four

======================================================
FILE: wave20/q59/REPORT.md
## Verdict

**Q59 is closed for the two named traits: no link found.** With the same method and sample as the Codex blue/red study, neither the green share nor the drawing size of a herbal page is announced by a word, a word start or a word end beyond chance: no p reaches 0.025 in both permutation families in ZL in any of the six tests, all global gains are negative, and the IT top units/words differ from ZL. The exact replication of the original blue/red results validates the pipeline. The result does not extend to root, leaf or flower *shapes*, which need judgement on the image, nor to the meaning of any word. A link weaker than the power table would still be invisible.


======================================================
FILE: wave21/q60/REPORT.md
## What this establishes

1. Two structurally different designs - a pairwise similarity U-statistic and a
   held-out predictive test - over the full qualifier taxonomy find **no label-object
   link beyond page style**, matching the Codex study and our b3/b4.
2. The absolute predictive signal in D2 is section style, not object identity: the
   null distribution is centred on the observed value.
3. The negatives are informative up to moderate effect sizes: a planted vocabulary
   of the strength used in P1 is detected 89-100% of the time.
4. The one suggestive direction (nymph/tube prefix similarity) is weak: it needs a
   new design on new data before it could mean anything.


======================================================
FILE: wave21/q61/REPORT.md
## 6. Verdict on Q61

- **Clause A (label form vs ring): closed, negative.** No form-unit link in two transcriptions; the sole ring-linked feature is label length, which text cannot attribute to content or layout. The Codex conclusion replicates.
- **Clause B (figure stance): remains open and cannot be closed from text alone.** Stance is a drawing property; the gap is data (images, independent readers, mixed pages), not method.

Proposed status in the map: keep Q61 "partial", with clause A answered and clause B explicitly data-blocked.

