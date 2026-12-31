# Lough Neagh Water Quality (1990–2026): A Synthesis of Public Environmental Data

**Working Preprint (Version 1.0, January 2027)**  
**Author:** Dr Dermot Kerr  
_Published independently in a personal capacity; all views, code, and analyses are the author's own._

[![License: CC BY 4.0](https://img.shields.io/badge/Text%20License-CC%20BY%204.0-lightgrey.svg)](LICENSE)
[![License: MIT](https://img.shields.io/badge/Code%20License-MIT-blue.svg)](LICENSE)

---

## Author Note, Reproducibility & Collaboration

This release is an open-source, reproducible **working preprint** published independently in a personal capacity by **Dr Dermot Kerr**; all views, code, and analyses are the author's own.

Drawing on a background in computer science, data science, and artificial intelligence, this work focuses on multi-source data integration, reproducible pipelines, statistical diagnostics, and numerical modelling. Ecological and policy context is drawn from peer-reviewed limnological literature and official statutory audits. All underlying datasets are publicly sourced, outputs are deterministically reproduced via `make all`, and core numerical invariants are validated via an automated `pytest` suite.

To strengthen a future peer-reviewed edition, interdisciplinary critique and collaboration are welcomed, particularly in:

- **Freshwater ecology & limnology:** sediment phosphorus dynamics, internal loading, and coupled 3D hydrodynamic–biogeochemical modelling;
- **Cross-border hydrology & agricultural economics:** Republic of Ireland (EPA/OPW) data harmonisation for Difference-in-Differences (DiD) controls and slurry N:P landbank modelling;
- **Environmental law & water engineering:** statutory enforcement benchmarks and wastewater/CSO abatement costing.

To flag a bug, suggest a methodological improvement, or discuss collaboration, please open an issue or discussion on this GitHub repository.

---

## Overview

Between 2023 and 2026, Lough Neagh experienced recurring, basin-wide summer cyanobacterial blooms. Covering 383 km², Lough Neagh is the largest freshwater lake in the UK and Ireland and supplies approximately 40% of Northern Ireland's public drinking water (~770,000–785,000 resident-equivalents; ~407 MLD total abstraction across four primary works totalling 377 MLD nominal capacity). Persistent algal blooms disrupted commercial fishing, placed additional strain on public drinking water treatment, and compounded long-term pressures on wild bird populations.

Public discussion has often focused on individual factors in isolation, agricultural runoff, wastewater overflows, invasive zebra mussels, warmer weather, or commercial sand dredging. To evaluate these drivers together on a consistent empirical basis, this study integrates **16 official public data domains** (207 source files, 4.13 GB, including 75 data tables, 18 government spreadsheets, 16 spatial map layers, and 40 statutory reports) spanning 1970 to September 2026. The archive draws on river water quality records, daily river flow gauges, agricultural censuses, anonymised subsidy disclosures, statutory planning logs, confirmed pollution registers, automated lake buoy telemetry, Copernicus Sentinel-2 satellite imagery, and peer-reviewed studies published through late 2026.

---

## Key Metrics at a Glance

- **48.9%** — Share of monitored dissolved phosphorus delivered by the River Blackwater alone (94.8 tonnes/year FWMC SRP; 226.8 tonnes/year storm TP).
- **2013** — Structural break year when weather-adjusted river phosphorus shifted from a pre-2013 decline (−3.78%/year) to a post-2013 rise (+3.04%/year; _p_ = 0.0012).
- **94.8%** — Approval rate among decided intensive agricultural planning applications (164 approved, 9 refused); 93.49% of mapped sites lie within 250 metres of top-decile runoff pathways.
- **11.51 : 1** — Ratio of Pillar 1 area-based farm income payments (£137.65M; £34.41M/year) to Pillar 2 agri-environment grants (£11.96M; £2.99M/year) across seven riparian postcode sectors (2022–2025).
- **£490.20** — Mean court fine across 51 agricultural pollution prosecutions (2017–2021 NIAO audit); 76.8% of 1,480 confirmed farm incidents drew no formal enforcement action.
- **2066** — Earliest modelled year in which lake Total Phosphorus reaches the ≤ 35 µg/L statutory target (41 years), achieved only when deep external load cuts (−65%) are paired with 80% internal sediment suppression.

---

## Summary Mechanism: Nutrient Accumulation, Physical Modifiers, and Sediment Lag

The multi-dataset synthesis indicates that no single factor accounts for the 2023–2026 blooms in isolation. Rather, three interacting mechanisms govern the lake's response:

- **Nutrient Accumulation (External Inputs and Legacy Sediment):** Phosphorus from livestock manure, fertiliser, and wastewater has accumulated over decades, leaving an estimated 20,000-tonne mobile phosphorus pool in Lough Neagh's bottom sediments alongside hundreds of tonnes of annual fluvial inputs.
- **Optical and Thermal Modifiers:** Invasive zebra mussels (_Dreissena polymorpha_) reduced suspended particulate matter (empirical NIEA in-lough median suspended solids fell to 4.5–6.0 mg/L in 2020–2022), extending underwater light penetration past 5.5 metres. Automated lake buoy telemetry (**Late 2024–2026**, applied diagnostically to interpret 2023 thermal forcing) indicates that open-water cyanobacterial fluorescence increases sharply once water temperature exceeds approximately 14.2°C–14.5°C (master inflection 14.45°C; 90th-percentile upper envelope *R*² = 0.835).
- **Internal Sediment Hysteresis:** Lough Neagh is wide (~30 km across) and shallow (8.9 metres mean depth). Routine wind mixing resuspends bottom sediments and recycles legacy phosphorus into the water column, creating multi-decadal lag times even after external river loads are reduced.

---

## 1. Tributary Phosphorus Loading (1990–2024)

Six primary tributaries account for the monitored river inflows to Lough Neagh. Pairing 35 years of discrete NIEA river chemistry (1990–2024; 4,330 samples) with daily NRFA hydrometric discharge records enables estimation of both Flow-Weighted Mean Concentration (FWMC) Soluble Reactive Phosphorus (SRP, the bioavailable dissolved fraction) and piecewise storm-integrated Total Phosphorus (TP, incorporating particulate transport during high flows).

| Main River                | Dissolved Phosphorus (SRP) | Share of Monitored SRP | Total Phosphorus (With Storms) |
| :------------------------ | :------------------------: | :--------------------: | :----------------------------: |
| **River Blackwater**      |     **94.8 tonnes/yr**     |       **48.9%**        |      **226.8 tonnes/yr**       |
| Ballinderry River         |       27.7 tonnes/yr       |         14.3%          |         75.2 tonnes/yr         |
| Upper Bann                |       22.0 tonnes/yr       |         11.4%          |         54.6 tonnes/yr         |
| Six Mile Water            |       20.3 tonnes/yr       |         10.4%          |         47.0 tonnes/yr         |
| Moyola River              |       15.1 tonnes/yr       |          7.8%          |         38.2 tonnes/yr         |
| River Main                |       14.1 tonnes/yr       |          7.3%          |         39.0 tonnes/yr         |
| **Total (6 Main Rivers)** |    **193.9 tonnes/yr**     |       **100.0%**       |      **480.7 tonnes/yr**       |

The River Blackwater contributes nearly half (**48.9%**) of monitored dissolved phosphorus (**94.8 tonnes/yr** FWMC SRP) and **226.8 tonnes/yr** of storm-integrated TP out of the **480.7 tonnes/yr** monitored six-river storm TP baseline. Across all six rivers, a parallel stratified Beale ratio estimator yields **192.9 tonnes/yr** SRP compared with **193.9 tonnes/yr** FWMC (agreeing within 0.56%). Three catchments—the Blackwater, Ballinderry, and Upper Bann—together account for **74.6%** of monitored SRP. Spatially, 74.6% of the Blackwater catchment lies within Northern Ireland and 25.4% in County Monaghan (Republic of Ireland); EPA Ireland and Monaghan County Council records were not ingested in this Northern Ireland-only archive.

Concentration–discharge ($C\text{–}Q$) scaling indicates how phosphorus enters the tributaries. Whereas point-source discharges are diluted during high rainfall, phosphorus concentrations across the monitored rivers increase markedly during high-flow storm events, consistent with diffuse mobilisation from saturated agricultural soils and surface-applied slurry.

Public wastewater infrastructure constitutes a distinct secondary source. Northern Ireland Water's register records **853** combined storm overflows (CSOs) across the basin: **325 modelled** assets discharge an estimated **3.76 million m³/yr** (mean **11,574 m³/yr** per modelled overflow), while **528 assets (61.9%)** lack published modelled volumes, making 3.76 million m³/yr a lower bound. Public wastewater treatment works also sustain bioavailable orthophosphate concentrations during dry summer baseflows when diffuse runoff subsides.

---

## 2. Post-2013 Structural Break Analysis

Between 1990 and 2012, monitored tributary phosphorus loads followed a steady downward trajectory, consistent with Urban Waste Water Treatment Directive phosphorus-stripping upgrades at public wastewater treatment works during the 1990s–2000s alongside earlier agricultural nutrient controls.

Around 2013, that trajectory reversed. In 2013, the Northern Ireland Executive launched _Going for Growth_, targeting major output expansion across the dairy, pig, and poultry sectors ahead of the 2015 abolition of EU milk quotas. From 2013 onward, the Northern Ireland dairy herd expanded roughly four times faster annually (+2,689 cows/yr compared with +655 cows/yr before 2013), accompanied by marked increases in pig and poultry inventories.

To test whether wetter weather alone accounts for post-2013 load increases, an interrupted time-series regression model with Newey–West HAC standard errors was fitted over 1990–2024 while controlling for annual river discharge ($\ln Q_t$) and an antecedent precipitation index derived from daily Aldergrove rainfall:

- **Pre-2013 trajectory:** Weather-adjusted basin SRP declined at **−3.78%/yr**, partly reflecting 1990s–2000s public wastewater treatment phosphorus-stripping upgrades alongside early agricultural controls.
- **Post-2013 structural shift:** The flow-adjusted slope shifted upward by **δ₂ = +0.0682/yr** (_p_ = 0.0012; multivariate Chow _F_(4,27) = 5.88, _p_ = 0.0016), reversing the prior decline into a net upward trend of **+3.04%/yr**.
- **Consistent reversal across tributaries:** Applying the same flow- and moisture-adjusted specification to each tributary individually shows that all six rivers reversed sign from negative to positive after 2013 (four reaching _p_ < 0.01, while the River Blackwater and Upper Bann exhibit the same upward shift amid higher inter-annual storm-hydrograph variance).

> **Methodological Scope Note:** _Going for Growth_ (2013) was explicitly designed to expand output in anticipation of the 2015 end of EU milk quotas, so domestic policy targets and European market liberalisation operated together as a combined 2013–2015 intensification regime. As harmonised Republic of Ireland control basins (EPA/OPW) were not ingested in this dataset, statistical tests cannot separate Northern Ireland-specific policy effects from wider island-wide dairy expansion. Controlling for meteorology, however, the post-2013 reversal is observed across all six monitored catchments and coincides with rapid livestock expansion and rising soil phosphorus saturation.

---

## 3. Planning Approvals and Hydrological Connectivity

Between 2016 and 2024, **442** planning applications for intensive livestock housing, slurry storage, and anaerobic digesters were logged within the Lough Neagh basin. Among the **173** applications with recorded final decisions (259 remained pending or unrecorded; 10 were withdrawn), **164** were approved and **9** refused, representing a **94.8%** approval rate.

To evaluate whether approved sites sit preferentially closer to drainage pathways than rural land in general, spatial point-process testing was conducted against official SciMAP surface-runoff layers (more than 2.19 million mapped 5 × 5 m cells across the Lough Neagh, Blackwater, and Upper Bann basins) using a 10,000-iteration terrestrial land-masked Monte Carlo null model (excluding open lake water):

- Across the three SciMAP-mapped basins (_N_ = 215), **47.44%** of intensive agricultural sites lie within 100 metres, **93.49%** within 250 metres, and **100%** within 500 metres of top-decile diffuse runoff pathways.
- Restricting strictly to **approved, non-biogas** livestock and slurry applications yields a nearly identical distribution: **91.67%–92.45%** lie within 250 metres (44/48 excluding all biogas-tagged applications; 49/53 excluding standalone biogas units) and **100%** within 500 metres.
- Random terrestrial points generated across the same basins fall within 250 metres of top-decile runoff pathways **94.22%** of the time (_p_ = 0.74).

These results indicate that intensive agricultural siting does not systematically target riparian strips relative to the regional baseline; instead, hydrological connectivity across the clay-rich, heavily drained basin is landscape-ubiquitous. Evaluating individual planning applications in isolation without a cumulative catchment nutrient ceiling therefore leaves aggregate watershed loading unconstrained.

Concurrently, under Nitrates Action Programme (NAP) derogations, an annual average of **451 farms** (**462 farms** covering **41,580 hectares** in 2024) held exemptions to apply up to 250 kg N/ha of livestock manure rather than the standard 170 kg N/ha limit. Applying reported spreading rates and standard UK/NI dairy slurry N:P bounds (4.5:1 to 6.5:1) indicates roughly **1,547 tonnes/yr** of surplus manure nitrogen (**2,079 tonnes** in 2024, with a single-year dip in 2018 corresponding to the summer drought/fodder crisis) and **238–344 tonnes/yr** of surplus manure phosphorus applied to land (central estimate **281 tonnes/yr**; **320–462 tonnes** in 2024), representing land-applied manure surpluses rather than direct river export, across catchments where **44%–54%** of tested fields already register at Olsen P Index 3 or above.

---

## 4. Agricultural Subsidies and Statutory Enforcement

Public agricultural expenditure and statutory pollution enforcement around Lough Neagh were audited using official 2022–2025 CAP payment disclosures across the seven primary riparian postcode sectors (`BT45`, `BT71`, `BT41`, `BT29`, `BT67`, `BT28`, `BT26`). All individual beneficiary names and identifiers were stripped prior to analysis in accordance with UK GDPR principles.

- **Pillar 1 area-based direct payments:** **£137.65 million** over four years (**£34.41 million/yr**), averaging **£12,283 per recipient per year** across approximately 2,801 beneficiaries.
- **Pillar 2 agri-environment grants:** **£11.96 million** over four years (**£2.99 million/yr**).
- **Public-funding alignment gap (11.51 : 1):** While Pillar 1 payments are designed for farm income support and food security rather than environmental subsidies, the **11.51 : 1** ratio (£137.65M vs. £11.96M, excluding £754,686.41 in other CAP schemes in `BT71`) indicates that approximately 92% of combined Pillar 1 and Pillar 2 funding in riparian postcodes carries no binding phosphorus-reduction conditionality.

Enforcement statistics from NIEA and the Northern Ireland Audit Office (NIAO) show limited financial deterrence alongside this funding distribution:

- Between 2011 and 2024, NIEA confirmed **16,098** water pollution incidents across Northern Ireland, including **4,195 (26.1%)** attributed to agriculture, 2,230 to industry, and 1,724 to Northern Ireland Water.
- In its 2024 audit of **1,480** confirmed agricultural pollution incidents (2017–2021), the NIAO reported that **76.8%** resulted in no formal enforcement action.
- **273 cases (18.4%)** resulted in cross-compliance subsidy deductions averaging **£1,634** (roughly 13% of mean annual riparian Pillar 1 payments).
- **51 cases (3.4%)** proceeded to court prosecution, with fines averaging **£490.20**, an indicative order-of-magnitude benchmark equivalent to roughly 4% of mean annual riparian direct aid (comparing 2017–2021 NIAO fines against 2022–2025 CAP payments rather than a matched cohort). While NIEA operates an advice-and-guidance framework and faces criminal evidentiary standards in court, these figures are consistent with NIAO (2024) and OEP (2026) conclusions regarding weak deterrence.

---

## 5. Ecological Modifiers, Drinking Water, and Waterfowl Trends

Peer-reviewed studies and statutory audits published between 2024 and late 2026 provide additional context on ecological modifiers and downstream impacts:

- **Invasive Zebra Mussels and Underwater Light Penetration:** Filter feeding by _Dreissena polymorpha_ reduced suspended solids (empirical NIEA median falling to **4.5–6.0 mg/L** in 2020–2022 before rising to 19.0–25.5 mg/L during the 2023–2024 blooms), expanding euphotic light penetration from approximately 2.5 metres to **5.5–8.0 metres**. In a nutrient-enriched, shallow lake, deeper light penetration illuminates benthic sediments containing resting cyanobacterial cells and accelerates bloom onset when summer temperatures cross the thermal threshold.
- **Commercial Sand Dredging (April 2026 Sonar Survey):** Dredging extracts approximately **1.45 million tonnes/yr** of sand from Lough Neagh (~58× estimated fluvial sediment inflow of ~25,000 tonnes/yr). A multi-beam sonar study published in April 2026 (_Reid et al._) documented lakebed lowering of approximately **12 metres** in parts of the northwest basin, removing submerged macrophyte habitat and increasing physical substrate disturbance. Dredging does not introduce external phosphorus, but it acts as a physical modifier of lakebed stability.
- **Public Drinking Water Supply (2024–2025 DWI Audits, Published 2026):** Four primary water treatment works abstract roughly **407 MLD** in total (377 MLD combined listed nominal capacity), supplying approximately **40%** of Northern Ireland's public drinking water (**~770,000–785,000 resident-equivalents**; nominal distribution-zone sums overlap across blended networks). Following a **97.84%** trihalomethane (THM) compliance dip in 2023 and two September 2024 taste-and-odour events at Castor Bay and Moyola (overall 2024 compliance **99.88%**), granular activated carbon treatment upgrades supported **99.91%** compliance across more than 102,000 tests in the Drinking Water Inspectorate's 2025 annual report (published 2026), with no major algae-related tap-water failures despite recurring raw-water blooms.
- **Waterfowl Declines, Toxins, and Fish Kills:** A 2024 peer-reviewed study confirmed microcystins and enteric bacteria in summer bloom waters. Over 35 years (1990–2024), British Trust for Ornithology (BTO) WeBS counts show wintering diving ducks declined sharply (**−87.3%** overall: Pochard **−95.0%**, Goldeneye **−87.4%**, Tufted Duck **−76.4%**), consistent with benthic food-web degradation alongside milder European winters. DAERA's fish-kill register (2018–2025) additionally records **9,109 casualties** across 11 major documented basin events.

---

## 6. Modelled 50-Year Recovery Trajectories (2025–2075)

A coupled two-compartment ordinary differential equation (ODE) model integrated via adaptive Runge–Kutta (`scipy.integrate.solve_ivp`, RK45) was used to simulate Total Phosphorus exchange between the well-mixed water column (initialised at **140 µg/L**) and a **20,000-tonne** active mobile sediment pool over 2025–2075 against the statutory Water Framework Directive Good Ecological Status threshold (**≤ 35 µg/L**).

| Modelled Scenario (2025–2075)                               | Projected 2035 | Projected 2050 | Projected 2075 | Reaches ≤ 35 µg/L Target?               |
| :---------------------------------------------------------- | :------------: | :------------: | :------------: | :-------------------------------------- |
| **A. Business as Usual** (0% external load cut)             |   133.4 µg/L   |   125.8 µg/L   |   118.1 µg/L   | No — remains well above target          |
| **B. Modest External Cuts** (−15% external load)            |   120.5 µg/L   |   111.7 µg/L   |   102.9 µg/L   | No — remains well above target          |
| **C. Major External Cuts Only** (−40% external load)        |   99.0 µg/L    |   88.2 µg/L    |   77.5 µg/L    | No — internal sediment release persists |
| **D. Deep External Cuts (−65%) + 80% Sediment Suppression** |   38.6 µg/L    |   36.6 µg/L    |   34.3 µg/L    | **Yes — by 2066 (41 years)**            |

_(Sensitivity bounds: Across a 27-point physical sensitivity grid varying initial mobile sediment mass across {15,000, 20,000, 25,000} tonnes, settling velocity, and burial rate, external load reductions of −15%, −40%, or −65% alone fail to achieve ≤ 35 µg/L by 2075 in **0/27** parameter sets. Scenario D achieves ≤ 35 µg/L in **15/27** parameter sets, or **3/27** under 60% partial sediment capping. Because external load cuts are applied instantaneously at t = 0 without catchment soil-P drawdown lag, simulated recovery timelines represent optimistic lower bounds.)_

> **Policy Implementation Status (Late 2026):** In-lake chemical sediment capping remains logistically challenging and unproven at the scale of a 383 km² wind-mixed lake where routine wind speeds (> 5 m/s) resuspend bottom sediments. Sustained reductions in external catchment inputs—prioritising the River Blackwater, Ballinderry, and Upper Bann—therefore remain the primary operational lever.
>
> By late 2026, DAERA reported roughly **23 of 37** Action Plan actions delivered (compared with **5 of 37** categorised as both funded and statutory in the July 2024 baseline), including soil-testing support, slurry-processing initiatives, and expanded buoy monitoring. Following the stalled 2026–2029 review, DAERA closed its revised **Nutrients Action Programme (NAP) 2027–2030** consultation in September 2026, accompanied by September 2026 Office for Environmental Protection (OEP) statutory advice recommending enforceable nutrient limits and expanded compliance resourcing; binding new regulations and legislation for an independent Environmental Protection Agency remained pending enactment.

---

## 7. Reports, Preprint, and Reproducible Code

This plain-text summary accompanies three downloadable PDF documents and the complete reproducible repository:

- **Executive Briefing (PDF, 4 Pages):** Concise executive summary with four core figures and a summary of scenario-consistent management options (`Executive_Briefing_Lough_Neagh.pdf`).
- **Full Technical Report (PDF, 48 Pages):** Full equations, 35 verified output tables, econometric diagnostics, 27-point ODE sensitivity grid, and complete references (`Lough_Neagh_Technical_Report_v1.0.pdf`).
- **Research Preprint (PDF, 40 Pages):** Academic working preprint detailing the multi-source data architecture, statistical methods, and coupled dynamic modelling (`Lough_Neagh_Research_Preprint_v1.0.pdf`).
- **Code & Anonymised Public Data:** Deterministic Python scripts (`scripts/01`–`08`), `Makefile`, `pytest` verification suite, and derived tables in the public repository.

---

**Lough Neagh Public Data Synthesis (Working Preprint v1.0, January 2027)**  
**Author:** Dr Dermot Kerr  
**Disclaimer:** Published independently in a personal capacity; all views, code, and analyses are the author's own.  
**Privacy & Licensing:** All individual beneficiary names and personal identifiers were removed from agricultural subsidy records in compliance with UK GDPR. Code is licensed under the MIT License; text, figures, and PDFs are licensed under CC BY 4.0. Underlying public-sector datasets retain their original Open Government Licence (OGL v3.0) and ODbL terms.
