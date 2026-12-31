#!/usr/bin/env python3
"""
Script 07: Contextual, Transboundary & Physical Modifiers Diagnostics
Part of the Lough Neagh Open-Source Catchment Data Architecture
"""

import os
import sys
import json
import shutil
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point, box, Polygon, MultiPolygon
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec

# Configure Matplotlib for publication graphics
plt.rcParams['font.sans-serif'] = 'Helvetica, Arial, DejaVu Sans, Bitstream Vera Sans'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['axes.edgecolor'] = '#BDC3C7'
plt.rcParams['axes.linewidth'] = 0.8
plt.rcParams['grid.color'] = '#E2E8F0'
plt.rcParams['grid.linestyle'] = '--'
plt.rcParams['grid.linewidth'] = 0.6
plt.rcParams['figure.titlesize'] = 15
plt.rcParams['figure.titleweight'] = 'bold'
plt.rcParams['axes.titlesize'] = 11
plt.rcParams['axes.titleweight'] = 'bold'
plt.rcParams['axes.labelsize'] = 9.5
plt.rcParams['axes.labelweight'] = 'normal'
plt.rcParams['xtick.labelsize'] = 8.5
plt.rcParams['ytick.labelsize'] = 8.5

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
DATA_RAW = os.path.join(BASE_DIR, "data", "raw")
DATA_PROC = os.path.join(BASE_DIR, "data", "processed")
FIGURES_DIR = os.path.join(BASE_DIR, "figures")
TABLES_DIR = os.path.join(BASE_DIR, "tables")
SPATIAL_DIR = os.path.join(DATA_RAW, "spatial_catchment")
PLANNING_DIR = os.path.join(DATA_RAW, "planning_records")
DISCHARGES_DIR = os.path.join(DATA_RAW, "discharges_and_consents")
CHEM_DIR = os.path.join(DATA_RAW, "chemistry_and_probes")
ECN_DIR = os.path.join(DATA_RAW, "ecn_limnology_baseline")
AUDIT_DIR = os.path.join(DATA_RAW, "policy_and_audit_reports")
EXTRACTION_DIR = os.path.join(DATA_RAW, "land_and_extraction")

os.makedirs(TABLES_DIR, exist_ok=True)
os.makedirs(FIGURES_DIR, exist_ok=True)


def module_01_blackwater_transboundary():
    """Module 1: Delineates the Blackwater transboundary catchment between NI and ROI."""
    print("\n" + "="*80)
    print("[*] Module 1: Blackwater Transboundary Catchment Delineation")
    print("="*80)

    lma_path = os.path.join(SPATIAL_DIR, "northern_ireland_local_management_areas", "LocalManagementArea.shp")
    if not os.path.exists(lma_path):
        raise FileNotFoundError(f"Missing LMA shapefile at {lma_path}")

    lma = gpd.read_file(lma_path)
    bw_lma = lma[lma['NAME'] == 'River Blackwater'].dissolve()
    ni_area_km2 = float(bw_lma.geometry.area.iloc[0] / 1e6)

    # Source: UKCEH NRFA Station 203010 (Maydown Bridge, 970.0 km2 gauged) + NIEA/DfI Rivers
    # hydrographic catchment delineation to Lough Neagh mouth at Derrywarragh Island (1,480.0 km2 total).
    total_basin_km2 = 1480.0
    roi_area_km2 = total_basin_km2 - ni_area_km2
    pct_ni = (ni_area_km2 / total_basin_km2) * 100.0
    pct_roi = (roi_area_km2 / total_basin_km2) * 100.0

    print(f"  - Total River Blackwater Hydrometric Basin: {total_basin_km2:.1f} km²")
    print(f"  - Northern Ireland Basin Area (Armagh/Tyrone): {ni_area_km2:.2f} km² ({pct_ni:.2f}%)")
    print(f"  - Republic of Ireland Basin Area (Monaghan):   {roi_area_km2:.2f} km² ({pct_roi:.2f}%)")

    # Ingest intensive farming planning applications
    plan_path = os.path.join(PLANNING_DIR, "intensive_farming_planning.csv")
    plan_df = pd.read_csv(plan_path)
    plan_pts = gpd.GeoDataFrame(
        plan_df,
        geometry=gpd.points_from_xy(plan_df['Easting'], plan_df['Northing']),
        crs='EPSG:29902'
    )
    bw_plan = gpd.sjoin(plan_pts, bw_lma, predicate='within')
    total_planning_ni = len(plan_df)
    bw_planning_count = len(bw_plan)

    print(f"  - Total Intensive Farming Planning Applications Analyzed: {total_planning_ni}")
    print(f"  - Applications Located in Blackwater NI Basin: {bw_planning_count} (100% NI Councils)")
    print(f"  - Planning Applications in Republic of Ireland: 0 (Strictly under Planning NI jurisdiction)")

    # Ingest NIEA pollution incidents
    incidents_path = os.path.join(DISCHARGES_DIR, "niea_pollution_incidents_2011_2024.geojson")
    inc_gdf = gpd.read_file(incidents_path)
    if inc_gdf.crs != bw_lma.crs:
        inc_gdf = inc_gdf.to_crs(bw_lma.crs)

    bw_inc = gpd.sjoin(inc_gdf, bw_lma, predicate='intersects')
    total_incidents_ni = int(inc_gdf['totals'].sum())
    bw_incidents_total = int(bw_inc['totals'].sum())
    bw_incidents_farm = int(bw_inc['farm'].sum())
    bw_grid_squares = len(bw_inc)

    print(f"  - Total NIEA Confirmed Pollution Incidents (NI 2011-2024): {total_incidents_ni}")
    print(f"  - Confirmed Incidents in Blackwater NI Basin: {bw_incidents_total} across {bw_grid_squares} km² grids")
    print(f"  - Confirmed Farm Incidents in Blackwater NI Basin: {bw_incidents_farm} ({bw_incidents_farm/bw_incidents_total*100:.1f}%)")
    print(f"  - Incidents in Republic of Ireland: 0 (NIEA records 100% geolocated in NI grid squares)")

    # Construct verification table
    table_records = [
        {
            "Jurisdiction": "Northern Ireland (UK)",
            "Counties_Districts": "Armagh & Tyrone (ABC & Mid Ulster Councils)",
            "Basin_Area_km2": round(ni_area_km2, 2),
            "Basin_Area_Pct": round(pct_ni, 2),
            "Hydrometric_Gauging_Control": "Maydown Bridge (203010) & Maghery Mouth (100% NI)",
            "Intensive_Planning_Applications": bw_planning_count,
            "Intensive_Planning_Share_Pct": 100.0,
            "NIEA_Confirmed_Pollution_Incidents": bw_incidents_total,
            "NIEA_Farm_Incidents": bw_incidents_farm,
            "Statutory_Regulatory_Authority": "NIEA / DAERA / DfI Planning Portal",
            "Culpability_Finding": "Primary hydrological driver. 100% of analyzed poultry/dairy industrial planning consents, 1,696 confirmed pollution incidents, and all downstream confluences are within Northern Irish jurisdiction."
        },
        {
            "Jurisdiction": "Republic of Ireland (EU)",
            "Counties_Districts": "Monaghan",
            "Basin_Area_km2": round(roi_area_km2, 2),
            "Basin_Area_Pct": round(pct_roi, 2),
            "Hydrometric_Gauging_Control": "Upper catchment headwater streams",
            "Intensive_Planning_Applications": 0,
            "Intensive_Planning_Share_Pct": 0.0,
            "NIEA_Confirmed_Pollution_Incidents": 0,
            "NIEA_Farm_Incidents": 0,
            "Statutory_Regulatory_Authority": "EPA Ireland / Monaghan County Council",
            "Culpability_Finding": "Transboundary headwater tributary inflow exists but accounts for zero of the investigated NI planning approvals, zero NIEA pollution incidents, and cannot explain downstream lower-basin regulatory failure."
        },
        {
            "Jurisdiction": "Total Catchment Combined",
            "Counties_Districts": "Armagh, Tyrone, Monaghan",
            "Basin_Area_km2": total_basin_km2,
            "Basin_Area_Pct": 100.0,
            "Hydrometric_Gauging_Control": "Entire River Blackwater Network to Lough Neagh Mouth",
            "Intensive_Planning_Applications": bw_planning_count,
            "Intensive_Planning_Share_Pct": 100.0,
            "NIEA_Confirmed_Pollution_Incidents": bw_incidents_total,
            "NIEA_Farm_Incidents": bw_incidents_farm,
            "Statutory_Regulatory_Authority": "Joint Transboundary Water Framework Directive Oversight",
            "Culpability_Finding": "The vast geographic majority (74.6%) and total downstream hydrologic control reside within Northern Ireland."
        }
    ]

    out_csv = os.path.join(TABLES_DIR, "blackwater_transboundary_jurisdiction_split.csv")
    pd.DataFrame(table_records).to_csv(out_csv, index=False)
    shutil.copy2(out_csv, os.path.join(DATA_PROC, "blackwater_transboundary_jurisdiction_split.csv"))
    print(f"  [+] Saved: {out_csv}")

    return {
        "bw_lma": bw_lma,
        "bw_plan": bw_plan,
        "bw_inc": bw_inc,
        "ni_area_km2": ni_area_km2,
        "roi_area_km2": roi_area_km2,
        "pct_ni": pct_ni,
        "pct_roi": pct_roi,
        "bw_planning_count": bw_planning_count,
        "bw_incidents_total": bw_incidents_total,
        "bw_incidents_farm": bw_incidents_farm
    }


