# Data Sources, Licences & Provenance (`DATA_LICENCES.md`)

This repository combines **16 official public data domains** covering the Lough Neagh catchment (1970–September 2026). All software code is released under the [MIT License](LICENSE), and all original report text, figures, and web pages are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Underlying third-party public datasets retain their original statutory or open licences as detailed below.

---

## 1. Included Public Datasets & Licences

| Domain Directory (`data/raw/`) | Custodian / Source | Licence / Terms | Notes & Privacy Hygiene |
|---|---|---|---|
| `tributary_chemistry_historical/` | DAERA / NIEA (OpenDataNI) | **Open Government Licence v3.0 (OGL v3.0)** | 6-tributary discrete water chemistry (`lough_neagh_6_major_tributaries_chemistry_1990_2024.csv`, 1990–2024). |
| `river_flows/` | UKCEH National River Flow Archive (NRFA) / DfI Rivers | **OGL v3.0 / NRFA Open Data Terms** | Daily mean gauged flows for NRFA Stations `203010`, `203011`, `203012`, `203017`, `203018`, `203020`, `203040`, `203097`. |
| `meteorology_drivers/` | UK Met Office / ECMWF ERA5 / Open-Meteo | **OGL v3.0 / CC BY 4.0** | Daily climate drivers for Aldergrove (`54.664°N, 6.224°W`, 1990–2026). |
| `chemistry_and_probes/` | DAERA / AFBI Limnology | **OGL v3.0** | Probe metadata, data dictionary, and shore fluoroprobe/chemistry summaries (daily buoy aggregates stored in `tables/crisis_timeline_daily_2021_2026.csv`). |
| `ecn_limnology_baseline/` | UK Environmental Change Network (ECN) / NIEA | **OGL v3.0** | In-lough station chemistry (1990–2024) and ECN Site L16 baseline archives. |
| `satellite_blooms/` | European Union Copernicus Sentinel-2 MSI (CDSE) | **Copernicus Open Access** | 6 cloud-free summer NDVI GeoTIFFs (2021–2026, 460 KB each) and cross-validation summaries. |
| `spatial_catchment/` | DAERA / NIEA (OpenDataNI) & OpenStreetMap contributors | **OGL v3.0** (LMA, lakes, WFD rivers) & **ODbL 1.0** (OSM named rivers) | Irish Grid (`EPSG:29902`) catchment boundaries, lakes, and river vectors. Contains © OpenStreetMap contributors data licensed under ODbL. |
| `planning_records/` | Local Councils / NI Planning Portal | **OGL v3.0** | 442 geocoded statutory planning register entries (2016–2024); contains zero applicant names, phone numbers, or emails. |
| `agriculture_pressures/` | DAERA / DEFRA | **OGL v3.0** | Agricultural Census ODS tables (1847–2024), NAP derogation registers (2011–2024), and **anonymised** 2022–2025 CAP payment records (`BeneficiaryName_F201` and `BeneficiaryCode` stripped for UK GDPR compliance). |
| `discharges_and_consents/` | NI Water & NIEA (OpenDataNI) | **OGL v3.0** | Modelled Combined Sewer Overflow (CSO) register (853 sites) and NIEA 1 km confirmed water pollution incident grids (2011–2024). |
| `drinking_water_impacts/` | NI Drinking Water Inspectorate (DWI) | **OGL v3.0** | WTW operational compliance summaries and tracked 2018–2025 DWI annual headline compliance CSV (`dwi_annual_headline_compliance_2018_2025.csv`). |
| `soil_nutrient_saturation/` | AFBI / DAERA Soil Nutrient Health Scheme (SNHS) | **OGL v3.0** | Sub-basin aggregated Olsen P Index distributions (no field-level or farm-identifying data). |
| `biodiversity_and_fish_kills/` | DAERA Inland Fisheries & published BTO WeBS alert summaries | **OGL v3.0** (DAERA fish kills) / **Public Benchmark Citation** (WeBS) | `bto_webs_waterbird_trends.csv` is a summary anchor table reconstructed strictly from publicly published BTO WeBS 1990 peak and 2023/24 alert benchmarks; raw licensed BTO annual counts are **not** redistributed. |
| `land_and_extraction/` | DfI / Planning Appeals Commission (PAC) | **OGL v3.0** | Public sand-extraction parameters derived from PAC 2017/C004 and DfI LA03/2017/0310/F. |
| `assembly_oversight/` | NI Assembly (Hansard / AQWs) | **Open Northern Ireland Assembly Licence** | Public Assembly Written Questions and debate theme summaries. |
| `policy_and_audit_reports/` | NIAO / DAERA / OEP | **OGL v3.0** | Structured CSV summaries of the DAERA 37-Point Action Plan (July 2024 baseline) and *Going for Growth* targets. |

