# Temporal evidence for the heat-demand sensitivity analysis

Purpose: set the size of the perturbations applied to the Hotmaps heat-demand density layer (reference year 2015) when testing ranking robustness. **This is not a reconstruction of current heat demand.** Compiled 2026-12-12. All numbers below come from the files in this folder or from the cited documents. Nothing was estimated from memory.

## Files

| File | Content |
|---|---|
| `national_heat_trends.csv` | Per-country table (columns as specified, plus `eurostat_geo`, `unit`, `note`) |
| `national_heat_trends_summary.json` | Min, quartiles and max of the three ratios |
| `national_heat_trends_smoothed.csv` | Robustness check: 3-year means (2022–24 vs 2015–17) |
| `hdd_trends.csv` | Eurostat HDD linear trends (1980–2025 and 2000–2025), plus HDD ratios |
| `gb_msoa_heterogeneity.json` / `.csv` | Local (MSOA) dispersion of 2015→2024 change, GB domestic gas |
| `raw/nrg_d_hhq.json`, `raw/nrg_chdd_a.json`, `raw/retrieval_log.json` | Eurostat downloads |
| `raw/ecuk/ECUK_2026_End_Use_tables.xlsx` | UK DESNZ ECUK 2026 end-use tables |
| `raw/desnz_gas/MSOA_domestic_gas_2010-2024.xlsx` | UK DESNZ MSOA domestic gas, 2010–2024 |
| `raw/bfe/Prognos_12387_Bericht_Haushalte_2024.pdf` | Swiss BFE/Prognos household ex-post analysis |
| `src/` | Scripts (stdlib only, `/usr/bin/python3 -I <script> <temporal_dir>`) |

Run order: `retrieve_national_trends.py` → `add_gb_ecuk.py` → `finalise_table.py`. The scripts `hdd_trends.py`, `smoothed_ratios.py` and `gb_msoa_heterogeneity.py` are independent. `xlsx_min.py` is a helper. Re-running `retrieve_national_trends.py` overwrites the GB row, so run the other two steps again afterwards. To reproduce from the saved raw files, pass `--offline`.

---

## A. Official statistics

### A.1 Codes and retrieval (verified)

- **Dataset nrg_d_hhq** ("Disaggregated final energy consumption in households – quantities"), DOI 10.2908/NRG_D_HHQ. Data updated 2026-06-09. Latest year 2024, oldest 2010.
  - Codes verified in the downloaded JSON-stat: `siec=TOTAL`, `nrg_bal=FC_OTH_HH_E_SH` (space heating) and `FC_OTH_HH_E_WH` (water heating). Unit `TJ`.
  - URL: `https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_d_hhq?format=JSON&siec=TOTAL&lang=en`
- **Dataset nrg_chdd_a**, `indic_nrg=HDD`, `unit=NR`. Data updated 2026-05-08. Covers 1980–2025, including CH and UK.
  - URL: `https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_chdd_a?format=JSON&indic_nrg=HDD&lang=en`
- Retrieved 2026-12-12 (UTC timestamps in the CSV). Latest common year with SH, WH and HDD: **2024**.
- **Data quirk:** years without the end-use breakdown are disseminated as **0.0**, not as missing. Affected:
  - BE for 2010–2015;
  - most countries for 2010–2014;
  - EL for 2014.

  The scripts treat 0 as not available.
- **Services sector:** nrg_d_hhq covers **households only**. Heating in the services (tertiary) sector is not separately available in this dataset, and there is no Eurostat end-use split for services. The ratios below therefore describe residential heat only. Any tertiary component of the Hotmaps total layer is not covered by this evidence.

### A.2 Ratios, latest year vs 2015

Definitions:
- `ratio_SH` = SH_latest / SH_2015
- `ratio_SHWH` = (SH + WH)_latest / (SH + WH)_2015
- `ratio_SH_per_HDD` = (SH/HDD)_latest / (SH/HDD)_2015. This is a **crude** climate correction: it assumes space heating is proportional to HDD and ignores base load, behaviour, price effects and HDD method.

