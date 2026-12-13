"""EXP-2: heat-demand vintage scenarios (PROTOCOL_R1 §4 + Amendment A1) and road-snapshot comparison (EXP-2b).
Robustness under ASSUMED changes; scenario ranges are NOT confidence intervals for current demand."""
import math, json
import numpy as np, pandas as pd
from pyproj import Transformer
from r_lib import *
require_gates("G1", "G2")

df = load_table(); n = len(df); fid = df.facility_id.to_numpy(); ctry = df.country.to_numpy()
wo, wf = eq_weights(); k10, k20 = n_top(n), int(math.ceil(0.2 * n))
HEAT = {s: f"hotmaps_heat_sum_{s}" for s in SCALES}
# fixed (non-heat) normalised indicators per radius + original heat normalisation parameters
NORM, PAR, H0 = {}, {}, {}
for s in SCALES:
    nn = S.normalise(M.scale_inputs(df, s)); NORM[s] = nn
    h = df[HEAT[s]].astype(float); H0[s] = h.to_numpy()
    lg = np.log1p(h); PAR[s] = (lg.quantile(0.05), lg.quantile(0.95))
    assert np.allclose(nn.norm_heat_sum_2p5km.to_numpy(), S.robust_minmax_log(h).fillna(0).to_numpy())
OPP_OTHER = {s: sum(wo[c] * NORM[s][c].to_numpy() for c in wo if c != "norm_heat_sum_2p5km") for s in SCALES}
A_ = {s: sum(wf[c] * NORM[s][c].to_numpy() for c in wf) for s in SCALES}
wh = wo["norm_heat_sum_2p5km"]

def norm_heat(h, s, mode):
    lg = np.log1p(h)
    if mode == "frozen": lo, hi = PAR[s]
    else: lo, hi = np.nanquantile(lg, 0.05), np.nanquantile(lg, 0.95)
    x = np.clip((lg - lo) / (hi - lo), 0, 1); return np.nan_to_num(x, nan=0.0)

def score(mult, s, mode):
    O = OPP_OTHER[s] + wh * norm_heat(H0[s] * mult, s, mode)
    return np.sqrt((O + EPS) * (A_[s] + EPS))

def rank_of(raw): return pd.Series(raw).rank(ascending=False, method="first").astype(int).to_numpy()
base_raw = {s: score(np.ones(n), s, "frozen") for s in SCALES}
base_rank = {s: rank_of(base_raw[s]) for s in SCALES}
o_ref, _ = baseline(df); assert (base_rank["2p5km"] == o_ref.echo_dc_rank_equal.to_numpy()).all()
stable0 = np.all([base_rank[s] <= k10 for s in SCALES], axis=0)

# French
lab = load_labels(); l = lab[lab.status_2500 != "indeterminate"]
ii = l.facility_id.map({f: i for i, f in enumerate(fid)}).to_numpy(); y = (l.status_2500 == "positive").to_numpy()
popf = df.pop_density_2p5km.to_numpy()[ii]; aucP = FL.auc(y, popf)
base_top_fr = (base_rank["2p5km"] <= k10)[ctry == "FR"].sum(); base_top_gb = (base_rank["2p5km"] <= k10)[ctry == "GB"].sum()

def metrics(mult, mode, multiscale=False):
    raw = score(mult, "2p5km", mode); r = rank_of(raw); b = base_rank["2p5km"]; ad = np.abs(r - b)
    m = {"rho": float(stats.spearmanr(b, r)[0]), "top10_overlap": int(((b <= k10) & (r <= k10)).sum()),
         "top20pct_overlap": int(((b <= k20) & (r <= k20)).sum()), "leaving_top10": int(((b <= k10) & (r > k10)).sum()),
         "median_abs_drank": float(np.median(ad)), "max_abs_drank": int(ad.max()),
         "top10_FR": int((r <= k10)[ctry == "FR"].sum()), "top10_GB": int((r <= k10)[ctry == "GB"].sum()),
         "fr_auc_A": FL.auc(y, raw[ii]), "fr_auc_H": FL.auc(y, (df.hotmaps_heat_sum_2p5km.to_numpy() * mult)[ii])}
    m["fr_dauc_A_P"] = m["fr_auc_A"] - aucP
    if multiscale:
        st = np.all([rank_of(score(mult, s, mode)) <= k10 for s in SCALES], axis=0)
        m["stable_n"] = int(st.sum()); m["stable_overlap_with_original"] = int((st & stable0).sum())
    return m