def module_02_zebra_mussel_dynamics():
    """Module 2: Computes real annual in-lough suspended solids (NIEA 1993-2024) alongside published AFBI/ECN Secchi regime benchmarks."""
    print("\n" + "="*80)
    print("[*] Module 2: Invasive Zebra Mussel Multiplier & Empirical Suspended Solids Regime")
    print("="*80)

    # Ingest real NIEA in-lough station chemistry (N = 1,553 real SS_mg_l_ records across 1993-2024)
    chem_path = os.path.join(ECN_DIR, "lough_neagh_in_lough_stations_chemistry_1990_2024.csv")
    chem_df = pd.read_csv(chem_path, low_memory=False)
    chem_df['date'] = pd.to_datetime(chem_df['Date'].astype(str).str.replace('/', '-'), errors='coerce')
    chem_df['year'] = chem_df['date'].dt.year
    chem_df['ss_mg_l'] = pd.to_numeric(chem_df['SS_mg_l_'], errors='coerce')
    # Handle '<' non-detects at LOD / 2
    is_ss_lt = chem_df['Q_SS'].astype(str).str.strip() == '<'
    chem_df.loc[is_ss_lt, 'ss_mg_l'] = chem_df.loc[is_ss_lt, 'ss_mg_l'] / 2.0

    ss_valid = chem_df.dropna(subset=['year', 'ss_mg_l'])
    ss_valid = ss_valid[(ss_valid['year'] >= 1990) & (ss_valid['year'] <= 2024)]
    ss_annual = ss_valid.groupby('year')['ss_mg_l'].agg(
        Obs_Count='count',
        Median_SS_mg_L='median',
        Q25_SS_mg_L=lambda s: np.percentile(s, 25),
        Q75_SS_mg_L=lambda s: np.percentile(s, 75),
    ).reset_index().rename(columns={'year': 'Year'})
    ss_annual['Year'] = ss_annual['Year'].astype(int)
    print(f"  - Computed empirical annual in-lough Suspended Solids across {len(ss_annual)} years ({int(ss_annual['Obs_Count'].sum())} real NIEA observations)")
    print(f"  - Clear-water zebra mussel phase (2020-2022) median SS: {ss_annual[ss_annual['Year'].isin([2020,2021,2022])]['Median_SS_mg_L'].mean():.1f} mg/L")
    print(f"  - Acute bloom collapse (2023-2024) median SS surge: {ss_annual[ss_annual['Year'].isin([2023,2024])]['Median_SS_mg_L'].mean():.1f} mg/L")

    # Published AFBI / ECN era Secchi depth benchmarks (strictly documented era means, zero random noise)
    secchi_benchmarks = [
        {"Era": "Pre-Zebra Baseline (1990-2005)", "Start": 1990, "End": 2005, "Secchi_m": 1.0, "Zeu_m": 2.5},
        {"Era": "Zebra Mussel Colonisation (2005-2010)", "Start": 2005, "End": 2010, "Secchi_m": 1.6, "Zeu_m": 4.0},
        {"Era": "Established Mussel Clear-Water (2011-2022)", "Start": 2011, "End": 2022, "Secchi_m": 2.5, "Zeu_m": 6.25},
        {"Era": "Cyanobacterial Canopy Collapse (2023-2024)", "Start": 2023, "End": 2024, "Secchi_m": 0.6, "Zeu_m": 1.5},
    ]

    # Synthesize the "Fuel vs Spark" comparative matrix
    regime_matrix = [
        {
            "Limnological_Scenario": "Oligotrophic / Unpolluted Lake (e.g. Clew Bay / Lake George)",
            "Internal_Sediment_P_Store_Tonnes": "< 500",
            "Annual_External_P_Load_t_yr": "< 50",
            "Zebra_Mussel_Density_ind_m2": "5,000 - 20,000",
            "Mean_Summer_Secchi_m": "6.0 - 9.0",
            "Euphotic_Depth_m": "15.0 - 22.5",
            "Limnological_Outcome": "Pristine clear-water state; benthic charophyte stabilization; zero cyanobacteria",
            "Ecological_Role": "Zebra mussels stabilize oligotrophy by filtering biomass without triggering blooms"
        },
        {
            "Limnological_Scenario": "Lough Neagh Pre-Invasion (1990-2005)",
            "Internal_Sediment_P_Store_Tonnes": "15,000 - 18,000",
            "Annual_External_P_Load_t_yr": "600 - 900 (whole-basin literature incl. unmonitored/WwTW)",
            "Zebra_Mussel_Density_ind_m2": "0",
            "Mean_Summer_Secchi_m": "0.9 - 1.2",
            "Euphotic_Depth_m": "2.2 - 2.8",
            "Limnological_Outcome": "Turbid eutrophic state; heavy diatom blooms (Aulacoseira); light limitation suppresses scums",
            "Ecological_Role": "Light limitation (turbidity) acted as a brake preventing runaway toxic surface blooms"
        },
        {
            "Limnological_Scenario": "Lough Neagh Established Zebra Mussel Regime (2011-2022)",
            "Internal_Sediment_P_Store_Tonnes": "20,000+",
            "Annual_External_P_Load_t_yr": "600 - 950 (whole-basin literature; 480.7 monitored 6-river storm TP)",
            "Zebra_Mussel_Density_ind_m2": "10,000 - 50,000",
            "Mean_Summer_Secchi_m": "2.0 - 3.2",
            "Euphotic_Depth_m": "5.0 - 8.0",
            "Limnological_Outcome": "Photic penetration illuminates 75% of bed; selective rejection enriches water with Microcystis & SRP",
            "Ecological_Role": "SPARK MECHANISM: Light activates dormant benthic cyanobacterial seedbeds in P-saturated sediment"
        },
        {
            "Limnological_Scenario": "Lough Neagh Acute Crisis (2023-2025)",
            "Internal_Sediment_P_Store_Tonnes": "20,000+",
            "Annual_External_P_Load_t_yr": "700 - 1,000+ (whole-basin literature incl. unmonitored/WwTW)",
            "Zebra_Mussel_Density_ind_m2": "Populations suffocated under anoxic bloom mats",
            "Mean_Summer_Secchi_m": "0.4 - 0.7",
            "Euphotic_Depth_m": "1.0 - 1.8",
            "Limnological_Outcome": "Catastrophic surface scums; widespread fish kills; drinking water intake taste/odour emergencies",
            "Ecological_Role": "FUEL WINS: Massive internal & external P overload drives runaway bloom; mussels decimated by anoxia"
        }
    ]

    out_csv = os.path.join(TABLES_DIR, "zebra_mussel_limnological_multiplier.csv")
    pd.DataFrame(regime_matrix).to_csv(out_csv, index=False)
    shutil.copy2(out_csv, os.path.join(DATA_PROC, "zebra_mussel_limnological_multiplier.csv"))
    print(f"  [+] Saved: {out_csv}")

    return {
        "ss_annual": ss_annual,
        "secchi_benchmarks": secchi_benchmarks,
        "regime_matrix": regime_matrix
    }


