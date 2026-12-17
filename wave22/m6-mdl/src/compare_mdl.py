#!/usr/bin/env python3
"""Apply the preregistered M6 scalar/profile gates to the evidence inventory."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
evidence = json.loads((root / "data" / "evidence.json").read_text())
target = evidence["registered_thresholds"]["sdep_target_bits"]
tol = evidence["registered_thresholds"]["sdep_tolerance_bits"]
rows = []
for item in evidence["candidates"]:
    value = item.get("sdep")
    if value is None:
        scalar = "not assessed"
        delta = None
    else:
        delta = abs(value - target)
        if delta <= tol:
            scalar = "within tolerance" if item.get("validated") else "nominal match; validation incomplete"
        elif item.get("measure_type") == "maximum synthetic upper bound" and value < target - tol:
            scalar = "upper bound below target"
        else:
            scalar = "outside tolerance"
    profile = item.get("profile_status", "not assessed")
    rows.append({
        "id": item["id"],
        "family": item["family"],
        "variant": item["variant"],
        "sdep_bits": value,
        "absolute_distance_from_target": delta,
        "scalar_status": scalar,
        "full_profile_status": profile,
        "explanatory_eligible": bool(item.get("explanatory_eligible")),
        "native_complexity": item.get("burden"),
        "source": item.get("source"),
    })
full_winners = [r["id"] for r in rows if r["scalar_status"] == "within tolerance" and r["full_profile_status"] == "pass" and r["explanatory_eligible"]]
scalar_matches = [r["id"] for r in rows if r["scalar_status"] == "within tolerance"]
nominal_matches = [r["id"] for r in rows if r["scalar_status"] == "nominal match; validation incomplete"]
result = {
    "target_bits": target,
    "tolerance_bits": tol,
    "formal_cross_family_mdl_bits_available": False,
    "full_profile_winners": full_winners,
    "validated_scalar_matches": scalar_matches,
    "unconfirmed_scalar_candidates": nominal_matches,
    "rows": rows,
    "verdict": "No full-profile MDL winner; native complexity units and held-out residual code lengths are not comparable in the available reports.",
}
(root / "data" / "analysis.json").write_text(json.dumps(result, indent=2))
print(json.dumps({"full_profile_winners": full_winners, "validated_scalar_matches": scalar_matches, "unconfirmed_scalar_candidates": nominal_matches, "verdict": result["verdict"]}, indent=2))
