"""Medieval Latin abbreviation rules and re-expansion schemes (M4).

The rule set is the documented subset fixed in PRE-REGISTRATION.md:
suspension (general dot), contraction (tilde for m/n), and the common signs for
-bus, -que, -tur, -rum/-ur, -us/-os, per-/prae-/pro-, con-/com-/cum-, et.

Segments are tuples:
  ("lit", text)              literal letters
  ("mark", char, original)   an abbreviation mark; original is the exact
                             substring it replaced (None for the suspension dot)
"""
from __future__ import annotations

import re

MARKS = ["~", "3", "9", "4", "5", "6", "7", "8", ".", "&"]

NOMINA = {"deus": "ds", "dominus": "dns", "iesus": "ihs",
          "christus": "xps", "spiritus": "sps"}
NOMINA_EXPAND = {v: k for k, v in NOMINA.items()}

# suffix rules in pre-registered order: (regex, mark, original-substring rule)
_SUFFIX = [
    (re.compile(r"bus$"), "5"),
    (re.compile(r"que$"), "3"),
    (re.compile(r"tur$"), "6"),
    (re.compile(r"rum$"), "9"),
    (re.compile(r"ur$"), "9"),
    (re.compile(r"[uo]s$"), "4"),
    (re.compile(r"et$"), "3"),
    (re.compile(r"[aeiou]m$"), "~"),
    (re.compile(r"[aeiou]n$"), "~"),
]
_PREFIX = [
    (re.compile(r"^(per|prae|pro)"), "7"),
    (re.compile(r"^(con|com|cum)"), "9"),
]

MECH = {"5": "bus", "3": "que", "6": "tur", "4": "us", "~": "m",
        "7": "per", "&": "et", ".": ""}

SUSPENSION_MIN = 10
SUSPENSION_KEEP = 6


def render(segs):
    return "".join(s[1] for s in segs)


def abbreviate(word):
    """Apply the rule set to one lowercase Latin word -> segment list."""
    if word in NOMINA:
        return [("lit", NOMINA[word])]
    if word == "et":
        return [("mark", "&", "et")]
    segs = [("lit", word)]
    # step 1: suffix (first match)
    form = segs[-1][1]
    for rx, mark in _SUFFIX:
        m = rx.search(form)
        if m:
            stem = form[: m.start()]
            orig = form[m.start():]
            segs = segs[:-1] + [("lit", stem), ("mark", mark, orig)]
            break
    # step 2: prefix (first match)
    form = segs[0][1] if segs[0][0] == "lit" else ""
    for rx, mark in _PREFIX:
        m = rx.match(form)
        if m:
            rest = form[m.end():]
            segs = [("mark", mark, m.group(0)), ("lit", rest)] + segs[1:]
            break
    # step 3: suspension
    if len(render(segs)) >= SUSPENSION_MIN:
        out, n = [], 0
        for s in segs:
            ln = len(s[1])
            if n + ln <= SUSPENSION_KEEP:
                out.append(s)
                n += ln
            else:
                take = SUSPENSION_KEEP - n
                if s[0] == "lit" and take > 0:
                    out.append(("lit", s[1][:take]))
                break
        out.append(("mark", ".", None))
        segs = out
    return segs


def expand_mech(segs):
    """Mechanical re-expansion: every mark takes its most frequent value."""
    out = []
    for i, s in enumerate(segs):
        if s[0] == "lit":
            out.append(NOMINA_EXPAND.get(s[1], s[1]))
        elif s[1] == "9":
            out.append("con" if i == 0 else "rum")
        else:
            out.append(MECH[s[1]])
    return "".join(out)


def expand_oracle(segs):
    """Informed re-expansion: marks recover their original substring."""
    out = []
    for s in segs:
        if s[0] == "lit":
            out.append(NOMINA_EXPAND.get(s[1], s[1]))
        elif s[2] is not None:
            out.append(s[2])
    return "".join(out)


def expand_stream(segs):
    """No re-expansion: the abbreviated form itself (marks kept)."""
    return render(segs)


def apply_to_lines(lines, scheme="mech"):
    """Latin lines (lists of words) -> lines of expanded tokens (strings)."""
    fn = {"mech": expand_mech, "oracle": expand_oracle, "stream": expand_stream}[scheme]
    out = []
    for line in lines:
        toks = []
        for w in line:
            t = fn(abbreviate(w))
            if t:
                toks.append(t)
        if toks:
            out.append(toks)
    return out


def truncate_random(lines, lengths):
    """V4 control: keep the first L characters (L from the V1 length
    distribution, in corpus order), else the whole word; the generic mark
    expands to nothing."""
    it = iter(lengths)
    out = []
    for line in lines:
        toks = []
        for w in line:
            L = next(it)
            t = w[:L] if L < len(w) else w
            if t:
                toks.append(t)
        if toks:
            out.append(toks)
    return out
