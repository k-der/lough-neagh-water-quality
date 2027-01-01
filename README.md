# Lough Neagh Water Quality (1990–2026): A Synthesis of Public Environmental Data

**Working Preprint (Version 1.0, January 2027)**  
**Author:** Dr Dermot Kerr ([ORCID: 0000-0002-5077-0658](https://orcid.org/0000-0002-5077-0658))  
_Published independently in a personal capacity; all views, code, and analyses are the author's own._

[![Preprint DOI](https://img.shields.io/badge/Preprint%20DOI-10.5281%2Fzenodo.25868893-0e3446.svg)](https://doi.org/10.5281/zenodo.25868893)
[![Code & Data DOI](https://img.shields.io/badge/Code%20%26%20Data%20DOI-10.5281%2Fzenodo.25842700-17696d.svg)](https://doi.org/10.5281/zenodo.25842700)
[![Web Page](https://img.shields.io/badge/GitHub%20Pages-Live%20Summary-17696d.svg)](https://k-der.github.io/lough-neagh-water-quality/)
[![CI](https://github.com/k-der/lough-neagh-water-quality/actions/workflows/ci.yml/badge.svg)](https://github.com/k-der/lough-neagh-water-quality/actions/workflows/ci.yml)
[![License: CC BY 4.0](https://img.shields.io/badge/Text%20License-CC%20BY%204.0-lightgrey.svg)](LICENSE-CONTENT.md)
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

Every summer from 2023 through 2026, Lough Neagh, the largest freshwater lake in the UK and Ireland ($383\text{ km}^2$) and the source of approximately 40% of Northern Ireland's public drinking water (~770,000–785,000 resident-equivalents; ~407 MLD total abstraction across four primary works totalling 377 MLD nominal capacity), turned thick green with toxic cyanobacterial blooms.

To separate evidence from speculation, this project integrates **16 official public data domains** spanning 35 years of discrete river water chemistry (1990–2024), daily NRFA river flow gauges, DAERA agricultural censuses (1990–2024), anonymised CAP subsidy records (2022–2025), statutory planning logs (2016–2024), NIEA pollution records (2011–2024), NI Water storm overflow logs, late 2024–2026 automated lake buoy telemetry, Copernicus Sentinel-2 satellite imagery (2021–2026), and 2024–2026 statutory audits.

## Choose Your Version

| Document | Focus | Length | File |
| :--- | :--- | :--- | :--- |
| **1. Public Web Page (GitHub Pages)** | Interactive overview with key figures and downloads | 5-min read | [k-der.github.io/lough-neagh-water-quality](https://k-der.github.io/lough-neagh-water-quality/) |
| **2. Executive Briefing** | High-level summary of findings and recovery timelines | 4 pages (PDF) | `outputs/Executive_Briefing_Lough_Neagh.pdf` |
| **3. Full Technical Report (v1.0)** | Complete methodology, data audit, and analytical diagnostics | 48 pages (PDF) | `outputs/Lough_Neagh_Technical_Report_v1.0.pdf` |
| **4. Academic Research Preprint (v1.0)** | Formal manuscript structured for peer review ([DOI: 10.5281/zenodo.25868893](https://doi.org/10.5281/zenodo.25868893)) | 40 pages (PDF) | `outputs/Lough_Neagh_Research_Preprint_v1.0.pdf` |

---

## Six Main Findings at a Glance

1. **One river brings nearly half of monitored dissolved phosphorus:**  
   Matching 35 years of river chemistry (1990–2024; 4,330 paired samples) with daily NRFA flow gauges shows the **River Blackwater delivers 48.9%** of monitored dissolved phosphorus (**94.8 t/yr** FWMC SRP; stratified Beale check **192.9 t/yr** vs. **193.9 t/yr** FWMC basin total, agreeing within 0.56%) and **226.8 t/yr** of storm-integrated Total Phosphorus out of a **480.7 t/yr** monitored six-river storm TP baseline. Three rivers, the Blackwater, Ballinderry (14.3%), and Upper Bann (11.4%), deliver **74.6%** of monitored SRP. Separately, NI Water's register lists 853 storm overflows (**325 modelled** discharging **3.76 million m³/yr**, mean **11,574 m³/yr** per modelled CSO; **528** or 61.9% unmodelled).
2. **Rivers were improving until 2013—then reversed across all six basins:**  
   Controlling for annual river discharge ($\ln Q_t$) and antecedent precipitation ($\text{API}_t$), weather-adjusted river SRP fell by **−3.78%/yr** before 2013, then reversed by **$\delta_2 = +0.0682/\text{yr}$** (_p_ = 0.0012; multivariate Chow $F(4,27) = 5.88$, _p_ = 0.0016) to a net rise of **+3.04%/yr** across the 2013–2015 intensification regime (_Going for Growth_ alongside 2015 EU milk quota abolition). Running the same flow-adjusted model per tributary shows **all six rivers reversed sign** (four at _p_ < 0.01).
3. **Ubiquitous hydrological connectivity across rural land:**  
   Among decided intensive farm planning applications (2016–2024), **94.8%** were approved (164 approved, 9 refused). Official SciMAP runoff maps show **93.49%** of mapped sites lie within 250 m (**100%** within 500 m) of top-decile runoff pathways, matching the terrestrial land-masked null baseline (**94.22%**; _p_ = 0.74). Restricting strictly to approved non-biogas livestock/slurry applications preserves this connectivity (**91.67%–92.45%** within 250 m; **100%** within 500 m).
4. **Public-funding alignment gap (11.51 : 1) alongside weak statutory deterrence:**  
   Across seven anonymised riparian postcode sectors (2022–2025), Pillar 1 area-based farm income aid totalled **£137.65M** (£34.41M/yr; avg. £12,283/beneficiary/yr) versus **£11.96M** (£2.99M/yr) for Pillar 2 agri-environment grants (**11.51 : 1** ratio; excluding £754,686.41 in `BT71` other CAP schemes). Across 1,480 NIAO-audited farm spills (2017–2021), **76.8%** drew no formal action, cross-compliance deductions averaged **£1,634**, and just **51 cases (3.4%)** reached court with fines averaging **£490.20** (an indicative order-of-magnitude benchmark of ~4% of mean annual riparian direct aid).
5. **Optical clarity, thermal activation (`Late 2024–2026` buoys), dredging, and cross-border scope:**  
   Invasive zebra mussels cleared suspended silt (empirical NIEA median dropping to 4.5–6.0 mg/L in 2020–2022), expanding underwater light penetration past **5.5 m**. Automated buoy telemetry (**Late 2024–2026**, applied diagnostically to 2023 thermal forcing) identifies a non-linear cyanobacterial activation inflection near **14.45°C** (90th-percentile upper envelope $R^2 = 0.835$). While 74.6% of the Blackwater basin lies in Northern Ireland, Republic of Ireland records (EPA Ireland / Monaghan County Council) were not ingested in this NI-only archive.
6. **Multi-decadal recovery lag robust across a 27-point ODE sensitivity grid:**  
   Using `scipy.integrate.solve_ivp` (RK45) across 27 physical parameter sets ($M_s(0) \in \{15\text{k}, 20\text{k}, 25\text{k}\}$ t, $v_s \in [6.5, 10.5]$, $k_{\text{burial}} \in [0.011, 0.025]$), cutting external loads by −15%, −40%, or even −65% alone fails to reach the **35 µg L⁻¹** WFD target by 2075 (**0/27** sets). Reaching **≤ 35 µg L⁻¹** by **2066 (41 yrs)** requires combining −65% external cuts with 80% sediment release suppression (**15/27** sets; **3/27** at 60% partial capping), and because external cuts are modelled instantaneously (omitting soil-P drawdown lag), simulated timelines are optimistic lower bounds. By late 2026, DAERA reported ~23/37 Action Plan actions delivered, while binding **NAP 2027–2030** regulations (consultation closed September 2026, with September 2026 OEP advice) remained pending enactment.

---

## Repository Structure & Reproducibility

```text
github_release/
├── docs/              # GitHub Pages site (Settings -> Pages -> main / docs)
├── outputs/           # Final metadata-stripped PDFs & accessible Markdown summary
├── figures/           # Metadata-stripped vector PDFs & 300 DPI PNG charts
├── tables/            # 35 verified CSV/JSON diagnostic & model output tables
├── scripts/           # Numbered reproducible Python pipelines (01–08)
├── src/               # Reusable hydrological, econometric, and ODE utilities
├── data/
│   ├── raw/           # Public, anonymised OGL v3.0 / ODbL datasets (16 domains)
│   └── processed/     # Synchronised mirror of tables/
├── tests/             # Automated pytest verification suite (18 tests)
├── Makefile           # Orchestrated pipeline (make data/models/figures/pages/strip-meta/test)
├── DATA_LICENCES.md   # Full dataset licence matrix, GDPR statement & fetch guide
├── CITATION.cff       # GitHub / arXiv citation metadata
├── LICENSE            # MIT license (software code)
├── LICENSE-CONTENT.md # CC BY 4.0 license (text, figures, PDFs, derived tables)
├── requirements.txt   # Pinned Python dependencies
└── environment.yml    # Conda environment specification
```

### Reproducing the Analysis

```bash
pip install -r requirements.txt
make data        # Script 01: River mass balances, C-Q diagnostics & 10k bootstrap
make figures     # Scripts 06 & 07: Regenerate all publication figures
make pages       # Sync figures and pre-compiled PDFs into docs/
make strip-meta  # Strip binary metadata and verify OPSEC/GDPR hygiene
make test        # Run all 18 pytest integrity & numerical checks
```

> **Re-running `scripts/02_spatial_permutation_test.py` (`make all`):** Six raw OpenDataNI SciMAP GIS layers (`data/raw/spatial_catchment/*_network_contribution1.{geojson,csv}`, 124 MB–1.8 GB each) exceed GitHub's 100 MB file limit and are excluded via `.gitignore` (all derived spatial tables are committed in `tables/` and `data/processed/`). See [`DATA_LICENCES.md`](DATA_LICENCES.md) for download instructions if re-running Script 02 from raw geometries. Scripts `01`, `03`, `04`, `05`, `06`, `07`, `08`, and `pytest` all run directly out of the box. Final compiled PDFs are distributed directly in `outputs/` and `docs/downloads/`.
>
> **Output Table Alias:** `tables/lake_recovery_scenarios_simulated.csv` is an identical compatibility alias of `tables/polymictic_ode_recovery_trajectories.csv` generated by `scripts/05_polymictic_ode_model.py`.

---

## Privacy, Metadata Hygiene & Licences

- **UK GDPR Compliance:** All personal beneficiary names and farm ID codes were stripped from CAP subsidy records; statutory planning records contain zero applicant names, phone numbers, or email addresses.
- **Metadata Stripping:** `scripts/08_strip_metadata.py` strips local paths, timestamps, compiler/tool identifiers, XMP streams, and PNG textual chunks from all PDFs and figures.
- **Licences:** Code under [MIT License](LICENSE); text, figures, and PDFs under [CC BY 4.0](LICENSE-CONTENT.md); third-party datasets under OGL v3.0 / ODbL 1.0 / Copernicus Open Access (see [`DATA_LICENCES.md`](DATA_LICENCES.md)).
