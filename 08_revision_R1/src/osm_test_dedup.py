"""Synthetic unit tests for dedup.py. Runs under pytest or `python3 -m unittest`."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import geopandas as gpd  # noqa: E402
import pandas as pd  # noqa: E402
from shapely.geometry import Point, box  # noqa: E402

import dedup as D  # noqa: E402

CRS = "EPSG:3035"


def mk(rows):
    """rows: (uid, geometry, tags dict)."""
    recs = []
    for uid, geom, tags in rows:
        r = dict(uid=uid, geometry=geom, is_node=geom.geom_type == "Point", **tags)
        recs.append(r)
    g = gpd.GeoDataFrame(recs, geometry="geometry", crs=CRS)
    for c in ["amenity", "leisure", "sport", "access", "healthcare", "social_facility"]:
        if c not in g:
            g[c] = None
    g["rp"] = g.geometry.representative_point()
    g["pool_group"] = g.apply(D.pool_group, axis=1)
    g["parent_ok"] = g.apply(D.is_parent, axis=1)
    return g


class TestClassify(unittest.TestCase):
    def test_orig_priority(self):
        self.assertEqual(D.classify_orig({"amenity": "hospital", "leisure": "sports_centre"}), "healthcare")
        self.assertEqual(D.classify_orig({"amenity": "university"}), "education")
        self.assertEqual(D.classify_orig({"social_facility": "group_home"}), "care")
        self.assertEqual(D.classify_orig({"leisure": "sports_centre"}), "leisure")
        self.assertEqual(D.classify_orig({"amenity": "school"}), "other")
        self.assertEqual(D.classify_orig({"amenity": "kindergarten"}), "other")

    def test_pool_groups(self):
        self.assertEqual(D.pool_group({"leisure": "sports_centre", "sport": "swimming;fitness"}),
                         "sports_centre_swimming")
        self.assertIsNone(D.pool_group({"leisure": "sports_centre", "sport": "tennis"}))
        self.assertEqual(D.pool_group({"amenity": "public_bath"}), "public_bath")
        self.assertEqual(D.pool_group({"leisure": "water_park"}), "water_park")
        self.assertEqual(D.pool_group({"leisure": "swimming_pool", "access": "customers"}), "pool_public")
        self.assertEqual(D.pool_group({"leisure": "swimming_pool", "access": "private"}), "pool_private")
        self.assertEqual(D.pool_group({"leisure": "swimming_pool", "access": "no"}), "pool_private")
        self.assertEqual(D.pool_group({"leisure": "swimming_pool"}), "pool_unknown_access")

    def test_indoor(self):
        self.assertEqual(D.indoor_status({"indoor": "yes"}), "indoor")
        self.assertEqual(D.indoor_status({"building": "yes"}), "indoor")
        self.assertEqual(D.indoor_status({"location": "indoor"}), "indoor")
        self.assertEqual(D.indoor_status({"covered": "no"}), "outdoor")
        self.assertEqual(D.indoor_status({}), "unknown")


class TestOrigExactDedup(unittest.TestCase):
    def test_cross_source(self):
        df = pd.DataFrame(dict(
            anchor_category=["leisure", "leisure", "leisure", "care"],
            name=["Gym", "gym ", "Gym", "Gym"],
            source_country_file=["GB", "IE_NI", "GB", "GB"],
            lon=[-6.0000001, -6.0, -6.1, -6.0], lat=[54.0, 54.0, 54.0, 54.0]))
        kept, n_within, n_cross = D.orig_exact_dedup(df)
        self.assertEqual(n_within, 0)
        self.assertEqual(n_cross, 1)        # GB/IE_NI copy of the same gym
        self.assertEqual(len(kept), 3)      # different coords and different category survive


class TestSpatial(unittest.TestCase):
    def test_union_find_chain(self):
        xy = [(0, 0), (90, 0), (180, 0), (1000, 0)]
        lab = D.union_find_labels(xy, 100)
        self.assertEqual(len(set(lab[:3])), 1)   # transitive chaining
        self.assertNotEqual(lab[0], lab[3])

    def test_osm_id_dup(self):
        df = pd.DataFrame(dict(uid=["node/1", "node/1", "way/1"]))
        out, n = D.drop_osm_id_duplicates(df)
        self.assertEqual(n, 1)
        self.assertEqual(len(out), 2)


class TestPools(unittest.TestCase):
    def test_parent_collapse_and_sports_centre_once(self):
        g = mk([
            ("way/1", box(0, 0, 200, 200), dict(leisure="sports_centre", sport="swimming")),
            ("way/2", box(10, 10, 60, 30), dict(leisure="swimming_pool", access="private")),
            ("node/3", Point(150, 150), dict(leisure="swimming_pool")),
            ("way/4", box(5000, 0, 5300, 300), dict(leisure="sports_centre", sport="soccer")),
            ("node/5", Point(5100, 100), dict(leisure="swimming_pool")),
        ])
        fac, st = D.build_pool_facilities(g, orig_uids={"way/1", "way/4"})
        self.assertEqual(st["pool_objects_collapsed_into_parent"], 3)
        self.assertEqual(len(fac), 2)                       # two parents
        self.assertTrue(fac["already_orig"].all())          # both already sports_centre anchors
        self.assertEqual(st["pool_facilities_new"], 0)

    def test_access_groups_outside_parent(self):
        g = mk([
            ("node/1", Point(0, 0), dict(leisure="swimming_pool", access="yes")),
            ("node/2", Point(2000, 0), dict(leisure="swimming_pool", access="private")),
            ("node/3", Point(4000, 0), dict(leisure="swimming_pool")),
            ("node/4", Point(6000, 0), dict(amenity="public_bath")),
        ])
        fac, st = D.build_pool_facilities(g, orig_uids=set())
        self.assertEqual(st["pools_private_excluded"], 1)
        self.assertEqual(st["pools_unknown_access_outside_parent"], 1)
        self.assertEqual(sorted(fac["facility_uid"]), ["node/1", "node/4"])
        fac2, _ = D.build_pool_facilities(g, orig_uids=set(), include_unknown=True)
        self.assertEqual(len(fac2), 3)

    def test_node_in_same_class_polygon_and_100m(self):
        g = mk([
            ("way/1", box(0, 0, 100, 100), dict(leisure="water_park")),
            ("node/2", Point(50, 50), dict(leisure="water_park")),          # inside -> dropped
            ("node/3", Point(140, 50), dict(amenity="public_bath")),        # 90 m from way/1 rp -> merged
            ("node/4", Point(900, 0), dict(amenity="public_bath")),         # separate
        ])
        fac, st = D.build_pool_facilities(g, orig_uids=set())
        self.assertEqual(st["pool_nodes_in_same_class_polygon"], 1)
        self.assertEqual(st["pool_merged_within_100m"], 1)
        self.assertEqual(len(fac), 2)
        big = fac[fac["facility_uid"] == "way/1"].iloc[0]
        self.assertEqual(big["n_members"], 3)


class TestSchools(unittest.TestCase):
    def test_school_rules(self):
        g = mk([
            ("way/1", box(0, 0, 100, 100), dict(amenity="school")),
            ("node/2", Point(10, 10), dict(amenity="school")),     # inside polygon -> dropped
            ("node/3", Point(130, 50), dict(amenity="school")),    # <=100 m of way/1 rp -> merged
            ("node/4", Point(5000, 0), dict(amenity="school", leisure="sports_centre")),  # orig object
        ])
        fac, st = D.build_school_facilities(g, orig_uids={"node/4"})
        self.assertEqual(st["school_nodes_in_same_class_polygon"], 1)
        self.assertEqual(st["school_merged_within_100m"], 1)
        self.assertEqual(st["school_facilities_total"], 2)
        self.assertEqual(st["school_facilities_new"], 1)


if __name__ == "__main__":
    unittest.main()
