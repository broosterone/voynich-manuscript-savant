
import json, collections, statistics

def load(path):
    rows = []
    with open(path) as f:
        for line in f:
            rows.append(json.loads(line))
    return rows

for tp in ["zl", "it"]:
    rows = load(f"/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave4/b7-paragraphs/data/paragraphs_{tp}.jsonl")
    bypage = collections.defaultdict(list)
    for r in rows:
        bypage[r["page"]].append(r)
    # sort by start line
    for p in bypage:
        bypage[p].sort(key=lambda r: r["start"])
    npages = len(bypage)
    per_page_counts = collections.Counter(len(v) for v in bypage.values())
    # adjacency: consecutive paragraphs in same page, check start == prev end + 1
    adjacent = 0; gap = 0; gap_details = []
    chain_pairs = 0
    for p, paras in bypage.items():
        for a, b in zip(paras, paras[1:]):
            chain_pairs += 1
            if b["start"] == a["end"] + 1:
                adjacent += 1
            else:
                gap += 1
                gap_details.append((p, a["end"], b["start"]))
    print(tp, "paragraphs", len(rows), "pages", npages)
    print("  paragraphs per page:", dict(sorted(per_page_counts.items())))
    print("  consecutive pairs on same page:", chain_pairs, "line-adjacent:", adjacent, "gapped:", gap)
    print("  first 10 gaps:", gap_details[:10])
    print("  sections:", dict(collections.Counter(r["section"] for r in rows)))
    print("  langs:", dict(collections.Counter(r["lang"] for r in rows)))
