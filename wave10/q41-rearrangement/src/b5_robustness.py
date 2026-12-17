"""Pre-registered robustness pass: all clean tokens (P0 filter dropped), 500 perms."""
import json, sys
sys.path.insert(0, "src")
from common import *
import b3_consistency as b3

b3.N_PERM = 500
out = {}
for name in ["ZL", "IT", "GC"]:
    toks = load_manuscript(name, main=False)
    out[name] = {"class_stats": class_stats(toks), "consistency": b3.consistency(toks, name + "_all")}
json.dump(out, open("data/b5_robustness.json", "w"), indent=1)
for k, v in out.items():
    c = v["consistency"]
    print(k, v["class_stats"]["tokens"], "cand", c["candidates"]["mean"], "self", c["self"]["mean"],
          "rand", c["rand"]["mean"], "p", c["perm_p"], "mid", c["gate_midpoint"],
          "pass", c["gate_pass_vs_rand"], c["gate_pass_effect"])
