# PROTOCOL_R1 — Reviewer-driven exploratory and sensitivity analyses (ECHO-DC, energies-4756971)

Version 1.0, frozen 12 Dec 2026 before any EXP result was computed. The SHA-256 of this file is recorded in `logs/protocol_fingerprints.txt`. Amendments are appended in §11, each with a timestamp, the reason, and the previous and revised definitions. Definitions are never edited in place.

## 0. Status and scope

- Every analysis here is **exploratory or a sensitivity analysis**. The original outcomes, scores and results have already been seen, so freezing this protocol does not make these analyses prospective or confirmatory.
- No claim is multiplicity-adjusted, and no new primary test is defined.
- The primary specification stays frozen:
  - nine indicators with ten memberships;
  - the hierarchical aggregation S = √((O+ε)(A+ε)), with ε = 10⁻⁶;
  - O = the equal-weight mean of 6 normalised indicators;
  - A = the equal-weight mean of 4 normalised indicators (compactness, road density, reversed road distance, population density). A is named **Spatial Accessibility** in the revised manuscript; it is `feasibility_*` in the code;
  - 2.5 km reference radius; 1,216 records; global 5–95% clipping; the rank tie rule.
- Nothing is tuned against the French outcome. Every variant listed here is reported, favourable or not.
- **Environment:** the frozen interpreter `/usr/bin/python3` (3.9.6; NumPy 2.0.2, SciPy 1.13.1, pandas 2.3.1, scikit-learn 1.6.1, geopandas 1.0.1, shapely 2.0.7, pyproj 3.6.1). Phase B `scoring.py`, Phase C `multiscale.py`, Phase D `d_lib.py` and Phase F2B `f2b_lib.py` / `classify()` are imported read-only.
- **Ranking convention:** rank 1 is best. k10 = ⌈0.1n⌉ and k20 = ⌈0.2n⌉. Ties follow the Phase B rule (row order of the master table).

## 1. Reproduction gates (run first; a failed gate blocks only the dependent experiment)

| Gate | Target (published / stored) | Tolerance |
|---|---|---|
| G1 | Table 3 ablation rows (ρ, top-decile overlap, top-20 overlap, median \|Δrank\|, records leaving) from `d3_ablation_summary.csv` | Exact to the published rounding |
| G2 | Table 6 / `f2b_five_arm_auc.csv`: AUC point estimates of all arms, the primary ΔAUC, and the 50 km CI with seeds as in `f2b_02_evaluate.py` | 1e-4 |
| G3 | `f2b_sensitivity.csv`, row S3_threshold_1000m (n = 311, positives = 194, ΔAUC_A = −0.0012) | 1e-4 |
| G4 | Ranks at 1/2.5/5/10 km of the 13 project records (`e3_case_record_ranks_with_groups.csv`) | Exact |
| G5 | Equal-weight raw score reconstruction (EXP-4 decomposition reproduces `echo_dc_score_raw_equal`) | 1e-12 |
| G6 (EXP-5) | Same-snapshot reconstruction of the original anchor indicators against the master columns | Reported, not a pass/fail tolerance (snapshot differs) |

## 2. Common estimation machinery

- **AUC:** Mann–Whitney, with ties counted as 0.5 (`f2b_lib.auc`). An AUC difference Δ is the change in the probability that a random positive outranks a random negative.
- **Uncertainty:** the paired spatial block bootstrap.
  - Records are resampled by whole 50 km EPSG:3035 grid cells (`block50`), with 2,000 resamples. These are the principal intervals.
  - 25 km and 100 km blocks are used for the principal cells only.
  - The 90% percentile interval is kept for comparability with the paper. It is read as an approximate interval under the block-exchangeability assumption, not as a test.
  - Seeds: `SeedSequence([20261212, exp_id, cell_id, block_km])`.
  - A replicate is **invalid** for a statistic when a class needed for it is absent. Valid and invalid counts are reported for every statistic.
- **Arms:** A (ECHO-DC); P (population density); H (Hotmaps heat sum); B* and C (exploratory, as in the paper); O and SA (the Opportunity and Spatial Accessibility components, descriptive). Values and positions come from `f2b_lib.load_arms()`.

