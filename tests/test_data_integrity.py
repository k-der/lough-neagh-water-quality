"""
Test Suite: Data Integrity and Statutory Dataset Verification
"""

from pathlib import Path
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = REPO_ROOT / "data" / "raw"
DATA_PROCESSED = REPO_ROOT / "data" / "processed"
TABLES_DIR = REPO_ROOT / "tables"


def test_raw_dataset_directories():
    """Verify all 16 statutory dataset domains exist and contain files."""
    domains = [
        "agriculture_pressures",
        "assembly_oversight",
        "biodiversity_and_fish_kills",
        "chemistry_and_probes",
        "discharges_and_consents",
        "drinking_water_impacts",
        "ecn_limnology_baseline",
        "land_and_extraction",
        "meteorology_drivers",
        "planning_records",
        "policy_and_audit_reports",
        "river_flows",
        "satellite_blooms",
        "soil_nutrient_saturation",
        "spatial_catchment",
        "tributary_chemistry_historical",
    ]
    for d in domains:
        domain_path = DATA_RAW / d
        assert domain_path.exists(), f"Raw data domain missing: {d}"
        files = list(domain_path.glob("*"))
        assert len(files) > 0, f"Domain directory {d} is empty"


def test_processed_tables_exist():
    """Verify key diagnostic tables exist in both tables/ and data/processed/."""
    key_tables = [
        "tributary_annual_loads_1990_2024.csv",
        "tributary_ranking_matrix.csv",
        "tributary_load_uncertainty_bootstrap.csv",
        "multivariate_structural_break_diagnostics.csv",
        "structural_break_robustness_summary.csv",
        "monte_carlo_spatial_siting_significance.csv",
        "polymictic_ode_recovery_trajectories.csv",
        "enforcement_prosecutions_and_penalties.csv",
        "subsidies_vs_incidents_postcode.csv",
    ]
    for tbl in key_tables:
        p1 = TABLES_DIR / tbl
        p2 = DATA_PROCESSED / tbl
        assert p1.exists(), f"Table missing in tables/: {tbl}"
        assert p2.exists(), f"Table missing in data/processed/: {tbl}"

        df = pd.read_csv(p1)
        assert len(df) > 0, f"Table {tbl} is empty"


def test_subsidy_microdata_anonymised():
    """Verify personal beneficiary names and IDs are stripped from raw CAP microdata."""
    sub_csv = (
        DATA_RAW
        / "agriculture_pressures"
        / "subsidies"
        / "lough_neagh_postcodes_subsidies_microdata.csv"
    )
    assert sub_csv.exists(), "CAP microdata CSV missing"
    cols = set(pd.read_csv(sub_csv, nrows=5).columns)
    assert "BeneficiaryName_F201" not in cols, "Personal beneficiary names must be stripped"
    assert "BeneficiaryCode" not in cols, "Beneficiary codes must be stripped"
    assert "Anonymous_Record_ID" in cols, "Anonymous_Record_ID missing"
