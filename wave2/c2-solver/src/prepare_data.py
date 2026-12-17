#!/usr/bin/env python3
"""Prepare Latin corpora for the C2 solver calibration.

Both source books are school editions that interleave Latin text with
English summaries/notes.  We take the identified Latin body ranges
(raw line numbers of the Gutenberg file) and drop lines containing any
strictly English function word (Latin prose has none of them).

  data/latin_lm.txt      LM training text (Cicero, Catilinarian speeches)
  data/latin_plain.txt   calibration plaintext (Aulus Gellius stories)
"""
import re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

# English function words that are NOT also Latin words.
STRICT_ENGLISH = {
    "the", "and", "of", "to", "with", "which", "from", "by", "that",
    "this", "these", "those", "his", "her", "was", "were", "are", "not",
    "but", "they", "their", "them", "then", "than", "who", "what", "when",
    "will", "would", "should", "could", "may", "might", "must", "have",
    "has", "had", "been", "into", "upon", "only", "also", "such", "some",
    "any", "every", "each", "most", "very", "more", "out", "my", "him",
    "our", "your", "its", "does", "did", "see", "after", "before",
    "other", "there", "where", "why", "how", "all", "one", "two",
}

WORD_RE = re.compile(r"[A-Za-z\u00c0-\u017f]+")


def is_latin(line):
    words = [w.lower() for w in WORD_RE.findall(line)]
    if len(words) < 2:
        return False
    return not any(w in STRICT_ENGLISH for w in words)


def normalize(line):
    line = re.sub(r"\{[0-9]+\}", " ", line)
    line = re.sub(r"\[[^\]]*\]", " ", line)
    line = re.sub(r"[0-9+*#]", " ", line)
    line = line.replace("_", " ").replace("|", " ").replace("=", " ")
    line = re.sub(r"\s+", " ", line).strip()
    return line


def extract(path, start, end, out_name):
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    body = lines[start - 1:end]
    kept = []
    for l in body:
        if not l.strip() or not is_latin(l):
            continue
        n = normalize(l)
        if len(WORD_RE.findall(n)) >= 2:
            kept.append(n)
    out = "\n".join(kept) + "\n"
    (DATA / out_name).write_text(out, encoding="utf-8")
    nwords = sum(len(WORD_RE.findall(l)) for l in kept)
    print(f"{path.name}: lines {start}-{end}, kept {len(kept)} lines, {nwords} words -> {out_name}")


def main():
    extract(DATA / "pg39355_cicero_catilina.txt", 562, 2185, "latin_lm.txt")
    extract(DATA / "pg25861_gellius.txt", 215, 1097, "latin_plain.txt")


if __name__ == "__main__":
    main()
