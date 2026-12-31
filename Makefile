# ==============================================================================
# Lough Neagh Catchment Data Architecture (Version 1.0) - Reproduction Pipeline
# ==============================================================================
# Automated orchestration for open-source data processing, econometric analysis,
# coupled dynamic ODE simulation, figure generation, metadata stripping,
# and automated testing. Compiled PDF deliverables are distributed directly
# in outputs/ and docs/downloads/.

PYTHON ?= python3

.PHONY: all data models figures pages strip-meta test clean help

all: data models figures pages strip-meta test
	@echo "======================================================================"
	@echo "Full Lough Neagh open-source pipeline reproduced successfully."
	@echo "Outputs available in: outputs/"
	@echo "======================================================================"

data:
	@echo "==> [1/6] Processing hydrometric and tributary mass balance data..."
	$(PYTHON) scripts/01_compute_tributary_loads.py

models:
	@echo "==> [2/6] Running spatial, econometric, fiscal, and RK45 ODE models..."
	$(PYTHON) scripts/02_spatial_permutation_test.py
	$(PYTHON) scripts/03_econometric_structural_break.py
	$(PYTHON) scripts/04_fiscal_subsidy_mapping.py
	$(PYTHON) scripts/05_polymictic_ode_model.py

figures:
	@echo "==> [3/6] Generating publication-grade vector PDFs and graphics..."
	$(PYTHON) scripts/06_generate_figures.py
	$(PYTHON) scripts/07_counter_arguments.py

# Note: Final PDF deliverables in outputs/ and docs/downloads/ are pre-compiled locally.

pages:
	@echo "==> [4/6] Syncing GitHub Pages assets and downloads into docs/..."
	mkdir -p docs/assets/figures docs/downloads
	cp figures/figure_01_tributary_loads.png figures/figure_02_spatial_risk_overlay.png figures/figure_03_crisis_catalyst_timeline.png figures/figure_04_policy_and_subsidies.png figures/figure_05_drinking_water_and_biodiversity.png figures/figure_06_lake_recovery_scenarios.png figures/figure_08_counter_argument_diagnostics.png docs/assets/figures/
	cp outputs/Executive_Briefing_Lough_Neagh.pdf outputs/Lough_Neagh_Technical_Report_v1.0.pdf outputs/Lough_Neagh_Research_Preprint_v1.0.pdf outputs/Lough_Neagh_OSINT_Article_writeas.md docs/downloads/

strip-meta:
	@echo "==> [5/6] Stripping binary metadata from PDFs and PNG figures..."
	$(PYTHON) scripts/08_strip_metadata.py

test:
	@echo "==> [6/6] Executing validation test suite (pytest)..."
	$(PYTHON) -m pytest tests/ -v

clean:
	@echo "==> Cleaning temporary caches..."
	rm -rf .pytest_cache tests/__pycache__ src/__pycache__ scripts/__pycache__
	find . -name ".DS_Store" -delete
	@echo "Clean completed."

help:
	@echo "Lough Neagh Catchment Data Architecture Reproduction Commands:"
	@echo "  make all        - Run complete end-to-end pipeline"
	@echo "  make data       - Ingest and process raw statutory datasets"
	@echo "  make models     - Execute spatial, econometric, fiscal, and RK45 ODE scripts"
	@echo "  make figures    - Re-render all figures"
	@echo "  make pages      - Sync figures and pre-compiled PDFs into docs/"
	@echo "  make strip-meta - Strip all identifying metadata from PDFs and PNG images"
	@echo "  make test       - Run automated pytest verification suite"
	@echo "  make clean      - Remove .DS_Store and Python caches"
