#!/usr/bin/env python3
"""Q07 witness counts. Reads data/witnesses.csv and applies the rules of
PRE-REGISTRATION.md. No tuning: date cut anchored to radiocarbon 1404-1438."""
import csv, pathlib

HERE = pathlib.Path(__file__).resolve().parent.parent
rows = list(csv.DictReader((HERE / "data" / "witnesses.csv").open()))

def passes_a(r):
    return r["attachment"] in ("on-volume", "dossier") or (
        r["attachment"] == "external" and r["identified"] == "yes")

def passes_b_strict(r):
    return r["date_class"] in ("T0", "T1")

def passes_b_generous(r):
    return r["date_early"].isdigit() and int(r["date_early"]) <= 1500

def passes_c(r):
    return r["intention"] == "yes"

def passes_d(r):
    return r["first_hand"] == "yes"

def w_star(r, generous=False):
    b = passes_b_generous(r) if generous else passes_b_strict(r)
    return passes_a(r) and b and passes_c(r) and passes_d(r)

print("rows:", len(rows))
print("on-volume:", sum(r["attachment"] == "on-volume" for r in rows))
print("dossier:", sum(r["attachment"] == "dossier" for r in rows))
print("correspondence:", sum(r["attachment"] == "correspondence" for r in rows))
print("record:", sum(r["attachment"] == "record" for r in rows))
print("external:", sum(r["attachment"] == "external" for r in rows))
print()
print("attached (passes a):", sum(passes_a(r) for r in rows))
print("attached and T0/T1 strict:", sum(passes_a(r) and passes_b_strict(r) for r in rows))
print("attached and <=1500 generous:", sum(passes_a(r) and passes_b_generous(r) for r in rows))
print("attached with intention proposition:", sum(passes_a(r) and passes_c(r) for r in rows))
print("with intention proposition (any attachment):", sum(passes_c(r) for r in rows))
print()
print("W* strict:", sum(w_star(r) for r in rows))
print("W* generous:", sum(w_star(r, generous=True) for r in rows))
print()
print("near misses:")
for r in rows:
    a, b_s, b_g, c, d = passes_a(r), passes_b_strict(r), passes_b_generous(r), passes_c(r), passes_d(r)
    if w_star(r) or w_star(r, generous=True):
        continue
    if a and (c or b_g):
        print(" ", r["id"], "a=%s b_strict=%s b_gen=%s c=%s d=%s" % (a, b_s, b_g, c, d), "-", r["element"][:60])
print()
# horizon arithmetic
for label, year in [("Tepenec mark (earliest datable attached 17th-c. mark)", 1608),
                    ("first attested contact (Baresch 1637)", 1637),
                    ("first surviving document (Baresch 1639)", 1639)]:
    print("%s: %d-%d = %d to %d years after radiocarbon bounds" % (
        label, year, 1438, year - 1438, year - 1404))
