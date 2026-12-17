#!/usr/bin/env python3
"""Validate the A5 request register against the source finding aid and PACKETS.md.

Checks (fixed before running; see REPORT.md):
  V1  every item's finding_aid_form occurs verbatim in wave3/a2-kircher/FINDING_AID.md
  V2  every item's finding_aid_form occurs in wave5/a5-archive-packets/PACKETS.md
  V3  counts: 7 core items = 1 Baresch + 6 Marci, 12 faces; 4 optional items
  V4  key contact strings occur in PACKETS.md and in at least one source file

Exit code 0 only if all checks pass. Read-only: reads files, writes nothing.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]        # wave5/a5-archive-packets
PROJ = ROOT.parents[1]                            # project root
FINDING = PROJ / "wave3" / "a2-kircher" / "FINDING_AID.md"
D1 = PROJ / "wave1" / "d1-imaging" / "REPORT.md"
PACKETS = ROOT / "PACKETS.md"
REGISTER = ROOT / "data" / "request_register.json"

CONTACT_STRINGS = [
    "Piazza della Pilotta",
    "+39 06 6701.5447",
    "+39 06 6701.5190",
    "beinecke.library@yale.edu",
    "(203) 432-2972",
    "P.O. Box 208330",
]

def main() -> int:
    reg = json.loads(REGISTER.read_text(encoding="utf-8"))
    finding = FINDING.read_text(encoding="utf-8")
    packets = PACKETS.read_text(encoding="utf-8")
    d1 = D1.read_text(encoding="utf-8")
    items = reg["items"]
    failures = []
    checks = 0

    # V1 / V2
    for it in items:
        form = it["finding_aid_form"]
        checks += 1
        if form not in finding:
            failures.append(f"V1 {it['id']}: '{form}' not in FINDING_AID.md")
        checks += 1
        if form not in packets:
            failures.append(f"V2 {it['id']}: '{form}' not in PACKETS.md")

    # V3
    core = [it for it in items if it["priority"] == "core"]
    opt = [it for it in items if it["priority"] == "optional"]
    baresch = [it for it in core if "Baresch" in it["sender_recipient"]]
    marci = [it for it in core if it["sender_recipient"].startswith("Marci")]
    faces = sum(it["face_count"] for it in core)
    for label, ok in [
        ("core items == 7", len(core) == 7),
        ("Baresch items == 1", len(baresch) == 1),
        ("Marci items == 6", len(marci) == 6),
        ("core faces == 12", faces == 12),
        ("optional items == 4", len(opt) == 4),
    ]:
        checks += 1
        if not ok:
            failures.append(f"V3 {label}: FALSE")

    # V4
    sources = {"FINDING_AID.md": finding, "d1 REPORT.md": d1}
    for s in CONTACT_STRINGS:
        checks += 1
        if s not in packets:
            failures.append(f"V4 '{s}' not in PACKETS.md")
        checks += 1
        if not any(s in text for text in sources.values()):
            failures.append(f"V4 '{s}' not found in any source file")

    print(f"checks run: {checks}")
    print(f"failures:   {len(failures)}")
    for f in failures:
        print(" -", f)
    print("RESULT:", "PASS" if not failures else "FAIL")
    return 0 if not failures else 1

if __name__ == "__main__":
    sys.exit(main())
