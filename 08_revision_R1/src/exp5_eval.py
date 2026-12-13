"""EXP-5 evaluation (PROTOCOL_R1 §7): score every anchor variant with the unchanged pipeline and compare.

Input : analysis/osm/results/anchor_indicators_long.csv (osm/src/build.py).
Mode  : FINAL only if all 20 extracts exist and logs report rc=0; otherwise PRELIMINARY (pipeline test),
        written to results/prelim/ and never to the final file names.
Comparison A (same snapshot): A_* vs A_orig.  Comparison B (frozen augmentation): B_* vs published baseline.
Normalisation is recalibrated (original method). Diversity range changes under D6 (0-6); robust 5-95% scaling applies.
"""
import json, re, sys
import numpy as np, pandas as pd
from r_lib import *
require_gates("G1", "G2", "G4")

OSM = AN / "osm"
man = json.load(open(OSM / "logs" / "download_manifest.json"))
have = sorted(p.stem for p in (OSM / "cache" / "extract").glob("*.gpkg") if not p.name.endswith(".tmp.gpkg"))
runlog = (OSM / "logs" / "run_extracts.log").read_text() if (OSM / "logs" / "run_extracts.log").exists() else ""
bad_rc = re.findall(r"(\w+) extract rc=(?!0\b)(-?\d+)", runlog)   # review fix: negative rc (killed) counted
blog = (OSM / "logs" / "build.log").read_text() if (OSM / "logs" / "build.log").exists() else ""
build_all20 = "from 20 extracts; missing: []" in blog and (OSM / "logs" / "build.log").stat().st_mtime < (OSM / "results" / "anchor_indicators_long.csv").stat().st_mtime + 3600
audit_ok = (RES / "exp5_extract_audit.csv").exists() and not (pd.read_csv(RES / "exp5_extract_audit.csv").verdict == "FAIL").any() if (RES / "exp5_extract_audit.csv").exists() else False
FINAL = len(have) == len(man) == 20 and not bad_rc and "ALL EXTRACTS DONE" in runlog and audit_ok and build_all20 and "--prelim" not in sys.argv
OUT = RES if FINAL else RES / "prelim"; OUT.mkdir(exist_ok=True)
PFX = "exp5_" if FINAL else "PRELIM_exp5_"
status = {"mode": "FINAL" if FINAL else "PRELIMINARY", "extracts_present": have, "nonzero_rc": bad_rc, "audit_ok": bool(audit_ok), "build_from_all_20": bool(build_all20)}

L = pd.read_csv(OSM / "results" / "anchor_indicators_long.csv")
df0 = load_table(); fid = df0.facility_id.to_numpy(); ctry = df0.country.to_numpy(); n = len(df0); k10 = n_top(n)
RL = {1.0: "1km", 2.5: "2p5km", 5.0: "5km", 10.0: "10km"}

def frame_for(variant, scheme):
    d = df0.copy()
    sub = L[(L.variant == variant) & (L.scheme == scheme)]
    for r, s in RL.items():
        x = sub[sub.radius_km == r].set_index("facility_id").reindex(fid)
        assert x.anchor_count.notna().all(), (variant, scheme, r)
        d[f"anchor_count_{s}"] = x.anchor_count.to_numpy(); d[f"anchor_type_diversity_{s}"] = x.diversity.to_numpy()
        if s == "2p5km": d["nearest_anchor_distance_m"] = x.nearest_anchor_distance_m.to_numpy()
    return d

def ranks_all(d):
    out = {}
    for s in SCALES:
        o, _ = M.score_scale(d, s); out[s] = (o.echo_dc_rank_equal.to_numpy(), o.echo_dc_score_raw_equal.to_numpy())
    return out

def stable(R): return np.all([R[s][0] <= k10 for s in SCALES], axis=0)

pub = ranks_all(df0)
variants = sorted(L.variant.unique())
R = {(v, sc): ranks_all(frame_for(v, sc)) for v in variants for sc in ("D4", "D6")}

