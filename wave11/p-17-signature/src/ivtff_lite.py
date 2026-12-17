#!/usr/bin/env python3
"""Minimal IVTFF loader, copied from JF10R/voynich src/voynich_lib.py (commit
648004d) so that the 17-signature port can be validated against the published
exp16 Currier B target values. Only path constants are dropped.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

HEADER_RE = re.compile(r"^<(f[^.>]+)>\s+<!\s*(.*?)>\s*$")
LOCUS_RE = re.compile(r"^<(f[^.>]+)\.(\d+),([^>]+)>\s+(.*)$")
META_KV_RE = re.compile(r"\$([A-Z])=([A-Za-z0-9]+)")
COMMENT_RE = re.compile(r"<!([^>]*)>")
ALT_RE = re.compile(r"\[([^:\]]+):[^\]]*\]")
CURLY_RE = re.compile(r"\{([^}]*)\}")


@dataclass
class TokenEntry:
    word: str
    after_break: bool
    before_break: bool
    seg_idx: int
    sep_before: str | None


@dataclass
class LocusEntry:
    page: str
    line_no: int
    tag: str
    is_para: bool
    is_pt: bool
    is_para_start: bool
    is_para_end: bool
    is_label: bool
    tokens: list[TokenEntry]
    is_ring: bool = False


@dataclass
class Corpus:
    pages_meta: dict[str, dict[str, str]]
    page_order: list[str]
    loci: list[LocusEntry]


def clean_word(raw: str) -> str:
    w = raw.replace("<%>", "").replace("<$>", "").replace("<~>", "")
    w = ALT_RE.sub(r"\1", w)
    w = CURLY_RE.sub(r"\1", w)
    return w.replace("'", "").strip()


def is_clean_eva(w: str) -> bool:
    return bool(w) and "?" not in w and "@" not in w and "<" not in w and ">" not in w


def load_ivtff(path: Path) -> Corpus:
    pages_meta: dict[str, dict[str, str]] = {}
    page_order: list[str] = []
    loci: list[LocusEntry] = []
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for raw_line in f:
            line = raw_line.rstrip("\r\n")
            if not line or line.startswith("#"):
                continue
            hm = HEADER_RE.match(line)
            if hm:
                page = hm.group(1)
                pages_meta[page] = dict(META_KV_RE.findall(hm.group(2)))
                if page not in page_order:
                    page_order.append(page)
                continue
            lm = LOCUS_RE.match(line)
            if not lm:
                continue
            page, line_no, tag, body = lm.group(1), int(lm.group(2)), lm.group(3), lm.group(4)
            is_para_start = "<%>" in body or tag.startswith("@P") or "*P" in tag
            is_para_end = "<$>" in body
            stripped = COMMENT_RE.sub("", body).replace("<%>", "").replace("<$>", "").replace("<~>", "")
            segs = stripped.split("<->")
            toks: list[TokenEntry] = []
            for seg_idx, seg in enumerate(segs):
                parts = re.split(r"([.,])", seg)
                first_in_seg = True
                pending_sep: str | None = None
                for part in parts:
                    if part in (".", ","):
                        pending_sep = part
                        continue
                    w = clean_word(part)
                    if not w:
                        continue
                    toks.append(TokenEntry(word=w, after_break=(seg_idx > 0 and first_in_seg),
                                           before_break=False, seg_idx=seg_idx, sep_before=pending_sep))
                    first_in_seg = False
                    pending_sep = None
                if seg_idx < len(segs) - 1 and toks and toks[-1].seg_idx == seg_idx:
                    toks[-1].before_break = True
            is_para = "P" in tag
            is_pt = "=Pt" in tag
            is_label = ("L" in tag) and ("P" not in tag)
            is_ring = (("C" in tag) or ("R" in tag)) and ("P" not in tag)
            loci.append(LocusEntry(page=page, line_no=line_no, tag=tag, is_para=is_para, is_pt=is_pt,
                                   is_para_start=is_para_start, is_para_end=is_para_end,
                                   is_label=is_label, tokens=toks, is_ring=is_ring))
    return Corpus(pages_meta=pages_meta, page_order=page_order, loci=loci)
