# PROVENANCE — EXP-5 OSM anchor extraction

Data: OpenStreetMap, Geofabrik dated extracts, snapshot 250101 (1 January 2025), the same snapshot as the project's road indicators.

**Attribution:** © OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright).

**Redistribution:** derived per-record counts and distances (results/*.csv) may be shared with the attribution above. The raw PBF extracts (cache/pbf) are kept locally for reproducibility only and are never redistributed.

Downloaded sequentially with User-Agent `echo-dc-research-client` (no personal data). Sizes verified against Phase_B_Baseline/data/geofabrik_250101_sources.json.

| country | status | source URL | final (redirected) URL | bytes | Last-Modified | SHA-256 | download start (UTC) | s |
|---|---|---|---|---|---|---|---|---|
| NL | ok | https://download.geofabrik.de/europe/netherlands-250101.osm.pbf | https://download.geofabrik.de/europe/netherlands/netherlands-250101.osm.pbf | 1316037646 | Thu, 02 Jan 2025 03:33:37 GMT | `9aee0e99fea917b8a1b8fb1339a8a979044a197822e4aec05c1bed451f919d50` | 2026-12-12T06:03:33.583734+00:00 | 585.4 |
| DE | ok | https://download.geofabrik.de/europe/germany-250101.osm.pbf | https://download.geofabrik.de/europe/germany/germany-250101.osm.pbf | 4448961758 | Thu, 02 Jan 2025 03:03:36 GMT | `1f2de44584d3d74593e689caf0fee64a1d8368862dfad135c59a66aeb653e698` | 2026-12-12T06:13:33.326699+00:00 | 903.1 |
| FR | ok | https://download.geofabrik.de/europe/france-250101.osm.pbf | https://download.geofabrik.de/europe/france/france-250101.osm.pbf | 4699752780 | Thu, 02 Jan 2025 03:33:37 GMT | `0a9790fda03e5fa21de421fb2dddf9012386d35e0d6ba57f84c82d398ca31874` | 2026-12-12T06:29:25.194990+00:00 | 731.6 |
| GB | ok | https://download.geofabrik.de/europe/united-kingdom-250101.osm.pbf | https://download.geofabrik.de/europe/united-kingdom/united-kingdom-250101.osm.pbf | 1924526462 | Thu, 02 Jan 2025 03:42:35 GMT | `48ebe3fbdb90ae0e97c2d745fa1338dccf8f9b8c8867eef1b8e96492cb676b99` | 2026-12-12T06:42:24.692930+00:00 | 352.9 |
| IE | ok | https://download.geofabrik.de/europe/ireland-and-northern-ireland-250101.osm.pbf | https://download.geofabrik.de/europe/ireland-and-northern-ireland/ireland-and-northern-ireland-250101.osm.pbf | 345362118 | Thu, 02 Jan 2025 03:42:35 GMT | `a202570e54aace2f58e3904fd1519be72f8101065c27150baf9f351ac8ffe9fb` | 2026-12-12T06:48:39.491276+00:00 | 50.8 |
| BE | ok | https://download.geofabrik.de/europe/belgium-250101.osm.pbf | https://download.geofabrik.de/europe/belgium/belgium-250101.osm.pbf | 616776596 | Thu, 02 Jan 2025 03:33:38 GMT | `f15969966b226db83099974dfec7f1c79ec1f3a62f599bae96bf5b4bc8daae56` | 2026-12-12T06:49:30.833361+00:00 | 28.9 |
| ES | ok | https://download.geofabrik.de/europe/spain-250101.osm.pbf | https://download.geofabrik.de/europe/spain/spain-250101.osm.pbf | 1288556119 | Thu, 02 Jan 2025 03:33:38 GMT | `6f1066d177d406b142a1c98f06fb13645715956497ec0cf8771567b1e83a6b4a` | 2026-12-12T06:50:00.441518+00:00 | 294.0 |
| IT | ok | https://download.geofabrik.de/europe/italy-250101.osm.pbf | https://download.geofabrik.de/europe/italy/italy-250101.osm.pbf | 2018787020 | Thu, 02 Jan 2025 03:13:22 GMT | `29b035cec60e751cdd636c243d8fcdd283631307e8ec58de8d1517d6138adef2` | 2026-12-12T06:55:07.196148+00:00 | 358.2 |
| PL | ok | https://download.geofabrik.de/europe/poland-250101.osm.pbf | https://download.geofabrik.de/europe/poland/poland-250101.osm.pbf | 1884546225 | Thu, 02 Jan 2025 03:03:36 GMT | `8647841e279fde68b87c23e883e186f8f3fc27610d5af5039af37d1bed247ac1` | 2026-12-12T07:01:38.803223+00:00 | 161.6 |
| SE | ok | https://download.geofabrik.de/europe/sweden-250101.osm.pbf | https://download.geofabrik.de/europe/sweden/sweden-250101.osm.pbf | 745763586 | Thu, 02 Jan 2025 03:07:21 GMT | `359fc5ec319c43506674582cc434ee1a5b08c8c9fac58b32ea8d1e9e0026302a` | 2026-12-12T07:04:27.735049+00:00 | 44.3 |
| FI | ok | https://download.geofabrik.de/europe/finland-250101.osm.pbf | https://download.geofabrik.de/europe/finland/finland-250101.osm.pbf | 655675548 | Thu, 02 Jan 2025 03:07:20 GMT | `10726cb2a04f9b3c219d1e18fa38269d77743f367e2115b5c9c966b4869b46c2` | 2026-12-12T07:05:12.897916+00:00 | 107.1 |
| NO | ok | https://download.geofabrik.de/europe/norway-250101.osm.pbf | https://download.geofabrik.de/europe/norway/norway-250101.osm.pbf | 1334120403 | Thu, 02 Jan 2025 03:07:20 GMT | `47c649349fde4986ca5fe809796332e8e9f1c8b2f271d415774169644230d7ab` | 2026-12-12T07:07:05.751110+00:00 | 140.5 |
| DK | ok | https://download.geofabrik.de/europe/denmark-250101.osm.pbf | https://download.geofabrik.de/europe/denmark/denmark-250101.osm.pbf | 456394816 | Thu, 02 Jan 2025 03:07:20 GMT | `9f3bd5086828ed8bd09e4aeb01e69bb0a279a28a9bc17dc2f9bfe082288d1c75` | 2026-12-12T07:09:42.439954+00:00 | 54.7 |
| AT | ok | https://download.geofabrik.de/europe/austria-250101.osm.pbf | https://download.geofabrik.de/europe/austria/austria-250101.osm.pbf | 760478733 | Thu, 02 Jan 2025 03:03:36 GMT | `7f4d2c6ab15416a303d44c8f711861f2d6b112b841793378eb7566393564352a` | 2026-12-12T07:10:39.083083+00:00 | 111.8 |
| CH | ok | https://download.geofabrik.de/europe/switzerland-250101.osm.pbf | https://download.geofabrik.de/europe/switzerland/switzerland-250101.osm.pbf | 481997861 | Thu, 02 Jan 2025 03:03:36 GMT | `25e5a67f6be7fb055ae0c421e8e8a18af5db6fe53888b639c40df7f0c221d146` | 2026-12-12T07:12:42.312194+00:00 | 40.0 |
| PT | ok | https://download.geofabrik.de/europe/portugal-250101.osm.pbf | https://download.geofabrik.de/europe/portugal/portugal-250101.osm.pbf | 356060135 | Thu, 02 Jan 2025 03:33:37 GMT | `d5dd64bf8fb511d9dfc341e0973b95ad2610deefd658db12d824caa87ac3d767` | 2026-12-12T07:13:22.931686+00:00 | 75.3 |
| CZ | ok | https://download.geofabrik.de/europe/czech-republic-250101.osm.pbf | https://download.geofabrik.de/europe/czech-republic/czech-republic-250101.osm.pbf | 875357971 | Thu, 02 Jan 2025 03:03:35 GMT | `f17cc6291122c15b9384cdd9dd25eba21cce41c8ad85824e2bbd2da5f2a36021` | 2026-12-12T07:14:39.110678+00:00 | 60.3 |
| HU | ok | https://download.geofabrik.de/europe/hungary-250101.osm.pbf | https://download.geofabrik.de/europe/hungary/hungary-250101.osm.pbf | 278802620 | Thu, 02 Jan 2025 03:03:36 GMT | `16768ca1139b2f236dd327e5f189afe5a0b747d08c679de7b3659f4bb688d791` | 2026-12-12T07:15:41.345069+00:00 | 90.9 |
| RO | ok | https://download.geofabrik.de/europe/romania-250101.osm.pbf | https://download.geofabrik.de/europe/romania/romania-250101.osm.pbf | 289723825 | Thu, 02 Jan 2025 02:40:54 GMT | `42b39b3ee295ea4c618930f183301f6baf7d69374e91006d25cf3378e64feaf5` | 2026-12-12T07:17:14.226041+00:00 | 21.7 |
| GR | ok | https://download.geofabrik.de/europe/greece-250101.osm.pbf | https://download.geofabrik.de/europe/greece/greece-250101.osm.pbf | 315851592 | Thu, 02 Jan 2025 02:44:53 GMT | `6ffa648d5d14c651042238242c2f5c238e71e2774df21e3d533e953e11bae901` | 2026-12-12T07:17:36.417828+00:00 | 95.8 |

## Extraction (GDAL OSM driver, src/osmconf.ini; layers points + multipolygons, attribute filter)

| country | objects | points s | multipolygons s |
|---|---|---|---|
| NL | 21424 | 53.2 | 202.0 |
| DE | 152397 | 145.6 | 5455.9 |
| FR | 804287 | 156.4 | 8376.2 |
| GB | 67715 | 62.3 | 1760.9 |
| IE | 8765 | 10.3 | 42.9 |
| BE | 38695 | 13.6 | 81.9 |
| ES | 377519 | 36.3 | 128.0 |
| IT | 145899 | 55.3 | 1345.3 |
| PL | 29940 | 53.1 | 2364.7 |
| SE | 16236 | 19.7 | 75.4 |
| FI | 7612 | 15.2 | 66.7 |
| NO | 9076 | 33.6 | 164.5 |
| DK | 7899 | 17.0 | 47.9 |
| AT | 80462 | 20.2 | 83.1 |
| CH | 48379 | 15.8 | 50.0 |
| PT | 43147 | 10.3 | 37.0 |
| CZ | 18349 | 27.7 | 91.6 |
| HU | 14146 | 9.0 | 35.5 |
| RO | 9830 | 9.4 | 33.2 |
| GR | 29567 | 7.8 | 30.6 |

## Build defect corrections (12 Dec 2026; documented, not methodological variants)

1. **Invalid OSM polygons.** These raised a GEOS TopologyException in the parent-containment query, so the full build aborted.
   - **Fix:** `shapely.make_valid` is applied to invalid polygons only, inside `dedup.points_in_polygons`. Up to 124 polygons are repaired per call, and each repair is logged.
   - **Effect:** the Netherlands-only results produced earlier are unaffected, because no invalid parents occurred there.
2. **Indoor-status field.** `location=outdoor` was ignored, although `location=indoor` was used. The consistency audit found this in 10 of 100 sampled pools.
   - **Fix:** a symmetric rule.
   - **Effect:** the field is descriptive only. `anchor_indicators_long.csv`, `gate_A_orig_vs_original.csv` and `dedup_stats.csv` are byte-identical before and after (SHA-256 in `logs/pre_indoorfix.sha`). Only `facilities_summary.csv` changes; the version before the fix is kept in `cache/`.
3. **Recorded, not corrected (immaterial).** 130 of 1,435,217 `leisure=swimming_pool` objects carry `access=unknown` or `access=undefined`.
   - Under the frozen A3 rule they are classed as other access (not public).
   - They affect only the `*_incl_unknown` sensitivity set, where 416,696 unknown-access objects are present.

## Extraction completeness
`analysis/results/exp5_extract_audit.csv` (Amendment A4) shows that all 20 countries pass. Six countries are flagged for object density only (AT, ES, FR, NO, PT high or low). The flags reflect mapped private outdoor pools before the access filter, and Norway's large PBF.

## Independent review of EXP-5 (12 Dec 2026; strong model, artefacts only)
The scoring, the baselines, the paired bootstrap, the seeding and every headline number were confirmed. The review's other findings were handled as follows; none changes a scoring indicator or a result:
- **Gating:** FINAL mode now also catches negative exit codes and requires the build log to show all 20 extracts. The outputs on rerun are byte-identical (`logs/pre_reviewfix_exp5.sha`).
- **Audit:** reframed. The automated rule check is labelled as such. Hand labels (consistent / inconsistent / cannot judge) are reported per stratum with population weights.
- **Disclosures added to R3 §6:**
  - single-linkage chaining in the unknown-access set;
  - PA10's gain comes from schools, not pools;
  - the `access=customers` share;
  - the corrected density-flag count and G6 wording.
- **Invalid polygons:** 0 of 125 representative points fall outside the repaired polygon, so there is no effect.
