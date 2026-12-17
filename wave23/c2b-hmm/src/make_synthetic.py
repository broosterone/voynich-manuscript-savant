"""Known-answer control: sample plaintext from the Latin trigram LM,
encrypt with the Naibbe encoder, write cipher/truth files."""
import sys, random
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/data")
from common import DATA, NgramLM, clean_line
import numpy as np
import naibbe

text = clean_line(open(DATA + "/latin_lm.txt").read())
lm = NgramLM(text, order=3)
rng = np.random.default_rng(20261216)
batis = list(lm.vocab)

def sample_line(nchars):
    ctx = ""
    out = []
    for _ in range(nchars):
        probs = []
        for ch in batis:
            probs.append(lm.logp(ch, ctx))
        p = np.exp(np.array(probs) - np.max(probs)); p /= p.sum()
        ch = batis[int(rng.choice(len(batis), p=p))]
        out.append(ch)
        ctx = (ctx + ch)[-2:]
    return "".join(out)

glyph_map = naibbe.load_glyph_table(DATA + "/naibbe_tables.csv")
prng = random.Random(20261216)
lines = []
for i in range(300):
    lines.append(sample_line(55))
cipher_lines, truth_lines = [], []
for line in lines:
    toks, stats, ngrams = naibbe.encrypt_naibbe(line, glyph_map, prng, use_78=True, unambiguous=True)
    cipher_lines.append(" ".join(toks))
    # truth tokens = the ngrams (1-2 letters each)
    truth_lines.append(ngrams)
open(DATA + "/synth_cipher.txt", "w").write("\n".join(cipher_lines) + "\n")
open(DATA + "/synth_truth.txt", "w").write("\n".join(lines) + "\n")
import json
json.dump(truth_lines, open(DATA + "/synth_truth_tokens.json", "w"))
print("lines", len(cipher_lines), "tokens", sum(len(l.split()) for l in cipher_lines),
      "letters", sum(len(x) for x in lines))
