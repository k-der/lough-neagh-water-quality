"""
Test Suite: Limnological RK45 ODE Simulation & Wave-Shear Physics
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from src.limnology import compute_bottom_wave_shear
from src.config import CRITICAL_SHEAR_STRESS_NM2


def test_wave_shear_thresholds():
    """Verify shallow polymictic wave-shear stress exceeds tau_crit at moderate winds."""
    tau_calm, _, _, _ = compute_bottom_wave_shear(wind_speed_ms=3.0)
    assert tau_calm < CRITICAL_SHEAR_STRESS_NM2, f"Calm shear too high: {tau_calm}"

    tau_storm, _, _, _ = compute_bottom_wave_shear(wind_speed_ms=12.0)
    assert tau_storm > CRITICAL_SHEAR_STRESS_NM2, f"Storm shear should exceed tau_crit: {tau_storm}"


def test_ode_recovery_trajectories():
    """Verify genuine RK45 two-box ODE trajectories and monotonic convergence."""
    ode_path = REPO_ROOT / "tables" / "polymictic_ode_recovery_trajectories.csv"
    assert ode_path.exists()

    df = pd.read_csv(ode_path)
    # 4 scenarios (A, B, C, D) over 51 years (2025-2075) = 204 rows
    assert len(df) == 204

    # All scenarios start consistently at C0 = 140 ug/L in 2025
    for key in ["Scenario_A", "Scenario_B", "Scenario_C", "Scenario_D"]:
        sub = df[df["Scenario_Key"] == key].sort_values("Year")
        assert len(sub) == 51
        assert np.isclose(sub["Lake_TP_ug_L"].iloc[0], 140.0, atol=0.5)
        # Verify monotonic non-increasing trajectory (prevents np.interp regression)
        diffs = np.diff(sub["Lake_TP_ug_L"].values)
        assert np.all(diffs <= 0.15), f"Non-monotonic jump detected in {key}: max diff {diffs.max()}"

    # Scenario A remains severely hypereutrophic (> 100 ug/L through 2075)
    scen_a = df[df["Scenario_Key"] == "Scenario_A"]
    assert scen_a["Lake_TP_ug_L"].min() > 100.0

    # Scenario C (-40% external cut) fails to reach 35 ug/L by 2075 due to legacy sediment P
    scen_c_2075 = float(df[(df["Scenario_Key"] == "Scenario_C") & (df["Year"] == 2075)]["Lake_TP_ug_L"].values[0])
    assert scen_c_2075 > 70.0, f"Scenario C 2075 TP unexpectedly low: {scen_c_2075}"

    # Scenario D (-65% external + 80% sediment inactivation) drops < 40 by 2035 and <= 35 by 2066
    scen_d = df[df["Scenario_Key"] == "Scenario_D"]
    tp_2035_d = float(scen_d[scen_d["Year"] == 2035]["Lake_TP_ug_L"].values[0])
    tp_2066_d = float(scen_d[scen_d["Year"] == 2066]["Lake_TP_ug_L"].values[0])
    assert tp_2035_d < 40.0, f"Scenario D 2035 TP should be < 40 ug/L: {tp_2035_d}"
    assert tp_2066_d <= 35.0, f"Scenario D should achieve WFD <= 35 ug/L by 2066: {tp_2066_d}"
    assert scen_d[scen_d["Year"] == 2066]["WFD_Target_35_Achieved"].values[0] == "Yes"


def test_ode_sensitivity_grid_and_partial_capping():
    """Verify 27-point physical ODE sensitivity envelope and partial sediment capping table."""
    p = REPO_ROOT / "tables" / "ode_parameter_sensitivity_grid.csv"
    assert p.exists(), "ODE sensitivity grid table missing"
    df = pd.read_csv(p)
    assert len(df) == 9

    # External-only cuts up to -65% must never achieve WFD <= 35 across any of the 27 grid points
    ext_only = df[df["Sediment_Inactivation_Pct"] == 0.0]
    assert len(ext_only) == 4
    assert (ext_only["Grid27_WFD_Achieved_Count"] == "0/27").all()


def test_thermal_upper_envelope_and_nap_p_bounds():
    """Verify 90th-percentile thermal ceiling R^2 and NAP slurry N:P sensitivity bounds."""
    tp = REPO_ROOT / "tables" / "thermal_threshold_diagnostics.csv"
    assert tp.exists(), "Thermal diagnostics table missing"
    tdf = pd.read_csv(tp)
    p90 = tdf[tdf["Model_Variant"].str.contains("90th-Percentile", case=False, na=False)]
    assert len(p90) == 1
    assert float(p90["R_squared"].values[0]) > 0.75
    assert 14.0 <= float(p90["T_crit_C"].values[0]) <= 15.0

    np_path = REPO_ROOT / "tables" / "nap_derogation_p_sensitivity.csv"
    assert np_path.exists(), "NAP slurry N:P sensitivity table missing"
    ndf = pd.read_csv(np_path)
    assert len(ndf) == 14
    assert (ndf["Surplus_P_Low_NP65_Tonnes"] < ndf["Surplus_P_Central_NP55_Tonnes"]).all()
    assert (ndf["Surplus_P_Central_NP55_Tonnes"] < ndf["Surplus_P_High_NP45_Tonnes"]).all()
