"""Render data/results.json into markdown tables for REPORT.md."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
R = json.loads((HERE / "data" / "results.json").read_text())


def f(v, nd=4):
    if v is None:
        return "n/a"
    if isinstance(v, float):
        return f"{v:.{nd}f}"
    return str(v)


def row(name, d, keys):
    return "| " + name + " | " + " | ".join(f(d.get(k)) for k in keys) + " |"


def decision(d):
    share = d.get("share_cell")
    dcm = d.get("delta_cmi_cell")
    if share is None:
        return "share undefined"
    if dcm is not None and dcm <= 0.02 and share <= 0.20:
        return "POSITION-MEDIATED"
    if share <= 0.50:
        return "PARTIALLY POSITION-MEDIATED"
    return "NOT POSITION-MEDIATED"


order = [k for k in R if k != "ZL_lengths"]
print("## Word level (pooled vocabulary, min count 5)\n")
print("| corpus | pairs | Delta_MI | CMI | cell-null | Delta_CMI | share | p | decision |")
print("|---|---|---|---|---|---|---|---|---|")
for k in order:
    d = R[k]["word"]
    print(f"| {k} | {R[k]['n_pairs']} | {f(d['delta_mi'])} | {f(d['cmi_obs'])} | "
          f"{f(d['cmi_cell_mean'])} | {f(d['delta_cmi_cell'])} | {f(d['share_cell'])} | "
          f"{f(d['p_cell'])} | {decision(d)} |")
print("\n## Pre-registered surrogate calibration\n")
print("| corpus | CMI | surrogate | Delta_CMI | share | p |")
print("|---|---|---|---|---|---|")
for k in order:
    d = R[k]["word"]
    print(f"| {k} | {f(d['cmi_obs'])} | {f(d['cmi_surr_mean'])} | {f(d['delta_cmi_surr'])} | "
          f"{f(d['share_surr'])} | {f(d['p_pos_surr'])} |")
print("\n## Glyph-boundary S_dep (E1 statistic)\n")
print("| corpus | S_dep | Delta_dep | CMI | cell-null | Delta_CMI | share | p |")
print("|---|---|---|---|---|---|---|---|")
for k in order:
    d = R[k]["glyph"]
    print(f"| {k} | {f(d['dep_obs'])} | {f(d['delta_dep'])} | {f(d['cmi_obs'])} | "
          f"{f(d['cmi_cell_mean'])} | {f(d['delta_cmi_cell'])} | {f(d['share_cell'])} | "
          f"{f(d['p_cell'])} |")
print("\n## Reverse MI (position vs word class)\n")
print("| corpus | class | n | classes | MI | H | NMI | perm mean | delta | p |")
print("|---|---|---|---|---|---|---|---|---|---|")
for k in order:
    if "reverse" not in R[k]:
        continue
    for name, d in R[k]["reverse"].items():
        print(f"| {k} | {name} | {d['n']} | {d['n_classes']} | {f(d['mi'])} | "
              f"{f(d['h_class'])} | {f(d['nmi'])} | {f(d['mi_perm_mean'])} | "
              f"{f(d['delta'])} | {f(d['p'])} |")
print("\n## Fine position conditioning (i, n-1-i capped at 8)\n")
print("| corpus | cells | CMI | cell-null | Delta_CMI | p |")
print("|---|---|---|---|---|---|")
for k in order:
    d = R[k].get("fine_position")
    if not d:
        continue
    print(f"| {k} | {d['n_cells']} | {f(d['cmi_obs'])} | {f(d['cmi_cell_mean'])} | "
          f"{f(d['delta_cmi_cell'])} | {f(d['p_cell'])} |")
print("\n## Vocabulary sensitivity (word level, share_cell)\n")
print("| corpus | k=2 | k=5 | k=20 | full |")
print("|---|---|---|---|---|")
for name in ("ZL", "IT", "LATIN"):
    vals = []
    for k in ("2", "5", "20", "1"):
        key = f"{name}/n5_v{k}" if k != "5" else f"{name}/n5"
        vals.append(f(R[key]["word"]["share_cell"]))
    print(f"| {name} | " + " | ".join(vals) + " |")
