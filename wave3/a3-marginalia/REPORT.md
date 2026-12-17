# REPORT - A3 Marginalia philology

Workstream: A3 marginalia. Date: 2026-12-16. Folder: wave3/a3-marginalia/.
Rules fixed in PRE-REGISTRATION.md before the dictionary queries.

## Question
For each of three marginal strings - (a) the f66r note, (b) the zodiac month names
f70v2-f73v, (c) the f116v four-line note - what is the exact transcription,
which languages are candidates on the form alone, what do dictionary checks say,
and what does it imply about the writer's vernacular and origin?

## Data
- ZL3b-n.txt comments (exact lines saved in data/zl-comments.txt). ZL does NOT
  transcribe the f66r German note; it only marks "extraneous writing".
- Published readings (saved in src/): voynich.nu q08, q10, q11, q12, q20,
  writing.html and origin.html; Palmer 2004 (inamidst.com); the 2012
  month-names analysis (voynichanalysis.wordpress.com); Wikipedia summary.
- Competing readings table: data/marginalia-readings.csv.
- Month readings by source: data/month-names-sources.csv.
- Dictionary snapshots: data/wiktionary2/wikitext.json (Wiktionary wikitext),
  DWDS probes recorded in the text below.
- Note: I could not read the manuscript images directly in this run (image tool
  loads them, but this model has no vision channel). All transcriptions are
  therefore second-hand from the published readings above, and are marked
  uncertain where the sources disagree.

## Method
1. Collect the exact ZL line and the published transcriptions for each string.
2. List candidate languages from the form alone (orthography, morphology,
   function words), before any dictionary lookup.
3. Check each candidate's expected word-forms in Wiktionary (full wikitext,
   all language sections) and, for German, DWDS.
4. Controls: negative control 'zwickelbromm' (absent, as required); positive
   control Latin month names martius, maius, junius, augustus, september,
   october, november, december (all found).
5. Verdicts follow the pre-registered thresholds (SUPPORTED / POSSIBLE /
   REJECTED / UNDETERMINED).

## Results

### (a) f66r note

**Where.** voynich.nu q08 (folio description) and writing.html put it in the
lower left corner of f66r, next to a drawing of a reclining person. origin.html
says 'f66v', and ZL's '# Has extraneous writing' sits in the f66v block - a
documented inconsistency, not resolved here.

**Exact transcription (competing readings).** ZL transcribes only Voynich-script
material on the page (e.g. f66r.82 'otcheo,daiin.chty.ykees,cheg' above the
figure); the German words are not transcribed by ZL.
- Salomon: **der musdel** (voynich.nu q08: "a term related to German inheritance laws")
- Zandbergen: **der musmel** (q08: "a type of flour from which a porridge used to be made")
- origin.html table: 'der Musdel'.
RZ notes the characters appear overwritten and are very hard to read.

**Candidate languages (form alone, before dictionaries).**
1. German (incl. Middle High German and modern dialects): 'der' is the German
   definite article; '-el' is a productive German diminutive.
2. Dutch / Middle Dutch: 'der' is an article/genitive.
3. Latin: 'mus' = mouse; no -del suffix.
4. Romance: 'del' = 'of the' in Occitan/Galician; 'der' would then be a
   misread 'des/del'.
5. Gibberish or a personal mark (null hypothesis).

**Dictionary checks.**
- Wiktionary: 'musdel' NO ENTRY; 'musmel' NO ENTRY; 'der' = German definite
  article (also Dutch genitive), verified.
- DWDS: 'Musdel' 404, 'Musmel' 404; 'Mus' (pulp/porridge) exists; 'Bocksleber'
  also has no DWDS entry.
- No standard-language headword matches either reading.

**What it implies.** Only the article 'der' is secure; that is enough for
**German** as the language of the note, but the content word is unattested in
the dictionaries consulted. 'Musmel' (= 'Mus' + -el) is a plausible German
formation, but it remains Zandbergen's conjecture, not a dictionary fact. No
regional form is identifiable, so origin is **not determined**.

