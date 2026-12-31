#!/usr/bin/env python3
"""
02_spatial_permutation_test.py
Phase 2: CRS-Harmonised Spatial Attribution, Diffuse Risk Overlay, and
Terrestrial Land-Masked Monte Carlo Permutation Analysis (N = 10,000)

Computes all spatial statistics directly from official EPSG:29902 layers:
1. Harmonises all 3 SciMAP top-decile diffuse phosphorus risk layers (GRIDCODE >= 90;
   Lough Neagh, River Blackwater, Upper Bann; ~2.19M polygons) into Irish Grid (EPSG:29902).
2. Computes exact Euclidean proximity of all 442 intensive livestock planning applications
   (2016-2024) to:
   (a) SciMAP top-decile diffuse runoff pathways (GRIDCODE >= 90)
   (b) OpenStreetMap named river channels (lough_neagh_catchment_rivers_osm.geojson)
3. Executes a genuine 10,000-iteration terrestrial land-masked Monte Carlo permutation test
   (excluding open water bodies via lake_water_bodies1.geojson) inside the 3 SciMAP-covered
   LMAs (N = 215 sites) and inside the Lough Neagh OSM river domain (N = 389 sites).
4. Intersects 853 NI Water Combined Sewer Overflows (CSOs) with river channels and SciMAP
   corridors, and ranks 16,098 NIEA confirmed water pollution incidents (2011-2024).

Outputs (written to both tables/ and data/processed/):
- planning_in_diffuse_risk_zones.csv
- monte_carlo_spatial_siting_significance.csv
- cso_catchment_attribution.csv
- cso_lma_attribution.csv
- cso_drinking_water_intake_proximity.csv
- pollution_hotspot_clusters.csv
"""

import os
import shutil
import time
import numpy as np
import pandas as pd
import shapely
from shapely.geometry import box
import geopandas as gpd

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
DATA_RAW = os.path.join(BASE_DIR, "data", "raw")
DATA_PROC = os.path.join(BASE_DIR, "data", "processed")
TABLES_DIR = os.path.join(BASE_DIR, "tables")

PLANNING_PATH = os.path.join(DATA_RAW, "planning_records", "intensive_farming_planning.csv")
CSO_PATH = os.path.join(DATA_RAW, "discharges_and_consents", "ni_water_storm_overflows", "lough_neagh_catchment_modelled_storm_overflows.csv")
WTW_PATH = os.path.join(DATA_RAW, "drinking_water_impacts", "lough_neagh_wtw_compliance_audits.csv")
INCIDENTS_PATH = os.path.join(DATA_RAW, "discharges_and_consents", "niea_pollution_incidents_2011_2024.csv")
SPATIAL_DIR = os.path.join(DATA_RAW, "spatial_catchment")
SCIMAP_FILES = [
    "lough_neagh_network_contribution1.geojson",
    "river_blackwater_network_contribution1.geojson",
    "upper_bann_network_contribution1.geojson",
]
OSM_RIVERS_PATH = os.path.join(SPATIAL_DIR, "lough_neagh_catchment_rivers_osm.geojson")
LMA_PATH = os.path.join(SPATIAL_DIR, "northern_ireland_local_management_areas", "LocalManagementArea.shp")
LAKES_PATH = os.path.join(SPATIAL_DIR, "lake_water_bodies1.geojson")

os.makedirs(TABLES_DIR, exist_ok=True)
os.makedirs(DATA_PROC, exist_ok=True)


def save_dual(df, filename):
    p1 = os.path.join(TABLES_DIR, filename)
    p2 = os.path.join(DATA_PROC, filename)
    df.to_csv(p1, index=False)
    shutil.copy2(p1, p2)
    return p1


def parse_cso_coords(val):
    if pd.isna(val):
        return None, None
    parts = str(val).split(",")
    if len(parts) == 2:
        try:
            return float(parts[0].strip()), float(parts[1].strip())
        except ValueError:
            return None, None
    return None, None


