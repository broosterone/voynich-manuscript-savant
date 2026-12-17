#!/usr/bin/env python3
"""Build the F1b contribution ledger: contributions.csv, classification and aggregate stats."""
import csv, glob, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "work")
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)

rows = []
for f in sorted(glob.glob(os.path.join(WORK, "rows_wave*.json"))):
    rows += json.load(open(f))
rows.sort(key=lambda r: (r["wave"], r["id"]))

# Per-workstream classification (prereg, controls, replication), keyed "waveNN:folder".
# prereg:      file = PRE-REGISTRATION.md present; text = pre-registered design stated in the report; none
# controls:    known-answer = runs on material with a known answer (planted signal, language, cipher, exact reproduction)
#              control-corpus = only corpus comparators (Latin/Italian/Naibbe/Timm/...)
#              null-only = permutation/shuffle null only;  source-verification = archival/source checks; none
# replication: yes = main result also obtained in a second transcription/corpus; partial = only some editions or only a sensitivity;
#              no = explicitly fails to replicate; n-a = single corpus by design
CLASS = {
"wave01:a1-anchors":("text","known-answer","n-a"), "wave01:b1-corpus":("text","known-answer","n-a"),
"wave01:b2-zodiac":("file","null-only","no"), "wave01:c1-naibbe":("text","known-answer","n-a"),
"wave01:d1-imaging":("text","none","n-a"), "wave01:e2-lit":("none","known-answer","n-a"),
"wave02:b6-line-grammar":("file","control-corpus","yes"), "wave02:c2-solver":("file","known-answer","n-a"),
"wave02:e1-bounds":("file","control-corpus","yes"), "wave02:e3-replication":("file","known-answer","partial"),
"wave03:a2-kircher":("file","source-verification","n-a"), "wave03:a3-marginalia":("file","known-answer","n-a"),
"wave03:b3-labels":("file","null-only","partial"), "wave03:b5-sections":("file","null-only","yes"),
"wave03:c4-battery":("file","control-corpus","partial"), "wave03:c5-schwartz":("file","control-corpus","yes"),
"wave04:a4-people":("file","source-verification","n-a"), "wave04:b4-label-registers":("file","known-answer","yes"),
"wave04:b7-paragraphs":("file","null-only","yes"), "wave04:c6-robustness":("file","control-corpus","yes"),
"wave04:d3-page-order":("file","null-only","partial"), "wave04:d4-scribes":("file","known-answer","yes"),
"wave05:a5-archive-packets":("none","none","n-a"), "wave05:b8-neighbors":("file","control-corpus","yes"),
"wave05:b9-paragraph-chain":("file","control-corpus","no"), "wave05:c7-ciphers":("file","control-corpus","partial"),
"wave05:d2-ink":("file","known-answer","n-a"), "wave05:d5-pen-pilot":("file","known-answer","n-a"),
"wave06:b10-meter":("file","control-corpus","yes"), "wave06:d6-fullres":("file","known-answer","n-a"),
"wave06:f0-matrix":("none","none","n-a"), "wave06:x1-refill-visibility":("file","known-answer","n-a"),
"wave06:x2-ink-bound":("file","known-answer","n-a"), "wave06:x3-pause":("file","known-answer","n-a"),
"wave07:e4-decisive":("text","control-corpus","n-a"), "wave07:g1-position-dependence":("file","control-corpus","yes"),
"wave07:g2-suffix-grammar":("file","control-corpus","partial"), "wave07:g3-positional-null":("file","known-answer","yes"),
"wave07:p1-codex-package":("file","known-answer","n-a"),
"wave08:a6-other-voynich":("file","source-verification","n-a"), "wave08:d7-f116v-retry":("file","known-answer","n-a"),
"wave08:h1-line-filling":("file","known-answer","partial"), "wave08:h2-length":("file","control-corpus","yes"),
"wave08:h3-gc":("file","known-answer","yes"), "wave08:t-audits":("file","known-answer","partial"),
"wave09:q1-open-questions":("none","none","n-a"), "wave09:q2-issues":("none","none","n-a"),
"wave10:p-hmm-gain":("file","control-corpus","partial"), "wave10:p-mz-test":("file","control-corpus","partial"),
"wave10:q24-all-cuts":("file","known-answer","yes"), "wave10:q38-stable-sign":("file","known-answer","yes"),
"wave10:q41-rearrangement":("file","known-answer","partial"), "wave10:q57-multi-spelling":("file","known-answer","yes"),
"wave11:p-17-signature":("file","control-corpus","partial"), "wave11:q10-block-regularity":("file","known-answer","yes"),
"wave11:q11-inscriptions":("file","known-answer","yes"), "wave11:q27-candidate-rows":("file","known-answer","partial"),
"wave11:th80-pen-threshold":("file","known-answer","n-a"),
"wave12:p-historical-nulls":("file","control-corpus","partial"), "wave12:p-position-key-retry":("file","known-answer","n-a"),
"wave12:p-super-unicity":("file","known-answer","n-a"), "wave12:q17-optional-substitution":("file","known-answer","yes"),
"wave12:q22-repeated-dose":("file","null-only","partial"), "wave12:q65-palaeography":("file","none","n-a"),
"wave13:q13-contact-indices":("file","known-answer","n-a"), "wave13:q14-stacking-marks":("file","known-answer","no"),
"wave13:q15-quire-strokes":("file","known-answer","n-a"), "wave13:q16-reclame-pair":("file","null-only","yes"),
"wave13:q19-abstention-f115r":("file","known-answer","yes"), "wave13:q23-fragment-table":("file","known-answer","n-a"),
"wave14:q05-ring-order":("file","known-answer","partial"), "wave14:q28-anticipation":("file","known-answer","partial"),
"wave14:q29-descender-controls":("file","known-answer","n-a"), "wave14:q32":("file","known-answer","partial"),
"wave14:q48":("file","known-answer","yes"), "wave14:q51":("file","known-answer","yes"),
"wave15:q01-quill-trial":("file","known-answer","n-a"), "wave15:q02-pause-without-ink":("file","known-answer","n-a"),
"wave15:q06-general-requirement":("file","known-answer","n-a"), "wave15:q07-contemporary-witness":("file","known-answer","n-a"),
"wave15:q52":("file","known-answer","yes"), "wave15:q54":("file","known-answer","yes"),
"wave16:q08":("file","known-answer","yes"), "wave16:q09":("file","known-answer","n-a"),
"wave16:q12":("file","known-answer","n-a"), "wave16:q18":("file","known-answer","yes"),
"wave16:q20":("file","null-only","partial"),
"wave17:q21-retry":("file","known-answer","yes"), "wave17:q25":("file","known-answer","yes"),
"wave17:q26":("file","known-answer","n-a"), "wave17:q30":("file","known-answer","n-a"),
"wave17:q31":("file","known-answer","yes"), "wave17:q33":("file","null-only","yes"),
"wave18:q34":("file","known-answer","n-a"), "wave18:q35":("file","known-answer","partial"),
"wave18:q36":("file","known-answer","yes"), "wave18:q37":("file","known-answer","n-a"),
"wave18:q39":("file","known-answer","yes"), "wave18:q40":("file","known-answer","yes"),
"wave19:q42":("file","known-answer","n-a"), "wave19:q43":("file","known-answer","yes"),
"wave19:q44":("file","known-answer","n-a"), "wave19:q45":("file","none","n-a"),
"wave19:q46":("file","known-answer","n-a"), "wave19:q47":("file","known-answer","n-a"),
"wave20:q49":("file","known-answer","n-a"), "wave20:q50":("file","none","n-a"),
"wave20:q53":("file","known-answer","n-a"), "wave20:q56":("file","control-corpus","partial"),
"wave20:q58":("file","control-corpus","n-a"), "wave20:q59":("file","known-answer","n-a"),
"wave21:q60":("file","known-answer","yes"), "wave21:q61":("file","known-answer","yes"),
"wave21:q62":("file","known-answer","n-a"), "wave21:q63":("file","control-corpus","partial"),
"wave21:q64":("file","known-answer","n-a"), "wave21:q69":("file","control-corpus","partial"),
}