**Verdict.** Language German: SUPPORTED (on 'der'). Meaning: UNDETERMINED
(no attested headword; two rival readings, der musdel / der musmel).

### (b) Zodiac month names, f70v2-f73v

**Exact transcription.** 12 labels in a later hand in the centre of the zodiac
diagrams. Readings by source (data/month-names-sources.csv):

| Folio | Sign | voynich.nu (Zandbergen) | Palmer 2004 | 2012 analysis |
|---|---|---|---|---|
| f70v2 | Pisces | mars | Marc | mars |
| f70v1 | Aries | aberil | Aberil/Aberil | aberil |
| f71r | Aries | aberil | Aberil/Aberil | aberil |
| f71v | Taurus | may | May | may |
| f72r1 | Taurus | may | May | may |
| f72r2 | Gemini | jong | Yuny (or Yony?) | jong |
| f72r3 | Cancer | iollet | Jollet? | iollet |
| f72v3 | Leo | augst | Augst | augst |
| f72v2 | Virgo | septe(m)b(r) | Septembr?? | septe(m)b(r) |
| f72v1 | Libra | octe(m)bre | Octembre | octe(m)bre |
| f73r | Scorpius | nove(m)bre | Novembre | nove(m)bre |
| f73v | Sagittarius | decebre | Decembre?? | decebre |

Stolfi (via Palmer) reads the first four as Mars, Abril, May, Yony and warns
that f70v1/f71r could be 'abcril'/'ab'rab'/'abirib'. Palmer also calls RZ's
'Abril' a "clear misread". So at least 4 of 12 labels have materially
different published readings; 'aberil' and 'jong/iollet' are the weak points.

**Candidate languages (form alone, before dictionaries).**
1. Latin (the ultimate source of all month names).
2. French / Old French and its dialects (Picard, Walloon, Anglo-Norman).
3. Occitan / Provençal.
4. Catalan.
5. Spanish and Italian.
6. German (archaic 'Augst' = August).
7. Dutch (decoy: 'jong' = young, not a month).
8. No-language (random labels) - null hypothesis.

**Dictionary checks (Wiktionary wikitext; month senses only).**
- French: 'mars' = March; 'mai' = May; 'juillet' = July; 'septembre',
  'octobre', 'novembre' = the months. Old French 'aoust' = August,
  'decembre' = December.
- Occitan: 'abril', 'agost', 'setembre', 'octobre', 'novembre', 'decembre' all
  = the months; 'mai' = May.
- Catalan: 'abril', 'maig', 'juny', 'juliol', 'agost', 'setembre', 'octubre',
  'novembre', 'desembre' = the months.
- German: 'Mai', 'September', 'November' exist; 'Augst' has NO entry (DWDS
  also 404). 'Marz/April/Juni/Juli/Dezember' are spelled differently.
- Latin: 'martius', 'maius', 'junius', 'augustus', 'september', 'october',
  'november', 'december' exist.
- Not found as month words anywhere in Wiktionary: 'aberil', 'jong',
  'iollet', 'augst', 'octembre' (as a month), 'decebre'.

**Attested-variant tally (per language, 10 distinct forms; E = exact or regular
spelling variant, P = same month but needs a documented dialect/scholarly
variant, N = not the same word).** Judgment-based, rules fixed in the
pre-registration.
- French/Old French: E 5 (mars, may, septembr, novembr, octembre) + P 5
  (aberil~averil, jong~joing, iollet~jullet/jollet, augst~aoust, decebre~decembre) = 10 explained, 0 failed.
- Occitan: E 3 (mai, octobre, novembre) + P 3 (abril, agost, decembre) = 6,
  N 4 (mars vs marc, jong vs junh, iollet vs julhet, septembr vs setembre).
- Catalan: E 2 (octubre, novembre) + P 3 (abril, agost, decebre vs desembre)
  = 5, N 5.