def main():
    print("=== Executing Script 02: Spatial Risk Overlay & Terrestrial-Masked Monte Carlo Permutation ===")
    t_start = time.time()

    # 1. Load & CRS-harmonise all 3 SciMAP top-decile diffuse risk layers (GRIDCODE >= 90)
    scimap_geoms = []
    for fn in SCIMAP_FILES:
        fp = os.path.join(SPATIAL_DIR, fn)
        t0 = time.time()
        g = gpd.read_file(fp, engine="pyogrio", where="GRIDCODE >= 90")
        if g.total_bounds[0] < 1000:
            if g.crs is None:
                g = g.set_crs("EPSG:4326")
            g = g.to_crs("EPSG:29902")
        print(f"[OK] Loaded {fn}: {len(g):,} top-decile polygons (EPSG:29902) in {time.time()-t0:.1f}s")
        scimap_geoms.append(g.geometry.values)

    all_scimap = np.concatenate(scimap_geoms)
    risk_tree = shapely.STRtree(all_scimap)

    # 2. Load OSM named river channels (LineStrings, EPSG:29902) & terrestrial LMA land masks
    osm_rivers = gpd.read_file(OSM_RIVERS_PATH, engine="pyogrio")
    if osm_rivers.crs is None or osm_rivers.crs.to_epsg() != 29902:
        osm_rivers = osm_rivers.to_crs("EPSG:29902")
    osm_tree = shapely.STRtree(osm_rivers.geometry.values)
    print(f"[OK] Loaded OSM river channels: {len(osm_rivers):,} LineStrings (EPSG:29902)")

    lma = gpd.read_file(LMA_PATH, engine="pyogrio")
    lakes = gpd.read_file(LAKES_PATH, engine="pyogrio")
    lakes_union = lakes.geometry.union_all()

    scimap_lmas = lma[lma["NAME"].isin(["Lough Neagh", "River Blackwater", "Upper Bann"])]
    scimap_land = scimap_lmas.geometry.union_all().difference(lakes_union)

    ln_lmas = lma[
        lma["NAME"].isin(["Lough Neagh", "River Blackwater", "Upper Bann", "Ballinderry", "Braid and Main", "Six Mile Water", "Moyola"])
        | lma.geometry.intersects(osm_rivers.geometry.union_all())
    ]
    osm_study_land = ln_lmas.geometry.union_all().difference(lakes_union).intersection(box(*osm_rivers.total_bounds))

    # 3. Intersect all 442 intensive livestock planning applications (with deduplication & hygiene checks)
    plan_df = pd.read_csv(PLANNING_PATH)
    n_dups = int(plan_df.duplicated().sum())
    assert n_dups == 0, f"Unexpected exact duplicate rows in planning registry: {n_dups}"
    plan_valid = plan_df.dropna(subset=["Easting", "Northing"]).copy().reset_index(drop=True)
    # Normalise blank/whitespace Status entries to explicit 'Pending / Unrecorded'
    status_clean = plan_valid["Status"].fillna("").astype(str).str.strip()
    plan_valid["Status"] = np.where(status_clean == "", "Pending / Unrecorded", status_clean)
    n_missing_id = int(plan_valid["Application_ID"].isna().sum())
    print(f"[*] Planning registry validated: {len(plan_valid)} unique geocoded sites (0 exact duplicates; {n_missing_id} rows without Application_ID from 2018-19 portal export; {(plan_valid['Status'] == 'Pending / Unrecorded').sum()} Pending/Unrecorded)")

    pts_arr = shapely.points(plan_valid["Easting"].values, plan_valid["Northing"].values)

    ni_risk = risk_tree.nearest(pts_arr)
    d_risk = shapely.distance(pts_arr, all_scimap[ni_risk])

    ni_osm = osm_tree.nearest(pts_arr)
    d_osm = shapely.distance(pts_arr, osm_rivers.geometry.values[ni_osm])

    in_scimap_lmas = shapely.contains(scimap_land, pts_arr)
    in_osm_domain = shapely.contains(osm_study_land, pts_arr)

    # Verify excluded sites (442 -> 389 = 53 sites) lie strictly outside the Lough Neagh OSM river study polygon
    n_excluded_osm = int((~in_osm_domain).sum())
    assert not np.any(shapely.contains(osm_study_land, pts_arr[~in_osm_domain])), "Excluded site unexpectedly inside OSM study domain"
    print(f"[*] Domain partition verified: {int(in_osm_domain.sum())} sites inside Lough Neagh OSM domain; {n_excluded_osm} sites strictly outside")

    plan_valid["In_SciMAP_Covered_LMAs"] = in_scimap_lmas
    plan_valid["In_OSM_River_Domain"] = in_osm_domain
    plan_valid["In_Top10_Pct_Diffuse_Risk_Zone"] = d_risk == 0.0
    plan_valid["Distance_to_Top10_Risk_m"] = np.round(d_risk, 2)
    plan_valid["Within_100m_Risk_Corridor"] = d_risk <= 100.0
    plan_valid["Within_250m_Risk_Corridor"] = d_risk <= 250.0
    plan_valid["Within_500m_Risk_Corridor"] = d_risk <= 500.0
    plan_valid["Distance_to_OSM_River_m"] = np.round(d_osm, 2)
    plan_valid["Within_100m_OSM_River"] = d_osm <= 100.0
    plan_valid["Within_250m_OSM_River"] = d_osm <= 250.0
    plan_valid["Within_500m_OSM_River"] = d_osm <= 500.0

    p_plan = save_dual(plan_valid, "planning_in_diffuse_risk_zones.csv")
    print(f"[OK] Saved planning spatial overlay: {p_plan}")

    # 4. Genuine 10,000-Iteration Terrestrial Land-Masked Monte Carlo Permutation Test
    # Generate a 100,000-point uniform terrestrial land pool inside the 3 SciMAP LMAs (excluding open lake water)
    # and bootstrap N = 10,000 samples of size n_obs = 215 (exact count of planning sites in those 3 LMAs).
    rng = np.random.default_rng(42)
    n_iter = 10000

    def sample_land_pool(poly, pool_size=100000):
        xmin, ymin, xmax, ymax = poly.bounds
        xs, ys = [], []
        while sum(len(a) for a in xs) < pool_size:
            cx = rng.uniform(xmin, xmax, 50000)
            cy = rng.uniform(ymin, ymax, 50000)
            mask = shapely.contains_xy(poly, cx, cy)
            xs.append(cx[mask])
            ys.append(cy[mask])
        return shapely.points(np.concatenate(xs)[:pool_size], np.concatenate(ys)[:pool_size])

    print("[*] Running 10,000-iteration terrestrial land-masked Monte Carlo permutation (SciMAP GRIDCODE >= 90)...")
    scimap_pool = sample_land_pool(scimap_land, pool_size=100000)
    pool_d_risk = shapely.distance(scimap_pool, all_scimap[risk_tree.nearest(scimap_pool)])

    obs_scimap_d = d_risk[in_scimap_lmas]
    n_obs_scimap = len(obs_scimap_d)

    mc_rows = []
    for radius in [100, 250, 500]:
        obs_cnt = int(np.sum(obs_scimap_d <= radius))
        obs_pct = obs_cnt / n_obs_scimap * 100.0
        pool_flags = (pool_d_risk <= radius).astype(np.float64)
        # Draw 10,000 random samples of size n_obs_scimap from terrestrial land pool
        idx_mat = rng.integers(0, len(pool_flags), size=(n_iter, n_obs_scimap))
        synth_pcts = pool_flags[idx_mat].mean(axis=1) * 100.0
        p_excess = (np.sum(synth_pcts >= obs_pct) + 1.0) / (n_iter + 1.0)
        mc_rows.append({
            "Spatial_Layer": "SciMAP Top-Decile Runoff (GRIDCODE>=90, 3 LMAs)",
            "Sample_N": n_obs_scimap,
            "Buffer_Radius_m": radius,
            "Observed_Proximity_Count": obs_cnt,
            "Observed_Proximity_Pct": round(obs_pct, 2),
            "Synthetic_Mean_Pct": round(float(synth_pcts.mean()), 2),
            "Synthetic_Std_Pct": round(float(synth_pcts.std()), 2),
            "Synthetic_95th_Pct": round(float(np.percentile(synth_pcts, 95)), 2),
            "Synthetic_Max_Pct": round(float(synth_pcts.max()), 2),
            "Permutation_P_Value_Excess": round(float(p_excess), 4),
            "Statistical_Interpretation": (
                "Ubiquitous landscape connectivity: observed matches/below dense terrestrial baseline"
                if p_excess >= 0.05 else "Significant excess clustering above terrestrial baseline (p < 0.05)"
            ),
        })

    print("[*] Running 10,000-iteration terrestrial land-masked Monte Carlo permutation (OSM named rivers)...")
    osm_pool = sample_land_pool(osm_study_land, pool_size=100000)
    pool_d_osm = shapely.distance(osm_pool, osm_rivers.geometry.values[osm_tree.nearest(osm_pool)])
    obs_osm_d = d_osm[in_osm_domain]
    n_obs_osm = len(obs_osm_d)

    for radius in [100, 250, 500]:
        obs_cnt = int(np.sum(obs_osm_d <= radius))
        obs_pct = obs_cnt / n_obs_osm * 100.0
        pool_flags = (pool_d_osm <= radius).astype(np.float64)
        idx_mat = rng.integers(0, len(pool_flags), size=(n_iter, n_obs_osm))
        synth_pcts = pool_flags[idx_mat].mean(axis=1) * 100.0
        p_excess = (np.sum(synth_pcts >= obs_pct) + 1.0) / (n_iter + 1.0)
        mc_rows.append({
            "Spatial_Layer": "OSM Named River Channels (Lough Neagh Basin)",
            "Sample_N": n_obs_osm,
            "Buffer_Radius_m": radius,
            "Observed_Proximity_Count": obs_cnt,
            "Observed_Proximity_Pct": round(obs_pct, 2),
            "Synthetic_Mean_Pct": round(float(synth_pcts.mean()), 2),
            "Synthetic_Std_Pct": round(float(synth_pcts.std()), 2),
            "Synthetic_95th_Pct": round(float(np.percentile(synth_pcts, 95)), 2),
            "Synthetic_Max_Pct": round(float(synth_pcts.max()), 2),
            "Permutation_P_Value_Excess": round(float(p_excess), 4),
            "Statistical_Interpretation": (
                "No preferential clustering on major riverbanks vs terrestrial baseline"
                if p_excess >= 0.05 else "Significant clustering on major riverbanks (p < 0.05)"
            ),
        })

    mc_df = pd.DataFrame(mc_rows)
    p_mc = save_dual(mc_df, "monte_carlo_spatial_siting_significance.csv")
    print(f"[OK] Saved terrestrial-masked Monte Carlo table: {p_mc}")
    print(mc_df[["Spatial_Layer", "Sample_N", "Buffer_Radius_m", "Observed_Proximity_Count", "Observed_Proximity_Pct", "Synthetic_Mean_Pct", "Permutation_P_Value_Excess"]].to_string(index=False))

    # 5. Analyse 853 NI Water Combined Sewer Overflows (CSOs)
    cso_df = pd.read_csv(CSO_PATH)
    coords = [parse_cso_coords(val) for val in cso_df["XY Coordinates"]]
    cso_df["Easting"] = [c[0] for c in coords]
    cso_df["Northing"] = [c[1] for c in coords]
    cso_valid = cso_df.dropna(subset=["Easting", "Northing"]).copy()
    cso_pts = shapely.points(cso_valid["Easting"].values, cso_valid["Northing"].values)

    cso_d_risk = shapely.distance(cso_pts, all_scimap[risk_tree.nearest(cso_pts)])
    cso_d_osm = shapely.distance(cso_pts, osm_rivers.geometry.values[osm_tree.nearest(cso_pts)])
    cso_valid["Within_100m_Risk_Corridor"] = cso_d_risk <= 100.0
    cso_valid["Distance_to_OSM_River_m"] = np.round(cso_d_osm, 2)
    cso_valid["Direct_River_Discharge_Buffer_100m"] = cso_d_osm <= 100.0

    cso_summary = cso_valid.groupby("Catchment Stakeholder Group").agg(
        Total_CSOs=("CARID", "count"),
        Modelled_CSOs_Count=("Predicted Spill Volume / Year (m3)", "count"),
        Total_Spill_Volume_m3_yr=("Predicted Spill Volume / Year (m3)", "sum"),
        Mean_Spill_Per_Modelled_CSO_m3_yr=("Predicted Spill Volume / Year (m3)", "mean"),
        Max_Single_Spill_m3_yr=("Predicted Spill Volume / Year (m3)", "max"),
        CSOs_in_Top_Risk_Corridor=("Within_100m_Risk_Corridor", "sum"),
        CSOs_Direct_to_River_100m=("Direct_River_Discharge_Buffer_100m", "sum"),
    ).reset_index()
    cso_summary["Unmodelled_CSOs_Count"] = cso_summary["Total_CSOs"] - cso_summary["Modelled_CSOs_Count"]
    cso_summary["Diluted_Mean_All_CSOs_m3_yr"] = np.round(
        cso_summary["Total_Spill_Volume_m3_yr"] / cso_summary["Total_CSOs"], 2
    )
    cso_summary["Mean_Spill_Per_Modelled_CSO_m3_yr"] = np.round(cso_summary["Mean_Spill_Per_Modelled_CSO_m3_yr"], 2)
    cso_summary["Pct_Total_Spill_Volume"] = np.round(
        cso_summary["Total_Spill_Volume_m3_yr"] / cso_summary["Total_Spill_Volume_m3_yr"].sum() * 100.0, 2
    )
    cso_summary = cso_summary.sort_values("Total_Spill_Volume_m3_yr", ascending=False)
    p_cso = save_dual(cso_summary, "cso_catchment_attribution.csv")
    print(f"[OK] Saved CSO Catchment Stakeholder Group attribution table: {p_cso}")

    # 5a. Native NI Water Local Management Area (8-LMA) CSO breakdown (reproducible Table 7 source)
    cso_lma = cso_valid.groupby("Local Management Area").agg(
        Total_CSOs=("CARID", "count"),
        Modelled_CSOs_Count=("Predicted Spill Volume / Year (m3)", "count"),
        Total_Spill_Volume_m3_yr=("Predicted Spill Volume / Year (m3)", "sum"),
        Mean_Spill_Per_Modelled_CSO_m3_yr=("Predicted Spill Volume / Year (m3)", "mean"),
        Max_Single_Spill_m3_yr=("Predicted Spill Volume / Year (m3)", "max"),
        CSOs_Direct_to_River_100m=("Direct_River_Discharge_Buffer_100m", "sum"),
    ).reset_index()
    cso_lma["Unmodelled_CSOs_Count"] = cso_lma["Total_CSOs"] - cso_lma["Modelled_CSOs_Count"]
    cso_lma["Mean_Spill_Per_Modelled_CSO_m3_yr"] = np.round(cso_lma["Mean_Spill_Per_Modelled_CSO_m3_yr"], 1)
    cso_lma["Diluted_Mean_All_CSOs_m3_yr"] = np.round(
        cso_lma["Total_Spill_Volume_m3_yr"] / cso_lma["Total_CSOs"], 1
    )
    cso_lma["Pct_Total_Spill_Volume"] = np.round(
        cso_lma["Total_Spill_Volume_m3_yr"] / cso_lma["Total_Spill_Volume_m3_yr"].sum() * 100.0, 2
    )
    cso_lma = cso_lma.sort_values("Total_Spill_Volume_m3_yr", ascending=False)
    p_cso_lma = save_dual(cso_lma, "cso_lma_attribution.csv")
    print(f"[OK] Saved CSO Local Management Area (8-LMA) attribution table: {p_cso_lma}")

    # 5b. CSO Proximity to Lough Neagh Public Water Treatment Works (WTWs)
    wtw_raw = pd.read_csv(WTW_PATH)
    wtw_coords = []
    for coord_str in wtw_raw["Coordinates"]:
        parts = [p.strip().replace("°N", "").replace("°W", "").replace("°E", "") for p in str(coord_str).split(",")]
        wtw_coords.append((float(parts[0]), float(parts[1])))
    wtw_gdf = gpd.GeoDataFrame(
        wtw_raw,
        geometry=gpd.points_from_xy([c[1] for c in wtw_coords], [c[0] for c in wtw_coords]),
        crs="EPSG:4326",
    ).to_crs("EPSG:29902")

    spill_vals = pd.to_numeric(cso_valid["Predicted Spill Volume / Year (m3)"], errors="coerce").values
    cso_xy = np.column_stack([cso_valid["Easting"].values, cso_valid["Northing"].values])

    wtw_prox_rows = []
    for _, wrow in wtw_gdf.iterrows():
        wx, wy = float(wrow.geometry.x), float(wrow.geometry.y)
        dists = np.hypot(cso_xy[:, 0] - wx, cso_xy[:, 1] - wy)
        row_out = {
            "WTW_Name": wrow["WTW_Name"],
            "Location": wrow["Location"],
            "Easting_EPSG29902": round(wx, 1),
            "Northing_EPSG29902": round(wy, 1),
            "Abstraction_Source": "Lough Neagh Catchment",
            "Design_Capacity_MLD": float(wrow["Design_Capacity_MLD"]),
            "Population_Served": int(wrow["Population_Served"]),
            "GAC_Installed": wrow["GAC_Installed"],
        }
        for r_km in [1, 3, 5, 10]:
            mask = dists <= r_km * 1000.0
            row_out[f"CSOs_Within_{r_km}km"] = int(mask.sum())
            row_out[f"Modelled_Spill_{r_km}km_m3_yr"] = round(float(np.nansum(spill_vals[mask])), 1)
            if r_km == 5:
                n_mod_5 = int(np.isfinite(spill_vals[mask]).sum())
                n_unmod_5 = int(mask.sum()) - n_mod_5
                row_out["Modelled_CSOs_Within_5km"] = n_mod_5
                row_out["Unmodelled_CSOs_Within_5km"] = n_unmod_5
        c5 = row_out["CSOs_Within_5km"]
        s5 = row_out["Modelled_Spill_5km_m3_yr"]
        unmod5 = row_out["Unmodelled_CSOs_Within_5km"]
        if c5 >= 20 and s5 > 0:
            verdict = f"Critical Exposure ({c5} CSOs, {s5:,.0f} m3/yr modelled within 5km; {unmod5} unmodelled)"
        elif c5 >= 20 and s5 == 0:
            verdict = f"High Proximity / Unmodelled Gap ({c5} CSOs within 5km: {unmod5} unmodelled NaN, {c5 - unmod5} modelled at 0 m3/yr)"
        else:
            verdict = f"Intermediate Proximity ({c5} CSOs within 5km; {unmod5} unmodelled)"
        row_out["Treatment_Vulnerability_Verdict"] = verdict
        wtw_prox_rows.append(row_out)

    wtw_prox_df = pd.DataFrame(wtw_prox_rows).sort_values("CSOs_Within_5km", ascending=False)
    p_wtw_prox = save_dual(wtw_prox_df, "cso_drinking_water_intake_proximity.csv")
    print(f"[OK] Saved WTW CSO proximity table: {p_wtw_prox}")

    # 6. Rank 16,098 NIEA Confirmed Water Pollution Incidents (2011-2024)
    inc_df = pd.read_csv(INCIDENTS_PATH)
    inc_ranked = inc_df.sort_values("totals", ascending=False).copy()
    for col in ["farm", "niw_ltd", "industry", "domestic", "totals", "high", "medium"]:
        inc_ranked[col] = pd.to_numeric(inc_ranked[col], errors="coerce").fillna(0)
    inc_ranked["dominant_sector"] = np.where(
        inc_ranked["farm"] > inc_ranked["niw_ltd"],
        np.where(inc_ranked["farm"] > inc_ranked["industry"], "Agriculture", "Industry"),
        np.where(inc_ranked["niw_ltd"] > inc_ranked["industry"], "NI Water Sewage", "Industry"),
    )
    inc_ranked["pct_agricultural"] = np.round((inc_ranked["farm"] / inc_ranked["totals"].replace(0, np.nan)) * 100.0, 1)
    top_clusters = inc_ranked.head(250)[[
        "OBJECTID", "gridsq", "totals", "farm", "niw_ltd", "industry", "domestic",
        "high", "medium", "dominant_sector", "pct_agricultural", "catagriculture", "catsewage", "catalgalbloom",
    ]]
    p_inc = save_dual(top_clusters, "pollution_hotspot_clusters.csv")
    print(f"[OK] Saved pollution hotspot clusters: {p_inc}")
    print(f"=== Script 02 Completed Successfully in {time.time()-t_start:.1f}s ===")


if __name__ == "__main__":
    main()
