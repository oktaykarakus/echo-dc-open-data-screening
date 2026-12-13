"""EXP-1: extended French benchmark (PROTOCOL_R1 §3). Exploratory; frozen index; no tuning."""
import warnings, math, json
import numpy as np, pandas as pd, shapely, geopandas as gpd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.exceptions import ConvergenceWarning
from r_lib import *
require_gates("G2", "G3")
from f2b_01_labels import classify

REPS = 2000
ARMS = ["A", "P", "H", "B*", "C", "Opportunity", "Feasibility"]   # Feasibility = Spatial Accessibility (manuscript name)
lab, dfa, vals, pos = french_frame()
tab = load_table().set_index("facility_id")
lab["dens"] = tab.loc[lab.facility_id, "pop_density_2p5km"].to_numpy()
lab["score"] = vals["A"][lab.inv.values]
out_rows = {}

def arrays(l):
    ii = l.inv.values
    return {a: vals[a][ii] for a in ARMS}, {a: pos[a][ii] for a in ARMS}

# ===================== §3.1 strata =====================
E = lab[lab.status_2500 != "indeterminate"].reset_index(drop=True)
E["y"] = (E.status_2500 == "positive").astype(int)
V, Pp = arrays(E)
y = E.y.values
q1, q2 = np.quantile(E.dens, [1 / 3, 2 / 3])
E["tert"] = np.where(E.dens <= q1, "T1_low", np.where(E.dens <= q2, "T2_mid", "T3_high"))
E["dcat"] = np.where(E.dens < 300, "D1_<300", np.where(E.dens < 1500, "D2_300-1500", "D3_>=1500"))

def strata_stats(strat, sparse_excl=()):
    labs = sorted(pd.unique(strat))
    def fn(idx):
        o = {}; yy = y[idx]; ss = strat[idx]; num = {a: 0.0 for a in ARMS}; den = 0.0
        for s in labs:
            m = ss == s; n1 = int(yy[m].sum()); n0 = int(m.sum() - n1)
            for a in ARMS:
                o[f"auc|{s}|{a}"] = auc_safe(yy[m], V[a][idx][m]) if (n1 and n0) else np.nan
            for a in ARMS:
                if a != "P": o[f"dauc|{s}|{a}"] = o[f"auc|{s}|{a}"] - o[f"auc|{s}|P"]
            if n1 and n0 and s not in sparse_excl:
                for a in ARMS: num[a] += n1 * n0 * o[f"auc|{s}|{a}"]
                den += n1 * n0
        for a in ARMS:
            o[f"auc|pooled|{a}"] = num[a] / den if den else np.nan
        for a in ARMS:
            if a != "P": o[f"dauc|pooled|{a}"] = o[f"auc|pooled|{a}"] - o["auc|pooled|P"]
        return o
    return fn, labs

BOUNDS = {"tertile": {"T1_low": f"<= {q1:.2f}", "T2_mid": f"({q1:.2f}, {q2:.2f}]", "T3_high": f"> {q2:.2f}"},
          "density_cat": {"D1_<300": "< 300", "D2_300-1500": "[300, 1500)", "D3_>=1500": ">= 1500"}}