# French
lab = load_labels(); l = lab[lab.status_2500 != "indeterminate"]
ii = l.facility_id.map({f: i for i, f in enumerate(fid)}).to_numpy(); y = (l.status_2500 == "positive").to_numpy()
popf = df0.pop_density_2p5km.to_numpy()[ii]

def french(raw, raw_base, cell):
    V = {"P": popf, "X": raw[ii], "B": raw_base[ii]}
    def fn(j):
        yy = y[j]
        if yy.min() == yy.max(): return {}
        a = {k: FL.auc(yy, v[j]) for k, v in V.items()}
        return {"auc": a["X"], "dP": a["X"] - a["P"], "dBase": a["X"] - a["B"]}
    return block_boot(l.block50.values, fn, 2000, seed_for(5, cell))

pr = project_records(); pr = pr[pr.case_id.isin([f"E0{i}" for i in range(1, 9)])]
pos = {f: i for i, f in enumerate(fid)}
rows, proj = [], []
for cell, ((v, sc), Rv) in enumerate(sorted(R.items())):
    fam = v.split("_")[0]
    base = R[("A_orig", sc)] if fam == "A" else pub
    base_name = f"A_orig/{sc}" if fam == "A" else "published"
    if v == "A_orig":
        base, base_name = pub, "published"          # snapshot + method effect, reported separately
    m = compare(base["2p5km"][0], Rv["2p5km"][0])
    st_b, st_v = stable(base), stable(Rv)
    pt, ci, nv, G = french(Rv["2p5km"][1], base["2p5km"][1], cell)
    sub = L[(L.variant == v) & (L.scheme == sc) & (L.radius_km == 2.5)].set_index("facility_id").reindex(fid)
    m.update(variant=v, scheme=sc, baseline=base_name, comparison="A_same_snapshot" if fam == "A" and v != "A_orig" else ("snapshot_method" if v == "A_orig" else "B_frozen_augmentation"),
             stable_n=int(st_v.sum()), stable_overlap_with_baseline=int((st_v & st_b).sum()), stable_n_baseline=int(st_b.sum()),
             fr_auc=pt.get("auc"), fr_dauc_vs_P=pt.get("dP"), fr_dauc_vs_P_lo=ci["dP"][0], fr_dauc_vs_P_hi=ci["dP"][1],
             fr_dauc_vs_baseline=pt.get("dBase"), fr_dauc_vs_baseline_lo=ci["dBase"][0], fr_dauc_vs_baseline_hi=ci["dBase"][1], boot_valid=nv["dP"],
             median_pools_2p5km=float(sub.pools.median()), share_records_with_pool_2p5km=float((sub.pools > 0).mean()),
             median_schools_2p5km=float(sub.schools.median()), share_records_with_school_2p5km=float((sub.schools > 0).mean()),
             top10_by_country=";".join(f"{c}:{q}" for c, q in pd.Series(ctry[Rv["2p5km"][0] <= k10]).value_counts().items()))
    rows.append(m)
    for _, r in pr.iterrows():
        i = pos[r.facility_id]
        proj.append({"variant": v, "scheme": sc, "case_id": r.case_id, "project": r.facility, "facility_id": r.facility_id,
                     **{f"rank_{s}": int(Rv[s][0][i]) for s in SCALES}, **{f"rank_{s}_baseline": int(base[s][0][i]) for s in SCALES},
                     "pools_2p5km": float(sub.pools.iloc[i]), "schools_2p5km": float(sub.schools.iloc[i])})
pd.DataFrame(rows).to_csv(OUT / f"{PFX}variants.csv", index=False)
pd.DataFrame(proj).to_csv(OUT / f"{PFX}project_ranks.csv", index=False)
json.dump(status, open(OUT / f"{PFX}status.json", "w"), indent=1)
if FINAL: fingerprint([OUT / f"{PFX}variants.csv", OUT / f"{PFX}project_ranks.csv", OUT / f"{PFX}status.json"])
print(status["mode"], len(rows), "variant rows")
