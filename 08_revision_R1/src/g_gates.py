"""Reproduction gates G1-G4 (PROTOCOL_R1 §1). Writes results/g_gates.json; exits non-zero on failure."""
import json, sys
import numpy as np, pandas as pd
from r_lib import *

res = {}
# ---- G1: Table 3 ablations ----
df = load_table(); o, _ = baseline(df); base = o.echo_dc_rank_equal.to_numpy()
wo, wf = eq_weights()
fam = {"heat_demand": ["norm_heat_sum_2p5km", "norm_hdd_2024"],
       "anchors": ["norm_anchor_count_2p5km", "norm_anchor_diversity_2p5km", "norm_nearest_anchor_distance_m"],
       "urban_compactness": ["norm_urban_compactness_2p5km"],
       "road_accessibility": ["norm_major_road_density_2p5km", "norm_nearest_major_road_distance_m"],
       "[sub] hotmaps_only": ["norm_heat_sum_2p5km"], "[sub] hdd_only": ["norm_hdd_2024"]}
d3 = pd.read_csv(PDR / "results" / "d3_ablation_summary.csv").set_index("family")
g1 = {}
for f, cols in fam.items():
    a = adjust(wo, [c for c in cols if c in wo]); b = adjust(wf, [c for c in cols if c in wf])
    m = compare(base, score_from_norm(o, a, b)["rank"].to_numpy())
    ref = d3.loc[f]
    ok = (abs(m["spearman"] - ref.spearman) < 1e-6 and m["top_decile_overlap"] == ref.top_decile_overlap
          and m["top20_overlap"] == ref.top20_overlap and abs(m["median_abs_drank"] - ref.median_abs_drank) < 1e-9)
    g1[f] = {"ok": bool(ok), **m}
res["G1"] = {"pass": all(v["ok"] for v in g1.values()), "rows": g1}

# ---- G2/G3: French benchmark ----
lab, dfa, vals, pos = french_frame()
ARMS = FL.ARMS + FL.DESCR
def sub(status):
    l = lab[lab[status] != "indeterminate"]; ii = l.inv.values
    return (l[status] == "positive").astype(int).values, {a: vals[a][ii] for a in ARMS}, {a: pos[a][ii] for a in ARMS}, l
y, v, p, l = sub("status_2500")
seed = int(np.random.SeedSequence([20261107, 50, 1, 0]).generate_state(1)[0])
pt, ci, info = FL.block_bootstrap(y, v, p, l.block50.values, ARMS, 2000, seed)
ref = pd.read_csv(PF / "results" / "f2b_five_arm_auc.csv").set_index("arm")
g2 = {a: abs(round(pt[f"auc|{a}"], 4) - ref.loc[a, "AUC"]) < 1e-4 for a in ARMS}
g2["dAUC_A_point"] = abs(round(pt["dauc|A"], 4) - ref.loc["A", "dAUC_vs_P"]) < 1e-4
g2["dAUC_A_ci50"] = (abs(ci["dauc|A"][0] - ref.loc["A", "dAUC_ci90_lo_50km"]) < 1e-4 and abs(ci["dauc|A"][1] - ref.loc["A", "dAUC_ci90_hi_50km"]) < 1e-4)
res["G2"] = {"pass": all(g2.values()), "checks": g2, "dAUC_A": pt["dauc|A"], "ci": ci["dauc|A"], "skipped": info["skipped"]}
y1, v1, p1, l1 = sub("status_1000")
seed1 = int(np.random.SeedSequence([20261107, 50, 11, 0]).generate_state(1)[0])   # variants index 1 + 10
pt1, ci1, _ = FL.block_bootstrap(y1, v1, p1, l1.block50.values, ARMS, 2000, seed1)
s = pd.read_csv(PF / "results" / "f2b_sensitivity.csv").set_index("variant").loc["S3_threshold_1000m"]
g3 = {"n": len(y1) == s.n_evaluated, "pos": int(y1.sum()) == s.n_positive, "dAUC_A": abs(pt1["dauc|A"] - s.dAUC_A) < 1e-4,
      "ci_lo": abs(ci1["dauc|A"][0] - s.dAUC_A_lo) < 1e-4, "ci_hi": abs(ci1["dauc|A"][1] - s.dAUC_A_hi) < 1e-4}
res["G3"] = {"pass": all(g3.values()), "checks": g3, "dAUC_A": pt1["dauc|A"], "ci": ci1["dauc|A"]}

# ---- G5: implemented score vs independently stored Phase B scores ----
b0qa = pd.read_csv(PB / "results" / "scores_B0QA.csv")
assert (b0qa.facility_id.to_numpy() == o.facility_id.to_numpy()).all()
g5 = float(np.max(np.abs(b0qa.echo_dc_score_raw_equal.to_numpy() - o.echo_dc_score_raw_equal.to_numpy())))
res["G5"] = {"pass": g5 < 1e-12, "max_abs_diff_vs_stored_B0QA": g5}

# ---- G4: project record ranks at four radii ----
pr = project_records(); g4 = {}
for sc, col in zip(SCALES, ["rank_1km", "rank_2p5km", "rank_5km", "rank_10km"]):
    out, _ = M.score_scale(df, sc)
    r = dict(zip(out.facility_id, out.echo_dc_rank_equal))
    g4[sc] = bool(all(r[f] == rk for f, rk in zip(pr.facility_id, pr[col])))
res["G4"] = {"pass": all(g4.values()), "checks": g4, "n_records": len(pr)}

json.dump(res, open(RES / "g_gates.json", "w"), indent=1, default=float)
fingerprint([RES / "g_gates.json"])
print({k: v["pass"] for k, v in res.items()})
sys.exit(0 if all(v["pass"] for v in res.values()) else 1)
