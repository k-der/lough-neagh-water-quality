#!/usr/bin/env python3
"""
04_fiscal_subsidy_mapping.py
Phase 4: Socio-Economic, CAP Subsidy Allocation, Drinking Water Compliance,
Biodiversity Trajectories, and DAERA Action Plan Synthesis

Computes all summary metrics directly from raw statutory datasets:
1. CAP Subsidy Disparity (2022-2025, 4-year cumulative & annual mean per postcode):
   Clearly distinguishes 4-year cumulative totals (£137.65M Pillar 1 vs £11.96M Pillar 2)
   from annual averages (£34.41M/yr vs £2.99M/yr; ~£12,280/beneficiary/yr) across the
   7 anonymised riparian postcode sectors (BT45, BT71, BT41, BT29, BT67, BT28, BT26).
2. Drinking Water Treatment Works (WTW) compliance summary.
3. Waterfowl (BTO WeBS) population decline summary (with consistent decline signs).
4. DAERA 37-Point Action Plan baseline matrix (July 2024 baseline + late-2026 notes).

Note: Dynamic lake recovery trajectories are computed exclusively by the RK45 ODE
integrator in scripts/05_polymictic_ode_model.py to guarantee single-source consistency.
"""

import os
import shutil
import time
import numpy as np
import pandas as pd

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
DATA_RAW = os.path.join(BASE_DIR, "data", "raw")
DATA_PROC = os.path.join(BASE_DIR, "data", "processed")
TABLES_DIR = os.path.join(BASE_DIR, "tables")

SUBSIDIES_PATH = os.path.join(DATA_RAW, "agriculture_pressures", "subsidies", "lough_neagh_postcodes_subsidies_microdata.csv")
WTW_PATH = os.path.join(DATA_RAW, "drinking_water_impacts", "lough_neagh_wtw_compliance_audits.csv")
DWI_EVENTS_PATH = os.path.join(DATA_RAW, "drinking_water_impacts", "dwi_algal_toxin_and_taste_events.csv")
WEBS_PATH = os.path.join(DATA_RAW, "biodiversity_and_fish_kills", "bto_webs_waterbird_trends.csv")
ACTION_PLAN_PATH = os.path.join(DATA_RAW, "policy_and_audit_reports", "daera_action_plan", "daera_37_action_points_summary.csv")
INCIDENTS_PATH = os.path.join(DATA_RAW, "discharges_and_consents", "niea_pollution_incidents_2011_2024.csv")

os.makedirs(TABLES_DIR, exist_ok=True)
os.makedirs(DATA_PROC, exist_ok=True)


def save_dual(df, filename):
    p1 = os.path.join(TABLES_DIR, filename)
    p2 = os.path.join(DATA_PROC, filename)
    df.to_csv(p1, index=False)
    shutil.copy2(p1, p2)
    return p1