# ---- multiplier generators ----
tr = Transformer.from_crs(4326, 3035, always_xy=True)
X, Y = tr.transform(df.lon.to_numpy(), df.lat.to_numpy()); XY = np.column_stack([X, Y]) / 1000.0
D = np.sqrt(((XY[:, None, :] - XY[None, :, :]) ** 2).sum(-1))
CH = {}
def chol(L):
    if L not in CH:
        C = np.exp(-D / L); CH[L] = np.linalg.cholesky(C + 1e-8 * np.eye(n))  # jitter 1e-8 (Amendment A2: one duplicated coordinate pair makes C singular at 1e-10)
    return CH[L]
nat = pd.read_csv(AN / "temporal" / "national_heat_trends.csv").set_index("country")
fN = np.array([nat.ratio_SH_per_HDD.get(c, np.nan) for c in ctry]); fN = np.where(np.isfinite(fN), fN, 1.0)
fO = np.array([nat.ratio_SHWH.get(c, np.nan) for c in ctry]); fO = np.where(np.isfinite(fO), fO, 1.0)
cu, cinv = np.unique(ctry, return_inverse=True)
dens = df.pop_density_2p5km.to_numpy(); t1, t2 = np.quantile(dens, [1 / 3, 2 / 3])

cells = []
for sg in (0.05, 0.10, 0.20, 0.30):
    grade = "evidence_typical" if sg == 0.05 else "evidence_upper" if sg == 0.10 else "hypothetical_stress"
    cells.append(("S1_unstructured", f"sigma={sg}", grade, lambda r, sg=sg: np.exp(r.normal(0, sg, n) - sg ** 2 / 2)))
    for L in (10, 50):
        cells.append(("S3_spatial_GRF", f"sigma={sg};L={L}km", grade,
                      lambda r, sg=sg, L=L: np.exp(sg * (chol(L) @ r.normal(0, 1, n)) - sg ** 2 / 2)))
for tau in (0.05, 0.10, 0.15):
    cells.append(("S2a_country_random", f"tau={tau};eta=0.05", "evidence_iqr" if tau <= 0.10 else "hypothetical_stress",
                  lambda r, tau=tau: np.exp(r.normal(0, tau, len(cu))[cinv] - tau ** 2 / 2 + r.normal(0, 0.05, n) - 0.05 ** 2 / 2)))
cells.append(("S2b_national_official", "HDD-normalised;eta=0.05", "official_statistics", lambda r: fN * np.exp(r.normal(0, 0.05, n) - 0.05 ** 2 / 2)))
cells.append(("S2b_national_official", "observed_SHWH;eta=0.05", "official_statistics", lambda r: fO * np.exp(r.normal(0, 0.05, n) - 0.05 ** 2 / 2)))
DET = {"S2b_national_official|HDD-normalised;deterministic": fN, "S2b_national_official|observed_SHWH;deterministic": fO,
       "S4|D1_dense_decline_x0.85": np.where(dens > t2, 0.85, 1.0), "S4|D2_peripheral_growth_x1.15": np.where(dens <= t1, 1.15, 1.0),
       "S4|D3_both": np.where(dens > t2, 0.85, np.where(dens <= t1, 1.15, 1.0)), "systematic|uniform_x0.85": np.full(n, 0.85)}

REPS = 1000; rows = []
for ci_, (fam, par, grade, gen) in enumerate(cells):
    rng = np.random.default_rng(seed_for(2, ci_))
    ms = gen.__defaults__ is not None and fam == "S3_spatial_GRF" and "sigma=0.2;L=50" in par
    acc = {"frozen": [], "recalibrated": []}
    for _ in range(REPS):
        mlt = gen(rng)
        for mode in acc: acc[mode].append(metrics(mlt, mode, multiscale=ms))
    for mode, lst in acc.items():
        t = pd.DataFrame(lst)
        for c in t.columns:
            rows.append({"family": fam, "parameters": par, "evidence_grade": grade, "normalisation": mode, "metric": c, "reps": REPS,
                         "median": t[c].median(), "p05": t[c].quantile(0.05), "p95": t[c].quantile(0.95)})
