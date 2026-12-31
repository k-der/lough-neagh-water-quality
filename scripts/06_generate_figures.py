#!/usr/bin/env python3
"""
Script 06: Publication-Quality Master Figures (Figures 1–6)
Part of the Lough Neagh Open-Source Catchment Data Architecture (Version 1.0)

Outputs: figures/figure_01_tributary_loads.{pdf,png}
         figures/figure_02_spatial_risk_overlay.{pdf,png}
         figures/figure_03_crisis_catalyst_timeline.{pdf,png}
         figures/figure_04_policy_and_subsidies.{pdf,png}
         figures/figure_05_drinking_water_and_biodiversity.{pdf,png}
         figures/figure_06_lake_recovery_scenarios.{pdf,png}
"""

import os
import sys
import json
import time
import shutil
import tempfile
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D

# Configure Matplotlib for publication-grade scientific graphics
plt.rcParams['font.sans-serif'] = 'Helvetica, Arial, DejaVu Sans, Bitstream Vera Sans'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['axes.edgecolor'] = '#BDC3C7'
plt.rcParams['axes.linewidth'] = 0.8
plt.rcParams['grid.color'] = '#E2E8F0'
plt.rcParams['grid.linestyle'] = '--'
plt.rcParams['grid.linewidth'] = 0.6
plt.rcParams['figure.titlesize'] = 16
plt.rcParams['figure.titleweight'] = 'bold'
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.titleweight'] = 'bold'
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['axes.labelweight'] = 'medium'
plt.rcParams['xtick.labelsize'] = 9
plt.rcParams['ytick.labelsize'] = 9

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
DATA_RAW = os.path.join(BASE_DIR, "data", "raw")
DATA_PROC = os.path.join(BASE_DIR, "data", "processed")
FIGURES_DIR = os.path.join(BASE_DIR, "figures")
TABLES_DIR = os.path.join(BASE_DIR, "tables")
SPATIAL_DIR = os.path.join(DATA_RAW, "spatial_catchment")
PLANNING_DIR = os.path.join(DATA_RAW, "planning_records")
DISCHARGES_DIR = os.path.join(DATA_RAW, "discharges_and_consents")
SOIL_DIR = os.path.join(DATA_RAW, "soil_nutrient_saturation")
BIODIV_DIR = os.path.join(DATA_RAW, "biodiversity_and_fish_kills")
DRINKING_DIR = os.path.join(DATA_RAW, "drinking_water_impacts")
POLICY_DIR = os.path.join(DATA_RAW, "policy_and_audit_reports")
AGRI_DIR = os.path.join(DATA_RAW, "agriculture_pressures")

os.makedirs(FIGURES_DIR, exist_ok=True)


def save_figure_dual(out_png_path, dpi=300):
    """Stage PNG/PDF saves in system temp dir before copying to avoid cloud-sync FUSE timeouts."""
    base_name = os.path.basename(out_png_path)
    tmp_dir = tempfile.gettempdir()
    tmp_png = os.path.join(tmp_dir, base_name)
    tmp_pdf = os.path.join(tmp_dir, base_name.replace(".png", ".pdf"))
    plt.savefig(tmp_png, dpi=dpi)
    plt.savefig(tmp_pdf, dpi=dpi)
    shutil.copy2(tmp_png, out_png_path)
    shutil.copy2(tmp_pdf, out_png_path.replace(".png", ".pdf"))

# Common Palette & Styles
BASIN_COLORS = {
    "Blackwater": "#C0392B",      # Deep Crimson (Dominant source)
    "Ballinderry": "#2980B9",     # Marine Blue
    "Upper Bann": "#27AE60",      # Forest Green
    "Six Mile Water": "#E67E22",  # Amber/Orange
    "Moyola": "#8E44AD",          # Amethyst Purple
    "Main": "#16A085"             # Teal
}


# ==============================================================================
# FIGURE 1: Tributary Load Rankings & 35-Year Trends
# ==============================================================================
def generate_figure_01():
    print("[*] Generating Figure 1: Tributary Load Rankings & 35-Year Trends...")
    ranking_path = os.path.join(TABLES_DIR, "tributary_ranking_matrix.csv")
    annual_path = os.path.join(TABLES_DIR, "tributary_annual_loads_1990_2024.csv")
    envelope_path = os.path.join(TABLES_DIR, "tributary_storm_uncertainty_envelope.csv")

    ranking_df = pd.read_csv(ranking_path)
    annual_df = pd.read_csv(annual_path)
    env_df = pd.read_csv(envelope_path)

    fig, axs = plt.subplots(2, 2, figsize=(16, 12), dpi=300)
    fig.suptitle("Lough Neagh Inflowing Tributary Nutrients: 35-Year Mass Flux & Catchment Dynamics (1990–2024)",
                 fontsize=15, fontweight="bold", y=0.98)

    # --------------------------------------------------------------------------
    # Panel A: Mean Annual SRP Mass Flux & Catchment Share (%)
    # --------------------------------------------------------------------------
    ax_a = axs[0, 0]
    ranking_sorted = ranking_df.sort_values(by="Mean_Annual_SRP_Tonnes", ascending=True)
    y_pos = np.arange(len(ranking_sorted))
    colors = [BASIN_COLORS.get(b, "#34495E") for b in ranking_sorted["PrimaryBasin"]]

    bars = ax_a.barh(y_pos, ranking_sorted["Mean_Annual_SRP_Tonnes"], color=colors, height=0.65, edgecolor="none")
    ax_a.set_yticks(y_pos)
    ax_a.set_yticklabels(ranking_sorted["PrimaryBasin"], fontweight="bold")
    ax_a.set_xlabel("Mean Annual Soluble Reactive Phosphorus Load (Tonnes SRP / yr)")
    ax_a.set_title("A. Mean Tributary SRP Loading & Catchment Mass Share (%)", loc="left", fontweight="bold")
    ax_a.grid(True, axis="x", linestyle="--", alpha=0.5)

    for i, bar in enumerate(bars):
        val = ranking_sorted.iloc[i]["Mean_Annual_SRP_Tonnes"]
        pct = ranking_sorted.iloc[i]["Pct_Catchment_SRP_Share"]
        ax_a.text(val + 1.5, bar.get_y() + bar.get_height() / 2,
                  f"{val:.1f} t/yr  ({pct:.1f}%)",
                  va="center", ha="left", fontsize=9, fontweight="bold", color="#2C3E50")

    ax_a.set_xlim(0, 115)
    bw_idx = int(ranking_sorted.index.get_loc(ranking_sorted[ranking_sorted["PrimaryBasin"] == "Blackwater"].index[0]))
    bw_row_a = ranking_sorted.iloc[bw_idx]
    bw_srp_val = float(bw_row_a["Mean_Annual_SRP_Tonnes"])
    bw_share_val = float(bw_row_a["Pct_Catchment_SRP_Share"])
    ax_a.annotate(f"River Blackwater delivers\n{bw_share_val:.1f}% of all tributary SRP",
                  xy=(bw_srp_val, bw_idx), xytext=(65, 3.8),
                  arrowprops=dict(arrowstyle="->", color="#C0392B", lw=1.5),
                  fontsize=9.5, fontweight="bold", color="#C0392B",
                  bbox=dict(boxstyle="round,pad=0.4", fc="#FDEDEC", ec="#E6B0AA"))

    # --------------------------------------------------------------------------
    # Panel B: Sub-Catchment SRP Export Intensity (kg/ha/yr)
    # --------------------------------------------------------------------------
    ax_b = axs[0, 1]
    export_sorted = ranking_df.sort_values(by="Mean_SRP_Export_kg_ha_yr", ascending=False)
    x_pos = np.arange(len(export_sorted))
    export_colors = [BASIN_COLORS.get(b, "#34495E") for b in export_sorted["PrimaryBasin"]]

    bars_b = ax_b.bar(x_pos, export_sorted["Mean_SRP_Export_kg_ha_yr"], color=export_colors, width=0.6, edgecolor="none")
    ax_b.set_xticks(x_pos)
    ax_b.set_xticklabels(export_sorted["PrimaryBasin"], rotation=25, ha="right", fontweight="bold")
    ax_b.set_ylabel("Catchment Export Coefficient (kg SRP / ha / yr)")
    ax_b.set_title("B. Diffuse Leaching Intensity per Hectare of Catchment", loc="left", fontweight="bold")
    ax_b.grid(True, axis="y", linestyle="--", alpha=0.5)

    for i, bar in enumerate(bars_b):
        val = export_sorted.iloc[i]["Mean_SRP_Export_kg_ha_yr"]
        ax_b.text(bar.get_x() + bar.get_width() / 2, val + 0.015,
                  f"{val:.2f}",
                  ha="center", va="bottom", fontsize=9, fontweight="bold", color="#2C3E50")

    ax_b.axhline(0.50, color="#E74C3C", linestyle=":", linewidth=1.2, label="Critical Leaching Threshold (0.50 kg/ha/yr)")
    ax_b.set_ylim(0, 0.82)
    ax_b.legend(loc="upper right", frameon=True, fontsize=8.5)

    # --------------------------------------------------------------------------
    # Panel C: 35-Year Long-Term Tributary SRP Loading Trajectories (1990–2024)
    # --------------------------------------------------------------------------
    ax_c = axs[1, 0]
    for basin, grp in annual_df.groupby("PrimaryBasin"):
        grp_sorted = grp.sort_values("Year")
        c = BASIN_COLORS.get(basin, "#34495E")
        lw = 2.4 if basin == "Blackwater" else 1.5
        ax_c.plot(grp_sorted["Year"], grp_sorted["Annual_SRP_Load_Sampled_Tonnes"],
                  label=basin, color=c, linewidth=lw, marker="o" if basin == "Blackwater" else "None", markersize=3.5)

    ax_c.set_xlabel("Hydrometric Year")
    ax_c.set_ylabel("Annual SRP Load (Tonnes SRP / yr)")
    ax_c.set_title("C. 35-Year Annual SRP Load Trajectories (1990–2024)", loc="left", fontweight="bold")
    ax_c.grid(True, linestyle="--", alpha=0.5)
    ax_c.set_xlim(1989, 2025)
    ax_c.set_ylim(0, 160)
    ax_c.legend(loc="upper right", ncol=2, frameon=True, fontsize=8.5)

    # Add dynamic trend note computed directly from ranking_df
    bw_row = ranking_df[ranking_df["PrimaryBasin"] == "Blackwater"].iloc[0]
    bw_p = float(bw_row["P_Value_SRP"])
    bw_sen = float(bw_row["Sen_Slope_SRP_Tonnes_yr"])
    ax_c.text(1991, 145, f"Blackwater: Persistent Dominance (p = {bw_p:.3f}, Sen = {bw_sen:.2f} t/yr)\nOther basins: Modest decreases, but total load remains severely enriched",
              fontsize=8.5, bbox=dict(boxstyle="round,pad=0.3", fc="#F8F9F9", ec="#BDC3C7"))

    # --------------------------------------------------------------------------
    # Panel D: Storm Rating-Curve Upper Bound vs Discrete Sampled Envelope
    # --------------------------------------------------------------------------
    ax_d = axs[1, 1]
    env_sorted = env_df.sort_values(by="Conservative_Sampled_SRP_Tonnes_yr", ascending=False)
    x = np.arange(len(env_sorted))
    width = 0.35

    ax_d.bar(x - width/2, env_sorted["Conservative_Sampled_SRP_Tonnes_yr"], width,
             label="Conservative Sampled Load (FWMC)", color="#2C3E50", alpha=0.85)
    ax_d.bar(x + width/2, env_sorted["Storm_Modelled_SRP_Tonnes_yr"], width,
             label="Rating-Curve Storm-Modelled Upper Bound", color="#E67E22", alpha=0.85)

    ax_d.set_xticks(x)
    ax_d.set_xticklabels(env_sorted["PrimaryBasin"], rotation=25, ha="right", fontweight="bold")
    ax_d.set_ylabel("Mean Annual SRP Load (Tonnes / yr)")
    ax_d.set_title("D. Storm Spate Uncertainty Envelope (Under-Sampled High-Flow Discharge)", loc="left", fontweight="bold")
    ax_d.grid(True, axis="y", linestyle="--", alpha=0.5)
    ax_d.legend(loc="upper right", frameon=True, fontsize=8.5)

    for i in range(len(env_sorted)):
        ratio = env_sorted.iloc[i]["Underestimation_Ratio_Storm_to_Sampled"]
        diff_pct = (ratio - 1.0) * 100
        y_max = max(env_sorted.iloc[i]["Conservative_Sampled_SRP_Tonnes_yr"],
                    env_sorted.iloc[i]["Storm_Modelled_SRP_Tonnes_yr"])
        sign = "+" if diff_pct > 0 else ""
        ax_d.text(x[i], y_max + 2.5, f"{sign}{diff_pct:.1f}%", ha="center", fontsize=8, fontweight="bold", color="#7F8C8D")

    plt.tight_layout(rect=[0, 0.02, 1, 0.96])
    out_fig = os.path.join(FIGURES_DIR, "figure_01_tributary_loads.png")
    save_figure_dual(out_fig, dpi=300)
    plt.close()
    print(f"[OK] Figure 1 saved to: {out_fig}")