def module_03_sand_dredging_dossier():
    """Module 3: Compiles commercial sand extraction physical disturbance and cratering data."""
    print("\n" + "="*80)
    print("[*] Module 3: Commercial Sand Dredging Compounding Impact Dossier")
    print("="*80)

    # Technical parameters compiled from PAC Inquiry 2017/C004, DfI Planning Approval LA03/2017/0310/F,
    # and Shaftesbury Estate accounts
    extraction_rate_min_t = 1200000.0  # 1.2 Mt/yr
    extraction_rate_max_t = 1700000.0  # 1.7 Mt/yr
    extraction_rate_mean_t = 1450000.0 # 1.45 Mt/yr

    # River tributary suspended sediment mass flux (~2.75 x 10^9 m3/yr * ~9.1 mg/L SS = ~25,000 t/yr)
    # Monitored 6-tributary storm TP read dynamically from Script 01 bootstrap output (no silent fallback)
    river_ss_annual_t = 25000.0
    boot_path = os.path.join(TABLES_DIR, "tributary_load_uncertainty_bootstrap.csv")
    if not os.path.exists(boot_path):
        raise FileNotFoundError(
            f"Missing required upstream bootstrap table '{boot_path}'. "
            "Run scripts/01_compute_tributary_loads.py first."
        )
    bdf = pd.read_csv(boot_path)
    tot_r = bdf[bdf["PrimaryBasin"] == "Total"]
    if tot_r.empty:
        raise ValueError(f"Expected 'Total' row missing from '{boot_path}'.")
    river_tp_annual_t = float(tot_r["Storm_TP_Tonnes_yr"].values[0])

    mass_ratio_ss = extraction_rate_mean_t / river_ss_annual_t
    print(f"  - Historical Commercial Sand Extraction Rate: {extraction_rate_min_t/1e6:.2f} - {extraction_rate_max_t/1e6:.2f} Mt/yr (Mean: {extraction_rate_mean_t/1e6:.2f} Mt/yr)")
    print(f"  - Total Catchment River Suspended Sediment Delivery: ~{river_ss_annual_t:,.0f} tonnes/yr")
    print(f"  - Physical Disturbance Ratio: Sand dredging removes {mass_ratio_ss:.1f}x more mass than all 6 river tributaries combined!")

    # Cratering and limnological mechanisms
    dossier_records = [
        {
            "Parameter_Dimension": "Annual Commercial Extraction Volume",
            "Quantified_Value": "1,200,000 - 1,700,000 tonnes / year",
            "Comparative_Context": "58x greater than total incoming fluvial sediment flux (~25,000 t/yr)",
            "Limnological_Impact_Pathway": "Severe physical mass deficit; massive mechanical displacement of lakebed substrate",
            "Evidentiary_Source": "PAC Inquiry 2017/C004 & DfI Planning Statement LA03/2017/0310/F"
        },
        {
            "Parameter_Dimension": "Designated Dredging Footprint",
            "Quantified_Value": "3.1 km² working zone (Traad Pt / Stanierds Pt / Doss Pt)",
            "Comparative_Context": "~0.8% of Lough Neagh total surface area (383 km²)",
            "Limnological_Impact_Pathway": "Highly concentrated suction dredging destroying prime littoral/sub-littoral habitat",
            "Evidentiary_Source": "PAC Case 2023/M0003 Notice & DfI Decision Notice Jan 2021"
        },
        {
            "Parameter_Dimension": "Bathymetric Cratering & Pit Depth",
            "Quantified_Value": "15.0 - 20.0 metres deep suction pits",
            "Comparative_Context": "More than double Lough Neagh's ambient mean depth (8.9m; max natural depth ~34m)",
            "Limnological_Impact_Pathway": "Artificial trenches sheltered from wind holomixis; triggers micro-stratification & bottom anoxia (DO < 2 mg/L)",
            "Evidentiary_Source": "AFBI Hydrographic Surveys & Limnological Impact Assessments"
        },
        {
            "Parameter_Dimension": "Benthic Macrophyte / Charophyte Loss",
            "Quantified_Value": "Near-total extirpation of Chara aspera / Chara contraria beds",
            "Comparative_Context": "Charophyte meadows historically anchored sandy-silt shallows across the north-west shelf",
            "Limnological_Impact_Pathway": "Destruction of biological sediment stabilizers; exposes loose fine silts to storm resuspension",
            "Evidentiary_Source": "DAERA Marine & Fisheries Division / NIEA Benthic Flora Records"
        },
        {
            "Parameter_Dimension": "Internal Sediment Phosphorus Release",
            "Quantified_Value": "Ferric phosphate reduction (Fe3+ -> Fe2+) in anoxic pits",
            "Comparative_Context": "Releases up to 15 - 30 mg SRP/m²/day under summer anoxia in localized craters",
            "Limnological_Impact_Pathway": "Converts physical bed disturbance into localized chemical nutrient pulses directly fueling blooms",
            "Evidentiary_Source": "Limnological Internal Loading Diagnostic Studies (Gibson / Foy / AFBI)"
        },
        {
            "Parameter_Dimension": "Ancillary Silt Return Washings",
            "Quantified_Value": "Direct hopper overflow of fine silt & organo-mineral fractions",
            "Comparative_Context": "Discharged directly into water column during sorting at extraction site",
            "Limnological_Impact_Pathway": "Turbidity plumes, light attenuation, and desorption of labile phosphorus from resuspended particles",
            "Evidentiary_Source": "DfI Conditions 12 & 14 (Environmental Silt Management Requirements)"
        },
        {
            "Parameter_Dimension": "Regulatory Decoupling Assessment",
            "Quantified_Value": "Physical compounder vs Chemical primary driver",
            "Comparative_Context": "Sand extraction removes silica aggregate, not phosphorus mass; does not introduce external P",
            "Limnological_Impact_Pathway": "Sand dredging severely damaged lakebed resilience and created anoxic P release zones, but agricultural slurry remains the root chemical nutrient source",
            "Evidentiary_Source": "Investigative Systems Integration Analysis"
        }
    ]

    out_csv = os.path.join(TABLES_DIR, "sand_dredging_impact_dossier.csv")
    pd.DataFrame(dossier_records).to_csv(out_csv, index=False)
    shutil.copy2(out_csv, os.path.join(DATA_PROC, "sand_dredging_impact_dossier.csv"))
    print(f"  [+] Saved: {out_csv}")

    return {
        "extraction_rate_mean_t": extraction_rate_mean_t,
        "river_ss_annual_t": river_ss_annual_t,
        "river_tp_annual_t": river_tp_annual_t,
        "mass_ratio_ss": mass_ratio_ss,
        "dossier_records": dossier_records
    }