## 3. EXP-1 — Extended French benchmark

**Base sample.** The 322 records that are eligible at 2.5 km (247 positive, 75 mapped negative), with labels from `f2b_labels.csv` (hash-checked).

### 3.1 Urbanisation strata (EXP-1a)

- **Primary.** Tertiles of `pop_density_2p5km` within the eligible sample.
  - Boundaries are the empirical 1/3 and 2/3 quantiles (numpy `quantile`, linear interpolation). A record goes to the lower tertile when its value is at or below the boundary.
  - The boundaries are computed once on the full eligible sample and held fixed in every bootstrap replicate.
- **Secondary.** Approximate buffer-density categories: below 300, 300 to below 1,500, and 1,500 or more inhabitants/km² at 2.5 km. These are inspired by Degree of Urbanisation thresholds; they are **not** official DEGURBA classes.
- **Reported for each stratum:**
  - boundaries, n, n⁺, n⁻ and prevalence;
  - estimability: a single-class stratum is *non-estimable*; a stratum with fewer than 10 records in either class is *estimable but sparse*, so its stratum-specific estimates are unreliable;
  - for estimable strata, the AUC of A, P, H, B*, C, O and SA, ΔAUC against P with intervals, and invalid-replicate counts.
- **Pooled within-stratum AUC:** AUC_within = Σ_s n_s⁺ n_s⁻ AUC_s / Σ_s n_s⁺ n_s⁻.
  - Every estimable stratum, including sparse ones, contributes. This is a pair-level average, so sparse strata contribute only their few pairs.
  - The strata that contribute are listed.
  - Sensitivity: sparse strata excluded.
  - ΔAUC_within against P uses the same weights. In bootstrap replicates, a stratum that has lost a class contributes 0 pairs; a replicate is invalid only if no stratum is estimable.

### 3.2 Conditional predictive comparison (EXP-1b)

**Models:**
- M0: logit p = α + f(log(1+d)).
- M1: M0 + β·S, where d = `pop_density_2p5km` and S = the frozen equal-weight raw score.
- f is a restricted cubic spline with 3 knots (Harrell), at the 10th, 50th and 90th percentiles of log(1+d) **in the training fold**, giving 2 basis columns.
- Features are standardised with training-fold means and SDs.
- Fitting: L2-penalised logistic regression (scikit-learn `LogisticRegression`, lbfgs, C = 10, max_iter = 5,000), identical for M0 and M1. The weak penalty is prespecified to guard against separation.
- Convergence warnings and quasi-separation are logged. Quasi-separation means more than 95% of training predictions fall outside [0.01, 0.99].

**Folds:**
- Groups are the connected components of records that share a `block50` cell or a campus `unit_id`.
- `StratifiedGroupKFold(n_splits = 5, shuffle = True)`; M0 and M1 use identical folds.
- A fold assignment is **infeasible** if any training fold lacks either class or any test fold has no negative. If 5 folds are infeasible, 4 folds are tried. Random record-level folds are never used as a fallback.

**Out-of-fold metrics** (pooled out-of-fold predictions): AUC, Brier score and log loss (with probabilities clipped to [1e-15, 1−1e-15]) for M0 and M1, and the differences M1 − M0.

**Uncertainty:**
- (i) **Partition variability:** 200 repetitions of the CV with different shuffle seeds; report the median and the 5–95% range.
- (ii) **Full procedure uncertainty:** 500 paired block-bootstrap replicates, in which the *entire* CV (fold assignment, knots, scaling and fit) is re-run on each resample. Duplicated records stay in the same group, and the 90% percentile interval is reported. Replicates in which the CV is infeasible are counted and reported.

This is a diagnostic comparison, not a new scoring model, and no likelihood-ratio test is reported.

### 3.3 Distance thresholds (EXP-1c)

- Thresholds t ∈ {500, 1,000, 2,500} m, using the frozen `classify()` rule unchanged:
  - **positive:** an identified trace within t;
  - **indeterminate:** not positive, and either an unidentified trace within t or a centroid-only network within 5 km;
  - **mapped negative:** otherwise.