---

## 2. Excluded Files (Not Committed to Git) & Fetch Instructions

To respect GitHub's 100 MB file-size limit, third-party copyright, and repository hygiene, the following bulk or third-party files are excluded via `.gitignore` (all derived outputs from them are committed in `tables/` and `data/processed/`):

1. **Oversized OpenDataNI SciMAP GIS Layers (>100 MB each, 3.6 GB total):**
   - `data/raw/spatial_catchment/lough_neagh_network_contribution1.{geojson,csv}` (560 MB / 124 MB)
   - `data/raw/spatial_catchment/river_blackwater_network_contribution1.{geojson,csv}` (1.8 GB / 231 MB)
   - `data/raw/spatial_catchment/upper_bann_network_contribution1.{geojson,csv}` (568 MB / 127 MB)
   - *How to fetch (only needed to re-run `scripts/02_spatial_permutation_test.py` from raw polygons):* Download the DAERA/NIEA *SciMAP Network Contribution* layers for Lough Neagh, River Blackwater, and Upper Bann from [OpenDataNI](https://www.opendatani.gov.uk/) into `data/raw/spatial_catchment/`.
2. **Third-Party Statutory & Corporate PDF Reports (`data/raw/**/*.pdf`, `*.zip`):**
   - Includes published NIAO, DAERA, DWI, PAC, NAP, and Companies House (Shaftesbury Estate) PDF reports (~105 MB). None are read by any Python script; full bibliographic references are provided in the Technical Report and Research Preprint PDFs.
3. **Unreferenced Bulk Raw CSV Dumps (>10 MB each):**
   - `data/raw/chemistry_and_probes/probe_*_metrics.csv` (9 raw 15-minute probe dumps, ~145 MB; daily aggregates used by the pipeline are committed in `tables/crisis_timeline_daily_2021_2026.csv`). Available from the [DAERA Lough Neagh Water Quality Data Viewer](https://www.daera-ni.gov.uk/).
   - `data/raw/tributary_chemistry_historical/daera_river_chemistry_*.csv` (8 NI-wide single-parameter dumps, ~167 MB; the paired 6-tributary dataset `lough_neagh_6_major_tributaries_chemistry_1990_2024.csv` IS included). Available from [OpenDataNI](https://www.opendatani.gov.uk/).
   - `data/raw/spatial_catchment/surface_water_bodies_status0151.geojson` (28.2 MB, unreferenced by scripts).

---

## 3. UK GDPR & Personal Data Statement

- **CAP Subsidies:** All personal sole-trader beneficiary names (`BeneficiaryName_F201`) and identifier codes (`BeneficiaryCode`) were stripped prior to archiving; `tests/test_data_integrity.py::test_subsidy_microdata_anonymised` enforces their permanent absence.
- **Planning Register:** Contains statutory public council planning application coordinates (`Easting`/`Northing`), `Site_Location`, `Proposal_Description`, categories, and decision statuses only; zero applicant names, phone numbers, or email addresses are present.
- **Binary Metadata Hygiene:** `scripts/08_strip_metadata.py` removes all local paths, timestamps, compiler/software tags, XMP streams, and PNG textual chunks from all published PDFs and figures.

---

## 4. Attribution Notice

Contains public sector information licensed under the **Open Government Licence v3.0** (Crown Copyright / DAERA / NIEA / DfI / NI Water / NIAO / DWI / UKCEH NRFA). River network map features include data from **© OpenStreetMap contributors**, available under the **Open Database License (ODbL 1.0)**. Satellite imagery contains modified **Copernicus Sentinel data (2021–2026)**.