# ==============================================================================
# FIGURE 2: Spatial Conflict Map - Planning & CSOs vs Catchment Geographies
# ==============================================================================
def generate_figure_02():
    print("[*] Generating Figure 2: Spatial Conflict Map - Planning & CSOs vs Catchment Geographies...")
    lma_path = os.path.join(SPATIAL_DIR, "northern_ireland_local_management_areas", "LocalManagementArea.shp")
    lake_path = os.path.join(SPATIAL_DIR, "lake_water_bodies1.geojson")
    rivers_path = os.path.join(SPATIAL_DIR, "wfd_river_water_bodiesnd_cycle1.geojson")
    rivers_osm_path = os.path.join(SPATIAL_DIR, "lough_neagh_catchment_rivers_osm.geojson")
    planning_path = os.path.join(TABLES_DIR, "planning_in_diffuse_risk_zones.csv")
    cso_path = os.path.join(DISCHARGES_DIR, "ni_water_storm_overflows", "lough_neagh_catchment_modelled_storm_overflows.csv")
    incidents_path = os.path.join(DISCHARGES_DIR, "niea_pollution_incidents_2011_2024.csv")

    fig = plt.figure(figsize=(18, 14), dpi=300)
    gs = fig.add_gridspec(2, 2, width_ratios=[1.3, 1.0], height_ratios=[1.0, 1.0], hspace=0.25, wspace=0.20)
    fig.suptitle("Catchment Spatial Pressures: Intensive Agriculture, Storm Overflows & Confirmed Incidents",
                 fontsize=15, fontweight="bold", y=0.98)

    # --------------------------------------------------------------------------
    # Panel A: Spatial Conflict Map (GeoPandas Catchment Layout)
    # --------------------------------------------------------------------------
    ax_map = fig.add_subplot(gs[:, 0])
    ax_map.set_title("A. Spatial Conflict Map: Intensive Livestock Planning & Storm Overflows", loc="left", fontweight="bold")

    # Load spatial boundary layers
    if os.path.exists(lma_path) and os.path.exists(lake_path):
        lma = gpd.read_file(lma_path)
        lakes = gpd.read_file(lake_path)
        neagh_lake = lakes[lakes["Area_km2"] > 300]
        
        # 1. Background: Surrounding Northern Ireland in neutral soft gray
        lma.plot(ax=ax_map, facecolor="#F4F6F6", edgecolor="#D5DBDB", linewidth=0.5, zorder=1)

        # 2. Lough Neagh Catchment Sub-Basins in subtle, distinct pastel tones
        basin_colors = {
            "River Blackwater": "#FDF2E9",
            "Upper Bann": "#EAFAF1",
            "Braid and Main": "#FEF9E7",
            "Ballinderry": "#F5EEF8",
            "Six Mile Water": "#E8F8F5",
            "Moyola": "#FDEDEC",
            "Lough Neagh": "#EBF5FB",
            "Lower Bann": "#F8F9F9"
        }
        neagh_sub = lma[lma["CSG"].str.contains("Neagh", na=False)].dissolve(by="NAME", as_index=False)
        for _, row in neagh_sub.iterrows():
            color = basin_colors.get(row["NAME"], "#FFFFFF")
            gpd.GeoSeries([row["geometry"]]).plot(ax=ax_map, facecolor=color, edgecolor="#BDC3C7",
                                                  linewidth=0.7, linestyle="--", zorder=2)

        catchment_union = neagh_sub.dissolve()

        # 3. Outer Catchment Perimeter: Strong dark navy border
        catchment_union.boundary.plot(ax=ax_map, edgecolor="#1B2631", linewidth=1.6, linestyle="-", zorder=3)

        # 4. Actual Linear River Networks: Tributaries and Major Arteries
        if os.path.exists(rivers_osm_path):
            rivers_osm = gpd.read_file(rivers_osm_path)
            major_pattern = "Blackwater|Bann|Maine|Ballinderry|Moyola|Six Mile|Braid|Callan"
            is_major = rivers_osm["name"].str.contains(major_pattern, case=False, na=False)
            tributaries = rivers_osm[~is_major]
            majors = rivers_osm[is_major]

            tributaries.plot(ax=ax_map, color="#5DADE2", linewidth=0.8, alpha=0.7, zorder=4, label="Tributary Streams")
            majors.plot(ax=ax_map, color="#1A5276", linewidth=1.4, alpha=0.9, zorder=4, label="Major River Arteries")

        # 5. Lough Neagh Lake: Sole prominent blue water body
        neagh_lake.plot(ax=ax_map, facecolor="#2980B9", edgecolor="#154360", linewidth=1.5, zorder=5)

    # Plot Planning Applications
    if os.path.exists(planning_path):
        planning_df = pd.read_csv(planning_path)
        poultry = planning_df[planning_df["Category"].str.contains("Poultry", case=False, na=False)]
        dairy = planning_df[planning_df["Category"].str.contains("Dairy|Cattle|Slurry", case=False, na=False)]
        biogas = planning_df[planning_df["Category"].str.contains("Digester|Biogas", case=False, na=False)]

        # High-contrast symbols for intensive agriculture
        ax_map.scatter(poultry["Easting"], poultry["Northing"], c="#E67E22", s=26, alpha=0.85, marker="^",
                       label="Poultry / Broiler Unit", zorder=6)
        ax_map.scatter(dairy["Easting"], dairy["Northing"], c="#27AE60", s=26, alpha=0.85, marker="s",
                       label="Dairy / Cattle / Slurry", zorder=6)
        ax_map.scatter(biogas["Easting"], biogas["Northing"], c="#8E44AD", s=34, alpha=0.9, marker="D",
                       label="AD Biogas / Digester", zorder=6)

        # Highlight sites within 100m of SciMAP top-decile diffuse runoff pathways (GRIDCODE >= 90)
        high_risk_plan = planning_df[planning_df["Within_100m_Risk_Corridor"] == True]
        ax_map.scatter(high_risk_plan["Easting"], high_risk_plan["Northing"],
                       facecolors="none", edgecolors="#C0392B", s=70, linewidth=1.2,
                       label=f"Facility ≤100m of SciMAP Top-10% Pathway (n={len(high_risk_plan)})", zorder=7)

    # Plot CSOs
    if os.path.exists(cso_path):
        cso_df = pd.read_csv(cso_path)
        coords = cso_df["XY Coordinates"].dropna().str.split(",", expand=True)
        cso_df["Easting"] = pd.to_numeric(coords[0], errors="coerce")
        cso_df["Northing"] = pd.to_numeric(coords[1], errors="coerce")
        cso_clean = cso_df.dropna(subset=["Easting", "Northing", "Predicted Spill Volume / Year (m3)"])

        # Size by spill volume
        sizes = np.clip(cso_clean["Predicted Spill Volume / Year (m3)"] / 7000, 10, 150)
        ax_map.scatter(cso_clean["Easting"], cso_clean["Northing"],
                       c="#2C3E50", s=sizes, alpha=0.45, edgecolor="#17202A", linewidth=0.4,
                       label="NI Water CSO (sized by spill m³/yr)", zorder=5)

    ax_map.set_xlim(240000, 340000)
    ax_map.set_ylim(322000, 446000)
    ax_map.set_aspect("equal")
    ax_map.set_xlabel("Irish Grid Easting (m)", fontsize=9)
    ax_map.set_ylabel("Irish Grid Northing (m)", fontsize=9)
    ax_map.legend(loc="lower left", frameon=True, fontsize=8.2, framealpha=0.95)

    # Sub-basin text annotations with clear callout boxes
    bbox_lake = dict(boxstyle="round,pad=0.3", fc="#D4E6F1", ec="#2980B9", alpha=0.9)
    bbox_box = dict(boxstyle="round,pad=0.25", fc="white", ec="#BDC3C7", alpha=0.88)

    ax_map.text(304000, 376000, "Lough Neagh\n(383 km²)", fontsize=9.5, fontweight="bold", color="#154360", ha="center", bbox=bbox_lake, zorder=8)
    ax_map.text(268000, 355000, "River Blackwater\n94.8 t/yr (48.9%)", fontsize=8.5, fontweight="bold", color="#922B21", ha="center", bbox=bbox_box, zorder=8)
    ax_map.text(276000, 385000, "Ballinderry\n27.7 t/yr (14.3%)", fontsize=8, fontweight="bold", color="#512E5F", ha="center", bbox=bbox_box, zorder=8)
    ax_map.text(312000, 345000, "Upper Bann\n22.0 t/yr (11.4%)", fontsize=8.5, fontweight="bold", color="#196F3D", ha="center", bbox=bbox_box, zorder=8)
    ax_map.text(324000, 396000, "Six Mile Water\n20.3 t/yr (10.5%)", fontsize=8, fontweight="bold", color="#A04000", ha="center", bbox=bbox_box, zorder=8)
    ax_map.text(280000, 402000, "Moyola\n15.1 t/yr (7.8%)", fontsize=8, fontweight="bold", color="#1A5276", ha="center", bbox=bbox_box, zorder=8)
    ax_map.text(300000, 412000, "Braid & Main\n14.1 t/yr (7.3%)", fontsize=8.5, fontweight="bold", color="#7D6608", ha="center", bbox=bbox_box, zorder=8)

    # North Arrow & Scale Bar (positioned in top corners to avoid legend overlap)
    ax_map.annotate("", xy=(0.94, 0.96), xytext=(0.94, 0.915), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="-|>", lw=2.0, color="#2C3E50", mutation_scale=14), zorder=10)
    ax_map.text(0.94, 0.885, "N", transform=ax_map.transAxes, fontsize=11, fontweight="bold",
                ha="center", va="center", color="#2C3E50", zorder=10)

    scale_x = 246000
    scale_y = 432000
    ax_map.plot([scale_x, scale_x + 20000], [scale_y, scale_y], color="#2C3E50", linewidth=2.5, zorder=9)
    ax_map.plot([scale_x, scale_x], [scale_y - 1200, scale_y + 1200], color="#2C3E50", linewidth=2.0, zorder=9)
    ax_map.plot([scale_x + 20000, scale_x + 20000], [scale_y - 1200, scale_y + 1200], color="#2C3E50", linewidth=2.0, zorder=9)
    ax_map.text(scale_x + 10000, scale_y + 1800, "20 km", ha="center", fontsize=8.5, fontweight="bold", color="#2C3E50", zorder=9)

    # --------------------------------------------------------------------------
    # Panel B: Planning Proximity to SciMAP Top-Decile Diffuse Pathways (3 LMAs)
    # --------------------------------------------------------------------------
    ax_b = fig.add_subplot(gs[0, 1])
    if os.path.exists(planning_path):
        p_df = pd.read_csv(planning_path)
        p_sub = p_df[p_df["In_SciMAP_Covered_LMAs"] == True]
        within_100 = int(p_sub["Within_100m_Risk_Corridor"].sum())
        within_250 = int(p_sub["Within_250m_Risk_Corridor"].sum())
        within_500 = int(p_sub["Within_500m_Risk_Corridor"].sum())
        total_p = len(p_sub)

        categories = ["≤ 100 m\nSciMAP Top-10%", "≤ 250 m\nSciMAP Top-10%", "≤ 500 m\nSciMAP Top-10%"]
        counts = [within_100, within_250, within_500]
        pcts = [c / total_p * 100 for c in counts]

        bars_prox = ax_b.bar(categories, pcts, color=["#E74C3C", "#E67E22", "#F39C12"], width=0.52, edgecolor="none", label="Observed Planning Sites")
        # Overlay terrestrial land-masked null expectation from Monte Carlo table
        mc_path = os.path.join(TABLES_DIR, "monte_carlo_spatial_siting_significance.csv")
        if os.path.exists(mc_path):
            mc_df = pd.read_csv(mc_path)
            mc_sub = mc_df[mc_df["Spatial_Layer"].str.contains("SciMAP", na=False)].sort_values("Buffer_Radius_m")
            if len(mc_sub) == 3:
                ax_b.plot(np.arange(3), mc_sub["Synthetic_Mean_Pct"].values, color="#2C3E50", marker="o",
                          linestyle="--", linewidth=1.8, markersize=6, label="Terrestrial Land Null (10k MC)")

        ax_b.set_ylabel("Percentage of Sites (%)")
        ax_b.set_title(f"B. Proximity to SciMAP Top-10% Runoff Pathways (3 Mapped LMAs, N = {total_p})", loc="left", fontweight="bold")
        ax_b.grid(True, axis="y", linestyle="--", alpha=0.5)
        ax_b.set_ylim(0, 118)
        ax_b.legend(loc="lower right", frameon=True, fontsize=8.0)

        for i, bar in enumerate(bars_prox):
            ax_b.text(bar.get_x() + bar.get_width() / 2, pcts[i] + 3.0,
                      f"{counts[i]}/{total_p} ({pcts[i]:.1f}%)", ha="center", fontsize=8.8, fontweight="bold", color="#2C3E50")

        ax_b.annotate("Landscape-ubiquitous connectivity:\n93.5% of sites sit ≤250m of top-decile\nrunoff paths (terrestrial baseline: 94.2%)",
                      xy=(1, pcts[1]), xytext=(0.05, 76),
                      arrowprops=dict(arrowstyle="->", color="#C0392B", lw=1.2),
                      fontsize=8.0, fontweight="bold", color="#78281F",
                      bbox=dict(boxstyle="round,pad=0.3", fc="#FDEDEC", ec="#E6B0AA"))

    # --------------------------------------------------------------------------
    # Panel C: Modelled Storm Overflow Spill Volumes & Hotspots
    # --------------------------------------------------------------------------
    ax_c = fig.add_subplot(gs[1, 1])
    if os.path.exists(cso_path):
        c_df = pd.read_csv(cso_path)
        group_vols = c_df.groupby("Catchment Stakeholder Group")["Predicted Spill Volume / Year (m3)"].sum() / 1e6

        x_cso = np.arange(len(group_vols))
        bars_cso = ax_c.bar(x_cso, group_vols.values, color=["#2980B9", "#27AE60"], width=0.5, edgecolor="none")
        ax_c.set_xticks(x_cso)
        ax_c.set_xticklabels(group_vols.index, fontweight="bold")
        ax_c.set_ylabel("Total Annual Spill Volume (Million m³ / yr)")
        ax_c.set_title("C. NI Water Modelled CSO Spills by Catchment Stakeholder Group", loc="left", fontweight="bold")
        ax_c.grid(True, axis="y", linestyle="--", alpha=0.5)
        ax_c.set_ylim(0, 3.2)

        for i, bar in enumerate(bars_cso):
            val = group_vols.iloc[i]
            pct = val / group_vols.sum() * 100
            ax_c.text(bar.get_x() + bar.get_width() / 2, val + 0.08,
                      f"{val:.2f}M m³/yr\n({pct:.1f}%)", ha="center", fontsize=8.5, fontweight="bold", color="#2C3E50")

        # Inset text for total
        total_spill = group_vols.sum()
        ax_c.text(0.98, 0.92, f"Total Catchment Spills:\n{total_spill:.2f} Million m³/yr\nacross 853 CSOs",
                  transform=ax_c.transAxes, ha="right", va="top", fontsize=8.5,
                  bbox=dict(boxstyle="round,pad=0.4", fc="#EBF5FB", ec="#AED6F1"))

    plt.tight_layout(rect=[0, 0.02, 1, 0.96])
    out_fig = os.path.join(FIGURES_DIR, "figure_02_spatial_risk_overlay.png")
    save_figure_dual(out_fig, dpi=300)
    plt.close()
    print(f"[OK] Figure 2 saved to: {out_fig}")