- G3 reproduces the 1 km result before 500 m is evaluated.
- **Reported per threshold:** eligible n, n⁺, n⁻, prevalence and indeterminate count; AUC per arm; ΔAUC against P (block bootstrap); precision@10% and @20%, enrichment, maximum achievable precision min(1, n⁺/k), and the difference in true positives against P.
- **Common-eligible sample:** records eligible at all three thresholds, analysed again at each threshold.

### 3.4 Network scale and qualifying-network distance (EXP-1d)

**Data.** Identified traces only (842 networks; each `Identifian` is one feature, verified). Network-level attributes, verified from the France Chaleur Urbaine (FCU) nomenclature:
- `livraisons` = annual total deliveries (MWh/yr) — **annual delivered energy, not capacity**;
- `puissance_` = total installed production capacity (MW);
- `nb_pdl` = number of delivery points;
- `longueur_r` = network length (km).

Each attribute is a separate proxy. They are never substituted for one another. Values of 0 for deliveries or capacity are treated as missing (2 and 7 networks), and missingness is audited, including its geography by region.

**Qualifying sets.** For attribute C and threshold q ∈ {median, upper-tercile boundary} of C, computed over networks with C present (one value per network):

  d_i^(q) = min over networks j with C_j ≥ q of dist(x_i, N_j), in EPSG:2154.

The unknown-size distance d_i^(u) is the distance to the nearest network whose C is missing.

**Q1 — qualifying network vs none** (2.5 km; 1 km secondary). Starting from the eligible sample at t:
- positive: d^(q) ≤ t;
- negative: d^(q) > t **and** d^(u) > t, and the record is not indeterminate under the original rule;
- excluded as *size-unknown*: d^(q) > t and d^(u) ≤ t.

Records near small networks only are negatives in Q1.

**Q2 — larger vs smaller-only among network-adjacent records.** Within the original positives at t:
- positive: d^(q) ≤ t;
- negative: d^(q) > t and every identified network within t has a known C below q;
- excluded: d^(q) > t and some network within t has unknown C.

**Reporting.** Attribute coverage, q values, and the same metrics as §3.3. The length proxy (69% coverage) is reported but flagged as coverage-limited. A cell with fewer than 10 records in either class is marked sparse.

### 3.5 Conditional shortlists (EXP-O3)

- Within each estimable primary stratum and for each arm: k = ⌈0.10 n_s⌉ and ⌈0.20 n_s⌉.
- Selection uses each arm's strict full-inventory position restricted to the stratum (stable order).
- Report true positives, precision, enrichment = precision / prevalence_s, maximum precision min(1, n_s⁺/k), and ΔTP against P.

### 3.6 Margin sensitivity (OD-05)

- For margins m ∈ {0.01, 0.015, 0.02, 0.025, 0.03, 0.04, 0.05}, report whether the published primary 90% upper bound for ΔAUC (A − P) lies below m.
- Report the pairwise interpretation: m equals 100·m more correctly ordered positive–negative pairs per 100 pairs, with ties counted as half.
- Report the available headroom, 1 − AUC(P), as retrospective context only.

## 4. EXP-2 — Data vintage and map currency

**Estimand.** The robustness of rankings to *assumed* changes in the 2015 heat-demand layer. Scenario distributions are **not** confidence intervals for current demand.

**Perturbation target.** `hotmaps_heat_sum_{s}` for every radius s. The **same multiplier field** applies at all radii of a record. No Hotmaps raster is held locally (checked), so the perturbation is applied at record level, with the multiplier evaluated at the record point as an approximation to buffer-averaged change. Overlapping buffers share correlated multipliers through the spatial structure. This limitation is reported.

**Multipliers.** M_i = exp(ε_i − σ²/2), which is mean-preserving. A **systematic** change is a separate deterministic factor and is never introduced silently.
- **S1 (unstructured):** ε_i i.i.d. N(0, σ²), σ ∈ {0.10, 0.20, 0.30}.
- **S2 (country-structured):** ε_i = c_k + η_i, with η_i ~ N(0, 0.10²).
  - S2a: c_k ~ N(0, τ²) with τ ∈ {0.05, 0.10, 0.15}, mean-preserving overall, i.e. exp(c_k − τ²/2 + η_i − 0.01/2).
  - S2b: **evidence-informed deterministic national factors**, from the official statistics table `temporal/national_heat_trends.csv` (HDD-normalised household space-heating ratio, latest/2015), applied as exp(log r_k) with η noise. Missing countries get factor 1. Defined in Amendment A1 once that table exists, and frozen before S2b is run.
