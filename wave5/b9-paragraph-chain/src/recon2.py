
import json, collections
for tp in ["zl","it"]:
    rows=[json.loads(l) for l in open(f"/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave4/b7-paragraphs/data/paragraphs_{tp}.jsonl")]
    print(tp, "min words", min(r["n_words"] for r in rows), "empty lines?", any(any(len(ln)==0 for ln in r["lines"]) for r in rows))
    # is file in manuscript order? first appearance order of pages
    seen=[]; 
    for r in rows:
        if not seen or seen[-1]!=r["page"]:
            if r["page"] in seen: print("  page revisited", r["page"])
            seen.append(r["page"])
    print("  pages in first-appearance order:", len(seen), "unique", len(set(seen)))
    # check words field equals flatten(lines)
    bad=sum(1 for r in rows if r["words"]!=[w for ln in r["lines"] for w in ln])
    print("  words != flatten(lines):", bad)
    # paragraph counts per page for ZL to reuse later
print("manifest pages?", )