# ==============================================================================
# FIGURE 3: The 2023–2026 Crisis Catalyst & Thermal Threshold Dynamics
# ==============================================================================
def generate_figure_03():
    print("[*] Generating Figure 3: The 2023–2026 Crisis Catalyst & Thermal Threshold Dynamics...")
    timeline_path = os.path.join(TABLES_DIR, "crisis_timeline_daily_2021_2026.csv")
    fit_path = os.path.join(TABLES_DIR, "thermal_threshold_fit.json")
    val_path = os.path.join(TABLES_DIR, "sentinel_insitu_cross_validation.csv")

    df = pd.read_csv(timeline_path)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    with open(fit_path, "r") as f:
        fit_data = json.load(f)

    fig = plt.figure(figsize=(18, 12), dpi=300)
    gs = fig.add_gridspec(4, 3, width_ratios=[1.8, 1.8, 1.4], hspace=0.30, wspace=0.25)
    fig.suptitle("The Limnological Trigger Mechanism: Antecedent Flushing, Thermal Threshold & Cyanobacteria Surges",
                 fontsize=15, fontweight="bold", y=0.98)

    # --------------------------------------------------------------------------
    # Panel A: Antecedent Precipitation Index & Rainfall (2021–2026)
    # --------------------------------------------------------------------------
    ax_a = fig.add_subplot(gs[0, :2])
    ax_a.bar(df["date"], df["precip_sum_mm"], color="#AED6F1", width=1.0, alpha=0.6, label="Daily Precipitation (mm)")
    ax_a.plot(df["date"], df["api_30d_mm"], color="#2980B9", linewidth=1.4, label="API 30-Day Soil Moisture Index")
    ax_a.plot(df["date"], df["api_90d_mm"], color="#1B4F72", linewidth=1.6, linestyle="--", label="API 90-Day Deep Saturation Index")
    ax_a.set_ylabel("Rainfall / API (mm)")
    ax_a.set_title("A. Catchment Meteorological Forcing: Rainfall Spates & Soil Saturation Index (Aldergrove 2021–2026)",
                   loc="left", fontweight="bold")
    ax_a.grid(True, linestyle="--", alpha=0.5)
    ax_a.legend(loc="upper right", frameon=True, fontsize=8.2, ncol=3)
    ax_a.set_ylim(0, 140)

    # Annotate wet winter
    ax_a.axvspan(pd.Timestamp("2022-10-01"), pd.Timestamp("2023-03-31"), color="#EBF5FB", alpha=0.5)
    ax_a.text(pd.Timestamp("2022-11-15"), 110, "Extreme Autumn/Winter Wet Period:\nSoil Matrix Saturated; Soluble P Flushed",
              fontsize=8.5, fontweight="bold", color="#1B4F72",
              bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#AED6F1"))

    # --------------------------------------------------------------------------
    # Panel B: Lake Water Temperature (°C) & Critical 15.0°C Trigger
    # --------------------------------------------------------------------------
    ax_b = fig.add_subplot(gs[1, :2], sharex=ax_a)
    ax_b.plot(df["date"], df["temp_max_c"], color="#BDC3C7", linewidth=0.8, alpha=0.6, label="Air Temp Max (°C)")
    ax_b.plot(df["date"], df["buoy_water_temp_c"], color="#E67E22", linewidth=1.8, label="Buoy Water Temp 0.5–1.5m (°C)")

    # 15.0 C line
    ax_b.axhline(15.0, color="#C0392B", linestyle="--", linewidth=1.3, label="Critical Thermal Trigger T_crit (15.0°C)")
    ax_b.fill_between(df["date"], 15.0, df["buoy_water_temp_c"],
                     where=(df["buoy_water_temp_c"] >= 15.0), color="#FDEDEC", alpha=0.8)

    ax_b.set_ylabel("Temperature (°C)")
    ax_b.set_title("B. Epilimnetic Water Temperature: Breaching the 15.0°C Micro-Stratification Threshold",
                   loc="left", fontweight="bold")
    ax_b.grid(True, linestyle="--", alpha=0.5)
    ax_b.legend(loc="upper right", frameon=True, fontsize=8.2, ncol=3)
    ax_b.set_ylim(0, 26)

    # Annotate heatwaves
    ax_b.annotate("June 2023 Heatwave\n(Water > 20°C; T > T_crit)",
                  xy=(pd.Timestamp("2023-06-20"), 22), xytext=(pd.Timestamp("2023-01-01"), 23),
                  arrowprops=dict(arrowstyle="->", color="#C0392B", lw=1.2),
                  fontsize=8.5, fontweight="bold", color="#C0392B")

    # --------------------------------------------------------------------------
    # Panel C: Dissolved Oxygen Saturation & Phycocyanin Spikes
    # --------------------------------------------------------------------------
    ax_c = fig.add_subplot(gs[2, :2], sharex=ax_a)
    ax_c.plot(df["date"], df["buoy_do_sat_pct"], color="#27AE60", linewidth=1.4, label="Dissolved Oxygen (% Saturation)")
    ax_c.axhline(100.0, color="#7F8C8D", linestyle=":", linewidth=1.0)
    ax_c.axhline(60.0, color="#E74C3C", linestyle="--", linewidth=1.1, label="Hypoxia Warning Level (60% Sat)")

    ax_c.set_ylabel("DO Saturation (%)")
    ax_c.set_title("C. Lake Geochemical Dynamics: Photosynthetic DO Supersaturation & Nocturnal Drops",
                   loc="left", fontweight="bold")
    ax_c.grid(True, linestyle="--", alpha=0.5)
    ax_c.legend(loc="upper right", frameon=True, fontsize=8.2)
    ax_c.set_ylim(40, 140)

    # --------------------------------------------------------------------------
    # Panel D: Sentinel-2 Satellite Bloom Detection (Mean NDVI & Coverage %)
    # --------------------------------------------------------------------------
    ax_d = fig.add_subplot(gs[3, :2], sharex=ax_a)
    val_df = pd.read_csv(val_path)
    val_df["Capture_Date"] = pd.to_datetime(val_df["Capture_Date"])

    ax_d.scatter(val_df["Capture_Date"], val_df["Fraction_NDVI_Above_0_40_pct"],
                 color="#C0392B", s=90, zorder=5, label="Sentinel-2 Bloom Area Fraction (% > 0.40 NDVI)")
    ax_d.vlines(val_df["Capture_Date"], 0, val_df["Fraction_NDVI_Above_0_40_pct"],
                color="#C0392B", linestyle="-", linewidth=1.5, alpha=0.7)

    for i, row in val_df.iterrows():
        ax_d.text(row["Capture_Date"], row["Fraction_NDVI_Above_0_40_pct"] + 4,
                  f"{row['Fraction_NDVI_Above_0_40_pct']:.1f}%\n(NDVI {row['NDVI_Mean']:.2f})",
                  ha="center", fontsize=7.5, fontweight="bold", color="#78281F")

    ax_d.set_ylabel("Lake Bloom Area (%)")
    ax_d.set_xlabel("Date (2021–2026)")
    ax_d.set_title("D. Sentinel-2 Satellite Verifications: Lake Surface Scum Coverage (%)", loc="left", fontweight="bold")
    ax_d.grid(True, linestyle="--", alpha=0.5)
    ax_d.set_ylim(0, 115)
    ax_d.legend(loc="upper left", frameon=True, fontsize=8.2)

    # --------------------------------------------------------------------------
    # Panel E: Empirical Logistic Thermal Growth Curve (Right Column)
    # --------------------------------------------------------------------------
    ax_e = fig.add_subplot(gs[:, 2])

    clean_fit = df.dropna(subset=["buoy_water_temp_c", "buoy_bga_pc_rfu"])
    ax_e.scatter(clean_fit["buoy_water_temp_c"], clean_fit["buoy_bga_pc_rfu"],
                 color="#34495E", s=20, alpha=0.5, edgecolor="none", label=f"Buoy In-Situ Obs (N = {fit_data['observations_count']})")

    # Plot fitted logistic curve
    t_range = np.linspace(clean_fit["buoy_water_temp_c"].min(), clean_fit["buoy_water_temp_c"].max(), 200)
    L = fit_data["carrying_capacity_L"]
    k = fit_data["steepness_k"]
    t_crit = fit_data["thermal_breakpoint_T_crit_C"]
    pc_fit = L / (1 + np.exp(-k * (t_range - t_crit)))

    ax_e.plot(t_range, pc_fit, color="#C0392B", linewidth=2.8,
              label=f"Logistic Fit (R² = {fit_data['r_squared']:.2f})\nT_crit = {t_crit:.2f}°C")

    ax_e.axvline(t_crit, color="#E74C3C", linestyle="--", linewidth=1.4)
    ax_e.axvspan(t_crit, 24, color="#FDEDEC", alpha=0.5, label="Exponential Growth Regime (>14.5°C)")

    ax_e.set_xlabel("Epilimnetic Water Temperature (°C)")
    ax_e.set_ylabel("BGA Phycocyanin Fluorescence (RFU)")
    ax_e.set_title("E. Cyanobacteria Thermal Response Model", loc="left", fontweight="bold")
    ax_e.grid(True, linestyle="--", alpha=0.5)
    ax_e.legend(loc="upper left", frameon=True, fontsize=8.5)

    ax_e.text(0.05, 0.55,
              f"Formula:\n$BGA\\_PC(T) = \\frac{{{L:.2f}}}{{1 + e^{{-{k:.2f}(T - {t_crit:.1f})}}}}$\n\n"
              f"Operational Trigger:\nWater temperature exceeding\n14.5–15.0°C activates\ngas-vesicle buoyancy,\nenabling Microcystis to dominate.",
              transform=ax_e.transAxes, fontsize=8.5,
              bbox=dict(boxstyle="round,pad=0.5", fc="#FADBD8", ec="#E6B0AA"))

    plt.tight_layout(rect=[0, 0.02, 1, 0.96])
    out_fig = os.path.join(FIGURES_DIR, "figure_03_crisis_catalyst_timeline.png")
    save_figure_dual(out_fig, dpi=300)
    plt.close()
    print(f"[OK] Figure 3 saved to: {out_fig}")


# ==============================================================================
# FIGURE 4: The Agricultural Policy Machine
# ==============================================================================
def generate_figure_04():
    print("[*] Generating Figure 4: The Agricultural Policy Machine...")
    growth_path = os.path.join(POLICY_DIR, "going_for_growth_targets_summary.csv")
    subsidies_path = os.path.join(TABLES_DIR, "subsidies_vs_incidents_postcode.csv")
    nap_path = os.path.join(AGRI_DIR, "nitrates_derogations", "nap_derogations_annual_register_2011_2024.csv")
    snhs_path = os.path.join(SOIL_DIR, "snhs_p_index_catchment_summary.csv")

    fig, axs = plt.subplots(2, 2, figsize=(16, 12), dpi=300)
    fig.suptitle("Agricultural Policy Drivers, Subsidy Allocation & Soil Saturation",
                 fontsize=15, fontweight="bold", y=0.98)

    # --------------------------------------------------------------------------
    # Panel A: Real DAERA Agricultural Census Livestock Trajectory (1990–2024)
    # --------------------------------------------------------------------------
    ax_a = axs[0, 0]
    # Read unified 1990-2024 livestock series parsed directly from DAERA ODS files by Script 03
    livestock_csv = os.path.join(TABLES_DIR, "daera_livestock_series_1990_2024.csv")
    census_df = pd.read_csv(livestock_csv).sort_values("Year")
    years = census_df["Year"].values
    poultry_millions = census_df["Total_Poultry"].values / 1e6
    dairy_thousands = census_df["Dairy_Cows"].values / 1e3

    ax_a2 = ax_a.twinx()
    l1 = ax_a.plot(years, poultry_millions, color="#D35400", linewidth=2.2, marker="^", markersize=3.5,
                   label="NI Total Poultry Flock (Millions, DAERA Census)")
    l2 = ax_a2.plot(years, dairy_thousands, color="#2980B9", linewidth=2.2, marker="s", markersize=3.5,
                    label="NI Dairy Cow Herd (Thousands, DAERA Census)")

    ax_a.set_xlabel("Year (DAERA Agricultural Census 1990–2024)")
    ax_a.set_ylabel("Total Poultry Flock (Millions of Birds)", color="#D35400")
    ax_a2.set_ylabel("Dairy Cow Herd (Thousands of Head)", color="#2980B9")
    ax_a.set_title("A. NI Livestock Expansion Trajectory (DAERA Census 1990–2024)",
                   loc="left", fontweight="bold")
    ax_a.grid(True, linestyle="--", alpha=0.5)

    ax_a.axvline(2013, color="#7F8C8D", linestyle=":", linewidth=1.6)
    ax_a.text(2013.4, 12.2, "Going for Growth (2013)\n& 2015 Quota End", fontsize=8.3, fontweight="bold", color="#566573")

    lines = l1 + l2
    labels = [l.get_label() for l in lines]
    ax_a.legend(lines, labels, loc="upper left", frameon=True, fontsize=8.2)
    ax_a.set_xlim(1989, 2025)
    ax_a.set_ylim(10, 28)
    ax_a2.set_ylim(250, 340)

    # --------------------------------------------------------------------------
    # Panel B: The Subsidy Paradox: Direct Production Aid vs Agri-Environment
    # --------------------------------------------------------------------------
    ax_b = axs[0, 1]
    sub_df = pd.read_csv(subsidies_path).sort_values("Fiscal_Disparity_Ratio_Pillar1_to_2", ascending=True)

    y_sub = np.arange(len(sub_df))
    h = 0.38
    b1 = ax_b.barh(y_sub + h/2, sub_df["Total_Direct_EAGF_Pillar1_GBP"] / 1e6, height=h,
                   color="#D4AC0D", label="Pillar 1 Direct Production Subsidies (£M)")
    b2 = ax_b.barh(y_sub - h/2, sub_df["Total_Rural_Dev_Pillar2_GBP"] / 1e6, height=h,
                   color="#27AE60", label="Pillar 2 Agri-Environment Schemes (£M)")

    ax_b.set_yticks(y_sub)
    ax_b.set_yticklabels(sub_df["PostcodePrefix_F202B"], fontweight="bold")
    ax_b.set_xlabel("4-Year Cumulative Subsidies 2022–2025 (Million £ GBP)")
    ax_b.set_title("B. Subsidy Alignment Gap: Pillar 1 vs Pillar 2 (11.5:1; £34.4M vs £3.0M/yr)",
                   loc="left", fontweight="bold")
    ax_b.grid(True, axis="x", linestyle="--", alpha=0.5)
    ax_b.legend(loc="lower right", frameon=True, fontsize=8.5)

    for i in range(len(sub_df)):
        ratio = sub_df.iloc[i]["Fiscal_Disparity_Ratio_Pillar1_to_2"]
        val = sub_df.iloc[i]["Total_Direct_EAGF_Pillar1_GBP"] / 1e6
        ax_b.text(val + 0.8, y_sub[i] + h/2, f"{ratio:.1f}:1", va="center", fontsize=8.5, fontweight="bold", color="#B7950B")

    ax_b.set_xlim(0, 56)

    # --------------------------------------------------------------------------
    # Panel C: Nitrates Derogation Slurry Burden & Surplus Nitrogen (2011–2024)
    # --------------------------------------------------------------------------
    ax_c = axs[1, 0]
    nap_df = pd.read_csv(nap_path)

    ax_c2 = ax_c.twinx()
    b_land = ax_c.bar(nap_df["Year"] - 0.18, nap_df["Total_Grassland_Hectares_Derogated"] / 1000, width=0.36,
                      color="#5DADE2", alpha=0.85, label="Derogated Grassland Area (Thousand ha)")
    l_surplus = ax_c2.plot(nap_df["Year"] + 0.18, nap_df["Surplus_N_Over_Standard_Limit_kg_ha_yr"],
                           color="#C0392B", linewidth=2.2, marker="o", markersize=4.5,
                           label="Surplus N Over Legal Limit (kg N/ha/yr)")

    ax_c.set_xlabel("Year")
    ax_c.set_ylabel("Derogated Area (Thousand ha)", color="#2874A6")
    ax_c2.set_ylabel("Surplus Manure N Applied (kg N / ha / yr)", color="#C0392B")
    ax_c.set_title("C. Nitrates Action Programme: Intensive Dairy Derogations (2011–2024)", loc="left", fontweight="bold")
    ax_c.grid(True, linestyle="--", alpha=0.5)
    ax_c.set_xlim(2010.5, 2024.5)
    ax_c.set_ylim(20, 50)
    ax_c2.set_ylim(0, 60)

    # Combine legends
    ax_c.legend(loc="upper left", frameon=True, fontsize=8.2)
    ax_c2.legend(loc="upper right", frameon=True, fontsize=8.2)

    # --------------------------------------------------------------------------
    # Panel D: Soil Phosphorus Saturation across Catchment Sub-Basins (AFBI SNHS)
    # --------------------------------------------------------------------------
    ax_d = axs[1, 1]
    snhs_df = pd.read_csv(snhs_path)
    sub_basins_snhs = snhs_df[snhs_df["Survey_Unit"].str.contains("Sub-basin")].copy()
    sub_basins_snhs["Basin_Label"] = sub_basins_snhs["Survey_Unit"].str.replace(" Catchment (Sub-basin)", "", regex=False)
    sub_basins_snhs = sub_basins_snhs.sort_values("Total_Above_Optimum_Index_3_Plus_pct", ascending=True)

    y_snhs = np.arange(len(sub_basins_snhs))
    opt = sub_basins_snhs["Olsen_Index_2_Optimum_Target_pct"].values
    idx3 = sub_basins_snhs["Olsen_Index_3_Above_Optimum_pct"].values
    idx4 = sub_basins_snhs["Olsen_Index_4_Excessive_pct"].values
    idx5 = sub_basins_snhs["Olsen_Index_5_Plus_Severe_pct"].values

    ax_d.barh(y_snhs, opt, height=0.6, color="#2ECC71", label="Index 2 (Agronomic Optimum)")
    ax_d.barh(y_snhs, idx3, left=opt, height=0.6, color="#F39C12", label="Index 3 (Above Optimum)")
    ax_d.barh(y_snhs, idx4, left=opt+idx3, height=0.6, color="#E67E22", label="Index 4 (Excessive)")
    ax_d.barh(y_snhs, idx5, left=opt+idx3+idx4, height=0.6, color="#C0392B", label="Index 5+ (Severe Saturation)")

    ax_d.set_yticks(y_snhs)
    ax_d.set_yticklabels(sub_basins_snhs["Basin_Label"], fontweight="bold")
    ax_d.set_xlabel("Percentage of Agricultural Fields Sampled (%)")
    ax_d.set_title("D. Soil Phosphorus Saturation: Olsen P Index Profiles (AFBI SNHS)", loc="left", fontweight="bold")
    ax_d.grid(True, axis="x", linestyle="--", alpha=0.5)
    ax_d.legend(loc="upper right", frameon=True, fontsize=8.2)

    for i in range(len(sub_basins_snhs)):
        total_sat = sub_basins_snhs.iloc[i]["Total_Above_Optimum_Index_3_Plus_pct"]
        ax_d.text(opt[i] + idx3[i] + idx4[i] + idx5[i] + 1.2, y_snhs[i],
                  f"{total_sat:.1f}% Sat.", va="center", fontsize=8.5, fontweight="bold", color="#78281F")

    ax_d.set_xlim(0, 105)

    plt.tight_layout(rect=[0, 0.02, 1, 0.96])
    out_fig = os.path.join(FIGURES_DIR, "figure_04_policy_and_subsidies.png")
    save_figure_dual(out_fig, dpi=300)
    plt.close()
    print(f"[OK] Figure 4 saved to: {out_fig}")


# ==============================================================================
# FIGURE 5: Drinking Water Vulnerability & Biodiversity Collapse
# ==============================================================================
def generate_figure_05():
    print("[*] Generating Figure 5: Drinking Water Vulnerability & Biodiversity Collapse...")
    wtw_path = os.path.join(TABLES_DIR, "wtw_risk_compliance_summary.csv")
    webs_path = os.path.join(BIODIV_DIR, "bto_webs_waterbird_trends.csv")
    fish_path = os.path.join(BIODIV_DIR, "fish_kills_register.csv")
    dwi_path = os.path.join(DRINKING_DIR, "dwi_algal_toxin_and_taste_events.csv")

    fig, axs = plt.subplots(2, 2, figsize=(16, 12), dpi=300)
    fig.suptitle("Human & Ecological Repercussions: Drinking Water Vulnerability & Ramsar Food-Web Collapse",
                 fontsize=15, fontweight="bold", y=0.98)

    # --------------------------------------------------------------------------
    # Panel A: Drinking Water Treatment Works Capacity & Vulnerability Profile
    # --------------------------------------------------------------------------
    ax_a = axs[0, 0]
    wtw_df = pd.read_csv(wtw_path).sort_values("Design_Capacity_MLD", ascending=True)

    y_pos = np.arange(len(wtw_df))
    colors_gac = ["#27AE60" if gac == "Yes" or "Yes" in str(gac) else "#C0392B" for gac in wtw_df["GAC_Installed"]]

    bars_wtw = ax_a.barh(y_pos, wtw_df["Design_Capacity_MLD"], height=0.6, color=colors_gac, edgecolor="none")
    ax_a.set_yticks(y_pos)
    ax_a.set_yticklabels(wtw_df["WTW_Name"], fontweight="bold")
    ax_a.set_xlabel("Nominal Abstraction Capacity (Mega-Litres per Day - MLD)")
    ax_a.set_title("A. Major Lough Neagh Water Treatment Works (~1.1M Pop. Served; 377 MLD Listed)", loc="left", fontweight="bold")
    ax_a.grid(True, axis="x", linestyle="--", alpha=0.5)

    for i, bar in enumerate(bars_wtw):
        cap = wtw_df.iloc[i]["Design_Capacity_MLD"]
        pop = wtw_df.iloc[i]["Population_Served"]
        gac = "GAC Equipped" if colors_gac[i] == "#27AE60" else "NO GAC (PAC Only - 2023 Failure)"
        ax_a.text(cap + 2.5, bar.get_y() + bar.get_height() / 2,
                  f"{cap:.0f} MLD | {pop:,.0f} pop | {gac}",
                  va="center", fontsize=8.5, fontweight="bold", color="#2C3E50")

    ax_a.set_xlim(0, 240)
    # Legend for GAC
    patches = [mpatches.Patch(color="#27AE60", label="Granular Activated Carbon (GAC) Installed"),
               mpatches.Patch(color="#C0392B", label="No Permanent GAC (PAC Dosing Only)")]
    ax_a.legend(handles=patches, loc="lower right", frameon=True, fontsize=8.5)

    # --------------------------------------------------------------------------
    # Panel B: BTO WeBS 35-Year Waterbird Censuses (1990–2024)
    # --------------------------------------------------------------------------
    ax_b = axs[0, 1]
    webs_df = pd.read_csv(webs_path)

    ax_b.plot(webs_df["Winter_Year"], webs_df["Pochard_Aythya_ferina"],
              color="#C0392B", linewidth=2.4, marker="o", markersize=4, label="Common Pochard (Aythya ferina) [-95.0%]")
    ax_b.plot(webs_df["Winter_Year"], webs_df["Goldeneye_Bucephala_clangula"],
              color="#D35400", linewidth=2.0, marker="s", markersize=4, label="Common Goldeneye (Bucephala clangula) [-87.4%]")
    ax_b.plot(webs_df["Winter_Year"], webs_df["Tufted_Duck_Aythya_fuligula"],
              color="#2980B9", linewidth=2.0, marker="^", markersize=4, label="Tufted Duck (Aythya fuligula) [-76.4%]")
    ax_b.plot(webs_df["Winter_Year"], webs_df["Total_Diving_Ducks"],
              color="#2C3E50", linewidth=2.2, linestyle="--", label="Total Diving Duck Assemblage [-87.3%]")

    ax_b.set_xlabel("Winter Census Year")
    ax_b.set_ylabel("Peak Wintering Population (Birds)")
    ax_b.set_title("B. Long-Term Decline in Wintering Diving Waterfowl (1990–2024)", loc="left", fontweight="bold")
    ax_b.grid(True, linestyle="--", alpha=0.5)
    ax_b.legend(loc="upper right", frameon=True, fontsize=8.2)
    ax_b.set_xlim(1989, 2025)
    ax_b.set_ylim(0, 92000)

    # Annotate loss
    ax_b.annotate("Pochard crashed from 41,074 to 2,050 birds\n(Loss of submerged charophytes & chironomids)",
                  xy=(2024, 2050), xytext=(2002, 35000),
                  arrowprops=dict(arrowstyle="->", color="#C0392B", lw=1.3),
                  fontsize=8.5, fontweight="bold", color="#C0392B",
                  bbox=dict(boxstyle="round,pad=0.3", fc="#FDEDEC", ec="#E6B0AA"))

    # --------------------------------------------------------------------------
    # Panel C: Confirmed Fish Kill Incidents & Casualties (2018–2025)
    # --------------------------------------------------------------------------
    ax_c = axs[1, 0]
    fish_df = pd.read_csv(fish_path)
    fish_df["Incident_Year"] = pd.to_datetime(fish_df["Incident_Date"]).dt.year

    # Aggregate by Sector
    sector_summary = fish_df.groupby("Source_Sector")["Kill_Count"].sum().sort_values(ascending=False)
    x_sec = np.arange(len(sector_summary))
    sec_colors = ["#C0392B", "#2980B9", "#E67E22", "#8E44AD", "#16A085"]

    bars_sec = ax_c.bar(x_sec, sector_summary.values, color=sec_colors[:len(sector_summary)], width=0.55, edgecolor="none")
    ax_c.set_xticks(x_sec)
    ax_c.set_xticklabels([s.replace(" / ", "/\n") for s in sector_summary.index], rotation=20, ha="right", fontweight="bold", fontsize=8.5)
    ax_c.set_ylabel("Total Confirmed Fish Casualties")
    ax_c.set_title("C. Fish Kill Incidents in Lough Neagh Basin (2018–2025 by Source Sector)", loc="left", fontweight="bold")
    ax_c.grid(True, axis="y", linestyle="--", alpha=0.5)
    ax_c.set_ylim(0, 4150)

    for i, bar in enumerate(bars_sec):
        val = sector_summary.iloc[i]
        ax_c.text(bar.get_x() + bar.get_width() / 2, val + 60,
                  f"{val:,}", ha="center", fontsize=9, fontweight="bold", color="#2C3E50")

    # --------------------------------------------------------------------------
    # Panel D: Drinking Water Quality Compliance (Tracked DWI Annual Report CSV 2018-2025)
    # --------------------------------------------------------------------------
    ax_d = axs[1, 1]
    dwi_headline_path = os.path.join(DRINKING_DIR, "dwi_annual_headline_compliance_2018_2025.csv")
    dwi_full = pd.read_csv(dwi_headline_path).sort_values("Year")

    comp_years = dwi_full["Year"].values
    rates = dwi_full["Compliance_Rate_Pct"].values

    ax_d.plot(comp_years, rates, color="#C0392B", linewidth=2.4, marker="o", markersize=6,
              label="DWI Annual Report Compliance (2018–2025)")
    ax_d.set_xlabel("Year")
    ax_d.set_ylabel("Drinking Water Compliance Rate (%)")
    ax_d.set_title("D. Drinking Water Compliance: 2023 THM Dip & 2024–2025 Recovery",
                   loc="left", fontweight="bold")
    ax_d.grid(True, linestyle="--", alpha=0.5)
    ax_d.set_ylim(97.0, 100.25)

    for y, r in zip(comp_years, rates):
        y_off = -0.22 if y == 2023 else 0.08
        ax_d.text(y, r + y_off, f"{r:.2f}%", ha="center", fontsize=8.3, fontweight="bold", color="#2C3E50")

    ax_d.annotate("2023 Algal Crisis:\nRegional THM dip (97.84%)\n& PAC exhaustion at Moyola",
                  xy=(2023, 97.84), xytext=(2019.2, 97.75),
                  arrowprops=dict(arrowstyle="->", color="#C0392B", lw=1.3),
                  fontsize=8.2, fontweight="bold", color="#C0392B",
                  bbox=dict(boxstyle="round,pad=0.3", fc="#FDEDEC", ec="#E6B0AA"))
    ax_d.annotate("2024–2025 Carbon Upgrades:\nOverall compliance 99.88%–99.91%\n(Sept 2024 Castor Bay/Moyola events)",
                  xy=(2024.5, 99.90), xytext=(2020.2, 98.85),
                  arrowprops=dict(arrowstyle="->", color="#27AE60", lw=1.2),
                  fontsize=8.0, fontweight="bold", color="#1E8449",
                  bbox=dict(boxstyle="round,pad=0.3", fc="#EAFAF1", ec="#A9DFBF"))

    plt.tight_layout(rect=[0, 0.02, 1, 0.96])
    out_fig = os.path.join(FIGURES_DIR, "figure_05_drinking_water_and_biodiversity.png")
    save_figure_dual(out_fig, dpi=300)
    plt.close()
    print(f"[OK] Figure 5 saved to: {out_fig}")


# ==============================================================================
# FIGURE 6: The 40-Year Shadow: Dynamic Polymictic Vollenweider Lake Recovery
# ==============================================================================
def generate_figure_06():
    print("[*] Generating Figure 6: Coupled 2-Box RK45 Mass-Balance Lake Recovery Simulation...")
    sim_path = os.path.join(TABLES_DIR, "polymictic_ode_recovery_trajectories.csv")
    action_path = os.path.join(TABLES_DIR, "action_plan_stress_test_matrix.csv")

    sim_df = pd.read_csv(sim_path)
    action_df = pd.read_csv(action_path)

    fig, axs = plt.subplots(2, 2, figsize=(16, 12), dpi=300)
    fig.suptitle("Coupled Two-Compartment Mass-Balance Lake Recovery Simulation (RK45) & Policy Audit",
                 fontsize=15, fontweight="bold", y=0.98)

    base_ext_tp = float(sim_df.loc[sim_df["Scenario_Key"] == "Scenario_A", "External_Load_Tonnes_yr"].iloc[0])
    SCENARIO_STYLES = {
        "Scenario_A": {"color": "#C0392B", "label": f"Scenario A: Business-as-Usual (0% cut; {base_ext_tp:.1f} t/yr ext)", "lw": 2.2, "ls": "-"},
        "Scenario_B": {"color": "#E67E22", "label": "Scenario B: Action Plan Baseline (-15% ext)", "lw": 2.0, "ls": "-"},
        "Scenario_C": {"color": "#2980B9", "label": "Scenario C: Mandatory Controls (-40% ext)", "lw": 2.0, "ls": "-"},
        "Scenario_D": {"color": "#27AE60", "label": "Scenario D: Dual Intervention (-65% ext + 80% sed. inact.)", "lw": 2.2, "ls": "-"}
    }

    # --------------------------------------------------------------------------
    # Panel A: 50-Year Lake Total Phosphorus Trajectory (2025–2075)
    # --------------------------------------------------------------------------
    ax_a = axs[0, 0]
    for key, style in SCENARIO_STYLES.items():
        subset = sim_df[sim_df["Scenario_Key"] == key].sort_values("Year")
        ax_a.plot(subset["Year"], subset["Lake_TP_ug_L"],
                  color=style["color"], label=style["label"], linewidth=style["lw"], linestyle=style["ls"])

    ax_a.axhline(35.0, color="#27AE60", linestyle="--", linewidth=1.4, label="WFD Good Ecological Status (≤ 35 µg/L TP)")
    ax_a.axhline(100.0, color="#C0392B", linestyle=":", linewidth=1.2, label="Hypereutrophic Boundary (100 µg/L TP)")

    ax_a.set_xlabel("Simulation Year (2025–2075)")
    ax_a.set_ylabel("In-Lake Total Phosphorus (µg TP / L)")
    ax_a.set_title("A. 50-Year Lake Total Phosphorus Trajectory (RK45 2-Box ODE)", loc="left", fontweight="bold")
    ax_a.grid(True, linestyle="--", alpha=0.5)
    ax_a.set_xlim(2025, 2075)
    ax_a.set_ylim(0, 165)
    ax_a.legend(loc="upper right", frameon=True, fontsize=8.0)

    sub_d = sim_df[sim_df["Scenario_Key"] == "Scenario_D"].sort_values("Year")
    d_hits = sub_d[sub_d["Lake_TP_ug_L"] <= 35.0]
    d_hit_yr = int(d_hits["Year"].iloc[0]) if not d_hits.empty else 2066
    d_2035 = float(sub_d.loc[sub_d["Year"] == 2035, "Lake_TP_ug_L"].iloc[0])
    ax_a.annotate(f"Internal sediment P (~20,000 t) delays recovery:\nExternal cuts alone (-40%) stay >75 µg/L in 2075;\nDual intervention drops to {d_2035:.1f} µg/L (2035) & ≤35 µg/L ({d_hit_yr})",
                  xy=(d_hit_yr, 35), xytext=(2036, 63),
                  arrowprops=dict(arrowstyle="->", color="#27AE60", lw=1.2),
                  fontsize=8.0, fontweight="bold", color="#1E8449",
                  bbox=dict(boxstyle="round,pad=0.3", fc="#EAFAF1", ec="#A9DFBF"))

    # --------------------------------------------------------------------------
    # Panel B: Lake Soluble Reactive Phosphorus (SRP) Trajectory (2025–2075)
    # --------------------------------------------------------------------------
    ax_b = axs[0, 1]
    for key, style in SCENARIO_STYLES.items():
        subset = sim_df[sim_df["Scenario_Key"] == key].sort_values("Year")
        ax_b.plot(subset["Year"], subset["Lake_SRP_est_ug_L"],
                  color=style["color"], label=style["label"], linewidth=style["lw"], linestyle=style["ls"])

    ax_b.axhline(20.0, color="#27AE60", linestyle="--", linewidth=1.4, label="Target Meso-Oligotrophic SRP (≤ 20 µg/L)")
    ax_b.set_xlabel("Simulation Year (2025–2075)")
    ax_b.set_ylabel("In-Lake Soluble Reactive Phosphorus (µg SRP / L)")
    ax_b.set_title("B. 50-Year Lake Soluble Reactive Phosphorus (SRP) Trajectory", loc="left", fontweight="bold")
    ax_b.grid(True, linestyle="--", alpha=0.5)
    ax_b.set_xlim(2025, 2075)
    ax_b.set_ylim(0, 115)
    ax_b.legend(loc="upper right", frameon=True, fontsize=8.0)

    # --------------------------------------------------------------------------
    # Panel C: External Loading vs Internal Sediment Recycling (Scenario C)
    # --------------------------------------------------------------------------
    ax_c = axs[1, 0]
    sub_c = sim_df[sim_df["Scenario_Key"] == "Scenario_C"].sort_values("Year")

    ax_c.plot(sub_c["Year"], sub_c["External_Load_Tonnes_yr"], color="#2980B9", linewidth=2.2,
              label="Scenario C (-40%): External Tributary Loading (Tonnes/yr)")
    ax_c.plot(sub_c["Year"], sub_c["Internal_Sediment_Release_Tonnes_yr"], color="#C0392B", linewidth=2.2, linestyle="--",
              label="Internal Sediment Recycling Flux F_int (Tonnes/yr)")
    ax_c.fill_between(sub_c["Year"], sub_c["External_Load_Tonnes_yr"],
                     sub_c["External_Load_Tonnes_yr"] + sub_c["Internal_Sediment_Release_Tonnes_yr"],
                     color="#FDEDEC", alpha=0.7, label="Combined Total Phosphorus Influx")

    ax_c.set_xlabel("Simulation Year (2025–2075)")
    ax_c.set_ylabel("Phosphorus Flux (Tonnes P / yr)")
    ax_c.set_title("C. Internal Sediment Hysteresis: External vs Internal Flux (Scenario C)",
                   loc="left", fontweight="bold")
    ax_c.grid(True, linestyle="--", alpha=0.5)
    ax_c.set_xlim(2025, 2075)
    ax_c.set_ylim(0, 720)
    ax_c.legend(loc="upper right", frameon=True, fontsize=8.2)

    ax_c.annotate("Legacy sediment recycling exceeds\n200 t/yr for decades even after\n40% external catchment cuts",
                  xy=(2045, 260), xytext=(2047, 410),
                  arrowprops=dict(arrowstyle="->", color="#C0392B", lw=1.3),
                  fontsize=8.2, fontweight="bold", color="#C0392B",
                  bbox=dict(boxstyle="round,pad=0.3", fc="#FDEDEC", ec="#E6B0AA"))

    # --------------------------------------------------------------------------
    # Panel D: DAERA 37 Action Points Baseline Structure (July 2024 Audit)
    # --------------------------------------------------------------------------
    ax_d = axs[1, 1]
    ct = pd.crosstab(action_df["Statutory_Bite"], action_df["Funding_Secured"])

    categories = ["Statutory Actions (N = 13)", "Voluntary / Advisory (N = 24)"]
    funded = [ct.loc["Statutory", "Yes"] if "Yes" in ct.columns else 0,
              ct.loc["Voluntary/Advisory", "Yes"] if "Yes" in ct.columns else 0]
    unfunded = [ct.loc["Statutory", "No"] if "No" in ct.columns else 0,
                ct.loc["Voluntary/Advisory", "No"] if "No" in ct.columns else 0]

    y_bar = np.arange(len(categories))
    h = 0.5

    ax_d.barh(y_bar, funded, height=h, color="#27AE60", label="Initial Budget Allocated (Jul 2024)")
    ax_d.barh(y_bar, unfunded, left=funded, height=h, color="#C0392B", label="Unallocated / Pending Budget (Jul 2024)")

    ax_d.set_yticks(y_bar)
    ax_d.set_yticklabels(categories, fontweight="bold")
    ax_d.set_xlabel("Number of DAERA Action Plan Measures")
    ax_d.set_title("D. DAERA 37-Point Action Plan Baseline Structure (Jul 2024 Audit)", loc="left", fontweight="bold")
    ax_d.grid(True, axis="x", linestyle="--", alpha=0.5)
    ax_d.set_xlim(0, 29)
    ax_d.legend(loc="lower right", frameon=True, fontsize=8.2)

    for i in range(len(categories)):
        f_val = funded[i]
        u_val = unfunded[i]
        tot = f_val + u_val
        ax_d.text(f_val / 2, y_bar[i], f"{f_val}", va="center", ha="center", fontsize=9, fontweight="bold", color="white")
        ax_d.text(f_val + u_val / 2, y_bar[i], f"{u_val}", va="center", ha="center", fontsize=9, fontweight="bold", color="white")
        ax_d.text(tot + 0.6, y_bar[i], f"{tot} Total\n({f_val/tot*100:.0f}% funded)", va="center", fontsize=8.5, fontweight="bold", color="#2C3E50")

    ax_d.text(0.04, 0.12,
              "Baseline vs Late-2026 Status:\nJul 2024: Only 5/37 combined statutory\nbite with initial funding.\nLate 2026: DAERA reports ~23/37 delivered;\nafter stalled 2026–29 cycle, NAP 2027–30\nconsultation closed Sep 2026 (rules pending).",
              transform=ax_d.transAxes, fontsize=7.8,
              bbox=dict(boxstyle="round,pad=0.4", fc="#FDEDEC", ec="#E6B0AA"))

    plt.tight_layout(rect=[0, 0.02, 1, 0.96])
    out_fig = os.path.join(FIGURES_DIR, "figure_06_lake_recovery_scenarios.png")
    save_figure_dual(out_fig, dpi=300)
    plt.close()
    print(f"[OK] Figure 6 saved to: {out_fig}")


# ==============================================================================
# MAIN EXECUTION ORCHESTRATOR
# ==============================================================================
def main():
    t_start = time.time()
    print("=== Executing Script 06: Publication Master Figures Generation ===")
    generate_figure_01()
    generate_figure_02()
    generate_figure_03()
    generate_figure_04()
    generate_figure_05()
    generate_figure_06()
    elapsed = time.time() - t_start
    print(f"=== Script 06 Completed Successfully in {elapsed:.2f}s ===")


if __name__ == "__main__":
    main()