- **S3 (spatially structured; principal interpretation):** a Gaussian random field on record coordinates (EPSG:3035) with exponential covariance σ²·exp(−h/L), σ ∈ {0.10, 0.20, 0.30} and L ∈ {10, 50} km, sampled by Cholesky with jitter 1e-10. Mean-preserving.
- **S4 (deterministic, heterogeneous, hypothetical):**
  - D1: dense-stock decline, ×0.85 for records in the top European tertile of `pop_density_2p5km`;
  - D2: peripheral growth, ×1.15 for the bottom tertile;
  - D3: D1 + D2.
  The magnitudes are hypothetical stress values unless Amendment A1 cites support for them.

**Replicates.** 1,000 per stochastic cell. Seed `SeedSequence([20261212, 2, cell])`.

**Normalisation.**
- **Frozen:** the 5–95% quantiles of log(1+heat) at each radius are taken from the original data, then clipped.
- **Recalibrated:** the quantiles are recomputed on the perturbed data.
- Both are reported.

**Metrics** (at the 2.5 km reference; all radii are perturbed consistently, and multiscale stability is reported for S3 σ = 0.2, L = 50 km only):
- Spearman ρ against the original ranking; top-decile overlap (of 122); top-20% overlap (of 244); records leaving the top decile; median and maximum |Δrank|;
- the country composition of the top decile (FR and GB shares);
- French AUC(A), AUC(H) and ΔAUC(A − P), where P is unchanged.

Each statistic is summarised by its median and its 5–95% scenario range, set alongside the Hotmaps-removed ablation as an **empirical reference comparison only** (not a bound).

**EXP-2b (road-map currency).**
- Compare recovered original literature-weighted scores and ranks (`recovered_literature_scores.csv`; original road source = undated `-latest` extracts) with the B0 literature-weighted reconstruction (250101 snapshot).
- The Opportunity component is reproduced exactly, so the differences come from the road indicators. They are **not** fully isolated as a snapshot effect:
  - the known CZ table-join bug record is excluded as a method difference;
  - one unexplained CZ residual is flagged.
- Report the |Δrank| distribution; counts with |Δrank| > 50, 100 and 200; top-decile changes; concentration by country; and the six Vantaa (FI) records.

## 5. EXP-3 — Spatial Accessibility specification sensitivity (2.5 km, equal weights)

Notation: ã = compactness, r̃ = normalised road density, ṽ = reversed-normalised road distance (1 − scaled log distance), p̃ = population density. Weights are renormalised equally within the component.

| Variant | Spatial Accessibility definition | Type |
|---|---|---|
| V0 original | (ã + r̃ + ṽ + p̃)/4 | — |
| V1 roads excluded | (ã + p̃)/2 | composition (reproduces Table 3) |
| V2 both roads reversed | (ã + (1−r̃) + (1−ṽ) + p̃)/4 | direction |
| V3 compactness only | ã | composition |
| V4 road density reversed only | (ã + (1−r̃) + ṽ + p̃)/4 | direction |
| V5 distance reversed only | (ã + r̃ + (1−ṽ) + p̃)/4 | direction |

Opportunity is unchanged in every variant, and so is the aggregation S = √((O+ε)(A+ε)).

