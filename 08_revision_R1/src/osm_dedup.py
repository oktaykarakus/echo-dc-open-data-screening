"""Classification and deduplication logic for EXP-5 anchors (pure functions, unit-tested).

All geometry inputs to the spatial functions are in EPSG:3035 (metres).
Object identity is `uid` = "<osm_type>/<osm_id>".
"""
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
from scipy.spatial import cKDTree

ORIG_CATS = ["healthcare", "education", "care", "leisure"]
PUBLIC_ACCESS = {"yes", "public", "customers", "permissive"}
PRIVATE_ACCESS = {"private", "no"}


def _s(v):
    return "" if v is None or (isinstance(v, float) and np.isnan(v)) else str(v)


# ---------------------------------------------------------------- original anchors
def classify_orig(row):
    """Exact replica of Europe_DC_Map.ipynb cell 136 (priority order matters)."""
    amenity, healthcare = _s(row.get("amenity")), _s(row.get("healthcare"))
    leisure, social = _s(row.get("leisure")), _s(row.get("social_facility"))
    if amenity == "hospital" or healthcare == "hospital":
        return "healthcare"
    if amenity in ["college", "university"]:
        return "education"
    if amenity == "nursing_home" or social in ["nursing_home", "assisted_living", "group_home"]:
        return "care"
    if leisure == "sports_centre":
        return "leisure"
    return "other"


def orig_exact_dedup(df):
    """Replicates notebook cells 142 (per-file key) and 154 (cross-source key).

    df: rows with anchor_category, name, source_country_file, lon, lat (EPSG:4326 of the
    representative point). Returns (kept_df, n_within_file_removed, n_cross_source_removed).
    """
    d = df.copy()
    x6 = d["lon"].round(6).astype(str)
    y6 = d["lat"].round(6).astype(str)
    name = d["name"].fillna("unnamed").astype(str).str.lower().str.strip()
    d["anchor_id"] = (d["source_country_file"].astype(str) + "_" + d["anchor_category"].astype(str)
                      + "_" + name + "_" + x6 + "_" + y6)
    n0 = len(d)
    d = d.drop_duplicates(subset=["anchor_id"], keep="first")
    n1 = len(d)
    cross = d["anchor_category"].astype(str) + "_" + name.loc[d.index] + "_" + x6.loc[d.index] + "_" + y6.loc[d.index]
    d = d.loc[~cross.duplicated(keep="first")]
    return d, n0 - n1, n1 - len(d)


# ---------------------------------------------------------------- pool / school tagging
def pool_group(row):
    """Candidate group for a pool object, or None if not a pool candidate."""
    leisure, amenity = _s(row.get("leisure")), _s(row.get("amenity"))
    if leisure == "sports_centre" and "swimming" in _s(row.get("sport")).lower():
        return "sports_centre_swimming"
    if amenity == "public_bath":
        return "public_bath"
    if leisure == "water_park":
        return "water_park"
    if leisure == "swimming_pool":
        acc = _s(row.get("access")).strip().lower()
        if acc == "":
            return "pool_unknown_access"
        if acc in PUBLIC_ACCESS:
            return "pool_public"
        if acc in PRIVATE_ACCESS:
            return "pool_private"
        return "pool_other_access"   # any other access value: treated like private (not public)
    return None


def is_parent(row):
    """Polygons that can absorb swimming_pool objects: sports_centre (any sport), water_park, public_bath."""
    return (_s(row.get("leisure")) in ("sports_centre", "water_park")
            or _s(row.get("amenity")) == "public_bath")


def indoor_status(row):
    yes = {"yes"}
    if (_s(row.get("indoor")).lower() in yes or _s(row.get("covered")).lower() in yes
            or _s(row.get("location")).lower() == "indoor" or _s(row.get("building")) != ""):
        return "indoor"
    if (_s(row.get("indoor")).lower() == "no" or _s(row.get("covered")).lower() == "no"
            or _s(row.get("location")).lower() == "outdoor"):   # defect fix 12 Dec: location=outdoor was ignored
        return "outdoor"
    return "unknown"