strata_rows, pooled_rows = [], []
for scheme, col in (("tertile", "tert"), ("density_cat", "dcat")):
    strat = E[col].values
    desc = E.groupby(col).agg(n=("y", "size"), n_pos=("y", "sum"), dens_min=("dens", "min"), dens_max=("dens", "max"))
    desc["n_neg"] = desc.n - desc.n_pos; desc["prevalence"] = desc.n_pos / desc.n
    desc["estimable"] = (desc.n_pos > 0) & (desc.n_neg > 0)
    desc["sparse_lt10"] = desc.estimable & ((desc.n_pos < 10) | (desc.n_neg < 10))
    sparse = tuple(desc.index[desc.sparse_lt10])
    for excl_sparse in (False, True):
        if excl_sparse and not sparse: continue
        fn, labs = strata_stats(strat, sparse if excl_sparse else ())
        for km in ((50, 25, 100) if not excl_sparse else (50,)):
            pt, ci, nv, G = block_boot(E[f"block{km}"].values, fn, REPS, seed_for(1, 1 if scheme == "tertile" else 2, km, int(excl_sparse)))
            for a in ARMS:
                r = {"scheme": scheme, "sparse_excluded": excl_sparse, "block_km": km, "blocks": G, "arm": a,
                     "auc_within": pt[f"auc|pooled|{a}"], "auc_lo": ci[f"auc|pooled|{a}"][0], "auc_hi": ci[f"auc|pooled|{a}"][1],
                     "contributing_strata": ";".join(s for s in labs if desc.loc[s, "estimable"] and not (excl_sparse and s in sparse))}
                if a != "P":
                    r.update(dauc=pt[f"dauc|pooled|{a}"], dauc_lo=ci[f"dauc|pooled|{a}"][0], dauc_hi=ci[f"dauc|pooled|{a}"][1], n_valid=nv[f"dauc|pooled|{a}"])
                pooled_rows.append(r)
            if km == 50 and not excl_sparse:
                for s in labs:
                    for a in ARMS:
                        r = {"scheme": scheme, "stratum": s, "defined_boundaries": BOUNDS[scheme][s], "observed_dens_min": float(desc.loc[s, "dens_min"]), "observed_dens_max": float(desc.loc[s, "dens_max"]),
                             "n": int(desc.loc[s, "n"]), "n_pos": int(desc.loc[s, "n_pos"]), "n_neg": int(desc.loc[s, "n_neg"]),
                             "prevalence": float(desc.loc[s, "prevalence"]), "estimable": bool(desc.loc[s, "estimable"]), "sparse_lt10": bool(desc.loc[s, "sparse_lt10"]),
                             "arm": a, "auc": pt[f"auc|{s}|{a}"], "auc_lo": ci[f"auc|{s}|{a}"][0], "auc_hi": ci[f"auc|{s}|{a}"][1], "auc_n_valid": nv[f"auc|{s}|{a}"]}
                        if a != "P":
                            r.update(dauc=pt[f"dauc|{s}|{a}"], dauc_lo=ci[f"dauc|{s}|{a}"][0], dauc_hi=ci[f"dauc|{s}|{a}"][1], dauc_n_valid=nv[f"dauc|{s}|{a}"])
                        strata_rows.append(r)
pd.DataFrame(strata_rows).to_csv(RES / "exp1_strata.csv", index=False)
pd.DataFrame(pooled_rows).to_csv(RES / "exp1_pooled.csv", index=False)
meta = {"tertile_boundaries_inh_km2": [float(q1), float(q2)], "n_eligible": int(len(E)), "n_pos": int(y.sum())}

# ===================== §3.5 conditional shortlists =====================
sl = []
for s, g in E.groupby("tert"):
    ns, npos = len(g), int(g.y.sum())
    if npos in (0, ns): continue   # non-estimable stratum: excluded per §3.5
    for frac in (0.10, 0.20):
        k = int(math.ceil(frac * ns)); tp = {}
        for a in ["A", "P", "H", "B*", "C"]:
            order = np.argsort(Pp[a][g.index.values], kind="stable")
            tp[a] = int(g.y.values[order[:k]].sum())
        for a, t in tp.items():
            sl.append({"stratum": s, "n": ns, "n_pos": npos, "prevalence": npos / ns, "budget": frac, "k": k, "arm": a, "tp": t,
                       "precision": t / k, "enrichment": (t / k) / (npos / ns) if npos else np.nan,
                       "max_precision": min(1, npos / k), "dTP_vs_P": t - tp["P"]})
pd.DataFrame(sl).to_csv(RES / "exp1_shortlists.csv", index=False)

# ===================== §3.2 conditional predictive comparison =====================
def rcs(x, knots):
    t1, t2, t3 = knots
    assert t1 < t2 < t3, "coincident RCS knots"
    p = lambda u: np.maximum(u, 0) ** 3
    nl = (p(x - t1) - p(x - t2) * (t3 - t1) / (t3 - t2) + p(x - t3) * (t2 - t1) / (t3 - t2)) / (t3 - t1) ** 2
    return np.column_stack([x, nl])