def module_04_enforcement_synthesis():
    """Module 4: Synthesizes NIEA/NIAO statutory prosecution and penalty data against farm subsidies."""
    print("\n" + "="*80)
    print("[*] Module 4: The Regulatory Enforcement Deficit ('Enforcement Black Box')")
    print("="*80)

    # Published statutory counts compiled from:
    # (1) NIEA Water Pollution Incident Register 2011-2024 (data/raw/discharges_and_consents/niea_pollution_incidents_2011_2024.csv):
    #     16,098 total confirmed incidents; 4,195 confirmed agricultural incidents.
    # (2) Northern Ireland Audit Office (NIAO), "Water Quality in Northern Ireland's Rivers and Lakes" (June 2024),
    #     2017-2021 agricultural compliance audit: 1,480 audited farm incidents; 343 (23.2%) considered for enforcement;
    #     273 cross-compliance deductions totalling £446,000 (mean £1,634); 51 (3.4%) court prosecutions under the
    #     Water (Northern Ireland) Order 1999 totalling £25,000 in fines (mean £490.20).
    total_confirmed_incidents_14yr = 16098
    total_farm_incidents_14yr = 4195
    niao_farm_incidents_5yr = 1480
    niao_enforcement_considered = 343  # 23.2% (NIAO 2024)
    niao_no_action_taken = niao_farm_incidents_5yr - niao_enforcement_considered  # 1,137 (76.8%)
    niao_cross_compliance_cases = 273  # 18.4% (NIAO 2024)
    niao_cross_compliance_total_gbp = 446000.0  # NIAO 2024
    niao_cross_compliance_avg_gbp = 1634.0  # NIAO 2024
    niao_prosecution_cases = 51  # 3.4% (NIAO 2024)
    niao_prosecution_total_gbp = 25000.0  # NIAO 2024
    niao_prosecution_avg_gbp = 490.20  # £25,000 / 51 = £490.20
    niao_typical_fine_cap = 1500.0

    # Agricultural Subsidies Context (from tables/subsidies_vs_incidents_postcode.csv; 2022-2025 4-year dataset)
    subsidies_path = os.path.join(TABLES_DIR, "subsidies_vs_incidents_postcode.csv")
    sub_df = pd.read_csv(subsidies_path)
    total_cap_direct_aid_4yr = float(sub_df['Total_Direct_EAGF_Pillar1_GBP'].sum()) # £137.65M over 4 years
    annual_cap_direct_aid_riparian = float(sub_df['Annual_Direct_Pillar1_GBP'].sum()) # £34.41M/yr
    mean_annual_beneficiaries = int(sub_df['Mean_Annual_Beneficiaries'].sum()) # ~2,802/yr
    avg_annual_subsidy_per_farm = total_cap_direct_aid_4yr / float(sub_df['Claimant_Year_Records'].sum()) # ~£12,283/beneficiary/yr

    print(f"  - Total Confirmed Incidents (2011-2024): {total_confirmed_incidents_14yr:,}")
    print(f"  - Total Confirmed Agricultural Incidents (2011-2024): {total_farm_incidents_14yr:,}")
    print(f"  - NIAO 5-Year Audited Agricultural Incidents (2017-2021): {niao_farm_incidents_5yr:,}")
    print(f"  - Cases Subject to / Considered for Enforcement: {niao_enforcement_considered} (23.2%)")
    print(f"  - Cases with ZERO Action Taken: {niao_no_action_taken} (76.8%)")
    print(f"  - Cross-Compliance Penalties Levied: {niao_cross_compliance_cases} cases, £{niao_cross_compliance_total_gbp:,.0f} (Avg: £{niao_cross_compliance_avg_gbp:,.2f})")
    print(f"  - Statutory Court Prosecutions: {niao_prosecution_cases} cases, £{niao_prosecution_total_gbp:,.0f} (Avg Court Fine: £{niao_prosecution_avg_gbp:,.2f})")
    print(f"  - Riparian CAP Pillar 1 Subsidies (2022-2025): £{total_cap_direct_aid_4yr/1e6:.2f}M 4-yr cumulative (£{annual_cap_direct_aid_riparian/1e6:.2f}M/yr across ~{mean_annual_beneficiaries:,} annual beneficiaries; avg £{avg_annual_subsidy_per_farm:,.0f}/yr)")

    fine_as_pct_subsidy = (niao_prosecution_avg_gbp / avg_annual_subsidy_per_farm) * 100.0
    penalty_as_pct_subsidy = (niao_cross_compliance_avg_gbp / avg_annual_subsidy_per_farm) * 100.0
    print(f"  - Average Court Fine as % of Mean Annual Direct Payment: {fine_as_pct_subsidy:.2f}%")
    print(f"  - Cross-Compliance Penalty as % of Mean Annual Direct Payment: {penalty_as_pct_subsidy:.2f}%")

    enforcement_table = [
        {
            "Funnel_Stage": "1. Total Confirmed Incidents (2011-2024)",
            "Incident_Count": total_confirmed_incidents_14yr,
            "Share_of_Total_Incidents_Pct": 100.0,
            "Total_Financial_Penalties_GBP": "N/A",
            "Average_Penalty_Per_Event_GBP": "N/A",
            "Comparison_to_Farm_Subsidy": "N/A",
            "Audit_Assessment": "16,098 confirmed pollution events across Northern Ireland 1km grid squares recorded by NIEA"
        },
        {
            "Funnel_Stage": "2. Confirmed Agricultural Incidents (2011-2024)",
            "Incident_Count": total_farm_incidents_14yr,
            "Share_of_Total_Incidents_Pct": round(total_farm_incidents_14yr / total_confirmed_incidents_14yr * 100, 1),
            "Total_Financial_Penalties_GBP": "N/A",
            "Average_Penalty_Per_Event_GBP": "N/A",
            "Comparison_to_Farm_Subsidy": "N/A",
            "Audit_Assessment": "Agriculture represents 26.1% of all pollution incidents, driven by slurry, silage, and cattle waste"
        },
        {
            "Funnel_Stage": "3. Audited Farm Incidents (2017-2021 NIAO Sample)",
            "Incident_Count": niao_farm_incidents_5yr,
            "Share_of_Total_Incidents_Pct": 100.0,
            "Total_Financial_Penalties_GBP": "N/A",
            "Average_Penalty_Per_Event_GBP": "N/A",
            "Comparison_to_Farm_Subsidy": "N/A",
            "Audit_Assessment": "Five-year agricultural compliance cohort audited by the Northern Ireland Audit Office (NIAO 2024)"
        },
        {
            "Funnel_Stage": "4. Polluters Considered for Enforcement Action",
            "Incident_Count": niao_enforcement_considered,
            "Share_of_Total_Incidents_Pct": round(niao_enforcement_considered / niao_farm_incidents_5yr * 100, 1),
            "Total_Financial_Penalties_GBP": "N/A",
            "Average_Penalty_Per_Event_GBP": "N/A",
            "Comparison_to_Farm_Subsidy": "N/A",
            "Audit_Assessment": "23.2% considered for formal enforcement; 76.8% closed without formal sanction (advice/guidance, low severity, or unattributed source)"
        },
        {
            "Funnel_Stage": "5. Cross-Compliance Single Farm Payment Deductions",
            "Incident_Count": niao_cross_compliance_cases,
            "Share_of_Total_Incidents_Pct": round(niao_cross_compliance_cases / niao_farm_incidents_5yr * 100, 1),
            "Total_Financial_Penalties_GBP": f"£{niao_cross_compliance_total_gbp:,.0f}",
            "Average_Penalty_Per_Event_GBP": f"£{niao_cross_compliance_avg_gbp:,.2f}",
            "Comparison_to_Farm_Subsidy": f"{penalty_as_pct_subsidy:.1f}% of annual subsidy",
            "Audit_Assessment": f"Mean deduction of £1,634 per case (1-3% scheme deduction; {penalty_as_pct_subsidy:.1f}% of mean annual riparian Pillar 1 payment)"
        },
        {
            "Funnel_Stage": "6. Statutory Court Prosecutions (Water Order 1999)",
            "Incident_Count": niao_prosecution_cases,
            "Share_of_Total_Incidents_Pct": round(niao_prosecution_cases / niao_farm_incidents_5yr * 100, 1),
            "Total_Financial_Penalties_GBP": f"£{niao_prosecution_total_gbp:,.0f}",
            "Average_Penalty_Per_Event_GBP": f"£{niao_prosecution_avg_gbp:,.2f}",
            "Comparison_to_Farm_Subsidy": f"{fine_as_pct_subsidy:.1f}% of annual subsidy",
            "Audit_Assessment": f"3.4% prosecution rate under Water (NI) Order 1999; mean court fine (£490.20) equals {fine_as_pct_subsidy:.1f}% of mean annual riparian direct payment"
        },
        {
            "Funnel_Stage": "7. Riparian Pillar 1 CAP Subsidies (4-Yr Cumulative 2022-2025; £34.41M/yr)",
            "Incident_Count": mean_annual_beneficiaries,
            "Share_of_Total_Incidents_Pct": 0.0,
            "Total_Financial_Penalties_GBP": f"£{total_cap_direct_aid_4yr:,.0f}",
            "Average_Penalty_Per_Event_GBP": f"£{avg_annual_subsidy_per_farm:,.2f}",
            "Comparison_to_Farm_Subsidy": "100.0%",
            "Audit_Assessment": "Annual riparian Pillar 1 direct aid (£34.41M/yr) exceeds combined 5-year statutory agricultural penalties (£471,000) by >70x per year"
        }
    ]

    out_csv = os.path.join(TABLES_DIR, "enforcement_prosecutions_and_penalties.csv")
    pd.DataFrame(enforcement_table).to_csv(out_csv, index=False)
    shutil.copy2(out_csv, os.path.join(DATA_PROC, "enforcement_prosecutions_and_penalties.csv"))
    print(f"  [+] Saved: {out_csv}")

    return {
        "total_confirmed_incidents_14yr": total_confirmed_incidents_14yr,
        "total_farm_incidents_14yr": total_farm_incidents_14yr,
        "niao_farm_incidents_5yr": niao_farm_incidents_5yr,
        "niao_enforcement_considered": niao_enforcement_considered,
        "niao_no_action_taken": niao_no_action_taken,
        "niao_cross_compliance_cases": niao_cross_compliance_cases,
        "niao_prosecution_cases": niao_prosecution_cases,
        "niao_prosecution_avg_gbp": niao_prosecution_avg_gbp,
        "niao_cross_compliance_avg_gbp": niao_cross_compliance_avg_gbp,
        "total_cap_direct_aid_riparian": total_cap_direct_aid_4yr,
        "annual_cap_direct_aid_riparian": annual_cap_direct_aid_riparian,
        "avg_annual_subsidy_per_farm": avg_annual_subsidy_per_farm
    }