| Country | Base→latest | ratio_SH | ratio_SHWH | ratio_SH_per_HDD (crude) | Note |
|---|---|---|---|---|---|
| AT | 2015→2024 | 0.995 | 0.986 | 1.087 | |
| BE | **2016**→2024 | 0.835 | 0.862 | 0.949 | 2015 not reported |
| CH | – | – | – | – | Not in Eurostat. See A.3 |
| CZ | 2015→2024 | 0.881 | 0.901 | 0.979 | |
| DE | 2015→2024 | 0.911 | 0.940 | 1.030 | |
| DK | 2015→2024 | 0.867 | 0.918 | 0.937 | |
| ES | 2015→2024 | 0.732 | 0.820 | 0.820 | |
| FI | 2015→2024 | 1.090 | 1.095 | 1.064 | |
| FR | 2015→2024 | 0.904 | 0.908 | 0.980 | |
| GB | 2015→2024 | 0.859 | 0.852 | 0.930 | **DESNZ ECUK**, not Eurostat. See A.3 |
| GR (EL) | 2015→2024 | 0.668 | 0.795 | 0.802 | |
| HU | 2015→2024 | 0.850 | 0.870 | 0.966 | |
| IE | 2015→2024 | 0.834 | 0.892 | 0.934 | |
| IT | 2015→2024 | 0.782 | 0.782 | 0.883 | |
| NL | 2015→2024 | 0.739 | 0.800 | 0.852 | |
| NO | 2015→2024 | 1.107 | 1.095 | 1.137 | |
| PL | 2015→2024 | 0.965 | 0.966 | 1.096 | |
| PT | 2015→2024 | 1.126 | 1.094 | 1.247 | Very low base (31.5 PJ), mild climate |
| RO | 2015→2024 | 0.952 | 0.970 | 1.067 | |
| SE | 2015→2024 | 0.957 | 0.967 | 0.973 | |

Summary over the **19 available countries** (all study countries except CH):

| Ratio | min | Q25 | median | Q75 | max |
|---|---|---|---|---|---|
| ratio_SH | 0.668 | 0.835 | 0.881 | 0.961 | 1.126 |
| ratio_SHWH | 0.782 | 0.857 | 0.908 | 0.969 | 1.095 |
| ratio_SH_per_HDD (crude) | 0.802 | 0.932 | 0.973 | 1.065 | 1.247 |

**Robustness check** (`national_heat_trends_smoothed.csv`): 3-year means, 2022–24 vs 2015–17 (BE 2016–18), 18 Eurostat countries.
- HDD-normalised ratio: min 0.835, Q25 0.908, median 0.982, Q75 1.037, max 1.341 (PT).
- The spread is similar to the single-year version, so the single-year results are not driven only by the warm year 2024.
- Caveat: 2022–23 include the energy-price-crisis demand response, a behavioural effect that is not structural.

**Climate context** (`hdd_trends.csv`, computed from Eurostat nrg_chdd_a):
- OLS HDD trend 1980–2025 ranges from −2.5 %/decade (NO) to −5.8 %/decade (IT, GR) across the 20 study countries.
- HDD_2024 / HDD_2015 ranges from 0.83 (GR) to 1.02 (FI). 2024 was warmer than 2015 almost everywhere.
- This is why the raw ratios fall well below the crude HDD-normalised ratios.

### A.3 Missing countries and national equivalents

- **GB:** Eurostat nrg_d_hhq has the UK only to **2019**. On that basis, 2015→2019 ratios were SH 1.043, SH+WH 1.033 and SH/HDD 1.073 (kept in the CSV note).
  - Replaced by **DESNZ, *Energy Consumption in the UK (ECUK) 2026*, End Use tables, Table U3** ("Domestic consumption by end use and fuel, 1970 to 2025 (ktoe)"). URL: https://assets.publishing.service.gov.uk/media/6aac067444ec1aa417346c38/ECUK_2026_End_Use_tables.xlsx. Verified: official data file.
  - Values: space heating 24,156 ktoe (2015) and 20,761 ktoe (2024); water heating 7,146 and 5,901 ktoe. Converted at 41.868 TJ/ktoe.
  - HDD from Eurostat (geo=UK).
  - Caveat: the ECUK end-use split is modelled, and its levels differ from Eurostat's: 2015 SH is 1,011 PJ in ECUK vs 952 PJ in Eurostat. The ratio is therefore not strictly comparable with the Eurostat ratios.
