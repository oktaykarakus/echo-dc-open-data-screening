"""EXP-3 (Spatial Accessibility specification variants) and EXP-4 (project diagnostics + exact log decomposition). PROTOCOL_R1 §5-6."""
import math, json
import numpy as np, pandas as pd
from r_lib import *
require_gates("G1", "G4", "G5")

df = load_table(); o, _ = baseline(df)
fid = o.facility_id.to_numpy(); ctry = o.country.to_numpy(); n = len(o)
base_rank = o.echo_dc_rank_equal.to_numpy()
wo, wf = eq_weights()
Oc = sum(wo[c] * o[c].to_numpy() for c in wo)
cmp_, rd, rv, pp = (o[c].to_numpy() for c in ("norm_urban_compactness_2p5km", "norm_major_road_density_2p5km",
                                               "norm_nearest_major_road_distance_m", "norm_pop_density_2p5km"))
assert df[["major_road_density_2p5km_km_per_km2", "nearest_major_road_distance_m"]].notna().all().all(), "reversal would turn zero-filled missing roads into best values"
VAR = {"V0_original": (cmp_ + rd + rv + pp) / 4, "V1_roads_excluded": (cmp_ + pp) / 2,
       "V2_both_roads_reversed": (cmp_ + (1 - rd) + (1 - rv) + pp) / 4, "V3_compactness_only": cmp_,
       "V4_density_reversed_only": (cmp_ + (1 - rd) + rv + pp) / 4, "V5_distance_reversed_only": (cmp_ + rd + (1 - rv) + pp) / 4}
assert np.allclose(VAR["V0_original"], o.feasibility_score_equal), "V0 must equal implemented Spatial Accessibility"

def rank_of(raw):
    return pd.Series(raw).rank(ascending=False, method="first").astype(int).to_numpy()

raws, ranks = {}, {}
for k, A in VAR.items():
    raws[k] = np.sqrt((Oc + EPS) * (A + EPS)); ranks[k] = rank_of(raws[k])
assert (ranks["V0_original"] == base_rank).all()
# V1 must reproduce Table 3 road ablation
d3 = pd.read_csv(PDR / "results" / "d3_ablation_summary.csv").set_index("family").loc["road_accessibility"]
m1 = compare(base_rank, ranks["V1_roads_excluded"])
assert abs(m1["spearman"] - d3.spearman) < 1e-6 and m1["top_decile_overlap"] == d3.top_decile_overlap

# ---- French benchmark for each variant ----
lab = load_labels(); idx = {f: i for i, f in enumerate(fid)}
l = lab[lab.status_2500 != "indeterminate"].copy(); ii = l.facility_id.map(idx).to_numpy(); y = (l.status_2500 == "positive").astype(int).to_numpy()
popraw = df.pop_density_2p5km.to_numpy()
VV = {"P": popraw[ii], **{k: raws[k][ii] for k in VAR}}
def fn(j):
    yy = y[j]
    if yy.min() == yy.max(): return {}
    r = {f"auc|{k}": FL.auc(yy, v[j]) for k, v in VV.items()}
    for k in VAR:
        r[f"dP|{k}"] = r[f"auc|{k}"] - r["auc|P"]; r[f"dV0|{k}"] = r[f"auc|{k}"] - r["auc|V0_original"]
    return r
pt, ci, nv, G = block_boot(l.block50.values, fn, 2000, seed_for(3, 1))
k10 = n_top(n); rows = []
for k in VAR:
    m = compare(base_rank, ranks[k]); A = VAR[k]
    m.update(variant=k, spearman_A_vs_V0=float(pd.Series(A).corr(pd.Series(VAR["V0_original"]), method="spearman")),
             fr_auc=pt[f"auc|{k}"], fr_auc_lo=ci[f"auc|{k}"][0], fr_auc_hi=ci[f"auc|{k}"][1],
             fr_dauc_vs_P=pt[f"dP|{k}"], fr_dauc_vs_P_lo=ci[f"dP|{k}"][0], fr_dauc_vs_P_hi=ci[f"dP|{k}"][1],
             fr_dauc_vs_V0=pt[f"dV0|{k}"], fr_dauc_vs_V0_lo=ci[f"dV0|{k}"][0], fr_dauc_vs_V0_hi=ci[f"dV0|{k}"][1], boot_valid=nv[f"dP|{k}"], blocks=G,
             top_decile_by_country=";".join(f"{c}:{v}" for c, v in pd.Series(ctry[ranks[k] <= k10]).value_counts().items()))
    rows.append(m)
pd.DataFrame(rows).to_csv(RES / "exp3_variants.csv", index=False)

# ---- project records: EXP-3 ranks + EXP-4 diagnostics ----
pr_all = project_records()
pr_all["primary_case"] = pr_all.case_id.isin([f"E0{i}" for i in range(1, 9)])
pr = pr_all
pos = {f: i for i, f in enumerate(fid)}
NORM = list(dict.fromkeys(S.OPP + S.FEAS))
pct = {c: o[c].rank(pct=True).to_numpy() * 100 for c in NORM}
RAWC = {"pop_density_2p5km": "pop_density_2p5km", "built_pct_2p5km": "built_pct_2p5km", "dw_built_pct_2p5km": "dw_built_pct_2p5km",
        "hotmaps_heat_sum_2p5km": "hotmaps_heat_sum_2p5km", "nearest_major_road_distance_m": "nearest_major_road_distance_m",
        "major_road_density_2p5km_km_per_km2": "major_road_density_2p5km_km_per_km2"}