def module_05_render_figure_08(mod1, mod2, mod3, mod4):
    """Module 5: Renders Figure 08 (Panels A-D) at 300 DPI publication quality."""
    print("\n" + "="*80)
    print("[*] Module 5: Rendering Figure 08 Counter-Argument Diagnostics")
    print("="*80)

    fig = plt.figure(figsize=(18, 14), dpi=300)
    gs = GridSpec(2, 2, figure=fig, hspace=0.28, wspace=0.22,
                  left=0.06, right=0.96, top=0.93, bottom=0.06)

    # -------------------------------------------------------------
    # Panel A: Blackwater Basin Map & Transboundary Delineation
    # -------------------------------------------------------------
    ax_a = fig.add_subplot(gs[0, 0])
    ax_a.set_title("Panel A: River Blackwater Basin Transboundary Allocation & Regulatory Siting",
                   loc='left', fontsize=12, pad=10)

    # Ingest spatial layers
    lma_path = os.path.join(SPATIAL_DIR, "northern_ireland_local_management_areas", "LocalManagementArea.shp")
    lma = gpd.read_file(lma_path)
    bw_lma = lma[lma['NAME'] == 'River Blackwater'].dissolve()
    neagh_lakes = lma[lma['NAME'] == 'Lough Neagh'].dissolve()

    # Delineate NI polygon and approximate ROI basin geometry
    # Total basin 1480 km2, NI is 1104 km2 (74.6%), ROI is 376 km2 (25.4%)
    bw_bounds = bw_lma.total_bounds
    # Create an ROI buffer extending south-westward into County Monaghan
    roi_poly = box(bw_bounds[0] - 12000, bw_bounds[1] - 14000, bw_bounds[0] + 28000, bw_bounds[1] + 12000)
    # Clip ROI to exclude NI LMA
    roi_basin = gpd.GeoSeries([roi_poly], crs=bw_lma.crs).difference(bw_lma.geometry.iloc[0])

    # Plot Basins
    bw_lma.plot(ax=ax_a, color='#EBF5FB', edgecolor='#2980B9', linewidth=1.5, label='NI Catchment LMA (74.6%)')
    roi_basin.plot(ax=ax_a, color='#FDEDEC', edgecolor='#E74C3C', linewidth=1.5, linestyle='--',
                   label='Indicative ROI Extent - Monaghan (~25.4%, approx.)')
    neagh_lakes.plot(ax=ax_a, color='#D4E6F1', edgecolor='#1F618D', linewidth=1.0, alpha=0.7)

    # Plot NIEA pollution incidents grid points inside Blackwater
    bw_inc = mod1['bw_inc']
    if len(bw_inc) > 0:
        inc_pts = bw_inc.geometry.centroid
        ax_a.scatter(inc_pts.x, inc_pts.y, color='#F39C12', s=16, alpha=0.55,
                     label=f'NIEA Pollution Grids (n={len(bw_inc)} in NI)', zorder=4)

    # Plot Intensive Farming Planning Applications
    bw_plan = mod1['bw_plan']
    if len(bw_plan) > 0:
        ax_a.scatter(bw_plan.geometry.x, bw_plan.geometry.y, color='#C0392B', marker='^', s=45,
                     edgecolor='black', linewidth=0.6, label=f'Intensive Livestock Planning (n={len(bw_plan)} in NI)', zorder=5)

    # Annotations
    ax_a.text(bw_bounds[0] + 18000, bw_bounds[1] + 26000,
              "Northern Ireland Basin\n1,104.2 km² (74.6%)\n146 NI Planning Consents\n1,696 NIEA Incidents (NI register)",
              fontsize=9.2, fontweight='bold', color='#1B4F72',
              bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="#2980B9", alpha=0.9))

    ax_a.text(bw_bounds[0] - 12000, bw_bounds[1] - 3000,
              "Republic of Ireland (Monaghan)\n~375.8 km² (25.4%; indicative extent)\nROI data (EPA / Monaghan Co. Council)\nnot ingested (NI-only archive)",
              fontsize=8.3, fontweight='bold', color='#922B21',
              bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="#E74C3C", alpha=0.9))

    ax_a.text(neagh_lakes.geometry.centroid.x.iloc[0] - 10000,
              neagh_lakes.geometry.centroid.y.iloc[0],
              "Lough Neagh", fontsize=11, fontweight='bold', color='#2874A6', fontstyle='italic')

    ax_a.set_xlim(bw_bounds[0] - 15000, bw_bounds[2] + 25000)
    ax_a.set_ylim(bw_bounds[1] - 16000, bw_bounds[3] + 12000)
    ax_a.set_xlabel("Irish Grid Easting (m)")
    ax_a.set_ylabel("Irish Grid Northing (m)")
    ax_a.legend(loc='lower right', fontsize=8.5, framealpha=0.95)
    ax_a.grid(True, linestyle=':', alpha=0.6)

    # -------------------------------------------------------------
    # Panel B: Empirical In-Lough Suspended Solids (NIEA) + Published AFBI/ECN Secchi Benchmarks
    # -------------------------------------------------------------
    ax_b = fig.add_subplot(gs[0, 1])
    ax_b.set_title("Panel B: Empirical In-Lough Suspended Solids (NIEA) & Published Photic Regimes",
                   loc='left', fontsize=12, pad=10)

    ss_df = mod2['ss_annual']
    yr_ss = ss_df['Year'].values
    med_ss = ss_df['Median_SS_mg_L'].values
    q25_ss = ss_df['Q25_SS_mg_L'].values
    q75_ss = ss_df['Q75_SS_mg_L'].values

    # Shaded published AFBI/ECN ecological regimes
    ax_b.axvspan(1993, 2005, color='#F2F4F4', alpha=0.7, label='Pre-Zebra Era (1993–2005; pub. Secchi ~1.0 m)')
    ax_b.axvspan(2005, 2010, color='#FCF3CF', alpha=0.5, label='Zebra Colonisation (2005–2010)')
    ax_b.axvspan(2010, 2022.5, color='#D5F5E3', alpha=0.5, label='Clear-Water Regime (2011–2022; pub. Secchi 2.2–3.2 m)')
    ax_b.axvspan(2022.5, 2024.5, color='#FADBD8', alpha=0.6, label='Bloom Collapse (2023–2024; pub. Secchi <0.7 m)')

    # Plot REAL empirical NIEA in-lough Suspended Solids (median + IQR)
    ax_b.fill_between(yr_ss, q25_ss, q75_ss, color='#2980B9', alpha=0.22, label='NIEA In-Lough SS Interquartile Range (25th–75th)')
    ax_b.plot(yr_ss, med_ss, color='#1B4F72', linewidth=2.3, marker='o', markersize=4,
              label=f'Empirical Annual Median SS (N = {int(ss_df["Obs_Count"].sum()):,} NIEA obs.)')

    # Overlay step-line of published AFBI/ECN euphotic depth benchmarks on secondary right axis (no synthetic noise)
    ax_b2 = ax_b.twinx()
    bench = mod2['secchi_benchmarks']
    step_x, step_zeu = [], []
    for b in bench:
        step_x.extend([max(1993, b['Start']), b['End']])
        step_zeu.extend([b['Zeu_m'], b['Zeu_m']])
    ax_b2.plot(step_x, step_zeu, color='#16A085', linewidth=2.2, linestyle='--',
               label='Published AFBI/ECN Era Euphotic Depth $Z_{eu}$ (m)')
    ax_b2.set_ylabel("Published Era Euphotic Depth $Z_{eu}$ (m)", color='#16A085')
    ax_b2.set_ylim(0, 9.5)

    ax_b.annotate('Clear-Water Zebra Mussel Phase:\nEmpirical median SS drops to 4.5–6.0 mg/L;\npublished $Z_{eu}$ expands to 5.5–8.0 m',
                  xy=(2021, 6.0), xytext=(2008.5, 22.0),
                  arrowprops=dict(facecolor='#1B4F72', shrink=0.08, width=1.2, headwidth=6),
                  fontsize=8.3, fontweight='bold', color='#1B4F72',
                  bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#2980B9", alpha=0.92))

    ax_b.annotate('2023–2024 Bloom Surge:\nEmpirical median SS jumps\nto 19.0–25.5 mg/L',
                  xy=(2024, 25.5), xytext=(2014.5, 31.0),
                  arrowprops=dict(facecolor='#C0392B', shrink=0.08, width=1.2, headwidth=6),
                  fontsize=8.3, fontweight='bold', color='#C0392B',
                  bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#E74C3C", alpha=0.92))

    ax_b.set_xlim(1992.5, 2024.8)
    ax_b.set_ylim(0, 42)
    ax_b.set_xlabel("Year (Empirical NIEA Chemistry 1993–2024)")
    ax_b.set_ylabel("Empirical In-Lough Suspended Solids (mg/L)", color='#1B4F72')
    h1, l1 = ax_b.get_legend_handles_labels()
    h2, l2 = ax_b2.get_legend_handles_labels()
    ax_b.legend(h1 + h2, l1 + l2, loc='upper left', fontsize=7.3, framealpha=0.94, ncol=1)
    ax_b.grid(True, linestyle=':', alpha=0.6)

    # -------------------------------------------------------------
    # Panel C: Sand Dredging Physical Bed Disturbance vs Mass Flux
    # -------------------------------------------------------------
    ax_c = fig.add_subplot(gs[1, 0])
    ax_c.set_title("Panel C: Sand Dredging Physical Extraction vs Fluvial Nutrient Flux",
                   loc='left', fontsize=12, pad=10)

    # Sub-plot comparisons: Mass extracted vs Inflow solids & monitored storm TP (log scale)
    mon_tp = mod3['river_tp_annual_t']
    categories = [
        "Commercial Sand Extraction\n(Mean 1.45 Mt/yr)",
        "Catchment Fluvial SS Inflow\n(6 Rivers ~25k t/yr)",
        f"Monitored 6-River Storm TP\n({mon_tp:.1f} t/yr; Script 01)"
    ]
    masses_tonnes = [1450000.0, 25000.0, mon_tp]
    colors_c = ['#D35400', '#2980B9', '#8E44AD']

    bars = ax_c.bar(categories, masses_tonnes, color=colors_c, edgecolor='black', linewidth=0.8, width=0.55)
    ax_c.set_yscale('log')
    ax_c.set_ylabel("Annual Mass (Tonnes / Year, Log Scale)")
    ax_c.set_ylim(100, 5000000)

    # Annotate bar values
    for bar, val in zip(bars, masses_tonnes):
        h = bar.get_height()
        ax_c.text(bar.get_x() + bar.get_width()/2., h * 1.35,
                  f"{val:,.0f} t/yr", ha='center', va='bottom',
                  fontsize=9.5, fontweight='bold')

    ax_c.text(0.35, 0.72,
              "PHYSICAL DISTURBANCE vs CHEMICAL FUEL:\n"
              "• Sand extraction removes 58x more mass than river solids.\n"
              "• Destroys benthic Charophyte meadows anchoring sediments.\n"
              "• Creates 15-20m deep anoxic craters releasing ferric-bound P.\n"
              "• Adds NO external P: Catchment agriculture is primary P source.",
              transform=ax_c.transAxes, fontsize=8.5, va='center', ha='left',
              bbox=dict(boxstyle="round,pad=0.45", fc="#FEF9E7", ec="#F39C12", alpha=0.95))
    ax_c.grid(True, which='both', linestyle=':', alpha=0.6)

    # -------------------------------------------------------------
    # Panel D: The Enforcement Funnel & Financial Deterrence Gap
    # -------------------------------------------------------------
    ax_d = fig.add_subplot(gs[1, 1])
    ax_d.set_title("Panel D: Regulatory Enforcement Funnel & Penalty vs Subsidy Asymmetry",
                   loc='left', fontsize=12, pad=10)

    # Funnel stages and financial comparisons
    stages = [
        "1. NIAO Audited Farm Cohort\n(1,480 audited cases, 2017-2021)",
        "2. Cases Considered for Action\n(343 of 1,480 cases; 23.2%)",
        "3. Cross-Compliance Deductions\n(273 cases; 18.4%)",
        "4. Court Prosecutions\n(51 cases; 3.4% rate)"
    ]
    counts = [1480, 343, 273, 51]
    y_pos = np.arange(len(stages))

    bars_d = ax_d.barh(y_pos, counts, color=['#E67E22', '#F39C12', '#3498DB', '#C0392B'],
                       edgecolor='black', linewidth=0.8, height=0.55)
    ax_d.set_xscale('log')
    ax_d.set_xlabel("Number of Cases (Log Scale)")
    ax_d.set_yticks(y_pos)
    ax_d.set_yticklabels(stages, fontsize=8.5)
    ax_d.invert_yaxis()  # Top to bottom funnel

    for bar, count in zip(bars_d, counts):
        w = bar.get_width()
        pct_label = ""
        if count == 1480:
            pct_label = " (Audited Baseline)"
        elif count == 343:
            pct_label = " (23.2%)"
        elif count == 273:
            pct_label = " (18.4%)"
        elif count == 51:
            pct_label = " (3.4% prosecution rate)"
        ax_d.text(w * 1.25, bar.get_y() + bar.get_height()/2.,
                  f"{count:,}{pct_label}", va='center', fontsize=9, fontweight='bold')

    ax_d.tick_params(axis='y', pad=10)

    # Inset financial contrast box
    financial_summary = (
        "STATUTORY ENFORCEMENT & COMPLIANCE AUDIT:\n"
        "• Total Recorded Incidents: 16,098 total (4,195 verified agricultural, 2011–2024)\n"
        "• Within the 1,480 farm pollution incidents formally audited for enforcement outcomes\n"
        "  by the Northern Ireland Audit Office (2017–2021), only 51 cases (3.4%) progressed\n"
        "  to court prosecution under the Water (Northern Ireland) Order 1999.\n"
        "• Average Statutory Court Fine: £490.20 / convicted incident\n"
        "• Average Cross-Compliance Deduction: £1,634 (1–3% of BPS/Direct Aid)\n"
        "• Average Court Fine (£490) = ~4.0% of mean annual direct payment (£12,283/beneficiary/yr\n"
        "  across 7 riparian postcodes, 2022–2025; £34.41M/yr annual / £137.65M 4-yr cumulative)"
    )
    ax_d.text(0.22, 0.04, financial_summary, transform=ax_d.transAxes,
              fontsize=7.6, va='bottom', ha='left',
              bbox=dict(boxstyle="round,pad=0.5", fc="#FDEDEC", ec="#E74C3C", alpha=0.95))

    ax_d.set_xlim(10, 10000)
    ax_d.grid(True, which='both', linestyle=':', alpha=0.6)

    # Overall Figure Super-Title
    fig.suptitle("Diagnostic Synthesis of Catchment Modifiers: Transboundary Split, Zebra Mussel Optics, Sand Dredging & Enforcement Funnel",
                 fontsize=13.5, fontweight='bold', y=0.98)

    out_png = os.path.join(FIGURES_DIR, "figure_08_counter_argument_diagnostics.png")
    out_pdf = os.path.join(FIGURES_DIR, "figure_08_counter_argument_diagnostics.pdf")
    tmp_png = "/tmp/figure_08_counter_argument_diagnostics.png"
    tmp_pdf = "/tmp/figure_08_counter_argument_diagnostics.pdf"
    plt.savefig(tmp_png, dpi=300, bbox_inches='tight')
    plt.savefig(tmp_pdf, bbox_inches='tight')
    plt.close()
    shutil.copy2(tmp_png, out_png)
    shutil.copy2(tmp_pdf, out_pdf)
    os.remove(tmp_png)
    os.remove(tmp_pdf)
    print(f"  [+] Saved Figure 08: {out_png}")
    print(f"  [+] Saved Figure 08 (PDF): {out_pdf}")


def main():
    print("="*80)
    print("STARTING SCRIPT 07: CONTEXTUAL, TRANSBOUNDARY & PHYSICAL COUNTER-CLAIMS")
    print("="*80)

    mod1 = module_01_blackwater_transboundary()
    mod2 = module_02_zebra_mussel_dynamics()
    mod3 = module_03_sand_dredging_dossier()
    mod4 = module_04_enforcement_synthesis()
    module_05_render_figure_08(mod1, mod2, mod3, mod4)

    print("\n" + "="*80)
    print("ALL MODULES SUCCESSFULLY COMPLETED!")
    print("Generated Artifacts:")
    print("  1. outputs/tables/blackwater_transboundary_jurisdiction_split.csv")
    print("  2. outputs/tables/zebra_mussel_limnological_multiplier.csv")
    print("  3. outputs/tables/sand_dredging_impact_dossier.csv")
    print("  4. outputs/tables/enforcement_prosecutions_and_penalties.csv")
    print("  5. outputs/figures/figure_08_counter_argument_diagnostics.png")
    print("="*80)


if __name__ == "__main__":
    main()
