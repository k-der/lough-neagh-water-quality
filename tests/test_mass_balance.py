"""
Test Suite: Tributary Mass Balance and Dual Estimators
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from src.estimators import beale_ratio_estimator, duan_smearing_factor

def test_beale_ratio_estimator():
    """Verify Beale ratio estimator on known synthetic series."""
    # Synthetic loads proportional to discharge
    flows = np.array([10.0, 20.0, 30.0, 40.0, 50.0])
    loads = flows * 2.5 # perfect linear relation
    mean_flow = 30.0
    
    annual_load = beale_ratio_estimator(loads, flows, mean_flow, len(flows))
    expected_daily_load = mean_flow * 2.5
    expected_annual_tonnes = (expected_daily_load * 365.25) / 1000.0
    
    assert np.isclose(annual_load, expected_annual_tonnes, rtol=1e-3)

def test_duan_smearing_factor():
    """Verify Duan smearing factor calculation."""
    res = np.array([0.0, 0.1, -0.1, 0.05, -0.05])
    bcf = duan_smearing_factor(res)
    assert bcf > 1.0, "Duan smearing factor should exceed 1.0 due to Jensen inequality"

def test_blackwater_monopoly_share():
    """Verify River Blackwater 48.9% load share and 94.8 t/yr flux."""
    ranking_path = REPO_ROOT / "tables" / "tributary_ranking_matrix.csv"
    assert ranking_path.exists()
    
    df = pd.read_csv(ranking_path)
    bw = df[df["PrimaryBasin"].str.contains("Blackwater", case=False, na=False)]
    assert len(bw) == 1
    
    srp_load = float(bw["Mean_Annual_SRP_Tonnes"].values[0])
    srp_share = float(bw["Pct_Catchment_SRP_Share"].values[0])
    
    assert np.isclose(srp_load, 94.8, atol=1.0), f"Blackwater load mismatch: {srp_load}"
    assert np.isclose(srp_share, 48.9, atol=0.5), f"Blackwater share mismatch: {srp_share}"