opp_rank = rank_of(Oc); acc_rank = rank_of(VAR["V0_original"])
crank = pd.Series(base_rank).groupby(ctry).rank(method="first").astype(int).to_numpy(); cn = pd.Series(ctry).map(pd.Series(ctry).value_counts()).to_numpy()
rec = []
for _, r in pr.iterrows():
    i = pos[r.facility_id]
    d = {"case_id": r.case_id, "project": r.facility, "facility_id": r.facility_id, "name": r["name"], "country": ctry[i],
         "score": raws["V0_original"][i], "rank_europe": int(base_rank[i]), "rank_country": int(crank[i]), "country_n": int(cn[i]),
         "O": Oc[i], "A_spatial_accessibility": VAR["V0_original"][i], "rank_O": int(opp_rank[i]), "rank_A": int(acc_rank[i]),
         "campus_group": r.campus_group, "primary_case": bool(r.primary_case)}
    for c in NORM: d[f"pct_{c.replace('norm_', '')}"] = round(pct[c][i], 1); d[c] = o[c].iloc[i]
    for c in RAWC: d[f"raw_{c}"] = df[c].iloc[i]
    for k in VAR: d[f"rank_{k}"] = int(ranks[k][i])
    rec.append(d)
R = pd.DataFrame(rec); R.to_csv(RES / "exp4_records.csv", index=False)
assert R.primary_case.sum() == 13
proj = R[R.primary_case].groupby(["case_id", "project"]).agg(n_records=("facility_id", "size"), median_rank=("rank_europe", "median"),
                                             best_rank=("rank_europe", "min"), worst_rank=("rank_europe", "max"),
                                             **{f"median_rank_{k}": (f"rank_{k}", "median") for k in VAR}).reset_index()
proj.to_csv(RES / "exp3_project_ranks.csv", index=False)

# ---- EXP-4 exact decomposition ----
X = o[NORM].to_numpy()
def comp(x):  # x: vector over NORM
    xo = sum(wo[c] * x[NORM.index(c)] for c in wo); xa = sum(wf[c] * x[NORM.index(c)] for c in wf); return xo, xa
def logmean(a, b): return a if abs(a - b) < 1e-15 else (a - b) / (math.log(a) - math.log(b))
refs = {"marginal_median_profile": np.median(X, axis=0), "median_ranked_record": X[np.flatnonzero(base_rank == 608)[0]]}
# G5: score reconstruction
recon = np.sqrt((X @ np.array([wo.get(c, 0) for c in NORM]) + EPS) * (X @ np.array([wf.get(c, 0) for c in NORM]) + EPS))
g5 = float(np.max(np.abs(recon - o.echo_dc_score_raw_equal.to_numpy())))
assert g5 < 1e-12
dec = []
for refname, xr in refs.items():
    Or, Ar = comp(xr); Sr = math.sqrt((Or + EPS) * (Ar + EPS))
    for _, r in R.iterrows():
        x = X[pos[r.facility_id]]; Oi, Ai = comp(x); Si = math.sqrt((Oi + EPS) * (Ai + EPS))
        LO, LA = logmean(Oi + EPS, Or + EPS), logmean(Ai + EPS, Ar + EPS)
        terms = {}
        for c in wo: terms[f"O:{c.replace('norm_', '')}"] = 0.5 * wo[c] * (x[NORM.index(c)] - xr[NORM.index(c)]) / LO
        for c in wf: terms[f"A:{c.replace('norm_', '')}"] = 0.5 * wf[c] * (x[NORM.index(c)] - xr[NORM.index(c)]) / LA
        tot = math.log(Si) - math.log(Sr); err = abs(sum(terms.values()) - tot)
        assert err < 1e-10, (r.facility_id, err)
        dec.append({"reference": refname, "S_ref": Sr, "O_ref": Or, "A_ref": Ar, "case_id": r.case_id, "project": r.project, "facility_id": r.facility_id,
                    "primary_case": bool(r.primary_case), "S": Si, "log_ratio_total": tot, "O_term": 0.5 * (math.log(Oi + EPS) - math.log(Or + EPS)),
                    "A_term": 0.5 * (math.log(Ai + EPS) - math.log(Ar + EPS)), "closure_error": err, **terms})
pd.DataFrame(dec).to_csv(RES / "exp4_decomposition.csv", index=False)
json.dump({"G5_max_abs_score_reconstruction_error": g5, "V1_reproduces_table3": True,
           "median_ranked_record": fid[np.flatnonzero(base_rank == 608)[0]]}, open(RES / "exp34_meta.json", "w"), indent=1)
fingerprint([RES / f for f in ("exp3_variants.csv", "exp3_project_ranks.csv", "exp4_records.csv", "exp4_decomposition.csv", "exp34_meta.json")])
print("EXP-3/4 done; G5", g5)
