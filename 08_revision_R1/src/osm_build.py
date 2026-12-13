"""Build EXP-5 anchor facility layers and per-record indicator tables (no scoring).

Inputs : cache/extract/<CC>.gpkg (from extract.py), master 87-col inventory, NE 50m countries.
Outputs: results/anchor_indicators_long.csv, facilities_summary.csv, dedup_stats.csv,
         gate_A_orig_vs_original.csv, validation_sample.csv (unannotated draft),
         border_flags.csv, cache/facilities_*.csv (intermediate).
"""
import json
import os
import sys
import time
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
os.environ["TMPDIR"] = str(WORK / "cache/tmp")
os.environ["CPL_TMPDIR"] = str(WORK / "cache/tmp")
sys.path.insert(0, str(WORK / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import geopandas as gpd  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

import dedup as D  # noqa: E402

ROOT = WORK.parents[2]
MASTER = ROOT / ("Phase_H4_Final_Submission/GitHub_Repository_Staging/echo-dc-open-data-screening/"
                 "data/inputs/inventory_indicator_master_87col.csv")
NE = ROOT / "Phase_H1_Energies_Manuscript/data/ne_50m_admin_0_countries.geojson"
RES = WORK / "results"
CACHE = WORK / "cache"
RADII = [1, 2.5, 5, 10]
RLAB = {1: "1km", 2.5: "2p5km", 5: "5km", 10: "10km"}
CATS6 = ["healthcare", "education", "care", "leisure", "pools", "schools"]
SEED = 20261212


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ------------------------------------------------------------------ load
def load_objects():
    man = json.load(open(WORK / "logs/download_manifest.json"))
    parts, missing = [], []
    for cc, m in man.items():
        f = CACHE / "extract" / f"{cc}.gpkg"
        if m.get("status") == "ok" and f.exists():
            parts.append(gpd.read_file(f, layer="objects"))
        else:
            missing.append(cc)
    g = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), geometry="geometry", crs="EPSG:4326")
    g["uid"] = g["osm_type"] + "/" + g["osm_id"].astype(str)
    g["is_node"] = g["osm_type"] == "node"
    g = g.to_crs("EPSG:3035")
    g["rp"] = g.geometry.representative_point()          # notebook cell 140: in EPSG:3035
    ll = gpd.GeoSeries(g["rp"].values, crs="EPSG:3035").to_crs("EPSG:4326")
    g["lon"], g["lat"] = ll.x.values, ll.y.values
    g["country"] = g["source_country_file"].replace({"IE_NI": "IE"})
    log(f"loaded {len(g)} raw objects from {len(parts)} extracts; missing: {missing}")
    return g, missing


# ------------------------------------------------------------------ counting
def buffers(rec_xy, r_km):
    pts = gpd.GeoSeries(gpd.points_from_xy(rec_xy[:, 0], rec_xy[:, 1]), crs="EPSG:3035")
    return pts.buffer(r_km * 1000, resolution=16)  # 16 segments per quadrant (geopandas default, as notebook)


def count_within(rec_xy, fac_xy, fac_cat, cats):
    """Return {radius: DataFrame(n_rec x cats)} of points within circular buffers."""
    out = {}
    fp = gpd.GeoSeries(gpd.points_from_xy(fac_xy[:, 0], fac_xy[:, 1]), crs="EPSG:3035")
    for r in RADII:
        bi, pi = fp.sindex.query(buffers(rec_xy, r), predicate="contains")
        df = pd.DataFrame({"rec": bi, "cat": np.asarray(fac_cat)[pi]})
        tab = pd.crosstab(df["rec"], df["cat"]).reindex(index=range(len(rec_xy)), columns=cats, fill_value=0)
        out[r] = tab.fillna(0).astype(int)
    return out


def nearest(rec_xy, fac_xy):
    if len(fac_xy) == 0:
        return np.full(len(rec_xy), np.inf)
    return cKDTree(fac_xy).query(rec_xy)[0]


