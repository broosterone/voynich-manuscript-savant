#!/usr/bin/env python3
"""Quire boundaries of MS 408, transcribed from the Codex repo's
research/2026-12-15-reclames/resultats/gatherings.csv (itself built from Davis /
Zandbergen's descriptions at voynich.nu).

Each entry: (quire number, last page of the quire, first page of the next quire,
bridge).  bridge=1 means both sides survive; bridge=0 means a quire is lost or
the quire end is missing, so no reclame comparison is possible.
"""
BOUNDARIES = [
    (1,  "f8v",   "f9r",   1),
    (2,  "f16v",  "f17r",  1),
    (3,  "f24v",  "f25r",  1),
    (4,  "f32v",  "f33r",  1),
    (5,  "f40v",  "f41r",  1),
    (6,  "f48v",  "f49r",  1),
    (7,  "f56v",  "f57r",  1),
    (8,  "f66v",  "f67r",  1),
    (9,  "f68v",  "f69r",  1),
    (10, "f70v",  "f71r",  1),
    (11, "f72v",  "f73r",  1),
    (12, "f74v",  "f75r",  0),   # end of quire 12 lost
    (13, "f84v",  "f85r",  1),
    (14, "f86v",  "f87r",  1),
    (15, "f90v",  None,    0),   # quire 16 lost
    (17, "f96v",  None,    0),   # quire 18 lost
    (19, "f102v", "f103r", 1),
    (20, "f116v", None,    0),   # end of volume
]

QUIRE_RANGES = [
    (1, 1, 8), (2, 9, 16), (3, 17, 24), (4, 25, 32), (5, 33, 40),
    (6, 41, 48), (7, 49, 56), (8, 57, 66), (9, 67, 68), (10, 69, 70),
    (11, 71, 72), (12, 73, 74), (13, 75, 84), (14, 85, 86), (15, 87, 90),
    (17, 93, 96), (19, 99, 102), (20, 103, 116),
]

def quire_of_folio(n):
    for q, a, b in QUIRE_RANGES:
        if a <= n <= b:
            return q
    return None
