"""Q39 summary tables from data/results.json."""
import json
import os

D = os.path.join(os.path.dirname(__file__), "..", "data")


def load(name):
    with open(os.path.join(D, name)) as fh:
        return json.load(fh)


def rank_within(reading):
    dist = reading["distances"]
    heb = dist["udhr-heb.txt.tra"]["within"] if "udhr-heb.txt.tra" in dist else None
    if heb is None:
        return None
    vals = {k: v["within"] for k, v in dist.items()}
    return 1 + sum(1 for v in vals.values() if v < heb - 1e-12)


def main():
    res = load("results.json")
    print("| reading | tokens | d_total | d_length | d_within | within share | equal | rank total | rank within | rank equal | eligible |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for name, rd in res["readings"].items():
        h = rd["hebrew"]
        rw = rank_within(rd)
        print("| %s | %d | %.5f | %.5f | %.5f | %.1f%% | %.5f | %d | %d | %s | %d |"
              % (name, rd["tokens"], h["total"], h["length"], h["within"],
                 100 * h["within"] / h["total"], h["equal"], h["rank_total"], rw,
                 h["rank_equal"], h["eligible_equal"]))
    print()
    for name, rd in res["readings"].items():
        print(name, "top5 equal:", [(k.replace("udhr-", "").replace(".txt.tra", ""), round(v, 5)) for k, v in rd["top5_equal"]])
    print()
    for name, rd in res["readings"].items():
        print(name, "controls:", {k: {kk: (round(vv, 5) if isinstance(vv, float) else vv) for kk, vv in v.items() if kk in ("total", "length", "within", "equal")} for k, v in rd["controls"].items()})


if __name__ == "__main__":
    main()
