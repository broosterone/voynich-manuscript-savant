"""Q39 verdicts from data/results.json, following PRE-REGISTRATION.md."""
import json
import os

D = os.path.join(os.path.dirname(__file__), "..", "data")
PUB = {"total": 0.020213669872514838647262754704409426071908506649431,
       "length": 0.012383034999514794490981479654200809517541763142879,
       "within": 0.0078306348730000441562812750502086165543667435065561}


def main():
    with open(os.path.join(D, "results.json")) as fh:
        res = json.load(fh)
    rows = {}
    for name, rd in res["readings"].items():
        h = rd["hebrew"]
        length_dominated = h["length"] >= h["within"]
        rank = h["rank_equal"]
        if rank <= 10:
            lab = "REPETITION-SURVIVES"
        elif rank > 50:
            lab = "REPETITION-WEAK"
        else:
            lab = "AMBIGUOUS"
        rows[name] = {"length_dominated": length_dominated, "label": lab,
                      "rank_equal": rank}
        print("%-9s length_dominated=%s label=%s rank=%s" %
              (name, length_dominated, lab, rank))
    ranks = [r["rank_equal"] for r in rows.values() if r["rank_equal"] is not None]
    print("rank range:", min(ranks), max(ranks),
          "TRANSCRIPTION-SENSITIVE:", max(ranks) - min(ranks) > 20)
    print("all survived:", all(r["label"] == "REPETITION-SURVIVES" for r in rows.values()))
    print("all dominated+weak:", all(r["length_dominated"] and r["label"] == "REPETITION-WEAK"
                                     for r in rows.values()))
    # anchor precision
    rk = res["readings"]["RK-raw"]["hebrew"]
    for k in PUB:
        print("anchor", k, "mine", rk[k], "published", PUB[k],
              "diff", abs(rk[k] - PUB[k]))
    # exact additivity
    worst = 0.0
    for name, rd in res["readings"].items():
        for ref, v in rd["distances"].items():
            if v["total"] != float("inf"):
                worst = max(worst, abs(v["total"] - (v["length"] + v["within"])))
    print("max |total - (length+within)| over all reading/reference pairs:", worst)
    with open(os.path.join(D, "verdicts.json"), "w") as fh:
        json.dump(rows, fh, indent=1)


if __name__ == "__main__":
    main()
