"""
Test Suite: Econometric Structural Break & HAC Diagnostics
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))


def test_multivariate_diagnostics_coefficients():
    """Verify multivariate interrupted time-series OLS coefficients and HAC significance."""
    diag_path = REPO_ROOT / "tables" / "multivariate_structural_break_diagnostics.csv"
    assert diag_path.exists()

    df = pd.read_csv(diag_path)
    assert len(df) == 5

    # Check pre-2013 negative trend
    pre_trend = df[df["Parameter"].str.contains("Pre-2013", case=False, na=False)]
    assert len(pre_trend) == 1
    assert float(pre_trend["Beta_Estimate"].values[0]) < -0.03

    # Check post-2013 trend acceleration
    post_shift = df[df["Parameter"].str.contains("Post-2013", case=False, na=False)]
    assert len(post_shift) == 1
    beta = float(post_shift["Beta_Estimate"].values[0])
    p_val_str = str(post_shift["p_value_Lag3"].values[0])

    assert np.isclose(beta, 0.0682, atol=0.002), f"Unexpected post-2013 slope shift: {beta}"
    assert ("<" in p_val_str) or (float(p_val_str) < 0.005), (
        f"Post-2013 slope shift must be statistically significant: {p_val_str}"
    )


def test_structural_break_robustness_summary():
    """Verify multivariate Chow F(4,27) and endogenous QLR sup-Wald diagnostics."""
    rob_path = REPO_ROOT / "tables" / "structural_break_robustness_summary.csv"
    assert rob_path.exists()

    df = pd.read_csv(rob_path)
    chow_row = df[df["Test_Domain"].str.contains("Multivariate Chow", case=False, na=False)]
    assert len(chow_row) == 1
    f_chow = float(chow_row["Value"].values[0])
    p_chow = float(chow_row["P_Value"].values[0])
    assert np.isclose(f_chow, 5.88, atol=0.1), f"Chow F mismatch: {f_chow}"
    assert p_chow < 0.01, f"Chow test should be significant at 1%: {p_chow}"

    qlr_kink = df[df["Test_Domain"].str.contains("Trend-Kink", case=False, na=False)]
    assert len(qlr_kink) == 1
    assert float(qlr_kink["Value"].values[0]) > 15.0


def test_per_tributary_multivariate_breaks():
    """Verify per-river flow- and API-adjusted multivariate HAC diagnostics across all 6 basins."""
    p = REPO_ROOT / "tables" / "tributary_multivariate_break_diagnostics.csv"
    assert p.exists(), "Per-tributary multivariate break table missing"
    df = pd.read_csv(p)
    assert len(df) == 7, "Expected Basin Total + 6 individual tributaries"

    indiv = df[df["Basin"] != "Basin Total (6 Rivers)"]
    assert len(indiv) == 6
    # All 6 individual rivers must reverse from negative pre-2013 to positive post-2013 net trends
    assert (indiv["Pre2013_Adj_Pct_Yr"] < 0).all()
    assert (indiv["Post2013_Net_Adj_Pct_Yr"] > 0).all()
    # At least 4 of 6 individual rivers are significant at p < 0.01 after flow conditioning
    assert int((indiv["HAC_p_value"] < 0.01).sum()) >= 4