def diversity(df, scheme):
    if scheme == "D4":
        return ((df["healthcare"] > 0).astype(int) + ((df["education"] + df["schools"]) > 0)
                + (df["care"] > 0) + ((df["leisure"] + df["pools"]) > 0)).astype(int)
    return sum((df[c] > 0).astype(int) for c in CATS6)


# ------------------------------------------------------------------ main
def main():
    t0 = time.time()
    RES.mkdir(exist_ok=True)
    g, missing = load_objects()
    stats = []

    def st(rule, cls, n, note=""):
        stats.append(dict(rule=rule, facility_class=cls, n_removed=int(n), note=note))

    # ---------- ORIGINAL categories (replicates notebook logic)
    g["anchor_category"] = g.apply(D.classify_orig, axis=1)
    orig = g[g["anchor_category"] != "other"].copy()
    orig_uids = set(orig["uid"])
    n_raw = len(orig)
    orig, n_within, n_cross = D.orig_exact_dedup(orig)
    st("orig_exact_key_within_extract", "orig", n_within, "notebook cell 142 key")
    st("orig_exact_key_cross_extract", "orig", n_cross, "notebook cell 154 key: category+name+lon/lat(6dp)")
    st("info_orig_remaining_same_osm_id", "orig", orig["uid"].duplicated().sum(),
       "NOT removed (original method); same OSM object still present twice after key dedup")
    log(f"orig anchors: raw {n_raw}, kept {len(orig)}")

    # ---------- POOLS
    g["pool_group"] = g.apply(D.pool_group, axis=1)
    g["parent_ok"] = g.apply(D.is_parent, axis=1)
    g["indoor_status"] = g.apply(D.indoor_status, axis=1)
    pobj = g[g["pool_group"].notna() | (g["parent_ok"] & ~g["is_node"])]
    pobj, n = D.drop_osm_id_duplicates(pobj)
    st("exact_osm_id_cross_extract", "pools(+parents)", n)
    pool_fac, pst = D.build_pool_facilities(pobj, orig_uids, include_unknown=False)
    pool_fac_u, pst_u = D.build_pool_facilities(pobj, orig_uids, include_unknown=True)
    for k, v in pst.items():
        st(k, "pools", v)
    for k in ["pool_nodes_in_same_class_polygon", "pool_merged_within_100m",
              "pool_facilities_already_orig_anchor"]:
        st(k, "pools_incl_unknown", pst_u[k])
    log("pools", pst)

    # ---------- SCHOOLS (amenity=school only)
    sobj = g[g["amenity"] == "school"]
    sobj, n = D.drop_osm_id_duplicates(sobj)
    st("exact_osm_id_cross_extract", "schools", n)
    school_fac, sst = D.build_school_facilities(sobj, orig_uids)
    for k, v in sst.items():
        st(k, "schools", v)
    log("schools", sst)

    # facility indoor status (any member indoor > any outdoor > unknown)
    ind = dict(zip(pobj["uid"], pobj["indoor_status"]))

    def fac_indoor(members):
        s = [ind.get(m, "unknown") for m in members.split(";")]
        return "indoor" if "indoor" in s else ("outdoor" if "outdoor" in s else "unknown")
    for f in (pool_fac, pool_fac_u):
        f["indoor_status"] = f["members"].map(fac_indoor)
    pool_fac.to_csv(CACHE / "facilities_pools_primary.csv", index=False)
    pool_fac_u.to_csv(CACHE / "facilities_pools_incl_unknown.csv", index=False)
    school_fac.to_csv(CACHE / "facilities_schools.csv", index=False)
    orig.drop(columns=["geometry", "rp"]).to_csv(CACHE / "facilities_orig.csv", index=False)

    # ---------- records
    m = pd.read_csv(MASTER)
    rec = gpd.GeoSeries(gpd.points_from_xy(m["lon"], m["lat"]), crs="EPSG:4326").to_crs("EPSG:3035")
    rxy = np.c_[rec.x.values, rec.y.values]
    oxy = np.c_[[p.x for p in orig["rp"]], [p.y for p in orig["rp"]]]
    oc = count_within(rxy, oxy, orig["anchor_category"].values, D.ORIG_CATS)
    od = nearest(rxy, oxy)
    new = {}
    for key, fac in [("pools", pool_fac), ("pools_incl_unknown", pool_fac_u), ("schools", school_fac)]:
        f = fac[~fac["already_orig"]]
        xy = f[["x", "y"]].values
        new[key] = (count_within(rxy, xy, np.array(["n"] * len(f)), ["n"]), nearest(rxy, xy))

    variants = {
        "orig": [], "pools": ["pools"], "schools": ["schools"], "both": ["pools", "schools"],
        "pools_incl_unknown": ["pools_incl_unknown"],
    }
    rows = []
    for fam in ["A", "B"]:
        for vname, adds in variants.items():
            if fam == "B" and vname == "orig":
                continue
            for r in RADII:
                if fam == "A":
                    base = oc[r].copy()
                    dist = od.copy()
                else:
                    base = pd.DataFrame({c: m[f"{c}_anchor_count_{RLAB[r]}"].values for c in D.ORIG_CATS})
                    dist = m["nearest_anchor_distance_m"].values.astype(float).copy()
                base["pools"] = 0
                base["schools"] = 0
                for a in adds:
                    col = "schools" if a == "schools" else "pools"
                    base[col] = new[a][0][r]["n"].values
                    dist = np.minimum(dist, new[a][1])
                base["anchor_count"] = base[CATS6].sum(axis=1)
                for scheme in ["D4", "D6"]:
                    d = base.copy()
                    d["diversity"] = diversity(d, scheme)
                    d["facility_id"] = m["facility_id"].values
                    d["variant"] = f"{fam}_{vname}"
                    d["scheme"] = scheme
                    d["radius_km"] = r
                    d["nearest_anchor_distance_m"] = dist
                    rows.append(d)
    long = pd.concat(rows, ignore_index=True)[
        ["facility_id", "variant", "scheme", "radius_km", "anchor_count", *CATS6, "diversity",
         "nearest_anchor_distance_m"]]
    long.to_csv(RES / "anchor_indicators_long.csv", index=False, float_format="%.3f")
    log(f"indicators: {long.shape}")

    # sanity: B with no additions must reproduce master diversity
    for r in RADII:
        dv = (pd.DataFrame({c: m[f"{c}_anchor_count_{RLAB[r]}"] for c in D.ORIG_CATS}) > 0).sum(axis=1)
        mism = int((dv != m[f"anchor_type_diversity_{RLAB[r]}"]).sum())
        log(f"master diversity recomputation mismatches at {r} km: {mism}")

    # ---------- gate
    gate(long, m)

    # ---------- summaries
    summaries(g, orig, pobj, pool_fac, pool_fac_u, school_fac, sobj)
    pd.DataFrame(stats).to_csv(RES / "dedup_stats.csv", index=False)

    # ---------- validation sample draft
    validation_sample(pobj, sobj, pool_fac, school_fac)

    # ---------- border flag
    border(m, rxy)
    log(f"done in {time.time() - t0:.0f}s")


