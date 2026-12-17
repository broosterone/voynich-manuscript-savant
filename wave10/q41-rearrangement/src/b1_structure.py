import json, sys
sys.path.insert(0, "src")
from common import *

N = 20000
res = {}
for name in ["ZL", "IT", "GC"]:
    toks = load_manuscript(name)
    res["manuscript_" + name] = class_stats(toks)

latin = clean_alpha(load_latin(N))
italian = clean_alpha(load_italian(N))
for lang, toks in [("Latin", latin), ("Italian", italian)]:
    res["plain_" + lang] = class_stats(toks)
    for mode in ["ana1", "ana2", "ana3"]:
        res["%s_%s" % (mode, lang)] = class_stats(anagram_cipher(toks, mode))
    res["rand_" + lang] = class_stats(random_multiset(anagram_cipher(toks, "ana1")))

json.dump(res, open("data/b1_structure.json", "w"), indent=1, ensure_ascii=False)
for k, v in res.items():
    print(k, {kk: v[kk] for kk in ("tokens","types","classes","compression","token_weighted_class_size","share_tokens_multi_type_class","max_class_types")})
