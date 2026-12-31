"""
Centralized Configuration, Path Management, and Physical Constants
"""

import os
from pathlib import Path
import matplotlib.pyplot as plt

# ==============================================================================
# Directory Architecture
# ==============================================================================
SRC_DIR = Path(__file__).resolve().parent
REPO_ROOT = SRC_DIR.parent

DATA_DIR = REPO_ROOT / "data"
DATA_RAW = DATA_DIR / "raw"
DATA_PROCESSED = DATA_DIR / "processed"

SCRIPTS_DIR = REPO_ROOT / "scripts"
FIGURES_DIR = REPO_ROOT / "figures"
TABLES_DIR = REPO_ROOT / "tables"
LATEX_DIR = REPO_ROOT / "latex"
OUTPUTS_DIR = REPO_ROOT / "outputs"
TESTS_DIR = REPO_ROOT / "tests"

# Ensure runtime directories exist
for path in [DATA_PROCESSED, FIGURES_DIR, TABLES_DIR, OUTPUTS_DIR]:
    path.mkdir(parents=True, exist_ok=True)

# ==============================================================================
# Limnological, Hydrometric & Physical Constants
# ==============================================================================
LAKE_VOLUME_M3 = 3.53e9          # Standard operational pool volume (3.53 billion m^3 at 12.60 m OD)
LAKE_VOLUME_LOW_M3 = 3.45e9      # Lower pool volume (3.45 billion m^3 at 8.9 m mean depth)
LAKE_SURFACE_AREA_M2 = 3.83e8    # Lake surface area (383 km^2)
LAKE_MEAN_DEPTH_M = 9.2          # Nominal mean depth at standard pool (m)
LAKE_LOW_MEAN_DEPTH_M = 8.9      # Mean depth at lower operational pool (m)
LOWER_BANN_OUTFLOW_M3_YR = 2.76e9 # Mean annual hydraulic discharge via Toome (m^3/yr)

APPARENT_SETTLING_VELOCITY_M_YR = 8.5  # Calibrated net diagenetic settling velocity (m/yr)
BURIAL_RATE_YR = 0.018                  # Permanent geochemical refractory sediment burial rate (1/yr)
INITIAL_SEDIMENT_P_MASS_TONNES = 20000.0 # Mobile sediment phosphorus legacy pool (tonnes P)

WATER_DENSITY_KG_M3 = 1000.0     # Water density (kg/m^3)
WAVE_FRICTION_FACTOR = 0.015     # Wave friction factor f_w (dimensionless)
CRITICAL_SHEAR_STRESS_NM2 = 0.05 # Critical bottom shear stress threshold for resuspension tau_crit (N/m^2)
LAKE_FETCH_M = 30000.0           # Effective open-water wind fetch (30 km)

THERMAL_TIPPING_POINT_DEGC = 14.45 # Critical physiological proliferation threshold T_crit (deg C)

# ==============================================================================
# Editorial & Visual Styling Config
# ==============================================================================
COLOR_PALETTE = {
    "NavyBlue": "#1B4F72",
    "DarkRed": "#922B21",
    "SlateGrey": "#2C3E50",
    "MutedAmber": "#D35400",
    "ForestTeal": "#16A085",
    "BoxBgBlue": "#EBF5FB",
    "BoxBgRed": "#FDEDEC",
    "BoxBgYellow": "#FEF9E7",
    "LightGrey": "#F5F7F8",
}

def apply_publication_theme():
    """Applies high-resolution styling rules for publication vector charts."""
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
        "axes.edgecolor": "#BDC3C7",
        "axes.linewidth": 0.8,
        "grid.color": "#E2E8F0",
        "grid.linestyle": "--",
        "grid.linewidth": 0.6,
        "figure.titlesize": 14,
        "figure.titleweight": "bold",
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.5,
        "axes.labelweight": "normal",
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "savefig.dpi": 300,
        "savefig.bbox": "tight"
    })