def gate(long, m):
    a = long[(long["variant"] == "A_orig") & (long["scheme"] == "D4")]
    rows = []
    for r in RADII:
        ar = a[a["radius_km"] == r].set_index("facility_id").loc[m["facility_id"]]
        pairs = [("anchor_count", f"anchor_count_{RLAB[r]}")] + \
                [(c, f"{c}_anchor_count_{RLAB[r]}") for c in D.ORIG_CATS] + \
                [("diversity", f"anchor_type_diversity_{RLAB[r]}")]
        if r == RADII[0]:
            pairs.append(("nearest_anchor_distance_m", "nearest_anchor_distance_m"))
        for new_c, old_c in pairs:
            x = ar[new_c].values.astype(float)
            y = m[old_c].values.astype(float)
            for country in [None] + sorted(m["country"].unique()):
                sel = np.ones(len(m), bool) if country is None else (m["country"].values == country)
                xs, ys = x[sel], y[sel]
                pos = ys > 0
                eq = np.isclose(xs, ys, atol=1.0) if new_c == "nearest_anchor_distance_m" else xs == ys
                rho = spearmanr(xs, ys).correlation if len(xs) > 2 and np.std(xs) > 0 and np.std(ys) > 0 else np.nan
                rows.append(dict(
                    level="overall" if country is None else "country", country=country or "ALL",
                    indicator=new_c, radius_km=(np.nan if new_c == "nearest_anchor_distance_m" else r),
                    n=int(sel.sum()), spearman_rho=rho, share_exactly_equal=float(eq.mean()),
                    median_ratio_new_over_orig=float(np.median(xs[pos] / ys[pos])) if pos.any() else np.nan,
                    mean_new=float(xs.mean()), mean_orig=float(ys.mean()),
                    sum_abs_diff=float(np.abs(xs - ys).sum()),
                    max_abs_diff=float(np.abs(xs - ys).max())))
    gdf = pd.DataFrame(rows)
    gdf.to_csv(RES / "gate_A_orig_vs_original.csv", index=False, float_format="%.4f")


