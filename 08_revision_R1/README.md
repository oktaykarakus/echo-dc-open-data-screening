# 08_revision_R1: reviewer-driven exploratory and sensitivity analyses (revision 1)

This stage holds the additional analyses carried out in the first review round of the manuscript (Section 2.9 of the revised manuscript), and the code for the figures of the revised manuscript.

**All analyses here are exploratory or sensitivity analyses.** The primary specification and the primary results (stages 01–07) are unchanged.

## Contents

| Item | Analysis | Revised manuscript |
|---|---|---|
| `PROTOCOL_R1.md` | Frozen definitions, version 1.0 plus amendments, with SHA-256 fingerprints | Section 2.9 |
| `src/g_gates.py` | Reproduction gates: Table 3, Table 6, the 1 km sensitivity and the project ranks | Reproducibility |
| `src/exp1_france.py` | Urbanisation strata, pooled within-stratum AUC, spatial-CV nested logistic comparison, 500 m / 1 km / 2.5 km thresholds, network-size comparisons, conditional shortlists, margin sensitivity | Section 3.6; Table 7; Figure 6 |
| `src/exp2_vintage.py` | Heat-demand vintage scenarios and the road-snapshot comparison | Section 3.7; Table 8 |
| `src/exp34.py` | Spatial Accessibility specification variants (EXP-3); project diagnostics and the exact log decomposition (EXP-4) | Sections 3.7–3.8; Table 8; Figure 7b |
| `src/expO1_balance.py` | Illustrative energy balance for one documented project, from stated values plus one flagged assumption | Section 4.4 |
| `src/osm_*` | Anchor expansion with public swimming facilities and schools (EXP-5) | Section 3.7; Table 8 |
| `results/` | Stored outputs of the scripts above | Tables 7–8; Figures 6–7 |
| `figures/make_figures_R1.py` | Regenerates Figures 1–7 of the revised manuscript from the stage 01–07 outputs and `results/` | Figures 1–7 |
| `evidence/` | Temporal heat-demand evidence, verified project quantities, literature verification log, OSM provenance | References; Section 3.8 |
| `tests/test_r1.py` | Plain-assert tests | — |
| `MANIFEST.json` | SHA-256 of every file in this folder | — |

## Naming

The manuscript's **Spatial Accessibility** component is the same quantity as `feasibility_score_*` and `FEAS` in the code (stages 01–08). It was called Feasibility in the original submission. The formula is unchanged.

## Path layout

The scripts are published exactly as they were run. Their path constants refer to the working layout in which the analyses were made. To re-run them from a clone of this repository, point those constants at the repository folders using the mapping below. Each mapped file is identical to the file the scripts read.

| Working layout (in the code) | This repository |
|---|---|
| `Phase_B_Baseline/` | `01_baseline_scoring/` |
| `Phase_C_Multiscale/` | `02_multiscale/` |
| `Phase_D_Robustness/` | `03_robustness/` |
| `Phase_E_External_Validation/` | `04_operational_projects/` |
| `Phase_F2B_France_Evaluation/` | `05_france_network_proximity/` |
| `Phase_G1B_Publication_Evidence_Closure/` | `06_gaussian_benchmark/` |
| `Phase_H1_Energies_Manuscript/data/` | `07_manuscript_assets/data/` |
| `Europe_DC_2024_with_population_builtup_DynamicWorld_Hotmaps_HDD_Anchors_FINAL.csv` | `data/inputs/inventory_indicator_master_87col.csv` (byte-identical) |
| `Revision-1/analysis/` (`AN` in `src/r_lib.py`; `AN` = its `results/` in the figure script) | `08_revision_R1/` |

Where the constants are defined:
- `src/r_lib.py`: `AN`, `V2`, `PB`, `PC`, `PDR`, `PF`, `PE`.
- `figures/make_figures_R1.py`: `V2`, `ROOT`, `AN`, and the helper `R()`.
- The EXP-5 scripts (`src/osm_*.py`): `WORK`. These expect `src/`, `cache/`, `logs/` and `results/` below `WORK`.

In this folder, the EXP-5 files carry an `osm_` prefix that they did not have in the working layout. For example, `src/osm_osmconf.ini` was `src/osmconf.ini`, and `results/osm_validation_sample.csv` was `results/validation_sample.csv`. Remove the prefix when re-running.

## Running

1. Use Python 3.9 with the versions in `../requirements.txt`. Run from `src/`: `python g_gates.py`, then the `exp*` scripts. The gates check that stages 01–05 are reproduced before any revision analysis is run.
2. **EXP-5 (needs downloads):**
   1. Run `osm_download.py`, which fetches the Geofabrik extracts of 1 January 2025 (about 25 GB). Then run `osm_run_extracts.py`.
   2. Run `exp5_check_extracts.py`, which audits completeness beyond exit codes.
   3. Run `osm_build.py`, then `osm_consistency_audit.py`.
   4. Run `exp5_eval.py`. It runs in final mode only if all 20 extracts pass the audit.
   5. Data sources and build-defect corrections are recorded in `evidence/OSM_PROVENANCE.md`.
   6. The tag-based audit is an internal consistency check only. It does not validate actual accessibility or heat demand.
3. Run the tests with `python ../tests/test_r1.py` (7 tests; all passed in the working layout).
4. All random components use fixed seeds (see `PROTOCOL_R1.md`). The code imports modules from stages 01, 02 and 05 and reads stored outputs of stages 01–07, all read-only.

## Data

- No raw data are redistributed here.
- **OSM data:** Geofabrik extracts dated 1 January 2025, © OpenStreetMap contributors, ODbL 1.0. Derived files in `results/` are under ODbL 1.0, as for the rest of the repository (see `../LICENSE-DATA.md`).
- **France heat-network data:** France Chaleur Urbaine, Licence Ouverte 2.0. See stage 05.
- **Official statistics:** Eurostat `nrg_d_hhq` and `nrg_chdd_a`, and UK DESNZ ECUK. Source URLs and retrieval times are given in `evidence/national_heat_trends.csv`.

## Attribution

ECHO-DC, the original research, the data extraction and the original scoring code are the work of Isobelle Turvey. This stage adds revision analyses only. They were prepared by the authors with generative-AI assistance, as disclosed in the manuscript, and were reviewed by the authors.