- **CH:** not in nrg_d_hhq. The official national ex-post analysis is **Kemmler A., Breitenstein J. (Prognos AG), *Der Energieverbrauch der Privaten Haushalte 2000–2024: Ex-Post-Analyse nach Verwendungszwecken und Ursachen der Veränderungen*, Bundesamt für Energie BFE, Nov 2025**. URL: https://www.prognos.com/sites/default/files/2026-01/12387-Bericht_Haushalte_2024.pdf. Verified: full text.
  - Its tables show 2000 and 2018–2024 only, **with no 2015 column**, so CH is left missing in the table.
  - Auxiliary evidence, Tabelle 12 (weather-corrected household space heat, p. 24): 176.0 PJ (2018) → 169.7 PJ (2024), ratio 0.964; 189.5 PJ (2000) → 169.7 PJ (2024), −10.4 %.
  - Tabelle 11 (actual, p. 23): 2024 = 140.0 PJ.
  - The text on p. 23 attributes the weather-corrected decline to better building envelopes and system efficiency outweighing growth in population and floor area.
- **NO:** present in Eurostat through 2024.

---

## B. Literature and official reports

| # | Reference | URL / DOI | Status | Claim supported | Evidence location |
|---|---|---|---|---|---|
| B1 | European Commission, *A Renovation Wave for Europe – greening our buildings, creating jobs, improving lives*, COM(2020) 662 final, 14.10.2020 (Council transmission ST 11855/20) | https://data.consilium.europa.eu/doc/document/ST-11855-2020-INIT/en/pdf (EUR-Lex CELEX 52020DC0662 was not retrievable by script) | Full text | "weighted annual energy renovation rate is low at some 1%"; deep renovations (≥60 % savings) "only in 0.2% of the building stock per year"; objective "to at least double" the rate by 2030 | PDF p. 4 of ST 11855/20 (introduction) |
| B2 | Ipsos Belgium (prepared for) European Commission DG ENER, *Comprehensive study of building energy renovation activities and the uptake of nearly zero-energy buildings in the EU – Final report*, Nov 2019 | https://energy.ec.europa.eu/system/files/2019-12/1.final_report_0.pdf | Full text | **Primary source of the ~1 %.** The weighted energy renovation rate is close to 1 %/yr for residential, non-residential and the total stock (2012–2016). It is **defined as the annual reduction of primary energy consumption within the total stock** achieved by renovations of all depths. Deep renovation ≈0.2 %/yr (residential) and ≈0.3 %/yr (non-residential). Any-depth energy renovation affects ≈12 % (res.) and ≈10 % (non-res.) of floor area per year. The 0.4–1.2 % range across Member States is quoted from other Commission estimates. | §4.1.1, pp. 15–19. Footnote 11 (p. 16) gives the definition; p. 19 covers the total stock; p. 79 the summary |
| B3 | ODYSSEE-MURE (Enerdata), "Heating consumption per m² and per dwelling", page updated Nov 2025 | https://odyssee-mure.eu/publications/efficiency-by-sector/households/heating-consumption-per-m2.html | Official indicator page (project site) | Observed intensity trend: climate-corrected heating consumption per m² fell **1.9 %/yr on average in the EU, 2000–2023**; >2 %/yr in NL, IE, LU, SI, LV, FR, RO, DE. Since 2019 the decline accelerated to −3.6 %/yr at EU level. A dwelling-size effect offset about a third of the progress until 2010. Note: a search snippet of an earlier version said −1.4 %/yr (2000–2022) and −0.6 %/yr since 2014. The figures here are the current page. | Page text |
| B4 | BFE/Prognos 2025 (see A.3) | as above | Full text | CH weather-corrected household space heat −10.4 % over 2000–2024, with envelope and efficiency gains outweighing floor-area growth | Tab. 12, pp. 23–24 |
| B5 | EEA / Climate-ADAPT, indicator "Heating degree days" (CLIM 047), published 2019, **archived** | https://climate-adapt.eea.europa.eu/en/metadata/indicators/heating-degree-days | Official indicator page (archived, "content is outdated") | Population-weighted HDD fell 6 % between 1950–1980 and 1981–2017. Largest decreases in northern Europe. The trend is projected to continue through the 21st century. | Key messages |
| B6 | EEA, "Current situation and projected changes in annual heating degree days in Europe" (published 19 Nov 2021, modified 12 Aug 2025), ERA5 and bias-adjusted CMIP5 | https://www.eea.europa.eu/en/analysis/publications/europes-changing-climate-hazards-an-index-based-interactive-eea-report/heat-and-cold/heat-and-cold-mean-air-temperature/current-situation-and-projected-changes-in-annual-heating-degree-days-in-europe | Official page. Values only in an interactive chart; **numbers not extracted** | Observed HDD for 1950–2020 and RCP2.6/4.5/8.5 projections exist | Chart description |
| B7 | Eurostat nrg_chdd_a, own OLS computation (`hdd_trends.csv`) | as A.1 | Official data | Study-country HDD trends of −2.5 to −5.8 %/decade (1980–2025); 2024 HDD 0–17 % below 2015 except FI | `hdd_trends.csv` |
| B8 | DESNZ, *Domestic gas consumption by MSOA, Great Britain, 2010–2024* (Accredited Official Statistics, weather-corrected, published 18 Dec 2025). Own computation in `gb_msoa_heterogeneity.json` | https://assets.publishing.service.gov.uk/media/694577302f02611393508989/MSOA_domestic_gas_2010-2024.xlsx | Official data | **Local heterogeneity:** national averages hide sub-national variation in change, including new-build-driven increases. See the section on local heterogeneity below. | Sheets "2015", "2024"; cover sheet for method |