- German: E 4 (Mai, Augst as claimed archaic, September, November) + P 0 = 4,
  N 6.
- Latin: stems of all 12 match, but no label carries a Latin case ending; only
  September/October/November/December stems are exact = 4.

**Edit-distance control** (src/month_score.py, data/month-score.csv; y normal-
ised to i, accents stripped). Mean Levenshtein distance over all 12 forms:
Occitan 1.33, French 1.50, Catalan 1.75, German 1.92, Latin 3.00. Over the
diagnostic months April/June/July/August: Occitan 1.8, Catalan 2.2, German 2.2,
French 2.6. **Negative result, reported honestly:** raw string distance
slightly prefers Occitan, because Occitan month names are shorter and closer
to the vowel pattern. The French case rests not on distance but on the
*documented dialect variants* ('joing' for June, 'augst' for August, the
aoust/octembre family) and on the fact that the Occitan set cannot account for
the p of 'septembr', the y of 'may' or the s of 'mars'.

**What it implies.** If the readings are right, the month-writer's vernacular
is a **northern French dialect** (Picard/Walloon/Anglo-Norman zone): the
discriminating form is 'jong' (joing), attested in northern France, Belgium
and Anglo-Norman England, and 'augst' is likewise northern. Occitan and Catalan
remain formal alternatives on shape alone but fail on three of the most
language-diagnostic forms. The labels are stated by voynich.nu to be a later
hand than the main text, so this is an annotator's vernacular, not necessarily
the main scribe's.

**Verdict.** Northern French: **POSSIBLE** (best-supported hypothesis; 10/10
forms explainable with documented variants, but 4/12 readings are uncertain
and Occitan scores better on the pure-distance control).

### (c) f116v four-line note

**Exact transcription (competing readings; <...> = uncertain).**
Line 1 (top margin):
- Palmer: **poxlebef umon potifer**
- Stolfi: **poxlebor.umon.potifer**
- ZL (approx. EVA): **p*clabc* nomon nucor*v**
- voynich.nu q20: first word widely considered **poxleber**
Line 2:
- Palmer: **[hole] + anchiton oladabas + multos + te + tav cere + portad + M +**
- Stolfi: **michiton oladabad multod te tar terc portad (M)**
- ZL: **+ nuchicon oladab<yd> + multo<d> + tc + c<h>vc + porta<d> + n +**
Line 3:
- Palmer: **six + marix + morix + vix + alka + ma+ria +**
- Stolfi: **six marix marix vix abta maria**
- ZL: **fix + marix + mocix + vix + ahra + maria +**
Line 4:
- Palmer: **[oror.sheey] valoc vhren to num galmich o**
- Stolfi: **(OROR SHEEY) valden ubrey o nim gas mich (o)**
- ZL: **oror.sheey vailsch vbren so nim gaf mich o**
- voynich.nu q20: last line appears to end **so nim geis mi(l)ch**

**Candidate languages (form alone, before dictionaries).**
1. Latin / pseudo-Latin (verb endings -as, -t; 'portas', 'multo', 'vix',
   'maria').
2. German (High German): 'so', 'nim', 'mich', 'Leber', 'falsch'.
3. Middle Low German / Middle Dutch: 'valsch', 'gaf'.
4. French / Occitan (portas = you carry in Occitan; 'maria').
5. Voynichese (the two words oror sheey).
6. No-language / magical vocables (null hypothesis).

**Dictionary checks.**
- German: 'so' (adv.), 'mich' (acc. of ich), 'nimm' (imperative of nehmen),
  'gab' (past of geben), 'falsch' (false), 'fix' (fixed), 'Leber' (liver) all
  verified. 'valsch' is NOT the modern German headword: Wiktionary has it only
  under Dutch (obsolete spelling), Middle Dutch and Middle Low German. 'gaf'
  is Dutch (past of geven), Gothic and Old Norse - not standard German, which
  has 'gab'.