def groups_union(blocks, units):
    parent = {}
    def f(a):
        while parent.setdefault(a, a) != a: a = parent[a]
        return a
    for b, u in zip(blocks, units):
        ra, rb = f("b" + str(b)), f("u" + str(u))
        if ra != rb: parent[ra] = rb
    return np.array([f("b" + str(b)) for b in blocks])

E["grp"] = groups_union(E.block50.values, E.unit_id.values)
X_d = np.log1p(E.dens.values); X_s = E.score.values

def cv_once(idx, seed, n_splits=5):
    yy, gg = y[idx], E.grp.values[idx]; xd, xs = X_d[idx], X_s[idx]
    for k in (n_splits, 4):
        try:
            folds = list(StratifiedGroupKFold(n_splits=k, shuffle=True, random_state=seed).split(xd, yy, gg))
        except ValueError:
            continue
        if all(yy[tr].min() == 0 and yy[tr].max() == 1 and (yy[te] == 0).any() for tr, te in folds):
            break
    else:
        return None
    pred = {0: np.full(len(idx), np.nan), 1: np.full(len(idx), np.nan)}; warn = 0; qsep = 0
    for tr, te in folds:
        kn = np.quantile(xd[tr], [0.10, 0.50, 0.90])
        B_tr, B_te = rcs(xd[tr], kn), rcs(xd[te], kn)
        for m in (0, 1):
            Xtr = B_tr if m == 0 else np.column_stack([B_tr, xs[tr]]); Xte = B_te if m == 0 else np.column_stack([B_te, xs[te]])
            mu, sd = Xtr.mean(0), Xtr.std(0); sd[sd == 0] = 1
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always", ConvergenceWarning)
                clf = LogisticRegression(C=10, max_iter=5000).fit((Xtr - mu) / sd, yy[tr])
                warn += sum(issubclass(x.category, ConvergenceWarning) for x in w)
            ptr = clf.predict_proba((Xtr - mu) / sd)[:, 1]
            qsep += int(((ptr < 0.01) | (ptr > 0.99)).mean() > 0.95)
            pred[m][te] = clf.predict_proba((Xte - mu) / sd)[:, 1]
    o = {"n_folds": len(folds), "conv_warn": warn, "quasi_sep": qsep}
    for m in (0, 1):
        p = np.clip(pred[m], 1e-15, 1 - 1e-15)
        o[f"auc{m}"] = auc_safe(yy, p); o[f"brier{m}"] = float(np.mean((p - yy) ** 2))
        o[f"logloss{m}"] = float(-np.mean(yy * np.log(p) + (1 - yy) * np.log(1 - p)))
    for k in ("auc", "brier", "logloss"):
        o[f"d_{k}"] = o[f"{k}1"] - o[f"{k}0"]
    return o

allidx = np.arange(len(E))
rep = [cv_once(allidx, seed_for(1, 2, r)) for r in range(200)]
rep = pd.DataFrame([r for r in rep if r is not None])
groups_b = [g.values for _, g in pd.Series(allidx).groupby(E.block50.values)]
rng = np.random.default_rng(seed_for(1, 3)); boot = []; infeasible = 0
for b in range(500):
    idx = FL.draw(groups_b, rng)
    if y[idx].min() == y[idx].max(): infeasible += 1; continue
    r = cv_once(idx, seed_for(1, 4, b))
    if r is None: infeasible += 1; continue
    boot.append(r)
boot = pd.DataFrame(boot)
cvrows = []
for k in ["auc0", "auc1", "d_auc", "brier0", "brier1", "d_brier", "logloss0", "logloss1", "d_logloss"]:
    cvrows.append({"metric": k, "rep_cv_median": rep[k].median(), "rep_cv_p05": rep[k].quantile(.05), "rep_cv_p95": rep[k].quantile(.95),
                   "boot_full_procedure_p05": boot[k].quantile(.05), "boot_full_procedure_p95": boot[k].quantile(.95)})