# map each row to its folder key using the source path
missing = []
for r in rows:
    folder = r["source"].split("/")[1]
    key = f"wave{r['wave']:02d}:{folder}"
    r["key"] = key
    if key not in CLASS:
        missing.append(key)
if missing:
    raise SystemExit("unclassified: " + ", ".join(missing))

# contributions.csv
with open(os.path.join(DATA, "contributions.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["wave","id","question","metric","value","control","gain","source file"])
    for r in rows:
        w.writerow([r["wave"], r["id"], r["question"], r["metric"], r["value"], r["control"], r["gain"], r["source"]])

# classification csv
with open(os.path.join(DATA, "workstream_classification.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["wave","id","folder","prereg","controls","replication"])
    for r in rows:
        pre, ctl, rep = CLASS[r["key"]]
        w.writerow([r["wave"], r["id"], r["key"], pre, ctl, rep])

# aggregates
from collections import Counter
pre = Counter(CLASS[k][0] for k in CLASS)
ctl = Counter(CLASS[k][1] for k in CLASS)
rep = Counter(CLASS[k][2] for k in CLASS)
agg = {
  "workstreams": len(CLASS),
  "reports_with_rows": len(rows),
  "prereg": {"file": pre["file"], "text": pre["text"], "none": pre["none"],
             "with_preregistration_inclusive": pre["file"] + pre["text"]},
  "controls": dict(ctl),
  "replication": dict(rep),
  "replicated_yes": rep["yes"],
  "replicated_yes_or_partial": rep["yes"] + rep["partial"],
  "waves": len(set(r["wave"] for r in rows)),
}
json.dump(agg, open(os.path.join(DATA, "aggregates.json"), "w"), indent=2)
print(json.dumps(agg, indent=2))
