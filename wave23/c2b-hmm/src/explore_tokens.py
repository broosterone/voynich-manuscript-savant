import sys, json
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import DATA, read_cipher, read_truth_tokens
from collections import Counter
lines = read_cipher(DATA + "/dev_cipher.txt")
tokens = [t for l in lines for t in l]
types = Counter(tokens)
print("tokens", len(tokens), "types", len(types))
print("length dist of types", sorted(Counter(len(t) for t in types).items()))
print("top types", types.most_common(10))
print("total chars", sum(len(t) for t in tokens), "distinct chars", sorted(set(''.join(tokens))))