# ---------------------------------------------------------------- spatial helpers
def drop_osm_id_duplicates(df):
    """Exact duplicates across country extracts: same OSM object (type+id)."""
    n0 = len(df)
    out = df.drop_duplicates(subset=["uid"], keep="first")
    return out, n0 - len(out)


INVALID_FIXED = []


def log_invalid(k):
    INVALID_FIXED.append(k)
    print(f"points_in_polygons: repaired {k} invalid polygon(s) with shapely.make_valid", flush=True)


def points_in_polygons(points, polys):
    """For each point (GeoSeries, 3035) return positional index into polys of the smallest
    containing polygon, or -1. Containment = point within polygon (boundary excluded)."""
    res = np.full(len(points), -1, dtype=int)
    if len(points) == 0 or len(polys) == 0:
        return res
    polys = gpd.GeoSeries(polys.values, crs=polys.crs)
    bad = ~polys.is_valid
    if bad.any():   # defect fix (EXECUTION_LOG 12 Dec): invalid OSM polygons raise GEOS TopologyException
        polys[bad] = shapely.make_valid(polys[bad].values)
        log_invalid(int(bad.sum()))
    pts = gpd.GeoSeries(points.values, crs=points.crs)
    pi, gi = polys.sindex.query(pts, predicate="within")
    if len(pi) == 0:
        return res
    area = polys.area.values[gi]
    order = np.lexsort((area, pi))       # by point, then smallest area first
    pi, gi = pi[order], gi[order]
    first = np.r_[True, pi[1:] != pi[:-1]]
    res[pi[first]] = gi[first]
    return res


def union_find_labels(xy, radius):
    """Connected components of points linked when distance <= radius (union-find)."""
    n = len(xy)
    parent = np.arange(n)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    if n > 1:
        for a, b in cKDTree(np.asarray(xy)).query_pairs(r=radius):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[max(ra, rb)] = min(ra, rb)
    return np.array([find(i) for i in range(n)])


def _pick_rep(g):
    """Representative member of a facility: polygon before node, then lowest uid."""
    return g.sort_values(["is_node", "uid"]).index[0]