def summaries(g, orig, pobj, pool_fac, pool_fac_u, school_fac, sobj):
    rows = []

    def add(cat, s, metric="n"):
        for cc, v in s.items():
            rows.append(dict(category=cat, country=cc, metric=metric, value=v))
        rows.append(dict(category=cat, country="ALL", metric=metric, value=s.sum()))
    for c in D.ORIG_CATS:
        add(f"orig_{c}", orig[orig["anchor_category"] == c].groupby("country").size())
    for grp, sub in pobj[pobj["pool_group"].notna()].groupby("pool_group"):
        add(f"pool_candidate_obj_{grp}", sub.groupby("country").size())
    pf = pool_fac.assign(country=pool_fac["country"].replace({"IE_NI": "IE"}))
    add("pool_facility_primary_all", pf.groupby("country").size())
    add("pool_facility_primary_new", pf[~pf["already_orig"]].groupby("country").size())
    add("pool_facility_primary_already_sports_centre_or_orig", pf[pf["already_orig"]].groupby("country").size())
    for s_, sub in pf[~pf["already_orig"]].groupby("indoor_status"):
        add(f"pool_facility_primary_new_indoor_{s_}", sub.groupby("country").size())
    pu = pool_fac_u.assign(country=pool_fac_u["country"].replace({"IE_NI": "IE"}))
    add("pool_facility_incl_unknown_new", pu[~pu["already_orig"]].groupby("country").size())
    add("pools_unknown_access_added_by_sensitivity",
        pu[~pu["already_orig"]].groupby("country").size().sub(
            pf[~pf["already_orig"]].groupby("country").size(), fill_value=0))
    for s_, sub in pobj[pobj["pool_group"].notna()].groupby("indoor_status"):
        add(f"pool_candidate_obj_indoor_{s_}", sub.groupby("country").size())
    sf = school_fac.assign(country=school_fac["country"].replace({"IE_NI": "IE"}))
    add("school_objects_after_osm_id_dedup", sobj.groupby("country").size())
    add("school_facility_all", sf.groupby("country").size())
    add("school_facility_new", sf[~sf["already_orig"]].groupby("country").size())
    # tag completeness
    sw = pobj[pobj["leisure"] == "swimming_pool"]
    pc = pobj[pobj["pool_group"].notna()]
    def share(mask, by):
        return mask.groupby(by).mean()
    add("tagcomp_swimming_pool_has_access", share(sw["access"].notna(), sw["country"]), "share")
    add("tagcomp_pool_candidates_has_access", share(pc["access"].notna(), pc["country"]), "share")
    ind_any = pc[["indoor", "covered", "location"]].notna().any(axis=1) | pc["building"].notna()
    add("tagcomp_pool_candidates_has_indoor_covered_location_or_building", share(ind_any, pc["country"]), "share")
    add("tagcomp_pool_candidates_has_indoor_tag", share(pc["indoor"].notna(), pc["country"]), "share")
    out = pd.DataFrame(rows)
    # overall share rows: recompute properly (sum of shares is meaningless)
    for name, mask, base in [("tagcomp_swimming_pool_has_access", sw["access"].notna(), sw),
                             ("tagcomp_pool_candidates_has_access", pc["access"].notna(), pc),
                             ("tagcomp_pool_candidates_has_indoor_covered_location_or_building", ind_any, pc),
                             ("tagcomp_pool_candidates_has_indoor_tag", pc["indoor"].notna(), pc)]:
        out.loc[(out["category"] == name) & (out["country"] == "ALL"), "value"] = mask.mean()
    out.to_csv(RES / "facilities_summary.csv", index=False, float_format="%.4f")