On a literature source for local heterogeneity: one extended search found no peer-reviewed study that quantifies observed neighbourhood-level change in heat demand over time in Europe, split into new build and renovation. The evidence above therefore uses an official local dataset (B8) instead of a paper. A peer-reviewed source remains a **gap**.

### B8: local heterogeneity, GB MSOA domestic gas, 2015→2024

Basis: 8,419 MSOAs with at least 100 meters, on the same Census-2021/22 geography in both years.

| Quantity | ln-ratio of total consumption | ln-ratio of mean per meter (intensity) |
|---|---|---|
| Median ratio | 0.894 | 0.849 |
| Ratio p05 / p25 / p75 / p95 | 0.838 / 0.868 / 0.934 / 1.049 | 0.785 / 0.826 / 0.876 / 0.926 |
| SD of log (all MSOAs) | 0.096 | 0.053 |
| Robust SD of log (1.4826·MAD) | 0.051 | 0.043 |
| **Within-local-authority SD of log** | **0.093** (robust 0.043) | 0.043 (robust 0.030) |
| Between-LA SD of LA medians | 0.030 | 0.029 |

- The upper tail is driven by growth in meters, i.e. new development: median meter growth is +3.4 %, p95 +30 %, p99 +72 %.
- 8.7 % of MSOAs increased total consumption, 1.7 % by more than 20 % and 0.4 % by more than 50 %.
- Within-LA variation is about three times the between-LA variation for total consumption. Most of the variation in change sits below the regional level.

Caveats:
- Gas only, so electrification and heat pumps appear as decline.
- Domestic gas includes cooking.
- Meters are classified as domestic by a consumption threshold.
- An MSOA (≈2,000–6,000 households) is much coarser than a 1 ha cell. Hectare-level dispersion is expected to be larger but is **not quantified by any source found**.