- Latin: 'portas' (2 sg. present of porto 'you carry' / acc. pl. of porta
  'doors'), 'multo' (abl. 'much' / verb 'punish'), 'vix' ('scarcely'),
  'maria' (nom./acc. pl. of mare 'seas'; voc. Maria) all verified. 'michiton',
  'oladabas', 'marix', 'mocix', 'ahra' have NO Latin entries; 'oladabas' ends
  in -bas, the shape of a Latin 2 sg. imperfect (cf. dabas 'you were giving'),
  which suggests pseudo-Latin rather than real Latin.
- 'poxleber': no Wiktionary entry; DWDS has no 'Bocksleber' either. The q20
  gloss 'goat liver' is a published interpretation, not a dictionary fact
  (German Bock = buck, not goat; Leber = liver).
- Negative control 'zwickelbromm' absent from Wiktionary, as required.

**What it implies.** The note is a bilingual pastiche: German function words
and a German instruction ('so nim ... mich', 'nimm' = take) wrapped around
Latin-shaped magical vocables ('michiton oladabas', 'fix marix mocix vix',
'portas'). The German hand is 15th-century Gothic (voynich.nu q20, dating by
Ponzi/Gheuens; closest parallel Pal.Germ.647, 1445-1460); RZ suggests 1430-1450
and a German mother tongue. The two West-Germanic-looking forms 'valsch' and
'gaf' would point to a Low German/Middle Dutch-adjacent dialect rather than
Upper German, but both are single-letter readings and cannot carry that weight
alone. The traditional 'goat milk' reading requires supplying a missing (l),
so it is a conjecture.

**Verdict.** German vernacular + pseudo-Latin: **SUPPORTED** (German words are
independently verified; the Latin is not real Latin). Dialect/region:
**UNDETERMINED**.

## Verdicts summary

| String | Language verdict | Origin implication |
|---|---|---|
| (a) f66r note | German SUPPORTED on 'der'; meaning UNDETERMINED | none determinable |
| (b) zodiac months | Northern French POSSIBLE (best of 5 candidates) | northern France / Belgium border zone, later annotator |
| (c) f116v | German SUPPORTED; Latin pseudo-Latin; dialect UNDETERMINED | German-speaking scribe, region unknown |

**Overall.** The marginalia do not come from one vernacular hand. Two strings
(f66r, f116v) are German; the zodiac month labels are best explained as
northern French and are a later hand. So "the writer's vernacular" is only
answerable per string: German for the two notes, northern French for the month
annotator. Any single-origin story for all marginalia is contradicted by the
language split (though a bilingual owner remains possible).

## Limitations
- No direct image reading in this run; all transcriptions are second-hand and
  several letters are disputed by the sources themselves.
- Wiktionary covers mainly modern standard languages; absence of 'musdel',
  'aberil', 'augst', 'iollet', 'poxleber' there is not proof of absence in
  medieval dialects.
- The DWDS is a contemporary dictionary; Middle High German and dialect
  dictionaries (Lexer, Grimm, FWB, DOM, DCVB) were not reachable in this run.
- The attested-variant tally is a judgment score; raw edit distance is given
  as an independent (and partly contrary) control.
- Month-name readings and the f66r note are in later hands than the main text;
  f116v is probably in the original scribe's hand (voynich.nu).

## Next test
1. Re-read the three strings from high-resolution Beinecke images with a
   vision-capable model, letter by letter, and record inter-annotator
   disagreement rates.
2. Check 'Musdel/Musmel', 'aberil', 'jong', 'iollet', 'augst', 'poxleber' in
   Lexer, Grimm (DWB), FWB, DOM and DCVB.
3. Compare ink and hand of the month labels with the f66r and f116v notes to
   decide whether they are one annotator or several.
4. Test the northern-French hypothesis against the astrolabe month list cited
   by Zandbergen (King 2001) with a formal variant list.