def main():
    print("=== Executing Script 04: Fiscal Subsidy, Drinking Water, Biodiversity & Policy Synthesis ===")
    t_start = time.time()

    # 1. Postcode Subsidies (Anonymised microdata spanning 2022-2025: 4 years)
    sub_df = pd.read_csv(SUBSIDIES_PATH)
    n_years = int(sub_df["Year"].nunique())

    sub_summary = sub_df.groupby("PostcodePrefix_F202B").agg(
        Total_Direct_EAGF_Pillar1_GBP=("DirectEAGFTotal", "sum"),
        Total_Rural_Dev_Pillar2_GBP=("RuralDevelopmentTotal", "sum"),
        Total_Public_Subsidies_GBP=("Total", "sum"),
        Claimant_Year_Records=("Year", "count"),
    ).reset_index()

    sub_summary["Other_CAP_Schemes_GBP"] = (
        np.round(
            sub_summary["Total_Public_Subsidies_GBP"]
            - sub_summary["Total_Direct_EAGF_Pillar1_GBP"]
            - sub_summary["Total_Rural_Dev_Pillar2_GBP"],
            2,
        )
        + 0.0
    )
    sub_summary["Years_Covered"] = n_years
    sub_summary["Mean_Annual_Beneficiaries"] = np.round(sub_summary["Claimant_Year_Records"] / n_years, 0).astype(int)
    sub_summary["Annual_Direct_Pillar1_GBP"] = np.round(sub_summary["Total_Direct_EAGF_Pillar1_GBP"] / n_years, 2)
    sub_summary["Annual_Rural_Dev_Pillar2_GBP"] = np.round(sub_summary["Total_Rural_Dev_Pillar2_GBP"] / n_years, 2)
    sub_summary["Mean_Annual_Direct_Per_Beneficiary_GBP"] = np.round(
        sub_summary["Total_Direct_EAGF_Pillar1_GBP"] / sub_summary["Claimant_Year_Records"], 2
    )
    sub_summary["Fiscal_Disparity_Ratio_Pillar1_to_2"] = np.round(
        sub_summary["Total_Direct_EAGF_Pillar1_GBP"] / sub_summary["Total_Rural_Dev_Pillar2_GBP"].replace(0, np.nan), 2
    )

    inc_df = pd.read_csv(INCIDENTS_PATH)
    total_incidents_ni = int(inc_df["totals"].sum())
    farm_incidents_ni = int(inc_df["farm"].sum())
    sub_summary["Regional_Farm_Pollution_Context"] = (
        f"NI Total (2011-2024): {farm_incidents_ni:,} agricultural incidents of {total_incidents_ni:,} overall"
    )
    sub_summary = sub_summary.sort_values("Total_Public_Subsidies_GBP", ascending=False)
    p_sub = save_dual(sub_summary, "subsidies_vs_incidents_postcode.csv")

    p1_4yr = sub_summary["Total_Direct_EAGF_Pillar1_GBP"].sum()
    p2_4yr = sub_summary["Total_Rural_Dev_Pillar2_GBP"].sum()
    p1_yr = p1_4yr / n_years
    p2_yr = p2_4yr / n_years
    avg_claim = p1_4yr / sub_summary["Claimant_Year_Records"].sum()
    print(f"[OK] Saved subsidies summary ({n_years} years, 2022-2025): {p_sub}")
    print(f"     4-Year Cumulative: Pillar 1 = £{p1_4yr:,.2f} vs Pillar 2 = £{p2_4yr:,.2f} (Ratio: {p1_4yr/p2_4yr:.2f}:1)")
    print(f"     Annual Mean:       Pillar 1 = £{p1_yr:,.2f}/yr vs Pillar 2 = £{p2_yr:,.2f}/yr (Avg £{avg_claim:,.2f}/beneficiary/yr)")

    # 2. Drinking Water Treatment Works (WTW) Risk & Compliance Summary
    wtw_df = pd.read_csv(WTW_PATH)
    dwi_df = pd.read_csv(DWI_EVENTS_PATH)
    alerts_count = dwi_df["WTW_Affected"].value_counts().to_dict()
    wtw_df["DWI_Audit_Alerts_Count"] = wtw_df["WTW_Name"].map(
        lambda name: sum(v for k, v in alerts_count.items() if k in name or name in k)
    )
    wtw_df["Primary_Chemical_Risk"] = np.where(
        wtw_df["GAC_Installed"].str.startswith("Yes", na=False),
        "Trihalomethanes (THMs) disinfection by-product formation",
        "Geosmin & 2-MIB breakthrough + cyanotoxin vulnerability",
    )
    p_wtw = save_dual(wtw_df, "wtw_risk_compliance_summary.csv")
    print(f"[OK] Saved drinking water compliance summary: {p_wtw}")

    # 3. Waterfowl Population Trajectories (BTO WeBS)
    webs_df = pd.read_csv(WEBS_PATH)
    row_1990 = webs_df[webs_df["Winter_Year"] == 1990].iloc[0]
    row_2024 = webs_df[webs_df["Winter_Year"] == 2024].iloc[0]

    tufted_decline_pct = round(
        (row_1990["Tufted_Duck_Aythya_fuligula"] - row_2024["Tufted_Duck_Aythya_fuligula"])
        / row_1990["Tufted_Duck_Aythya_fuligula"] * 100.0, 1
    )

    biodiv_records = [
        {
            "Species_or_Group": "Common Pochard (Aythya ferina)",
            "Ecological_Guild": "Diving duck / Benthic macroinvertebrate feeder",
            "Baseline_Count_1990": int(row_1990["Pochard_Aythya_ferina"]),
            "Current_Count_2024": int(row_2024["Pochard_Aythya_ferina"]),
            "Net_Population_Change": int(row_2024["Pochard_Aythya_ferina"] - row_1990["Pochard_Aythya_ferina"]),
            "Percentage_Decline_pct": float(row_2024["Pochard_Decline_pct_from_1990"]),
            "IUCN_Conservation_Status": "Vulnerable (Global Red List)",
        },
        {
            "Species_or_Group": "Common Goldeneye (Bucephala clangula)",
            "Ecological_Guild": "Diving duck / Chironomid prey specialist",
            "Baseline_Count_1990": int(row_1990["Goldeneye_Bucephala_clangula"]),
            "Current_Count_2024": int(row_2024["Goldeneye_Bucephala_clangula"]),
            "Net_Population_Change": int(row_2024["Goldeneye_Bucephala_clangula"] - row_1990["Goldeneye_Bucephala_clangula"]),
            "Percentage_Decline_pct": float(row_2024["Goldeneye_Decline_pct_from_1990"]),
            "IUCN_Conservation_Status": "Amber List (UK Birds of Conservation Concern)",
        },
        {
            "Species_or_Group": "Tufted Duck (Aythya fuligula)",
            "Ecological_Guild": "Diving duck / Zebra mussel & plant consumer",
            "Baseline_Count_1990": int(row_1990["Tufted_Duck_Aythya_fuligula"]),
            "Current_Count_2024": int(row_2024["Tufted_Duck_Aythya_fuligula"]),
            "Net_Population_Change": int(row_2024["Tufted_Duck_Aythya_fuligula"] - row_1990["Tufted_Duck_Aythya_fuligula"]),
            "Percentage_Decline_pct": tufted_decline_pct,
            "IUCN_Conservation_Status": "Amber List",
        },
        {
            "Species_or_Group": "Total Diving Duck Assemblage",
            "Ecological_Guild": "Combined Open Water Wintering Population",
            "Baseline_Count_1990": int(row_1990["Total_Diving_Ducks"]),
            "Current_Count_2024": int(row_2024["Total_Diving_Ducks"]),
            "Net_Population_Change": int(row_2024["Total_Diving_Ducks"] - row_1990["Total_Diving_Ducks"]),
            "Percentage_Decline_pct": float(row_2024["Total_Diving_Duck_Decline_pct"]),
            "IUCN_Conservation_Status": "SPA Qualifying Feature Severe Decline (>87%)",
        },
    ]
    p_bio = save_dual(pd.DataFrame(biodiv_records), "biodiversity_collapse_summary.csv")
    print(f"[OK] Saved biodiversity summary: {p_bio}")

    # 4. DAERA Action Plan Baseline Stress-Test Matrix (July 2024 baseline structure)
    ap_df = pd.read_csv(ACTION_PLAN_PATH)
    ap_df["Funding_Secured"] = ap_df["Funding_Status"].apply(
        lambda s: "Yes" if "Funded" in str(s) and "Pending" not in str(s) else "No"
    )
    ap_df["Statutory_Bite"] = ap_df["Statutory_vs_Voluntary"].apply(
        lambda s: "Statutory" if "Statutory" in str(s) else "Voluntary/Advisory"
    )
    ap_df["Feasibility_Score_1_to_5"] = np.where(
        (ap_df["Funding_Secured"] == "Yes") & (ap_df["Statutory_Bite"] == "Statutory"), 5,
        np.where((ap_df["Funding_Secured"] == "Yes") & (ap_df["Statutory_Bite"] == "Voluntary/Advisory"), 3,
        np.where((ap_df["Funding_Secured"] == "No") & (ap_df["Statutory_Bite"] == "Statutory"), 2, 1))
    )

    # Deterministic 4-group mapping for reproducible Table 15 aggregation
    def map_table15_group(row):
        p = str(row["Pillar_Category"]).strip()
        t = str(row["Action_Title"]).lower()
        if "infrastructure" in p.lower() or "septic tank upgrade" in t or "wastewater" in t:
            return "Wastewater & Septic Infrastructure"
        if p in ("Regulation", "Enforcement", "Enforcement & Compliance", "Regulation & Advisory", "Regulation & Science"):
            return "Regulation & Enforcement"
        if "science" in p.lower() or "governance" in p.lower() or "emergency" in p.lower():
            return "Science, Monitoring & Governance"
        return "Education & Voluntary Incentivisation"

    ap_df["Table15_Group"] = ap_df.apply(map_table15_group, axis=1)
    p_ap = save_dual(ap_df, "action_plan_stress_test_matrix.csv")
    print(f"[OK] Saved Action Plan baseline matrix (with deterministic Table15_Group): {p_ap}")

    ap_summary = ap_df.groupby("Table15_Group").agg(
        Action_Count=("Action_Number", "count"),
        Jul_2024_Funded=("Funding_Secured", lambda s: int((s == "Yes").sum())),
        Statutory_Count=("Statutory_Bite", lambda s: int((s == "Statutory").sum())),
        Funded_And_Statutory=("Action_Number", lambda idx: int(
            ((ap_df.loc[idx.index, "Funding_Secured"] == "Yes") & (ap_df.loc[idx.index, "Statutory_Bite"] == "Statutory")).sum()
        )),
    ).reset_index().sort_values("Action_Count", ascending=False)
    p_ap_sum = save_dual(ap_summary, "action_plan_pillar_summary.csv")
    print(f"[OK] Saved Action Plan 4-group summary (Table 15 source): {p_ap_sum}")

    # 5. NAP Derogation Slurry N:P Ratio Sensitivity Bounds (RB209 / AFBI dairy slurry range 4.5:1 - 6.5:1)
    nap_path = os.path.join(DATA_RAW, "agriculture_pressures", "nitrates_derogations", "nap_derogations_annual_register_2011_2024.csv")
    nap_df = pd.read_csv(nap_path)
    nap_df["Actual_Surplus_N_Tonnes"] = (
        nap_df["Total_Grassland_Hectares_Derogated"] * nap_df["Surplus_N_Over_Standard_Limit_kg_ha_yr"] / 1000.0
    )
    nap_df["Surplus_P_Low_NP65_Tonnes"] = np.round(nap_df["Actual_Surplus_N_Tonnes"] / 6.5, 1)
    nap_df["Surplus_P_Central_NP55_Tonnes"] = np.round(nap_df["Actual_Surplus_N_Tonnes"] / 5.5, 1)
    nap_df["Surplus_P_High_NP45_Tonnes"] = np.round(nap_df["Actual_Surplus_N_Tonnes"] / 4.5, 1)
    nap_out = nap_df[[
        "Year", "Farms_Approved", "Total_Grassland_Hectares_Derogated",
        "Average_Livestock_Manure_N_kg_ha_yr", "Surplus_N_Over_Standard_Limit_kg_ha_yr",
        "Actual_Surplus_N_Tonnes", "Surplus_P_Low_NP65_Tonnes",
        "Surplus_P_Central_NP55_Tonnes", "Surplus_P_High_NP45_Tonnes",
    ]].copy()
    nap_out["Actual_Surplus_N_Tonnes"] = np.round(nap_out["Actual_Surplus_N_Tonnes"], 1)
    p_nap = save_dual(nap_out, "nap_derogation_p_sensitivity.csv")
    print(f"[OK] Saved NAP slurry N:P sensitivity bounds: {p_nap}")
    print(
        f"     Mean 2011-2024 surplus N = {nap_out['Actual_Surplus_N_Tonnes'].mean():.1f} t/yr -> "
        f"P range {nap_out['Surplus_P_Low_NP65_Tonnes'].mean():.1f}-{nap_out['Surplus_P_High_NP45_Tonnes'].mean():.1f} t/yr "
        f"(central 5.5:1 = {nap_out['Surplus_P_Central_NP55_Tonnes'].mean():.1f} t/yr)"
    )
    r24 = nap_out[nap_out["Year"] == 2024].iloc[0]
    print(
        f"     2024 surplus N = {r24['Actual_Surplus_N_Tonnes']:.1f} t -> "
        f"P range {r24['Surplus_P_Low_NP65_Tonnes']:.1f}-{r24['Surplus_P_High_NP45_Tonnes']:.1f} t "
        f"(central 5.5:1 = {r24['Surplus_P_Central_NP55_Tonnes']:.1f} t)"
    )
    print(f"=== Script 04 Completed Successfully in {time.time()-t_start:.2f}s ===")


if __name__ == "__main__":
    main()