---

## C. Newer harmonised European heat-demand datasets

Main finding: as of Dec 2026, no harmonised, open, pan-European heat-demand density raster at hectare (100 m) resolution with a base year after 2015 was found. This is an assessment only. It is not a recommendation to replace Hotmaps.

| Dataset | Reference / URL | Base year | Resolution | Coverage | Licence | Status | Suitability vs Hotmaps 2015 |
|---|---|---|---|---|---|---|---|
| Hotmaps heat_tot_curr_density | Müller et al. (2019) *Energies* 12:4789, doi:10.3390/en12244789. Data: gitlab.com/hotmaps/heat/heat_tot_curr_density; Zenodo doi:10.5281/zenodo.4687129 (v0.18.0, 2020-08-09) | 2015 | 100 m | EU28 + CH, NO, IS | CC BY 4.0 | Official repo / Zenodo page (subagent-checked) | Current layer. No later reference year found in any Hotmaps release. |
| sEEnergies Peta 5.0.1 / 5.2 heat demand density | Wiechers, Möller, Persson et al. (2022), sEEnergies D5.7 *Spatial models and spatial analytics results* (Zenodo 6524594); D5.5 doi:10.5281/zenodo.6524569 | **2015**. D5.7 §2.1.1 p. 18: "Heat demands in the base year 2015 have been distributed to the 1 hectare-grid level using methods from the Heat Roadmap Europe project" (text checked by me in the extracted PDF) | 1 ha | EU27 + UK (no CH, NO, IS) | CC BY 4.0 | Full text | Independent method, same base year. Has 2030/2050 scenario layers (modelled, not observed). Useful as a cross-check of spatial patterns, not as a newer baseline. Peta 5.2 portal terms were not verified. |
| Peta 6 | – | – | – | – | – | Searched, not found | No evidence it exists |
| Heat Roadmap Europe 4, Peta 4 | Möller et al. (2018) *Energy* 158:281–292 | 2015 | 100 m | 14 MS (per search summaries) | Not verified | Search summaries only | Older and smaller coverage |
| HRE updated heat atlas | Georgati, Nielsen, Moreno, Mathiesen (2026) *IJSEPM* 49:53–68, doi:10.54337/ijsepm.11215; github.com/mgeorgati/heatingatlas; Zenodo 15363552 | Not stated (target year 2050; repo processes 2015) | 1 ha internally. **Published data NUTS2 only** | EU27 | Paper CC BY-NC-ND 4.0; data CC BY 4.0 | Full text (subagent) | No 100 m layer released. Not usable |
| JRC Digital Building Stock Model (DBSM) R2025 | data.jrc.ec.europa.eu/collection/id-00382 (JRC135616) | R2025 | Per building | EU27 | Open, licence not stated | Official page | Geometry, epoch and use only. **No heat-demand attribute**. Could support a bespoke update, not a substitute |
| JRC-IDEES-2021 | data.jrc.ec.europa.eu/dataset/82322924-506a-4c9a-8532-2bdd30d69bf5 | 2000–2021 | National | EU27 | Open | Catalogue / search summary | National end-use detail including services. Could inform national scaling only |
| EU Building Stock Observatory (relaunched 2024) | building-stock-observatory.energy.ec.europa.eu | Years not verified (earlier version 2016–2020) | Country / EU | EU27 | Not stated | Official page | Not gridded. Unusable for density maps |
| PyHeatDemand / NW-Europe map | Jüstel et al. (2024) *Energies* 17:481, doi:10.3390/en17020481 | Mixed; §4.2 says a consistent reference year was not derivable | 100 m | NW Europe only, partly filled from Hotmaps | Not verified | Full text (partial, subagent) | Regional, mixed years. Not a pan-European replacement |

Verification note: rows not marked as checked by me rest on a subagent's reading of the official pages and papers. Two items were re-checked directly against the downloaded PDF: Peta's 2015 base year and the B1/B2 quotes.

