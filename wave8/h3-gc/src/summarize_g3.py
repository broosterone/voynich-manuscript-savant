"""Compact pre-registered verdict table from data/g3_results_{main,full}.json."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"


def row(res):
    obs = res["observed"]["mi_within"]["delta"]
    pos = res["pos"]["mi_within"]
    uni = res["uni"]["mi_within"]
    return {
        "corpus": res["corpus"], "tag": res["tag"], "glyph_mode": res["glyph_mode"],
        "N": res["N_tokens"], "lines": res["N_lines"], "V": res["V"],
        "pairs": res["n_within_pairs"],
        "obs": round(obs, 4),
        "pos_mean": round(pos["mean"], 4),
        "pos_q025": round(pos["q025"], 4), "pos_q975": round(pos["q975"], 4),
        "uni_mean": round(uni["mean"], 4),
        "verdict": res["verdict_mi_within"],
        "obs_minus_pos": round(obs - pos["mean"], 4),
        "nmi_obs": round(res["position_nmi"]["observed"], 4),
        "nmi_pos": round(res["position_nmi"]["pos_mean"], 4),
        "h2_obs": round(res["observed"]["h2"], 4), "h2_pos": round(res["pos"]["h2"]["mean"], 4),
        "Hw_obs": round(res["observed"]["H_word"], 4), "Hw_pos": round(res["pos"]["H_word"]["mean"], 4),
        "break_obs": round(res["observed"]["mi_break"]["delta"], 4),
        "break_pos": round(res["pos"]["mi_break"]["mean"], 4),
    }


def main(which):
    d = json.load(open(DATA / f"g3_results_{which}.json"))
    for res in d.values():
        print(json.dumps(row(res)))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