def validation_sample(pobj, sobj, pool_fac, school_fac):
    rng = np.random.default_rng(SEED)
    cols = ["uid", "country", "pool_group", "name", "amenity", "leisure", "sport", "access",
            "indoor", "covered", "location", "building", "indoor_status", "lon", "lat"]
    pc = pobj[pobj["pool_group"].notna()].copy()
    # in-parent flag for swimming_pool objects
    in_parent = set()
    for mem in pool_fac_members(pool_fac):
        in_parent |= mem
    pc["in_parent_or_merged"] = pc["uid"].isin(in_parent)
    pc["stratum"] = pc["pool_group"]
    sw = pc["pool_group"].str.startswith("pool_")
    pc.loc[sw & pc["in_parent_or_merged"] & ~pc["pool_group"].eq("pool_public"), "stratum"] = \
        pc["pool_group"] + "_inside_parent"
    picks = []
    strata = sorted(pc["stratum"].unique())
    per = max(10, int(np.ceil(60 / len(strata))))
    for s_ in strata:
        sub = pc[pc["stratum"] == s_]
        # spread over countries: shuffle, then round-robin by country
        sub = sub.iloc[rng.permutation(len(sub))]
        sub = sub.assign(_r=sub.groupby("country").cumcount()).sort_values("_r", kind="stable")
        picks.append(sub.head(per))
    ps = pd.concat(picks)
    ps["sample_set"] = "pool"
    ss = sobj.iloc[rng.permutation(len(sobj))]
    ss = ss.assign(_r=ss.groupby("country").cumcount()).sort_values("_r", kind="stable").head(30).copy()
    ss["sample_set"] = "school"
    ss["stratum"] = "school"
    ss["pool_group"] = None
    for c in ["indoor_status", "in_parent_or_merged"]:
        if c not in ss:
            ss[c] = None
    v = pd.concat([ps, ss])[["sample_set", "stratum", "in_parent_or_merged"] + cols]
    v["osm_url"] = "https://www.openstreetmap.org/" + v["uid"]
    v.to_csv(CACHE / "validation_sample_draft.csv", index=False)
    log(f"validation draft: {len(ps)} pools over {ps['country'].nunique()} countries, {len(ss)} schools")


def pool_fac_members(pool_fac):
    return [set(m.split(";")) for m in pool_fac["members"] if ";" in m]


def border(m, rxy):
    ne = gpd.read_file(NE).to_crs("EPSG:3035")
    iso = ne["ISO_A2_EH"] if "ISO_A2_EH" in ne.columns else ne["ISO_A2"]
    study = set(m["country"].unique())
    U = ne[iso.isin(study)].geometry.buffer(0).unary_union
    N = ne[~iso.isin(study)].geometry.buffer(0).unary_union
    line = U.boundary.intersection(N.buffer(2000))     # land borders with non-study countries
    pts = gpd.GeoSeries(gpd.points_from_xy(rxy[:, 0], rxy[:, 1]), crs="EPSG:3035")
    d = pts.distance(line)
    out = pd.DataFrame(dict(facility_id=m["facility_id"], country=m["country"],
                            dist_to_nonstudy_border_m=d.values.round(0),
                            within_10km_nonstudy_border=(d.values <= 10000)))
    out.to_csv(RES / "border_flags.csv", index=False)
    log(f"records within 10 km of a non-study border: {int(out['within_10km_nonstudy_border'].sum())}; "
        f"by country {out[out['within_10km_nonstudy_border']].groupby('country').size().to_dict()}")


if __name__ == "__main__":
    main()