for k, mlt in DET.items():
    for mode in ("frozen", "recalibrated"):
        m = metrics(mlt, mode, multiscale=True)
        for c, v in m.items():
            rows.append({"family": k.split("|")[0], "parameters": k.split("|")[1], "evidence_grade": "deterministic", "normalisation": mode,
                         "metric": c, "reps": 1, "median": v, "p05": v, "p95": v})
out = pd.DataFrame(rows)
ref = {"original": {"top10_FR": int(base_top_fr), "top10_GB": int(base_top_gb), "fr_auc_A": FL.auc(y, base_raw["2p5km"][ii]), "fr_dauc_A_P": FL.auc(y, base_raw["2p5km"][ii]) - aucP,
                    "stable_n": int(stable0.sum())}}
d3 = pd.read_csv(PDR / "results" / "d3_ablation_summary.csv").set_index("family").loc["[sub] hotmaps_only"]
ref["hotmaps_removed_empirical_reference"] = {"rho": float(d3.spearman), "top10_overlap": int(d3.top_decile_overlap)}
out.to_csv(RES / "exp2_scenarios.csv", index=False)

# ---- EXP-2b road snapshot (like-for-like: B0 early_literature_score, same 4-dp rounding as the recovered original) ----
rec = pd.read_csv(PB / "data" / "recovered_literature_scores.csv")
b0 = pd.read_csv(PB / "results" / "scores_B0.csv")[["facility_id", "country", "early_rank", "early_opp"]]
m = rec.merge(b0, on=["facility_id", "country"]); assert len(m) == n
m["drank"] = m.early_rank - m.lit_rank_recovered; m["absd"] = m.drank.abs()
JOINBUG, UNEXPL = "CZ_node_9956577119", "CZ_way_22776917"
m["flag"] = np.where(m.facility_id == JOINBUG, "excluded_known_join_bug", np.where(m.facility_id == UNEXPL, "unexplained_CZ_residual", ""))
opp_diff = float((m.early_opp - m.lit_opp_recovered).abs().max())
h = m[m.facility_id != JOINBUG]
road = {"n_compared": len(h), "excluded": {JOINBUG: {"drank": int(m.loc[m.facility_id == JOINBUG, "drank"].iloc[0])}},
        "unexplained_residual": {UNEXPL: {"drank": int(m.loc[m.facility_id == UNEXPL, "drank"].iloc[0])}},
        "opp_max_abs_diff": opp_diff, "spearman": float(stats.spearmanr(h.lit_rank_recovered, h.early_rank)[0]),
        "exact_rank_matches": int((h.drank == 0).sum()),
        "median_abs_drank": float(h.absd.median()), "p90_abs_drank": float(h.absd.quantile(.9)), "max_abs_drank": int(h.absd.max()),
        **{f"n_absd_gt_{t}": int((h.absd > t).sum()) for t in (50, 100, 200)},
        "top10_overlap": int(((h.lit_rank_recovered <= k10) & (h.early_rank <= k10)).sum()),
        "absd_gt_50_by_country": ";".join(f"{c}:{v}" for c, v in h[h.absd > 50].country.value_counts().items()),
        "absd_gt_100_by_country": ";".join(f"{c}:{v}" for c, v in h[h.absd > 100].country.value_counts().items())}
fi = h[h.country == "FI"].nlargest(6, "absd")
road["six_largest_FI"] = fi[["facility_id", "lit_rank_recovered", "early_rank", "drank"]].to_dict("records")
tabll = df.set_index("facility_id").loc[fi.facility_id, ["lat", "lon"]]
road["six_largest_FI_location_check"] = {"lat_range": [float(tabll.lat.min()), float(tabll.lat.max())], "lon_range": [float(tabll.lon.min()), float(tabll.lon.max())]}
road["note"] = ("Like-for-like: B0 early_literature_score (250101 roads, Opp/Feas rounded to 4 dp as in the original) vs recovered original "
                "(undated -latest roads). Opportunity identical, so rank differences arise in the road indicators; snapshot effect is not fully isolated "
                "because one CZ residual is unexplained (flagged).")
m[["facility_id", "country", "lit_rank_recovered", "early_rank", "drank", "flag"]].to_csv(RES / "exp2_roads.csv", index=False)
json.dump({"scenario_reference": ref, "roads": road}, open(RES / "exp2_meta.json", "w"), indent=1, default=float)
fingerprint([RES / "exp2_scenarios.csv", RES / "exp2_roads.csv", RES / "exp2_meta.json"])
print("EXP-2 done", json.dumps(road, default=float)[:600])
