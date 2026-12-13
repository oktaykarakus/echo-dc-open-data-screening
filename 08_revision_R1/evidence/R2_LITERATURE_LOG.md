# R2 Literature Evidence Log (Revision 1, ECHO-DC, MDPI Energies)

Compiled: 2026-12-12. Each entry was checked against the source itself, via the DOI landing page, publisher page, official page or a repository PDF/text.

**Status key**
- **full-text**: the relevant passage was read in the article text (publisher version, accepted manuscript or official report). If an accepted manuscript was used, this is stated and section numbers are given rather than journal pages.
- **abstract-verified**: only the abstract or official record was read. The entry supports only what the abstract says.
- **not verified**: the source could not be opened. Do not cite it for the claim.

**Access notes.** ScienceDirect, Wiley's PDF endpoint, DiVA (Halmstad) and some university repositories blocked automated access. Where an author or repository copy existed, it was used. One affected source is listed at the end as NOT VERIFIED: Lund et al. 2014 (4GDH). Several other candidates were dropped and do not appear in this log (Ebrahimi et al. 2014; Huang et al. 2020; Wahlroos et al. 2017/2018; Arpagaus et al. 2018; Guelpa & Verda 2019; Kampel et al. 2013; Ballou et al. 2002; Mandrekar 2010; Lumbreras et al. 2022). Lakens 2017 was then verified in full text through PMC. Persson & Werner 2011 is verified at abstract level only (RePEc record) and is listed under Topic 2.

---

## Topic 1. DH pipes in or along road corridors; construction, trenching and crossing costs

**1.1** Danish Energy Agency; Energinet. *Technology Data for Energy Transport* (Technology Data – Energy transport), version 0008; Danish Energy Agency: Copenhagen, Denmark, 2017, amended to Dec. 2025.
- URL: https://ens.dk/media/7680/download (catalogue page: https://ens.dk/en/analyses-and-statistics/technology-data-transport-energy)
- Status: **full-text** (official report)
- Claims supported:
  - Burying cables and pipes costs much more in city areas, where many lines run close together and traffic management is harder. Burial in paved areas usually costs considerably more than in open land.
  - DH trenches in paved areas are narrower (vertical walls, sometimes sheet piles) than in unpaved areas: for twin pipes, 0.4–0.7 m paved vs 1.5–1.8 m unpaved.
  - The DH datasheets give separate costs for suburban, city and new-area network types.
  - For pipelines, road, railway and stream crossings are often made by directional drilling. This has made crossings much cheaper than before. This statement is in the gas-distribution chapter, so use it as an analogy only.
- Evidence location:
  - Guideline/Introduction, investment-cost paragraph, p. 26.
  - Ch. 3 "Distribution and transmission of district heating", "Space requirement for district heating pipes" and Table 14, p. 81.
  - Ch. 3, "Technology data", list of area types, p. 87.
  - Ch. 2 "Distribution of natural gas", p. 75 (crossings).
