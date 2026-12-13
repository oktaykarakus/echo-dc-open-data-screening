"""EXP-5 extraction completeness audit (beyond exit codes). Read-only on osm/cache/extract.

Per country:
  readable      file opens; layer `objects` present; no leftover *.tmp.gpkg
  schema        all required fields present; geometry readable; CRS EPSG:4326
  coverage      >= 98% of object representative points inside the country polygon buffered by 25 km (NE 50m;
                GB file covers UK, IE file covers IE + NI); >= 95% of the country's data-centre records have an extracted
                object within 25 km (anchors are dense where data centres are)
  counts        > 0 objects of each class (hospital-type, school-type, swimming pool, leisure sports centre);
                objects per MB of PBF within [1/3, 3] x the cross-country median (flag, not fail)
Writes results/exp5_extract_audit.csv and prints PASS/FAIL per country. Exit 1 on any FAIL.
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, pyogrio
from scipy.spatial import cKDTree
from r_lib import AN, RES, load_table, fingerprint

OSM = AN / "osm"; EXT = OSM / "cache" / "extract"
REQ = ["osm_type", "osm_id", "name", "amenity", "leisure", "healthcare", "social_facility", "sport", "access",
       "indoor", "covered", "building", "location", "source_country_file"]
man = json.load(open(OSM / "logs" / "download_manifest.json"))
NE = AN.parents[1] / "Phase_H1_Energies_Manuscript" / "data" / "ne_50m_admin_0_countries.geojson"
ne = gpd.read_file(NE).to_crs(3035)
iso = ne["ISO_A2_EH"] if "ISO_A2_EH" in ne else ne["ISO_A2"]
ALIAS = {"GB": ["GB"], "IE": ["IE", "GB"], "GR": ["GR"]}
inv = load_table(); inv_xy = gpd.GeoSeries(gpd.points_from_xy(inv.lon, inv.lat), crs=4326).to_crs(3035)
only = sys.argv[1:] or sorted(man)
rows = []
for cc in only:
    f = EXT / f"{cc}.gpkg"; r = {"country": cc, "pbf_mb": man[cc].get("bytes", 0) / 1e6 if isinstance(man[cc], dict) else np.nan}
    r["tmp_left"] = (EXT / f"{cc}.tmp.gpkg").exists()
    try:
        info = pyogrio.read_info(f, layer="objects")
        g = gpd.read_file(f, layer="objects")
        r["readable"] = True
    except Exception as e:
        r.update(readable=False, error=repr(e)[:200]); rows.append(r); continue
    r["n_objects"] = len(g); r["missing_fields"] = ";".join(c for c in REQ if c not in g.columns)
    r["crs_ok"] = str(g.crs).upper().endswith("4326"); r["null_geom"] = int(g.geometry.isna().sum())
    rp = g.to_crs(3035).geometry.representative_point()
    poly = ne[iso.isin(ALIAS.get(cc, [cc]))].geometry.buffer(25000).union_all() if hasattr(ne.geometry, "union_all") else ne[iso.isin(ALIAS.get(cc, [cc]))].geometry.buffer(25000).unary_union
    r["share_inside_country_25km"] = float(rp.within(poly).mean()) if len(rp) else 0.0
    dc = inv_xy[(inv.country == cc).to_numpy()]
    if len(dc) and len(rp):
        d, _ = cKDTree(np.c_[rp.x, rp.y]).query(np.c_[dc.x, dc.y]); r["dc_records"] = len(dc); r["share_dc_with_object_25km"] = float((d <= 25000).mean())
    a, l, h, s = (g[c].fillna("") for c in ("amenity", "leisure", "healthcare", "social_facility"))
    r["n_hospital"] = int(((a == "hospital") | (h == "hospital")).sum()); r["n_school"] = int((a == "school").sum())
    r["n_pool"] = int((l == "swimming_pool").sum()); r["n_sports_centre"] = int((l == "sports_centre").sum())
    r["n_care"] = int(((a == "nursing_home") | (s != "")).sum())
    rows.append(r)
A = pd.DataFrame(rows)
if "n_objects" in A and A.pbf_mb.notna().any():
    dens = A.n_objects / A.pbf_mb; med = dens.median(); A["objects_per_mb"] = dens; A["density_flag"] = (dens < med / 3) | (dens > med * 3)
def verdict(r):
    if not r.get("readable", False) or r.get("tmp_left"): return "FAIL"
    if r.get("missing_fields") or not r.get("crs_ok") or r.get("null_geom", 0) > 0: return "FAIL"
    if r.get("share_inside_country_25km", 0) < 0.98: return "FAIL"
    if r.get("dc_records", 0) and r.get("share_dc_with_object_25km", 0) < 0.95: return "FAIL"
    if min(r.get("n_hospital", 0), r.get("n_school", 0), r.get("n_pool", 0), r.get("n_sports_centre", 0)) == 0: return "FAIL"
    return "PASS" + (" (density flag)" if r.get("density_flag") else "")
A["verdict"] = A.apply(verdict, axis=1)
out = RES / ("exp5_extract_audit.csv" if len(only) == len(man) else "prelim/PRELIM_exp5_extract_audit.csv")
A.to_csv(out, index=False); fingerprint([out]) if len(only) == len(man) else None
print(A[["country", "n_objects", "share_inside_country_25km", "share_dc_with_object_25km", "n_pool", "n_school", "verdict"]].to_string(index=False))
sys.exit(int((A.verdict == "FAIL").any()))
