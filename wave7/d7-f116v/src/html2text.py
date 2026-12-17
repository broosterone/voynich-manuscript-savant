#!/usr/bin/env python3
"""Minimal HTML to plain text for saved source pages (no external deps)."""
import html
import re
import sys
from pathlib import Path


def convert(raw: str) -> str:
    # drop script/style/noscript blocks
    raw = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", raw)
    # block-level tags -> newline
    raw = re.sub(r"(?i)<br\s*/?>", "\n", raw)
    raw = re.sub(r"(?i)</(p|div|h[1-6]|li|tr|table|blockquote|pre)>", "\n", raw)
    # all remaining tags
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    raw = html.unescape(raw)
    # collapse spaces within lines, keep blank lines bounded
    lines = [re.sub(r"[ \t\xa0]+", " ", ln).strip() for ln in raw.splitlines()]
    out, blank = [], 0
    for ln in lines:
        if ln:
            blank = 0
            out.append(ln)
        elif blank < 1:
            blank += 1
            out.append("")
    return "\n".join(out).strip() + "\n"


def main() -> int:
    for name in sys.argv[1:]:
        p = Path(name)
        txt = convert(p.read_text(errors="replace"))
        q = p.with_suffix(".txt")
        q.write_text(txt)
        print(f"{p.name} -> {q.name} ({len(txt)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
