#!/usr/bin/env python3
"""Regenerate OPEN_QUESTIONS_MAP.md from data/open_questions.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
entries = json.loads((ROOT / "data" / "open_questions.json").read_text())
HEAD = ("| ID | Question (short statement) | Source | Date | Repo state | Our status | Our wave(s) | Note |\n"
        "|---|---|---|---|---|---|---|---|")
SECTIONS = [
    ("A. PISTES.md register (repo's own deduplicated open-lead list, in document order)", "pistes"),
    ("B. Standing unknowns in BILAN.md", "bilan"),
    ("C. Concrete tests in SUITE.md / QUESTIONS.md", "suite"),
    ("D. Distinct next tests found only in RAPPORT.md bodies", "rapport"),
]
DEDUPE = """## E. Not separate entries (dedupe notes)

- `research/2026-12-16-physique-de-la-plume/SUITE.md` (third 30 mm stroke) is Q03; `QUESTIONS.md` sections 1-3 are Q01-Q03. `wave7/p1-codex-package/TABLE-PISTES.md` maps 20 of their sub-questions to our X1/X2/X3 results (12 answered, 7 extended, 1 not replayed).
- `docs/REPRISE.md` rows duplicate existing entries: labels/drawings -> Q60 + B2; recover a key -> Q37/Q38; scribe adapts signs -> Q18/Q35; folio order -> Q13-Q15 + Q68; regularity explains text -> B4; ink refill vs pause -> Q01-Q03.
- `docs/PISTES.md` (Condition de reprise) lists a three-question process gate, not a manuscript question: what result would abandon the hypothesis, what would prefer it to its best rival, and whether the data can actually produce both. `wave7/p1-codex-package/TABLE-PISTES.md` records it as answered by our dated pre-registrations.
- PISTES bullets already closed by the repo (null signs / two-letter abbreviations, 2026-12-14; lists and numbers, 2026-12-18) are not counted as open.

Generated from `data/open_questions.json` by `src/build_map.py`; the extraction is described in REPORT.md."""

def esc(s):
    return str(s).replace("|", "\\|")

def status(e):
    return {"addressed": "**addressed**", "partial": "partial", "not": "not addressed"}[e["ours"]]

def row(e):
    waves = "<br>".join(e["waves"]) if e["waves"] else "—"
    return (f"| {e['id']} | {esc(e['statement'])} | {esc(e['source'])} | {e['date']} | "
            f"{e['repo_state']} | {status(e)} | {waves} | {esc(e.get('note', ''))} |")

counts = {"addressed": 0, "partial": 0, "not": 0}
for e in entries:
    counts[e["ours"]] += 1
lines = [
    "# OPEN_QUESTIONS_MAP",
    "",
    "Inventory of the open questions and next tests of `alxbouchard/voynich-research` (main tree fetched 2026-12-16 via the GitHub API), cross-referenced with the 40 REPORT.md files of waves 1-8 of this project.",
    "",
    (f"**Totals: {len(entries)} distinct entries - {counts['addressed']} addressed, "
     f"{counts['partial']} partially addressed, {counts['not']} not addressed.** Repo state `open`/`stopped` "
     "is the repository's own state; our status is `addressed` (a wave answers the question), `partial` "
     "(a wave gives relevant evidence but not the full answer) or `not` (no wave bears on it)."),
    "",
]
for title, key in SECTIONS:
    lines += ["## " + title, "", HEAD]
    lines += [row(e) for e in entries if e["section"] == key]
    lines.append("")
lines.append(DEDUPE)
lines.append("")
(ROOT / "OPEN_QUESTIONS_MAP.md").write_text("\n".join(lines))
print(f"wrote OPEN_QUESTIONS_MAP.md: {len(entries)} entries")