# ---------------------------------------------------------------- facility builders
def build_pool_facilities(objs, orig_uids, include_unknown=False, radius=100.0):
    """Build pool facilities.

    objs: GeoDataFrame (EPSG:3035) of all candidate-relevant objects after OSM-id dedup,
      columns uid, is_node, geometry (original geometry), rp (representative point,
      GeoSeries-compatible shapely points), pool_group, parent_ok (bool).
    orig_uids: set of uids that are original-category anchor objects.
    Returns (facilities DataFrame, member table, stats dict).
    """
    stats = {}
    o = objs.copy()
    pools = o[o["pool_group"].fillna("").str.startswith("pool_")]
    parents = o[o["parent_ok"] & ~o["is_node"]]
    # Rule P: swimming_pool objects inside a parent polygon collapse into that parent.
    # A parent never absorbs itself (a swimming_pool cannot also be a parent; leisure is single-valued).
    pidx = points_in_polygons(gpd.GeoSeries(pools["rp"].values, crs=o.crs), parents.geometry)
    puids = parents["uid"].values
    pools = pools.assign(parent_uid=[puids[i] if i >= 0 else None for i in pidx])
    inside = pools["parent_uid"].notna()
    stats["pool_objects_collapsed_into_parent"] = int(inside.sum())
    outside = pools[~inside]
    stats["pools_private_excluded"] = int(outside["pool_group"].isin(["pool_private", "pool_other_access"]).sum())
    stats["pools_unknown_access_outside_parent"] = int((outside["pool_group"] == "pool_unknown_access").sum())
    keep_groups = {"pool_public"} | ({"pool_unknown_access"} if include_unknown else set())
    standalone = outside[outside["pool_group"].isin(keep_groups)]
    # entities: non-pool candidates + parents that absorbed a pool + standalone pools
    used_parents = set(pools.loc[inside, "parent_uid"])
    ent = pd.concat([
        o[o["pool_group"].isin(["sports_centre_swimming", "public_bath", "water_park"])],
        o[o["uid"].isin(used_parents) & o["pool_group"].isna()],
        standalone,
    ])
    ent = ent[~ent["uid"].duplicated()].copy()
    members = {u: [u] for u in ent["uid"]}
    for u, p in zip(pools.loc[inside, "uid"], pools.loc[inside, "parent_uid"]):
        members[p].append(u)
    # Rule N: node inside a polygon of the same class (pool entity polygon) is dropped.
    nodes, polys = ent[ent["is_node"]], ent[~ent["is_node"]]
    nidx = points_in_polygons(gpd.GeoSeries(nodes["rp"].values, crs=o.crs), polys.geometry)
    drop = nodes["uid"].values[nidx >= 0]
    for nu, pu in zip(drop, polys["uid"].values[nidx[nidx >= 0]]):
        members[pu].extend(members.pop(nu))
    stats["pool_nodes_in_same_class_polygon"] = int(len(drop))
    ent = ent[~ent["uid"].isin(set(drop))]
    # Rule R: same-class representative points within `radius` m -> one facility (union-find)
    xy = np.c_[[p.x for p in ent["rp"]], [p.y for p in ent["rp"]]] if len(ent) else np.empty((0, 2))
    ent = ent.assign(cluster=union_find_labels(xy, radius))
    stats["pool_merged_within_100m"] = int(len(ent) - ent["cluster"].nunique())
    fac = _facilities_from_clusters(ent, members, orig_uids)
    stats["pool_facilities_total"] = int(len(fac))
    stats["pool_facilities_already_orig_anchor"] = int(fac["already_orig"].sum())
    stats["pool_facilities_new"] = int((~fac["already_orig"]).sum())
    return fac, stats


def build_school_facilities(objs, orig_uids, radius=100.0):
    """objs: GeoDataFrame (3035) of amenity=school objects after OSM-id dedup."""
    stats = {}
    ent = objs.copy()
    members = {u: [u] for u in ent["uid"]}
    nodes, polys = ent[ent["is_node"]], ent[~ent["is_node"]]
    nidx = points_in_polygons(gpd.GeoSeries(nodes["rp"].values, crs=ent.crs), polys.geometry)
    drop = nodes["uid"].values[nidx >= 0]
    for nu, pu in zip(drop, polys["uid"].values[nidx[nidx >= 0]]):
        members[pu].extend(members.pop(nu))
    stats["school_nodes_in_same_class_polygon"] = int(len(drop))
    ent = ent[~ent["uid"].isin(set(drop))]
    xy = np.c_[[p.x for p in ent["rp"]], [p.y for p in ent["rp"]]] if len(ent) else np.empty((0, 2))
    ent = ent.assign(cluster=union_find_labels(xy, radius))
    stats["school_merged_within_100m"] = int(len(ent) - ent["cluster"].nunique())
    fac = _facilities_from_clusters(ent, members, orig_uids)
    stats["school_facilities_total"] = int(len(fac))
    stats["school_facilities_already_orig_anchor"] = int(fac["already_orig"].sum())
    stats["school_facilities_new"] = int((~fac["already_orig"]).sum())
    return fac, stats


def _facilities_from_clusters(ent, members, orig_uids):
    rows = []
    for c, g in ent.groupby("cluster", sort=False):
        rep = g.loc[_pick_rep(g)]
        mem = [m for u in g["uid"] for m in members[u]]
        rows.append(dict(facility_uid=rep["uid"], country=rep.get("source_country_file"),
                         x=rep["rp"].x, y=rep["rp"].y,
                         n_members=len(mem), members=";".join(sorted(mem)),
                         already_orig=any(m in orig_uids for m in mem)))
    return pd.DataFrame(rows, columns=["facility_uid", "country", "x", "y", "n_members", "members",
                                       "already_orig"])