pd.DataFrame(cvrows).to_csv(RES / "exp1_cv.csv", index=False)
meta["cv"] = {"repeats_feasible": int(len(rep)), "boot_valid": int(len(boot)), "boot_infeasible": infeasible,
              "conv_warnings_total": int(rep.conv_warn.sum() + boot.conv_warn.sum()), "quasi_sep_total": int(rep.quasi_sep.sum() + boot.quasi_sep.sum()),
              "n_groups": int(E.grp.nunique()), "folds_used": sorted(rep.n_folds.unique().tolist())}

# ===================== §3.3 thresholds =====================
d1, d2, dc = lab.d_tier1_m.values, lab.d_tier2_m.values, lab.d_centroid_m.values
for t in (500, 1000, 2500):
    lab[f"st_{t}"] = classify(d1, d2, dc, float(t))
assert (lab.st_2500 == lab.status_2500).all() and (lab.st_1000 == lab.status_1000).all()
common = (lab.st_500 != "indeterminate") & (lab.st_1000 != "indeterminate") & (lab.st_2500 != "indeterminate")
BA = ["A", "P", "H", "B*", "C"]
def run_variant(l, ycol_pos, tag):
    yy = l[ycol_pos].values.astype(int); ii = l.inv.values
    vv = {a: vals[a][ii] for a in BA}; pp = {a: pos[a][ii] for a in BA}
    if yy.min() == yy.max(): return None
    pt, ci, info = FL.block_bootstrap(yy, vv, pp, l.block50.values, BA, REPS, seed_for(1, 5, tag))
    r = {"n": len(yy), "n_pos": int(yy.sum()), "n_neg": int(len(yy) - yy.sum()), "prevalence": yy.mean(), "blocks": info["groups"], "skipped_reps": info["skipped"]}
    for a in BA:
        r[f"AUC_{a}"] = pt[f"auc|{a}"]
        if a != "P": r[f"dAUC_{a}"], (r[f"dAUC_{a}_lo"], r[f"dAUC_{a}_hi"]) = pt[f"dauc|{a}"], ci[f"dauc|{a}"]
    for f in (10, 20):
        k = int(math.ceil(f / 100 * len(yy)))
        r[f"k{f}"] = k; r[f"maxprec{f}"] = min(1, yy.sum() / k)
        for a in BA:
            r[f"TP{f}_{a}"] = int(pt[f"tp@{f}|{a}"]); r[f"prec{f}_{a}"] = pt[f"precision@{f}|{a}"]
            r[f"enrich{f}_{a}"] = pt[f"precision@{f}|{a}"] / yy.mean()
            if a != "P": r[f"dTP{f}_{a}"] = int(pt[f"tp@{f}|{a}"] - pt[f"tp@{f}|P"])
    return r
th = []
for ti, t in enumerate((500, 1000, 2500)):
    for samp in ("own_eligible", "common_eligible"):
        l = lab[(lab[f"st_{t}"] != "indeterminate") & (common if samp == "common_eligible" else True)].copy()
        l["ypos"] = (l[f"st_{t}"] == "positive").astype(int)
        r = run_variant(l, "ypos", 10 + ti * 2 + (samp == "common_eligible"))
        r.update(threshold_m=t, sample=samp, n_indeterminate=int((lab[f"st_{t}"] == "indeterminate").sum())); th.append(r)
pd.DataFrame(th).to_csv(RES / "exp1_thresholds.csv", index=False)

# ===================== §3.4 network scale =====================
Lg = gpd.read_file(PF / "data" / "extracted" / "reseaux_de_chaleur.shp")
T1 = Lg[Lg.Identifian.notna()].copy(); T1["geometry"] = shapely.make_valid(T1.geometry.values)
assert T1.Identifian.is_unique
attrs = {"deliveries_MWh_yr": "livraisons", "capacity_MW": "puissance_", "delivery_points": "nb_pdl", "length_km": "longueur_r"}
pts = shapely.points(lab.x2154.values, lab.y2154.values)
def dmin(geoms):
    if len(geoms) == 0: return np.full(len(pts), np.inf)
    tree = shapely.STRtree(geoms); idx, d = tree.query_nearest(pts, return_distance=True, all_matches=False)
    out = np.full(len(pts), np.inf); out[idx[0]] = d; return out