- Note: the catalogue gives no euro cost per road or railway crossing. A Feb. 2025 brief (https://ens.dk/media/6442/download, full-text) records that DH chapter costs were revised upwards because materials and labour costs rose.

**1.2** Persson, U.; Wiechers, E.; Möller, B.; Werner, S. Heat Roadmap Europe: Heat distribution costs. *Energy* **2019**, *176*, 604–622.
- DOI: https://doi.org/10.1016/j.energy.2019.03.189
- Status: **full-text** (CC BY publisher PDF via Aalborg University repository)
- Claim supported: Distribution capital cost is modelled per metre of trench route. The specific investment cost is a linear function of average pipe diameter. Its cost constants differ between inner-city, outer-city and park areas, with a uniform EU average of 212 €/m and 4464 €/m² (2015 prices) applied to hectare cells.
- Evidence location: Section 2.2, Eq. (5) and Fig. 2, p. 608.

**1.3** Persson, U. *District Heating in Future Europe: Modelling Expansion Potentials and Mapping Heat Synergy Regions*. PhD Thesis, Chalmers University of Technology, Gothenburg, Sweden, 2015. ISBN 978-91-7597-088-2.
- URL: https://publications.lib.chalmers.se/records/fulltext/207521/207521.pdf
- Status: **full-text**
- Claim supported: Construction cost levels for DH distribution are higher in inner-city areas (plot ratio ≥ 0.5; C1 = 286 €/m, C2 = 2022 €/m²) than in outer-city (214 €/m; 1725 €/m²) and park areas (151 €/m; 1378 €/m²). The values come from Swedish cost data.
- Evidence location: Ch. 2 "Methodology", Table 1, pp. 17–18.

**1.4** Möller, B.; Wiechers, E.; Persson, U.; Grundahl, L.; Lund, R.S.; Mathiesen, B.V. Heat Roadmap Europe: Towards EU-Wide, local heat supply strategies. *Energy* **2019**, *177*, 554–564.
- DOI: https://doi.org/10.1016/j.energy.2019.04.098
- Status: **full-text** (accepted author manuscript, Aalborg University repository)
- Claim supported: In a pan-European model, a road network (gROADS v1) was used as a proxy for DH transmission corridors between excess-heat sources and supply districts. Allocation was limited to 50 km of road-network distance. The authors note that transmission pipes are routed along the road network.
- Evidence location: Section 2.7.1 "Network allocation data" and the text after it on allocation results.
- Also used under Topics 3 and 7.

Barrier effect: Boscoe et al. (Topic 3) report that rivers, lakes and mountains cause large detours on road routes. A DH-specific study treating roads and railways as cost-raising barriers (Lumbreras et al., J. Clean. Prod. 2022, 349, 131491) could not be opened and is not used.

---

## Topic 2. Urban density or compactness, linear heat density and distribution capital cost

**2.1** Persson, U.; Werner, S. Heat distribution and the future competitiveness of district heating. *Appl. Energy* **2011**, *88*, 568–576.
- DOI: https://doi.org/10.1016/j.apenergy.2010.09.020
- Status: **abstract-verified** (RePEc/IDEAS record). The method content is verified via 2.2 below, which reproduces the model of this paper.
- Claim supported: Distribution capital costs were modelled for 83 cities in Belgium, Germany, France and the Netherlands from population density, specific building space, specific heat demand and effective width. Costs are low in these dense cities and most favourable in large cities and inner-city areas. District heating loses competitiveness in low heat-density areas.
- Evidence location: abstract.

**2.2** Persson 2015, PhD thesis (full reference at 1.3).
- Status: **full-text**
- Claim supported: Linear heat density Q_S/L is reformulated as the product of population density, specific building space, specific heat demand and effective width, equal to plot ratio × q × w. Distribution capital cost is C_d = a(C1 + C2·d_a)/(p·α·q·w). Effective width follows w = 61.8·e^(−0.15), where e is the plot ratio. Higher urban compactness (plot ratio) therefore lowers distribution capital cost per GJ.
- Evidence location: Ch. 2, Eqs. (1)–(3), pp. 17–20.

**2.3** Persson et al. 2019, *Energy* 176 (full reference at 1.2).
- Status: **full-text**
- Claims supported:
  - 78% of building heat demand in EU28 lies in dense urban areas covering 1.4% of the land area and holding 70% of the population. These areas have heat densities above 50 MJ/m².
  - Linear heat density equals heat density × effective width.
- Evidence location: abstract; Section 2.2, Eqs. (4)–(6), p. 608.

**2.4** Danish Energy Agency, *Technology Data for Energy Transport* (full reference at 1.1).
- Status: **full-text**
- Claim supported: DH is described as most efficient in densely populated areas and possibly impractical in sparse areas. The cost datasheets are differentiated by heat density: about 6.5, 10 and 15 GWh/yr/km² for new, suburban and city areas.
- Evidence location: Ch. 3, "Disadvantages", p. 83; "Technology data", p. 87.

---

## Topic 3. Euclidean versus network (route) distance; detour factor

**3.1** Unternährer, J.; Moret, S.; Joost, S.; Maréchal, F. Spatial clustering for district heating integration in urban energy systems: Application to geothermal energy. *Appl. Energy* **2017**, *190*, 749–763.
- DOI: https://doi.org/10.1016/j.apenergy.2016.12.136
- Status: **full-text** (accepted manuscript, EPFL Infoscience)
- Claims supported:
  - For Lausanne, the existing DH network is 23,235 m long. A road-constrained model network is 24,132 m (+3.7%). A network built on Euclidean distances is only 13,482 m.
  - Road-following routing therefore approximates real DH length well. Euclidean distance underestimates it substantially: about 1.8× in this case, a ratio of network totals rather than point-to-point distances.
  - Detours are unavoidable when pipes follow roads.
- Evidence location: Section 3.4 "DH network length estimation"; Section 2.3 (routing on the road network, Johnson's algorithm).

**3.2** Boscoe, F.P.; Henry, K.A.; Zdeb, M.S. A nationwide comparison of driving distance versus straight-line distance to hospitals. *Prof. Geogr.* **2012**, *64*, 188–196.
- DOI: https://doi.org/10.1080/00330124.2011.583586
- Status: **full-text** (PMC3835347)
- Claims supported:
  - Driving and straight-line distances are highly correlated (r² ≈ 0.94).
  - The overall detour index is 1.417.
  - Straight-line distance is an adequate proxy once a detour index of about 1.4 is applied.
  - Large deviations occur near shorelines, rivers, lakes and mountains, and within urban areas at river crossings.
  - The authors caution that results may not transfer to fine spatial scales.
- Evidence location: Abstract; Results (Tables 1–2); Discussion.
- Caveat: this concerns road travel in the USA, not pipelines.

**3.3** Kavvadias, K.C.; Quoilin, S. Exploiting waste heat potential by long distance heat transmission: Design considerations and techno-economic assessment. *Appl. Energy* **2018**, *216*, 452–465.
- DOI: https://doi.org/10.1016/j.apenergy.2018.02.080
- Status: **full-text** (publisher PDF, ORBi Liège)
- Claim supported: The Mělník–Prague heat transmission line is 67 km long for a direct distance of 32 km, a route/straight-line ratio of about 2.1.
- Evidence location: Section 1, p. 453.

**3.4** Möller et al. 2019 (full reference at 1.4).
- Status: **full-text** (accepted manuscript)
- Claim supported: In pan-European allocation of excess heat, source–district distances were measured along the road network rather than as straight lines.
- Evidence location: Section 2.7.1.

No pipeline-specific, harmonised detour factor was found in a verified source.

---

## Topic 4. Heat losses, pumping energy and investment vs pipe length and diameter; economic transmission distance

**4.1** Kavvadias & Quoilin 2018 (full reference at 3.3).
- Status: **full-text**
- Claims supported:
  - Pumping energy is modelled from the Darcy–Weisbach pressure drop, which is proportional to pipe length L and depends on hydraulic diameter. Hydraulic diameter is sized from flow (D_h = 0.34·V^0.45…).
  - Heat loss per metre depends on the temperature difference and insulation thickness.
  - In larger pipes the fraction of heat lost is smaller.
  - Most literature uses a feasible-distance threshold of 30–50 km. Break-even distances for most EU countries fall in 40–80 km for the large flows studied.
  - The maximum economic distance scales approximately with the square root of the heat transmitted, so smaller sources have shorter feasible distances.
- Evidence location: Section 2.1.1, Eqs. (1)–(8), p. 456; Section 2.1.2; Section 3.2, p. 459; Section 3.3 (list after Fig. 8); Section 4 "Conclusions", p. 462; Highlights.
- Caveat: these cases are MW-to-GW plant flows. No verified economic-distance figure for few-MW, 25–60 °C data-centre heat was extracted.

**4.2** Persson et al. 2019, *Energy* 176 (full reference at 1.2).
- Status: **full-text**
- Claim supported: Specific network investment per trench metre rises linearly with average pipe diameter (C1 + C2·d_a). Average diameter is linked to linear heat density, so capital cost per GJ falls as heat delivered per metre rises.
- Evidence location: Section 2.2, Eq. (5), Fig. 2, p. 608.

**4.3** Danish Energy Agency, *Technology Data for Energy Transport* (full reference at 1.1).
- Status: **full-text**
- Claims supported:
  - Heat losses during transmission are a recognised drawback, especially over long distances.
  - Lowering operating temperatures still offers room to reduce heat loss.
- Evidence location: Ch. 3, "Disadvantages", p. 83; "Technology data", p. 87.

**4.4** Möller et al. 2019 (full reference at 1.4).
- Status: **full-text** (accepted manuscript)
- Claim supported: A 50 km road-network distance was used as the maximum allocation distance for excess heat. It was based on experience with large interconnected systems such as Copenhagen.
- Evidence location: Section 2.7.1.

---

## Topic 7. Availability of European DH network geometries (existing traces)

**7.1** Möller et al. 2019 (full reference at 1.4).
- Status: **full-text** (accepted manuscript)
- Claims supported:
  - The pan-European Halmstad University District Heating and Cooling database (HUDHC) describes 3,104 DH systems in 2,360 urban areas, but it is point-based. The authors state that "the actual supply areas of current DH systems are not mapped".
  - The HRE model deliberately assumes a "clean slate" that disregards existing DH systems.
- Evidence location: Section 1.2 "Objectives"; Section 2.2 (last paragraph).

**7.2** Fleiter, T.; Manz, P.; Neuwirth, M.; Mildner, F.; Persson, U.; Kermeli, K.; Crijns-Graus, W.; Rutten, C. *sEEnergies D5.1: Documentation on Excess Heat Potentials of Industrial Sites Including Open Data File with Selected Potentials*; Fraunhofer ISI: Karlsruhe, Germany, 2020 (H2020 grant 846463).
- URL: https://publica-rest.fraunhofer.de/server/api/core/bitstreams/6bf230c1-abcf-4fa8-b199-24ae88191594/content
- Status: **full-text** (official project report)
- Claims supported:
  - Peta/sEEnergies "expected district heating areas" are modelled polygons. They are built from hectare cells with heat density ≥ 500 GJ/ha (HRE4 classes 3–5).
  - Existing DH systems from HUDHC_v5 are located only by city-centre coordinates (point sources), which the authors call a limitation. These points were spatially joined to the modelled areas within a 3 km radius.
  - The areas are therefore not traces of existing networks.
- Evidence location: Section 5.1 (pp. 48–49); Section 5.1.1, Table 20 and Fig. 13 (pp. 50–51).

**7.3** Wiechers, E.; Möller, B.; Persson, U. *sEEnergies D5.5: Geographic Layers that Illustrate Future Energy Efficiency Potentials* (Peta 5.2); Zenodo, 2022.
- DOI: https://doi.org/10.5281/zenodo.6524569
- Status: **full-text**
- Claims supported:
  - Peta 5.2 carries forward a "Current District Heating Systems (DHS)" layer from HRE4/sEEnergies D5.1 without updating it.
  - The modelled Prospective Supply Districts are replaced by Urban Areas.
  - The DH layers are heat demand density, distribution capital cost, current systems (HUDHC-based) and modelled supply areas. No layer of existing pipe traces is listed.
- Evidence location: Section 2.2 "Changes of existing content", Table 1, pp. 14–15.

**7.4** Möller, B.; Wiechers, E.; Persson, U.; Grundahl, L.; Connolly, D. Heat Roadmap Europe: Identifying local heat demand and supply areas with a European thermal atlas. *Energy* **2018**, *158*, 281–292.
- DOI: https://doi.org/10.1016/j.energy.2018.06.025
- Status: **full-text** (accepted manuscript, Aalborg University repository)
- Claims supported:
  - Peta4 displays "present district heating systems" from HUDHC alongside modelled prospective supply areas.
  - For validation in Aarhus, the authors used existing DH zone boundaries from the Danish national planning portal Plansystem.dk. This is an example of a national open dataset of DH zones, not pipe traces.
- Evidence location: Section 3.2 and Fig. 5; Section 4.

**7.5** Hotmaps project.
- (a) Fallahnejad, M. *CM – District Heating Potential Areas: User-Defined Thresholds*; Hotmaps Wiki, TU Wien/HES-SO; reviewed by M. Hummel. https://wiki.hotmaps.hevs.ch/en/CM-District-heating-potential-areas-user-defined-thresholds
- (b) Hotmaps open-data repository group on GitLab, https://gitlab.com/hotmaps (135 data repositories listed via the GitLab API on 2026-12-12).
- Status: **full-text** (official documentation and repository listing)
- Claims supported:
  - Hotmaps DH "potential areas" are computed from the 1-ha heat density map with two thresholds (minimum per-hectare demand and minimum area demand), grouping contiguous cells. Per the wiki, "The output layer demonstrates the potential DH areas". The module does not use existing networks.
  - None of the 135 Hotmaps data repositories is a layer of existing DH networks or pipes. The heat, building, climate, potential and load-profile layers are all present.
- Evidence location: (a) Inputs, Method and Outputs sections of the wiki page; (b) GitLab group project list.

**7.6** OpenStreetMap.
- Sources: OpenStreetMap Wiki. *Key:substance*. https://wiki.openstreetmap.org/wiki/Key:substance. OpenStreetMap Taginfo, tag statistics, data as of 2026-12-11 (https://taginfo.openstreetmap.org).
- Status: **full-text** (documentation and live statistics)
- Claims supported:
  - Pipelines carrying heat are tagged substance=hot_water or steam. The value "heat" is listed as a possible tagging mistake.
  - Worldwide there were about 13,000 ways with substance=hot_water, about 8,300 with substance=heat and about 3,000 with substance=steam. By comparison, about 387,000 ways carry man_made=pipeline.
  - Coverage is crowd-sourced and not harmonised.
- Evidence location: Key:substance value table and "Possible tagging mistakes"; Taginfo /api/4/tag/stats.
- Caveat: no verified study of OSM's completeness for buried DH networks was found.

**7.7** France Chaleur Urbaine (Ministère de la Transition écologique). *Tracés des réseaux de chaleur et de froid*; data.gouv.fr; Licence Ouverte 2.0; updated 17 Nov 2026.
- URL: https://www.data.gouv.fr/datasets/64f05d3568e4d575eb454ffe
- Status: **full-text** (dataset page)
- Claims supported:
  - The dataset is a national open dataset of 1,022 network traces collected from local authorities and operators.
  - Networks without a trace appear only as a point at the municipality centroid (2024 survey).
  - Networks under construction may be shown as a trace or a zone.
  - The producer does not guarantee freedom from errors or omissions.
- Evidence location: dataset description ("Tracés", "Réseaux sans tracé", "Réseaux en construction", disclaimer).
- Completeness context: SDES (2026). *Les réseaux de chaleur et froid en 2025*, https://www.statistiques.developpement-durable.gouv.fr/les-reseaux-de-chaleur-et-froid-en-2025 (**full-text**, published 23/10/2026). The 2025 survey counts 1,073 heat networks with 8,395 km. Counts are not directly comparable because reference years and definitions differ.

**Verdict for Topic 7.** No harmonised, open, pan-European dataset of existing DH network traces was found.
- Hotmaps and Peta/sEEnergies provide modelled DH potential or expected areas and city-level point data on existing systems (HUDHC). They do not provide pipe traces.
- France (FCU) is a verified national open trace dataset. Denmark (Plansystem.dk) provides DH zones (verified via 7.4).
- Datasets for other countries were not verified.

---

## Topic 8. Year-round and warm-season sinks for low-temperature heat (compact)

**8.1 Domestic hot water.** World Health Organization. *Legionella and the Prevention of Legionellosis*; Bartram, J., Chartier, Y., Lee, J.V., Pond, K., Surman-Lee, S., Eds.; WHO: Geneva, Switzerland, 2007. ISBN 92-4-156297-8.
- URL: https://www.who.int/publications/i/item/9241562978 (PDF copy: https://www.epicentro.iss.it/legionellosi/pdf/9241562978_eng.pdf)
- Status: **full-text**
- Claim supported: Hot-water systems should ideally stay above 50 °C and avoid 25–45 °C. Keeping water above 50 °C requires circulation near 60 °C. DHW therefore needs a sink temperature that 25–35 °C data-centre heat cannot reach without a heat pump.
- Evidence location: Ch. 3, "Control of temperature" bullet list and Table 3.2 (PDF pp. 72–74 of the ISS copy).

**8.2 Healthcare.** Atienza-Márquez, A.; Domínguez Muñoz, F.; Fernández Hernández, F.; Cejudo López, J.M. Domestic hot water production system in a hospital: Energy audit and evaluation of measures to boost the solar contribution. *Energy* **2022**, *261*, 125275.
- DOI: https://doi.org/10.1016/j.energy.2022.125275
- Status: **full-text** (publisher PDF, RIUMA repository)
- Claims supported:
  - Hospitals use large amounts of energy for hot water and recirculation losses.
  - The 193-bed case hospital has DHW demand throughout the year.
  - Its system pasteurises DHW, supplied at 90 °C by boiler, against Legionella and runs round the clock.
- Evidence location: Abstract; Section 1; Section 2 (system description), p. 3.

**8.3 Swimming pools and sports facilities.** Li, Y.; Nord, N.; Huang, G.; Li, X. Swimming pool heating technology: A state-of-the-art review. *Build. Simul.* **2021**, *14*, 421–440.
- DOI: https://doi.org/10.1007/s12273-020-0669-3
- Status: **full-text** (open access)
- Claims supported:
  - Indoor pools operate all year round, unlike outdoor pools.
  - Waste heat recovery is an established indoor-pool heating option. In an example, waste heat from a liquid-cooled data centre heated a pool, with pool water around 27 °C and an 18% cut in operating cost.
- Evidence location: Section 4 introduction, p. 427; Section 4.2.3 "Waste heat recovery technology" and Fig. 8, p. 431.

**8.4 Industrial process heat and drying.** Arpagaus, C. High-temperature heat pumps: market overview, state of the art, and application potential. *Clean Technol. Environ. Policy* **2026**, *28*, 148.
- DOI: https://doi.org/10.1007/s10098-026-03452-5
- Status: **full-text** (open access)
- Claims supported:
  - Industrial HTHPs are commonly fed by 30–50 °C waste heat.
  - A temperature lift below about 100 K is needed to keep COP above 2.
  - EU demonstrations deliver steam at about 120–160 °C, including paper drying, with COP 2.5–4.5.
  - Milk-powder spray dryers need steam at 120–200 °C.
- Evidence location: Abstract; "HTHP technology status and key challenges", p. 4; Table 1, pp. 7–8; p. 11 (dairy).

**8.5 Low-temperature uses by temperature band, including absorption cooling.** Oltmanns, J.; Sauerwein, D.; Dammel, F.; Stephan, P.; Kuhn, C. Potential for waste heat utilization of hot-water-cooled data centers: A case study. *Energy Sci. Eng.* **2020**, *8*, 1793–1810.
- DOI: https://doi.org/10.1002/ese3.633
- Status: **full-text** (open access, read on the publisher HTML page)
- Claim supported: The uses of data-centre waste heat depend on its temperature: local space or hot-water heating at 30–40 °C, district heating supply at 50–60 °C, and absorption cooling at 70–90 °C.
- Evidence location: Section 1.2 "Waste heat utilization".

**8.6 Seasonal or thermal storage.** Sornek, K.; Homa, M.; Frigura-Iliasa, F.M.; Frigura-Iliasa, M.; Jankowski, M.; Papis-Frączek, K.; Katerla, J.; Janus, J. Power-to-Heat and seasonal thermal energy storage: Pathways toward a low-carbon future for district heating. *Energies* **2025**, *18*, 5577.
- DOI: https://doi.org/10.3390/en18215577
- Status: **full-text** (open access)
- Claims supported:
  - Seasonal thermal energy storage captures heat during surplus periods such as summer for use in winter. The review covers ATES, BTES, PTES, TTES and packed-bed storage.
  - In a cited Finnish case, summer waste-incineration heat was stored in boreholes, with median storage efficiency of 61%.
- Evidence location: Abstract; Section on TES, p. 13; p. 21.

**8.7 Desalination.** Camacho, L.M.; Dumée, L.; Zhang, J.; Li, J.; Duke, M.; Gomez, J.; Gray, S. Advances in membrane distillation for water desalination and purification applications. *Water* **2013**, *5*, 94–196.
- DOI: https://doi.org/10.3390/w5010094
- Status: **full-text** (open access)
- Claims supported:
  - Membrane distillation runs at low feed temperatures; around 60 °C is typical in the text.
  - Small desalination units using waste heat are considered the more feasible MD application.
- Evidence location: Section 1.5.2 "Feed Temperature"; Section 1.7 "Applications of Membrane Distillation".
- Caveat: no verified source on desalination using data-centre heat specifically.

**8.8 Carnot batteries (heat pump + thermal storage + ORC).** Dumont, O.; Frate, G.F.; Pillai, A.; Lecompte, S.; De Paepe, M.; Lemort, V. Carnot battery technology: A state-of-the-art review. *J. Energy Storage* **2020**, *32*, 101756.
- DOI: https://doi.org/10.1016/j.est.2020.101756
- Status: **full-text** (ORBi Liège)
- Claims supported:
  - A Carnot battery stores electricity as heat (via heat pump or resistive heater) and regenerates power with a power cycle such as an ORC.
  - "Thermally integrated" Carnot batteries use low-grade or waste heat to raise round-trip efficiency.
- Evidence location: Abstract; Section 1.3.4 "Thermally integrated Carnot batteries (waste heat integration)", Fig. 6.

**Year-round vs seasonal sinks, as supported above:**
- Year-round: DHW (8.1), hospitals (8.2), indoor pools (8.3), industrial process heat (8.4).
- Seasonal: space heating and outdoor pools (8.3). Seasonal storage (8.6) shifts summer surplus into winter.

---

## Topic 9. Data-centre heat recovery with heat pumps: source temperatures, COP, energy balance

**9.1** Wang, P.; Kowalski, S.; Gao, Z.; Sun, J.; Yang, C.-M.; Grant, D.; Boudreaux, P.; Huff, S.; Nawaz, K. District heating utilizing waste heat of a data center: High-temperature heat pumps. *Energy Build.* **2024**, *315*, 114327.
- DOI: https://doi.org/10.1016/j.enbuild.2024.114327
- Status: **full-text** (accepted manuscript, OSTI 2372986)
- Claims supported:
  - Typical data-centre waste-heat temperatures are 25–35 °C for air cooling, 50–60 °C for water cooling, and up to 90 °C for two-phase refrigerant cooling.
  - COP is defined as Q_HTHP/W_HTHP, with Q_HTHP the condenser heat.
  - For the Frontier HPC case (coolant 32→27 °C, hot water 75→85 °C), modelled maximum COPs are about 3.6.
- Evidence location: Section 1 (Introduction); Section 4.3, Eqs. (22), (23) and (31); Section 5.1.

**9.2** Oltmanns et al. 2020 (full reference at 8.5).
- Status: **full-text**
- Claims supported:
  - Air-cooled servers with water-cooled rear doors run at 17–24 °C.
  - Direct hot-water cooling supplies heat at 45 °C.
  - If the waste-heat temperature is too low for direct use, a heat pump can upgrade it.
- Evidence location: Abstract; Sections 1.1.1, 1.1.3 and 1.2.

**9.3** David, A.; Mathiesen, B.V.; Averfalk, H.; Werner, S.; Lund, H. Heat Roadmap Europe: Large-scale electric heat pumps in district heating systems. *Energies* **2017**, *10*, 578.
- DOI: https://doi.org/10.3390/en10040578
- Status: **full-text** (open access)
- Claims supported:
  - Surveyed large DH heat pumps have a practical COP mostly between 3 and 4. The range spans 2.65 at a 75 °C lift to 6.5.
  - COP is the ratio of thermal output to electricity input.
  - HRE assumes COP 3 for large heat pumps in 2050.
- Evidence location: Section 1, p. 2; Section 3.4 "Coefficient of Performance", p. 7.

**9.4** European Parliament and Council. Directive (EU) 2018/2001 on the promotion of the use of energy from renewable sources (recast). *Off. J. Eur. Union* **2018**, *L 328*, 82–209.
- URL: https://eur-lex.europa.eu/eli/dir/2018/2001/oj
- Status: **full-text** (EUR-Lex)
- Claim supported: Annex VII counts the ambient or source energy captured by a heat pump as E_RES = Q_usable·(1 − 1/SPF). The rest of the usable heat, Q_usable/SPF, is the electricity input. This implies the balance Q_delivered = Q_source + P_el, with Q_source = Q_delivered·(1 − 1/COP).
- Evidence location: Annex VII "Accounting of energy from heat pumps".
- Note: the text was checked in the original 2018 version only. Whether later amendments (Directive (EU) 2023/2413) changed it was not checked.

**Gap.** No verified data-centre paper states Q_delivered = Q_recovered + P_HP explicitly in words. It is the first-law balance for a heat pump (condenser heat = evaporator heat + compressor work), and it is consistent with 9.1 (COP = Q_cond/W) and 9.4.

---

## Topic 10. AUC effect size, Mann–Whitney interpretation, non-significance vs equivalence

**10.1** Hanley, J.A.; McNeil, B.J. The meaning and use of the area under a receiver operating characteristic (ROC) curve. *Radiology* **1982**, *143*, 29–36.
- DOI: https://doi.org/10.1148/radiology.143.1.7063747
- Status: **full-text** (scanned PDF copy: https://math.ucdavis.edu/~saito/data/roc/hanley-mcneil-auc.pdf; abstract also checked on PubMed 7063747)
- Claims supported:
  - The AUC equals the probability that a randomly chosen positive is ranked above a randomly chosen negative. This is the quantity the Wilcoxon (Mann–Whitney) statistic estimates.
  - In W, each pairwise comparison "is scored as 1, 1/2, or 0", so ties count as one half.
- Evidence location: Abstract; Section III "Relationship B: The Wilcoxon statistic and the probability of correct pairwise rankings", p. 31.

**10.2** DeLong, E.R.; DeLong, D.M.; Clarke-Pearson, D.L. Comparing the areas under two or more correlated receiver operating characteristic curves: A nonparametric approach. *Biometrics* **1988**, *44*, 837–845.
- DOI: https://doi.org/10.2307/2531595
- Status: **abstract-verified** (PubMed 3203132)
- Claim supported: The paper gives a nonparametric method, based on generalised U-statistics, to estimate the covariance of correlated AUCs computed on the same subjects. This allows paired AUC differences to be tested.
- Evidence location: abstract.
- Not verified: the ½ tie convention in DeLong's kernel; full text not accessed. Use 10.1 for ties.

**10.3** Lakens, D. Equivalence tests: A practical primer for t tests, correlations, and meta-analyses. *Soc. Psychol. Personal. Sci.* **2017**, *8*, 355–362.
- DOI: https://doi.org/10.1177/1948550617697177
- Status: **full-text** (PMC5502906)
- Claims supported:
  - A non-significant result does not allow the conclusion that there is no effect.
  - Equivalence (TOST) testing with bounds set by the smallest effect size of interest can statistically reject effects large enough to matter.
- Evidence location: Abstract; Introduction; sections "Testing for Equivalence" and "Setting Equivalence Bounds".

**10.4** Riesthuis, P.; Otgaar, H.; Bücken, C. Ready to ROC? A tutorial on simulation-based power analyses for null hypothesis significance, minimum-effect, and equivalence testing for ROC curve analyses. *Behav. Res. Methods* **2025**, *57*, 120.
- DOI: https://doi.org/10.3758/s13428-025-02646-x
- Status: **full-text** (open access)
- Claims supported:
  - AUC benchmarks exist: 0.7–0.8 acceptable, 0.8–0.9 good, above 0.9 excellent (attributed to Mandrekar 2010). But there are no universal benchmarks for whether an AUC or an AUC difference is meaningful. The smallest effect size of interest must be set and justified a priori for the context.
  - For equivalence testing, check whether the 90% CI of ΔAUC lies within ±SESOI.
  - SE(ΔAUC) can come from DeLong's method or bootstrapping.
- Evidence location: "Smallest effect size of interest and the AUC", p. 6; "SESOI, hypotheses, and confidence intervals", p. 7 and footnote 6; p. 8 (CI formula).

**10.5** Altman, D.G.; Bland, J.M. Absence of evidence is not evidence of absence. *BMJ* **1995**, *311*, 485.
- DOI: https://doi.org/10.1136/bmj.311.7003.485
- Status: **abstract-verified** (PubMed 7647644; the abstract is a PIP summary, not the authors' own)
- Claim supported: A non-significant P value does not mean no important difference exists. Underpowered studies often cannot detect worthwhile differences.
- Evidence location: abstract (PIP summary).

---

## Reviewer-suggested references

### R-A. DOI 10.29227/IM-2026-02-01-040

**Resolution and metadata**
- The DOI resolves (302 redirect) to https://inz-min.online/index.php/im/article/view/2150.
- Status: **full-text** (English PDF galley).
- Metadata: Adamski, M.; Bargłowski, L.; Zhelykh, V.; Myroniuk, K.; Furdas, Y. Design heating load versus real utilized heating power in multifamily buildings under changing climate conditions. *Inżynieria Mineralna* **2026**, issue July–December 2026; article pp. 1–7 (paginated per article).
- Volume/issue: the landing page states "Vol. 1 No. 2". The footer marks it as a paper of the 11th World Multidisciplinary Congress on Civil Engineering, Architecture, and Urban Planning (WMCCAU 2026). The site gives publication 2026-11-01.

**What the paper studies**
- Location and buildings: 23 multifamily buildings (built 1972–1998, with differing thermal-modernisation histories) plus one office building, in a town in north-eastern Poland, climatic zone V (−24 °C design).
- Method: design loads from a 2022 Audytor OZC report for the post-modernisation state; heating degree days (HDD) for Suwałki 1951–2025; measured 2022 space-heating + DHW delivery for 6 buildings.
- Main findings:
  - Mean HDD fell 9.0% from 1961–1990 to 1991–2020, with a trend of −109.2 HDD per decade (p < 0.001).
  - Area-weighted design load is 46.0 W/m², with ventilation at 40.7% of it.
  - Measured 2022 indicators are 149.6–185.5 kWh/(m²·a).
  - The authors conclude that design capacity should be read together with long-term climate and metering boundaries.
- Evidence location: Abstract; §2.1, §2.2, §3.1 (Fig. 1), §4.

**Relevance**
- It is local evidence for two parts of the statement: (a) heating-season severity has declined, and (b) refurbishment changes heat loads.
- It does not cover new development, heat-demand maps or layers, or European scale.
- It is a 7-page congress paper using one weather station and 23 buildings.

**Recommendation: CONDITIONAL INCLUDE.** Cite only as a local illustration alongside a European-scale source, for example: "e.g., a 9% HDD decline between 1961–1990 and 1991–2020 in north-eastern Poland [Adamski 2026]". Its reference [3], Spinoni et al. 2018 (Int. J. Climatol.) on European HDD change, is not verified here; the other worker should check it.

### R-B. DOI 10.29227/IM-2025-02-02-012

**Resolution and metadata**
- The DOI resolves (302 redirect) to https://inz-min.online/index.php/im/article/view/1736.
- Status: **full-text** (English PDF galley).
- Metadata: Bargłowski, L.; Adamski, M.; Furdas, Y.; Myroniuk, K.; Zhelykh, V. Analysis of changes in heat consumption in the developing housing estate. *Inżynieria Mineralna* **2025**, issue July–December 2025; article pp. 1–4.
- Volume/issue: the landing page states "Vol. 2 No. 2"; R-A cites it as 2(2). It is a WMCCAU 2025 congress paper, published 2025-11-05.

**What the paper studies**
- Location and buildings: an unnamed town in Polish climatic zone III (−20 °C design); new residential buildings occupied in successive years.
- Method: heat-supplier invoices (ordered thermal power and monthly consumption) over about 7 years. It fits a coefficient Ψ (consumption per unit ordered power) against monthly outdoor temperature.
- Main findings:
  - Ordered DHW power rose from 0.459 to 2.639 MW. Ordered heating power fell from 10.078 to 8.967 MW (−11%). Total ordered power rose 11%.
  - The fit is printed as Ψ_heating = 74 (t_e − 16), Eq. (6), with Ψ in GJ/MW.
  - A balance-point degree-day value D₀ = 1282 is cited from earlier work.
- Internal inconsistency: Section 3 says heating ordered power decreased by 11%, but the Conclusions say it "increased by 11%".
- Evidence location: Abstract; §1.1; §2; §3; §4.

**Relevance**
- It shows only weakly, for one estate, that loads in newly built areas change during build-out and occupation.
- It concerns contracted (ordered) power and DHW, not mapped heat demand.
- It does not address climate change or refurbishment, and has no European or screening-scale content.

**Recommendation: EXCLUDE.** It is off-topic for heat-demand layers, a single unnamed site, a short congress paper with an internal inconsistency, and adds nothing beyond R-A.

---

## Claims that could NOT be supported with verified sources

1. **Crossing costs.** No verified source gives costs per road or railway crossing for DH pipes. Only qualitative statements were found: paved and city burial costs more; crossings are often drilled (gas chapter, DEA).
2. **Trenching costs.** No euro figures were extracted for paved-street trenching specifically. Only area-class cost functions (Persson) and trench widths (DEA) were found.
3. **Pipeline detour factor.** No harmonised detour factor for pipelines was found. There are only one DH case (Lausanne, about 1.8× Euclidean network length), one transmission line (Prague, about 2.1×) and a road-travel index (about 1.4, USA).
4. **Economic distance for data-centre heat.** No verified economic transmission distance for few-MW, 25–60 °C data-centre heat was found. Kavvadias gives the square-root-of-heat scaling only.
5. **Energy balance in words.** No verified data-centre paper states Q_delivered = Q_recovered + P_HP verbatim. It is supported via RED II Annex VII and first-law COP definitions.
6. **AUC-difference threshold.** No universal practical threshold for AUC differences exists. The verified sources say the SESOI must be justified for the context.
7. **Desalination with data-centre heat.** Not verified for data-centre heat specifically.
8. **OSM completeness.** OSM completeness for buried DH pipes is unquantified.
9. **Other national datasets.** National open DH trace datasets other than France (traces) and Denmark (zones) were not verified.
10. **NOT VERIFIED (access blocked):** Lund, H. et al. 4th Generation District Heating (4GDH). *Energy* **2014**, *68*, 1–11 (https://doi.org/10.1016/j.energy.2014.02.089). Metadata was confirmed via OpenAlex only. Do not use it for content claims without checking.
