"""Extract candidate anchor objects from one Geofabrik PBF with the GDAL OSM driver.

Usage: python3 extract.py <COUNTRY_CODE>
Reads only the `points` and `multipolygons` layers, with an attribute filter, using
src/osmconf.ini. Writes cache/extract/<CC>.gpkg (layer `objects`, EPSG:4326, original
geometry) with columns osm_type, osm_id, tags..., source_country_file.
"""
import json
import os
import sys
import time
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
TMP = WORK / "cache/tmp"
TMP.mkdir(parents=True, exist_ok=True)
os.environ["TMPDIR"] = str(TMP)
os.environ["CPL_TMPDIR"] = str(TMP)

import pandas as pd  # noqa: E402
import geopandas as gpd  # noqa: E402
import pyogrio  # noqa: E402

pyogrio.set_gdal_config_options({
    "OSM_CONFIG_FILE": str(WORK / "src/osmconf.ini"),
    "CPL_TMPDIR": str(TMP),
    # Temp index files on disk (cache/tmp) but a 4 GB in-process SQLite page cache: an in-RAM
    # /vsimem temp DB caused swapping on DE, and a small cache made USB random I/O dominate.
    "OSM_MAX_TMPFILE_SIZE": os.environ.get("OSM_MAX_TMPFILE_SIZE", "3500"),
    "OSM_SQLITE_CACHE": os.environ.get("OSM_SQLITE_CACHE", "1000"),
    "OSM_USE_CUSTOM_INDEXING": "YES",
    "OSM_COMPRESS_NODES": "YES",
})

TAGS = ["name", "amenity", "leisure", "healthcare", "social_facility", "sport",
        "access", "indoor", "covered", "building", "location"]

WHERE = (
    "amenity IN ('hospital','college','university','nursing_home','public_bath','school') "
    "OR healthcare = 'hospital' "
    "OR social_facility IN ('nursing_home','assisted_living','group_home') "
    "OR leisure IN ('sports_centre','water_park','swimming_pool')"
)


def src_index():
    root = WORK.parents[2]
    src = json.load(open(root / "Phase_B_Baseline/data/geofabrik_250101_sources.json"))
    return {s["country"]: s for s in src}


def read_layer(path, layer):
    cols = TAGS + (["osm_id"] if layer == "points" else ["osm_id", "osm_way_id"])
    info = pyogrio.read_info(path, layer=layer)
    cols = [c for c in cols if c in list(info["fields"])]
    df = pyogrio.read_dataframe(path, layer=layer, columns=cols, where=WHERE)
    for t in TAGS:
        if t not in df.columns:
            df[t] = None
    if layer == "points":
        df["osm_type"] = "node"
        df["osm_id"] = df["osm_id"].astype("int64")
    else:
        way = df["osm_way_id"].notna()
        df["osm_type"] = "relation"
        df.loc[way, "osm_type"] = "way"
        df["osm_id"] = df["osm_id"].where(~way, df["osm_way_id"])
        df["osm_id"] = pd.to_numeric(df["osm_id"]).astype("int64")
        df = df.drop(columns=["osm_way_id"])
    return df


def main(cc):
    s = src_index()[cc]
    pbf = WORK / "cache/pbf" / s["url"].rsplit("/", 1)[1]
    out = WORK / "cache/extract" / f"{cc}.gpkg"
    out.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    parts, timing = [], {}
    for layer in ["points", "multipolygons"]:
        t = time.time()
        parts.append(read_layer(str(pbf), layer))
        timing[layer] = round(time.time() - t, 1)
        print(f"{cc} {layer}: {len(parts[-1])} objects in {timing[layer]}s", flush=True)
    df = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), geometry="geometry", crs="EPSG:4326")
    df["source_country_file"] = "IE_NI" if cc == "IE" else cc
    df = df[["osm_type", "osm_id"] + TAGS + ["source_country_file", "geometry"]]
    tmp = out.with_suffix(".tmp.gpkg")
    if tmp.exists():
        tmp.unlink()
    df.to_file(tmp, layer="objects", driver="GPKG")
    tmp.rename(out)
    rec = dict(country=cc, n_objects=len(df), seconds=round(time.time() - t0, 1), **timing)
    with open(WORK / "logs/extract_timing.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