cov, ns = [], []
tag = 100
for an, col in attrs.items():
    v = pd.to_numeric(T1[col], errors="coerce")
    if an in ("deliveries_MWh_yr", "capacity_MW"): v = v.where(v > 0)
    miss = v.isna()
    cov.append({"attribute": an, "field": col, "networks": len(T1), "present": int((~miss).sum()), "missing": int(miss.sum()),
                "missing_by_region": ";".join(f"{k}:{c}" for k, c in T1[miss].region.value_counts().items())})
    du = dmin(T1.geometry.values[miss.values])
    for qn, qq in (("median", 0.5), ("upper_tercile", 2 / 3)):
        thr = float(np.quantile(v.dropna(), qq)); dq = dmin(T1.geometry.values[(v >= thr).values])
        for t in (2500, 1000):
            base = lab[f"st_{t}"].values
            # Q1
            pos1 = (dq <= t); unk1 = (dq > t) & (du <= t)
            l = lab[(base != "indeterminate") & ~unk1].copy(); l["ypos"] = pos1[l.index.values].astype(int)
            for qname, ll in (("Q1_qualifying_vs_none", l),):
                tag += 1; r = run_variant(ll, "ypos", tag)
                rr = {"attribute": an, "quantile": qn, "threshold_value": thr, "distance_m": t, "question": qname,
                      "excluded_size_unknown": int(((base != "indeterminate") & unk1).sum())}
                if r: rr.update(r); rr["sparse_lt10"] = (r["n_pos"] < 10) or (r["n_neg"] < 10)
                ns.append(rr)
            # Q2 among original positives
            m2 = (base == "positive") & ~((dq > t) & (du <= t))
            l2 = lab[m2].copy(); l2["ypos"] = (dq[l2.index.values] <= t).astype(int)
            tag += 1; r = run_variant(l2, "ypos", tag)
            rr = {"attribute": an, "quantile": qn, "threshold_value": thr, "distance_m": t, "question": "Q2_larger_vs_smaller_only",
                  "excluded_size_unknown": int(((base == "positive") & (dq > t) & (du <= t)).sum())}
            if r: rr.update(r); rr["sparse_lt10"] = (r["n_pos"] < 10) or (r["n_neg"] < 10)
            ns.append(rr)
pd.DataFrame(cov).to_csv(RES / "exp1_netsize_coverage.csv", index=False)
pd.DataFrame(ns).to_csv(RES / "exp1_netsize.csv", index=False)

# ===================== §3.6 margins =====================
ref = pd.read_csv(PF / "results" / "f2b_five_arm_auc.csv").set_index("arm")
ub = float(ref.loc["A", "dAUC_ci90_hi_50km"]); pt_ = float(ref.loc["A", "dAUC_vs_P"])
pd.DataFrame([{"margin": m, "pairs_per_100": 100 * m, "upper_bound_90": ub, "point": pt_, "upper_below_margin": ub < m,
               "headroom_1_minus_AUC_P": 1 - float(ref.loc["P", "AUC"])} for m in (0.01, 0.015, 0.02, 0.025, 0.03, 0.04, 0.05)]).to_csv(RES / "exp1_margin.csv", index=False)

json.dump(meta, open(RES / "exp1_meta.json", "w"), indent=1, default=float)
fingerprint([RES / f for f in ("exp1_strata.csv", "exp1_pooled.csv", "exp1_shortlists.csv", "exp1_cv.csv", "exp1_thresholds.csv",
                               "exp1_netsize.csv", "exp1_netsize_coverage.csv", "exp1_margin.csv", "exp1_meta.json")])
print("EXP-1 done", meta)