---

## Evidence-informed scenario ranges

### (i) Country-level systematic change factors (multiplicative, 2015 → latest)

Evidence base: the 19 country ratios in A.2. The central and plausible ranges use the crude HDD-normalised ratio. Use the raw ratio for a "weather as observed" variant.

| Scenario band | Factor range | Basis |
|---|---|---|
| Central (IQR, HDD-normalised) | **0.93 – 1.07** (median 0.97) | Q25–Q75 of ratio_SH_per_HDD, n = 19. The 3-yr-mean check gives 0.91–1.04 |
| Plausible (min–max, HDD-normalised) | **0.80 – 1.25** | GR 0.80 to PT 1.25. Excluding PT (low-base outlier), the max is NO 1.14 |
| Observed, not weather-corrected (SH+WH) | **0.78 – 1.10** (IQR 0.86 – 0.97, median 0.91) | ratio_SHWH. Hotmaps covers SH+DHW |
| Cross-check | ≈0.91 – 0.99 | ~1 %/yr weighted renovation (B2) compounded over 9 years ≈ 0.91, ignoring stock growth. ODYSSEE −1.9 %/yr per m² (B3) ≈ 0.84 per m² before floor-area growth. CH weather-corrected 2018→2024 is 0.964 (B4) |

Practical guidance:
- **Apply country-specific factors, not one EU factor.** A uniform multiplier leaves rankings unchanged unless the screening uses absolute density thresholds.
- Suggested scenarios:
  - (a) each country's own crude HDD-normalised ratio;
  - (b) its raw SH+WH ratio;
  - (c) adversarial draws within 0.80–1.25, e.g. assigning low factors to top-ranked countries.
- For CH, which has no 2015-based ratio, use the panel median (0.97) bracketed by the IQR.
- The raw services-sector change is unknown (A.1). If the screened densities include a large tertiary share, widen the bands rather than narrow them.

### (ii) Within-country local heterogeneity (log-scale SD)

- **Partially evidence-based, at neighbourhood (MSOA) scale only, and for GB only (B8).**
  - Within-LA SD of ln(2015→2024 change) is about 0.04 (robust) to 0.09 (classical, including new-build tails).
  - The tail is heavy: about 2 % of areas rose by more than 20 %, against a national median fall of about 10 %.
- **Proposed values:**
  - **σ_log = 0.05** (evidence-anchored, typical neighbourhood dispersion);
  - **σ_log = 0.10** (evidence-anchored upper, includes new-development tails);
  - **σ_log = 0.20** as a **hypothetical stress-test value** for hectare scale. No source quantifies hectare-level change dispersion, so this value is an assumption.
- Optionally add a heavy-tail component, such as 2 % of cells multiplied by 1.2–1.5, to mimic new-build districts.

### Why national ratios must not be applied as hectare-level changes

The national ratios are aggregates. They net out:
- falling demand in refurbished stock;
- rising demand from new districts (more meters and floor area);
- fuel switching;
- weather.

In GB, a national change of about −10 % coexists with local changes from about −18 % to +29 % (MSOA p01–p99). Any hectare-level change would vary even more. Applying the national ratio to each 100 m cell would:
- impose a spatially uniform shift that no data supports;
- understate local divergence, especially new-build hot-spots, which matter most for data-centre heat-reuse siting.

National factors should therefore perturb country-level levels only (systematic component). Local heterogeneity should be a separate random (or adversarial) multiplicative field with the σ values above, applied as a stress test and reported as such.

## Gaps

- No 2015-based Swiss ratio. BFE tables start at 2018.
- The GB ratio comes from a different (modelled) source than Eurostat.
- No services-sector end-use data.
- No hectare-scale evidence on dispersion of change, and no peer-reviewed study of local change.
- The EEA HDD projection values sit only in an interactive chart.
- Peta 5.2 portal licence terms and EU Building Stock Observatory years were not verified.
- The EUR-Lex text of COM(2020) 662 was read through the Council transmission copy.