**Metrics:**
- ρ against V0; top-decile and top-20% overlap; records leaving the top decile; median |Δrank|;
- Spearman of A_variant against A_V0;
- French AUC and ΔAUC against P, and against V0 (paired block bootstrap, 50 km);
- project ranks (8 projects; a multi-record project takes the median of its records' ranks).

Reversed roads are **alternative assumptions** about roads as possible barriers. They are not validated engineering-cost models.

## 6. EXP-4 — Project diagnostics

**Records.** The 13 records of the 8 projects (from `e3_case_record_ranks_with_groups.csv`).

**Reported per record:**
- the indicator values and their European percentiles;
- O, A and S, with their component and European ranks;
- the within-country rank and the country's n;
- the EXP-3 variant ranks;
- raw population density, GHSL and Dynamic World built-up shares;
- project-level medians.

**Decomposition** (exact; the score is reconstructed from the implemented formula, G5). With a reference profile R:

  log S − log S_R = ½[log(O+ε) − log(O_R+ε)] + ½[log(A+ε) − log(A_R+ε)].

- Each component term is split exactly over its indicators using the logarithmic mean:

  ½ · w_j (x_j − x_R,j) / Λ(O+ε, O_R+ε), where Λ(a, b) = (a−b)/(log a − log b).

  Population density appears in both components and gets one term in each. Clipping and the zero-fill of missing values are already inside the normalised x.
- **Primary reference R:** the vector of European marginal medians of the 10 normalised memberships, with S_R computed from that vector. This is explicitly *not* the median-scoring record.
- **Secondary reference:** the record at European rank 608.
- **Check:** the contributions sum to log S − log S_R within 1e-10.
- No facility siting motives are inferred.

## 7. EXP-5 — Anchor expansion

**Data.** Geofabrik dated extracts 250101 for the 20 countries; the facility definitions are frozen in `osm/README_definitions` (copied from the acquisition brief):
- public swimming facilities;
- pools with unknown access, as a sensitivity group;
- private pools, excluded;
- indoor status recorded but never assumed;
- schools as seasonal anchors;
- deduplication rules;
- category schemes D4 (pools → leisure, schools → education; diversity 0–4) and D6 (separate categories; diversity 0–6).

**Comparisons:**
- **A (same snapshot):** A_orig, A_pools, A_schools, A_both. Effects are measured against A_orig, so the anchor-definition effect is isolated from the snapshot effect.
- **B (frozen augmentation):** B_pools, B_schools, B_both, against the published baseline. This mixes data vintages, and is reported as such.

**Scoring.** The new anchor count, diversity and nearest-anchor distance replace the original columns at every radius. Everything else in the original pipeline is unchanged; normalisation is recalibrated, as in the original method.

**Metrics:**
- the indicator changes;
- ρ, top-decile and top-20% overlap, and records leaving the top decile, against the relevant baseline (A_orig for A, published for B);
- the multiscale stable set (top decile at all 4 radii);
- French AUC and ΔAUC against P;
- project ranks, including Equinix PA10 (the Paris aquatic-centre case).

**Scheme sensitivity.** D6 for the A_both and B_both variants; pools with unknown access included.

**Failure rule.** If G6 shows that the original categories cannot be reconstructed to a usable degree (country-level Spearman of 2.5 km counts below 0.8 in most countries), Comparison A is reported as the primary result and Comparison B is reported only with an explicit vintage-mixing caveat.

## 8. EXP-O1 — Illustrative energy balance

- Uses only the project-stated quantities in `projects/PROJECT_QUANTITIES.md`.
- **Primary example:** Vienna Floridsdorf, which states 3.0 MW heating capacity and 2.1 MW cooling (recovered) capacity.
- **Assumption A1** (flagged): the two figures describe the same operating point, and losses are neglected. Then P_HP = 0.9 MW and COP_H = 3.0/0.9 ≈ 3.3.
- Energy terms come only from the stated annual demand and share. Power (MW) and energy (MWh/yr) are kept apart.
- Figures are never combined across projects.

## 9. Missing data and numerical stability

- Missing data are handled as in the original: missing indicators are scored 0 after scaling.
- Bootstrap replicates are invalid only for the reasons stated above.
- Logistic fits log convergence warnings.
- The Cholesky factorisation uses jitter.
- All results are written as CSV/JSON with their SHA-256 recorded in `logs/result_fingerprints.txt`.

## 10. Prespecified outputs

`results/`:
- `g_*` (gates);
- `exp1_strata.csv`, `exp1_pooled.csv`, `exp1_cv.csv`, `exp1_thresholds.csv`, `exp1_netsize.csv`, `exp1_shortlists.csv`, `exp1_margin.csv`;
- `exp2_scenarios.csv`, `exp2_roads.csv`;
- `exp3_variants.csv`, `exp3_project_ranks.csv`;
- `exp4_records.csv`, `exp4_decomposition.csv`;
- `exp5_*.csv`;
- `expO1_balance.csv`.

## 11. Amendments

(none yet)

### Amendment A1 — EXP-2 scenario parameters from the temporal evidence (12 Dec 2026, frozen before any EXP-2 computation)

**Reason.** §4 deferred the S2b factors and the evidence grading of the magnitudes to the temporal evidence review (`temporal/TEMPORAL_EVIDENCE.md`, `temporal/national_heat_trends.csv`), which arrived after v1.0.

**Previous → revised definitions:**

1. **S2b (evidence-informed national factors).** Previously the factor was undefined beyond "HDD-normalised ratio". It is now defined as two deterministic national-factor sets, run separately:
   - **S2b-N:** `ratio_SH_per_HDD` (structural, weather-normalised household space heating, 2015 to latest year);
   - **S2b-O:** `ratio_SHWH` (observed space plus water heating, not weather-corrected).

   Countries without a value (CH) get factor 1.0. GB comes from ECUK 2026 (modelled end-use split; flagged). For BE the base year is 2016. These are household-sector national ratios, applied uniformly within a country. They are not local estimates.

   The local term is η_i ~ N(0, 0.05²), mean-preserving, 1,000 replicates. A deterministic version without η is also reported.

2. **Noise scale in S2a.** η sd was 0.10; it is now **0.05**. Rationale: the GB MSOA evidence gives a typical local log-scale SD of 0.05. A value of 0.10 is treated as the upper bound.

3. **Evidence grading of σ (S1, S3).** The grid becomes {0.05, 0.10, 0.20, 0.30}:
   - 0.05 is *evidence-typical*;
   - 0.10 is *evidence upper*;
   - 0.20 and 0.30 are *hypothetical stress* (no source supports them).

   τ in S2a stays {0.05, 0.10, 0.15}. The interquartile range of the national ratios (0.93–1.07) corresponds to a log SD of about 0.05–0.10. τ = 0.15 is labelled stress.

4. **S4 magnitudes.** ×0.85 and ×1.15 fall inside the observed GB MSOA 1st–99th percentile range of local change (−18% to +29%). The **spatial pattern**, however (dense areas declining, peripheral areas growing), remains a hypothetical assumption.

### Amendment A2 — Implementation corrections after independent code review (12 Dec 2026, ≈06:22 UTC)

**Reason.** An independent review was carried out on a strong model and was given only the artefacts. It found no critical defects. The amendment covers its implementation-level findings. No estimand changed. All affected scripts were re-run, and the earlier outputs are superseded.

1. **GRF jitter (§4 S3).** Changed from 1e-10 to **1e-8**. The inventory contains one duplicated coordinate pair, which makes the covariance matrix singular at 1e-10.
2. **EXP-2b record handling.**
   - The known join-bug record `CZ_node_9956577119` is excluded. Its Δrank is reported separately and is 0.
   - The unexplained residual `CZ_way_22776917` stays in the headline figures and is flagged per record.
   - The comparison now uses the like-for-like `early_literature_score` from Phase B. It applies the same 4-dp rounding of Opp/Feas as the recovered original, so the Opportunity difference is exactly 0.
   - The output file is `exp2_roads.csv`.
3. **Multiscale stability for S3 (σ = 0.2, L = 50 km)** is now reported under both normalisations.
4. **Gates.**
   - G5 compares against the independently stored `scores_B0QA.csv`.
   - G2 also checks the primary ΔAUC point estimate.
   - All gate tolerances are 1e-4, as §1 specifies.
   - Experiment scripts abort unless their prerequisite gates are recorded as passed.
5. **EXP-1 outputs.**
   - The defined stratum boundaries are written to `exp1_strata.csv`, alongside the observed minimum and maximum.
   - Non-estimable strata are dropped from the conditional shortlists, per §3.5.
   - The threshold table now covers all benchmark arms, with enrichment and ΔTP against P.
   - Stratum bootstrap seeds now follow the `[SEED, exp, cell, block_km, variant]` layout. The bootstrap draws therefore differ from the first run.
6. **Guards.**
   - An assertion checks that there are no missing road inputs before the reversal variants run.
   - An assertion checks that the restricted cubic spline knots are distinct.

### Amendment A3 — EXP-5 implementation details (12 Dec 2026, frozen before any full-inventory EXP-5 result)

**Reason.** The acquisition and build code is now written (`osm/src/`), and the original notebook logic has been confirmed (cells 128–178). The details below must be fixed before results exist. A preliminary pipeline test on the Netherlands only is not a result and is stored under `results/prelim/`.

1. **Reconstruction of the original anchors (gate G6, Comparison A baseline):**
   - one category per object, with priority healthcare > education > care > leisure;
   - an exact duplicate means the same category, lower-cased name and lon/lat to 6 decimals, applied within each file and then across files;
   - representative points are taken in EPSG:3035;
   - counting uses the *within* predicate.

   Two residual differences are reported, not corrected:
   - extraction uses the GDAL OSM driver, whereas the original used osmium, so area semantics for closed ways may differ;
   - the original combined-file step is missing from the notebook, so LineString handling is unknown.
2. **Pools:**
   - Primary set: public access, which includes facilities inside a public sports centre.
   - Unknown access forms the `*_incl_unknown` sensitivity set.
   - Private pools are excluded. A pool tagged with an access value outside both the public and private lists (e.g. `permit`) counts as not public.
   - Only `swimming_pool` objects are absorbed into a parent polygon.
   - Facilities of the same class within 100 m are merged (union-find).
   - Indoor status is recorded, never assumed.
3. **Schools** are seasonal anchors and go into the education category under D4.
4. **Deduplication:**
   - Cross-extract duplicates of new objects are removed by OSM type and id.
   - A new facility that coincides with an object already in the original categories is flagged `already_orig` and is not added again.
5. **Evaluation (`src/exp5_eval.py`):**
   - FINAL mode requires all 20 extracts with exit code 0 and "ALL EXTRACTS DONE" in the run log. Otherwise output is labelled PRELIMINARY.
   - Normalisation is recalibrated, as in the original method.
   - D6 diversity therefore runs from 0 to 6 and is scaled by the same robust 5–95% rule.
   - French bootstrap seeds follow `SeedSequence([SEED, 5, cell])`, with cells numbered in sorted variant order.
6. **Validation:**
   - The stratified sample drafted by `build.py` is classified by hand from its OSM tags, name and type, recorded as `results/validation_sample.csv`.
   - The labels are: consistent with the class / inconsistent / cannot judge from tags.
   - The proportion inconsistent is reported with a Wilson 95% interval.
   - No imagery is used. This limitation is stated.

### Amendment A4 — Extraction completeness audit; scope of the tag-based audit (12 Dec 2026, before any full-inventory EXP-5 result; A3 unchanged)

1. **Completeness audit (`src/exp5_check_extracts.py`).**
   - A successful exit code alone is *not* enough. Each country must also pass all of the following:
     - **readability:** the file opens, the layer exists, and no temporary file is left behind;
     - **schema:** all required fields are present, CRS is EPSG:4326, and there are no null geometries;
     - **coverage:** at least 98% of objects lie within 25 km of the country polygon, and at least 95% of the country's data-centre records have an extracted object within 25 km;
     - **counts:** hospitals, schools, swimming pools and sports centres are each above 0.
   - Object density per MB of PBF outside [⅓, 3] times the median is flagged, but does not fail a country.
   - Gate G6, the per-country reconstruction of the original anchor counts, is a further plausibility check.
   - FINAL mode in `exp5_eval.py` additionally requires this audit to pass.
2. **Wording of §7 / A3 item 6.** The hand classification of sampled facilities from their OSM tags is an **internal classification and implementation-consistency audit**. It checks that the filters and deduplication applied the frozen definitions to the tags as intended. It is **not** an independent validation of:
   - actual public accessibility;
   - pool heating characteristics or operating seasons;
   - school heat demand;
   - OSM completeness.

   It is reported under that name, with a Wilson interval, and is not given evidential weight beyond that.
