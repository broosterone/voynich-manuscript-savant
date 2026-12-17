# REPORT - Q49: the reopening gate for stopped leads

Workstream Q49, wave 20, 2026-12-17. Folder: wave20/q49/.
Pre-registration: PRE-REGISTRATION.md, written before the numbers below were computed.
No word of Beinecke MS 408 is assigned a meaning.

## Question

Q49 of the open-questions map (wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md):

> Reopening framework after 12 Dec: a new proof, a distinct prediction, and a method
> that recovers positive controls are required before reviving a stopped lead.

Source: docs/PISTES.md, "Bilan précédent", which points to
research/2026-12-12-unites-de-lecture/BILAN_FINAL.md. The repo state is *stopped* and our
status was *partial* (wave7/e4-decisive: "E4 embodies the design principle; no new proof on
the manuscript"). Q49 is not a question about the manuscript but about the criterion the
project uses to restart a stopped lead. A later formulation of the same policy is the
"Condition de reprise" of PISTES.md, pointing to
research/2026-12-15-deux-couronnes/DECISIONS.md (three decision questions). Since the two
documents are three days apart, the first question is whether they say the same thing.

## Sources read

From alxbouchard/voynich-research (main, fetched 2026-12-17; hashes in Files):

- docs/PISTES.md - Q49 entry, "Condition de reprise", the decision paragraphs.
- research/2026-12-12-unites-de-lecture/BILAN_FINAL.md - the 12 Dec bilan and its stop rule.
- research/2026-12-15-deux-couronnes/DECISIONS.md - the three decision questions.
- The three stopped leads of the Bilan: images/LIMITE_JONCTION.md, images/MULTIPLES.md,
  images/VOISINAGE.md, lectures/RAPPORT.md, lectures/ESSAI.md.

Ours: wave7/e4-decisive/REPORT.md and DECISIVE_TESTS.md; wave19/q46 and wave19/q47 (restart
audits on the S101 and S89 stops, used as context only).

## Method

The three conditions were first made operational (definitions below), then four analyses were
run, all fixed in PRE-REGISTRATION.md:

- **A1** exact-substring coverage of R1, R2, R3 in the three policy documents;
- **A2** one toy witness per pattern "two conditions met, one not", with exact binomial
  probabilities, to test that no condition implies another;
- **A3** exact Clopper-Pearson bounds on the junction-test calibration points published in
  LIMITE_JONCTION.md (Espaces lead);
- **A4** a coded ledger of the three leads plus a positive and a negative control, with the
  gate verdict computed from the codes;
- **A5** exploratory coding of the 46 bold decision paragraphs of PISTES.md (manual coding as
  criterion, keyword pass as the automated method whose agreement is measured).

**The gate.** For a proposal to reopen a stopped lead, with target H and best competitor H':

| Condition | Requirement |
|---|---|
| **R1** new proof | a documented fact F, checkable independently of H, not used at stop time, and **not a function of the same data D**: no new window, threshold, permutation, convention or subset of D; F bears on H |
| **R2** distinct prediction | before computing: H and at least H', a statistic and an event, a decision rule and an abstention zone, predicted outcomes differing by at least the design's minimum detectable effect |
| **R3** method recovers positive controls | a known-answer positive control of the same effect class, independent of the pages used to build the method, with lower 95 % power bound >= 0.8 at alpha = 0.05, plus a negative control the method rejects; if the control fails, abstain |

The gate reopens iff R1 and R2 and R3; otherwise it stays stopped.

## Results

### 1. The 12 Dec and 15 Dec formulations are one gate (A1)

Every exact phrase was found in every document (A1 in data/q49_out.json):

| Document | R1 | R2 | R3 |
|---|---|---|---|
| PISTES.md (12-16 Dec) | "preuve nouvelle" | "prédiction distincte" | "contrôles positifs" |
| BILAN_FINAL.md (12 Dec) | "mêmes pages", "passage parallèle authentifié" | "prédiction différente", "prédit un passage entier sans retouche" | "contrôle positif" |
| DECISIONS.md (15 Dec) | "fait nouveau", "mêmes pages", "indépendance" | "concurrentes" | "contrôle positif" |

The mapping is one-to-one: DECISIONS question 2 is R2; question 3 is R3 plus R1
(independence of the observations); the "already-discarded lead" rule ("nommer le fait
nouveau... une autre fenêtre ou un autre seuil sur les mêmes pages ne suffit pas") is R1; the
Bilan's three stop reasons are R2+R3 (its reason 1), R1 (its reason 2, same pages reused),
and R1+R2 (its reason 3, no anchor imposes a meaning). The framework has not changed between
12 and 15 December; it has only been rewritten.

### 2. The three conditions are independent (A2)

Each witness realizes one pattern with exact probabilities (src/q49.py, A2 in the JSON):

| Witness | R1 | R2 | R3 | Exact numbers |
|---|---|---|---|---|
| W1: correct design, sign-flipped implementation | MET | MET | **NOT MET** | n = 23, design threshold 16, alpha = 0.047, design power 0.928; buggy threshold 7, control power 3.7e-7 |
| W2: calibrated instrument, empty contrast | MET | **NOT MET** | MET | n = 20, threshold 15, control power 0.804, separation exactly 0 |
| W3: post-hoc event after seeing x = 17 | **NOT MET** | MET | MET | likelihood ratio 188.9, detector control power 0.804 |

No condition implies another: R2 without R3 is a design whose implementation fails its
control; R3 without R2 is a working instrument applied to a contrast where both hypotheses
predict the same distribution; R1 without the others is a post-hoc event that separates
perfectly in sample. Removing any one condition from the gate would admit one of these three
proposals, so the gate is minimal.

### 3. The junction test meets R3 only for a dense signal (A3)

From the published calibration of LIMITE_JONCTION.md (229 matched interruptions, exact
Clopper-Pearson 95 % intervals):

| Calibration | Rate | 95 % CI | R3 (lower bound >= 0.8) |
|---|---|---|---|
| 1 interruption in 10 is a true cut | 16/500 = 0.032 | [0.018, 0.051] | **NOT MET** |
| 1 in 2 is a true cut | 441/500 = 0.882 | [0.850, 0.909] | MET |
| Macer words recovered at the two-notice threshold | 2325/3393 = 0.685 | [0.669, 0.701] | **NOT MET** |
| ordinary-space junctions giving an attested word (false positive) | 3/3606 = 0.0008 | [0.0002, 0.0024] | - |

The method is specific and it does recover a dense planted signal. At the sparse rate an
"occasional cut" hypothesis would have, it is powerless. Since only the two injection points
are published, the minimum detectable cut rate is bracketed strictly between 10 % and 50 %:
no model-free value inside the bracket can be claimed. Any reopening of the Espaces lead that
predicts occasional cuts below 10 % is therefore not testable with this method, whatever the
result.

### 4. The gate on the record (A4)

Codes and quotes are in data/cases.json; the verdict is computed from the codes.

| Case | R1 | R2 | R3 | Verdict |
|---|---|---|---|---|
| L1 Dessins et inscriptions | NOT MET | NOT MET | MET | STAY STOPPED |
| L2 Espaces | NOT MET | NOT MET | NOT MET | STAY STOPPED |
| L3 Lecture | NOT MET | NOT MET | MET | STAY STOPPED |
| P1 positive control: post-S101 reopen | MET | MET | MET | **REOPEN** |
| N1 negative control: ring order after 158-160 | NOT MET | NOT MET | NOT MET | STAY STOPPED |

- **L1**: the ranking method has a working positive control (16 balanced artificial cases
  recovered; 2/256 reassignments equal it; identical-legend negative control scores 0.5), but
  only one motif was evaluable on real data (35/192 reassignments at least as high), and a
  third admissible occurrence of okchdy does not exist in the 60 windows. Missing: new data,
  not a new statistic.
- **L2**: the junction test is powerless at sparse rates (A3), and the multiple-stem
  inventory is the repo's own example of post-hoc stops ("Toutes ces recherches ont été
  choisies après observation. Aucune n'établit une frontière de mot", MULTIPLES.md).
- **L3**: two masked readers reached 20 agreements and 2 abstentions on 22 witnesses, so R3
  is met, but the announced criterion abstains on f106r.45 and no key states exceptions and
  predicts a passage. Missing: a specialist reading with criteria fixed in advance, or
  another photograph (LECTURES_RAPPORT.md), and a key that predicts before adjusting.
- **P1**: the only explicit reopen in PISTES.md was driven by historical witnesses, with
  predictions on drawings and encoded doubles. R3 is coded from controls documented in the
  reopened program (constructed Lapidario example, ranking control) - a retrospective
  coding, see Limitations.
- **N1**: the 75 % local ring preference dissolves against same-connection decoys and a swap
  preserving the four neighbour distances; it also appears in message-free fabricated
  sequences. All three conditions fail, and the gate keeps it stopped.

### 5. How the repo's decisions name the conditions (A5, exploratory)

The 46 bold decision paragraphs of PISTES.md were coded manually (data/manual_coding.csv):
R1 is named in 18, R2 in 22, R3 in 20, and 6 state no continuation condition at all. The
categories co-occur (many paragraphs name two or three). A keyword pass, meant as the
automated version of the same coding, agrees with the manual coding on only 78 %, 78 % and
72 % of the paragraphs for R1, R2, R3 and undercounts every category (8, 14, 15). It is
rejected as a method; the manual counts remain descriptive and subjective. Qualitatively,
the repo's decision practice does use all three conditions, not only the 12 Dec text.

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
   the junction test it does not below a 10 % cut rate. R2 is the only condition that text
   analysis can still improve, and it is not satisfied by any of the three leads. The
   framework therefore answers Q49 completely as a criterion, and the remaining work is
   external by construction: new observations, not new statistics on the same pages. This
   matches E4's conclusion (external witnesses, control corpora and mechanism challenges are
   the bottleneck) and Q47's (restart conditions reduce to one external-information gate).

## Limitations

- The A4 codes are judgments with quoted evidence; another coder could differ, most plausibly
  on L1's R2 (a designed but underpowered prediction) and on P1's R3.
- P1's R3 is retrospective: the controls come from the studies the reopen enabled, not from
  the reopen decision itself. Without it the positive control would be UNDECIDABLE, not
  REOPEN.
- The 0.8 power threshold is a convention (the one E4 uses); the repo fixes no number. The
  junction bracket (10 %, 50 %) is exact but wide: no MDE inside it follows from two points.
- The Macer recovery is word-level while the injection powers are series-level; they are
  reported separately and not compared.
- A5's manual coding is one coder's reading of 46 long paragraphs; the keyword control shows
  only that a simple automated proxy is inadequate, not that the manual codes are right.

## Résumé en français

La question Q49 demande à quelles conditions une piste arrêtée peut être rouverte : preuve
nouvelle, prédiction distincte, méthode qui retrouve les contrôles positifs. Nous montrons
d'abord que cette formulation du 12 décembre et les trois questions de décision du
15 décembre sont une seule et même porte à trois conditions (R1, R2, R3). Ces trois
conditions sont indépendantes : pour chacune, un exemple calculé exactement satisfait les
deux autres et échoue à la troisième. Appliquée au dossier : les trois pistes arrêtées le
12 décembre restent fermées (aucune ne satisfait R1 et R2 ; pour les espaces, le test de
jonction n'a que 3,2 % de puissance à 10 % de coupures vraies contre 88 % à 50 %, donc R3
échoue aussi) ; le seul cas de reprise réelle du dépôt (après l'étude 101, sur témoins
historiques) passe la porte, et une réanalyse des anneaux la manque. Ce qui manque n'est plus
du texte : une troisième occurrence, un témoin de puissance ou une lecture externe. Rien de
plus ne peut être établi par le texte seul.

## Reproduction

    cd wave20/q49
    python3 src/q49.py      # runs A1-A5, writes data/q49_out.json

Inputs: the fetched repo documents in src/ (hashes below), data/cases.json (coded ledger),
data/manual_coding.csv (A5). Python 3, standard library only.

## Files

| file | role | sha256 (first 16) |
|---|---|---|
| PRE-REGISTRATION.md | rules fixed before results | 1fec862412db119a |
| src/q49.py | all code (A1-A5) | fd2aa4810142cf3b |
| data/cases.json | coded gate ledger | f013b392f1fe1618 |
| data/manual_coding.csv | A5 manual codes for 46 paragraphs | 507d3945fe4a91a6 |
| data/q49_out.json | all computed numbers | 1a2be92ed414d8e9 |
| src/PISTES.md | fetched policy document | 30f5064afbd9bd51 |
| src/BILAN_FINAL.md | fetched 12 Dec bilan | 5a7cfe229f304e90 |
| src/DECISIONS.md | fetched 15 Dec decision questions | f0c11a1a3d495739 |
| src/LIMITE_JONCTION.md | junction calibration | c878967bd2b838bf |
| src/MULTIPLES.md | multiple-stem inventory | 59f0fbed762c1dda |
| src/VOISINAGE.md | drawings-inscriptions windows | 641486b7d65ba63c |
| src/LECTURES_RAPPORT.md | f106r.45 readings | 13d51d33cd2f0453 |
| src/LECTURES_ESSAI.md | key-free reading sheet | 22add0f4df98cb51 |
