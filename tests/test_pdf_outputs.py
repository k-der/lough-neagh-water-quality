"""
Test Suite: Publication Deliverables, Page Count & OPSEC Metadata Verification
"""

from pathlib import Path
import pypdf

REPO_ROOT = Path(__file__).resolve().parent.parent
OUTPUTS_DIR = REPO_ROOT / "outputs"

DEFAULT_FORBIDDEN_METADATA_TOKENS = [
    "pdftex",
    "texlive",
    "matplotlib",
    "pypdf",
]


def _load_forbidden_metadata_tokens() -> list[str]:
    tokens = list(DEFAULT_FORBIDDEN_METADATA_TOKENS)
    opsec_file = REPO_ROOT / ".opsec_patterns"
    if opsec_file.exists():
        for raw_line in opsec_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw_line.strip().lower()
            if line and not line.startswith("#") and line not in tokens:
                tokens.append(line)
    return tokens


FORBIDDEN_METADATA_TOKENS = _load_forbidden_metadata_tokens()

EXPECTED_AUTHOR = "Dr Dermot Kerr"


def test_deliverables_exist():
    """Verify all v1.0 publication PDFs and the write.as OSINT article exist in outputs/."""
    expected_pdfs = [
        "Lough_Neagh_Technical_Report_v1.0.pdf",
        "Lough_Neagh_Research_Preprint_v1.0.pdf",
        "Executive_Briefing_Lough_Neagh.pdf",
    ]
    for pdf_name in expected_pdfs:
        p = OUTPUTS_DIR / pdf_name
        assert p.exists(), f"PDF missing: {pdf_name}"
        assert p.stat().st_size > 100_000, f"PDF file size too small: {pdf_name}"

    article = OUTPUTS_DIR / "Lough_Neagh_OSINT_Article_writeas.md"
    assert article.exists(), "Accessible write.as OSINT article missing"
    text = article.read_text(encoding="utf-8")
    assert len(text) > 5_000, "OSINT article unexpectedly short"
    assert "Dr Dermot Kerr" in text, "Author name missing from portable article"


def test_executive_briefing_exact_page_count():
    """Verify Executive Briefing is strictly 4 pages."""
    p = OUTPUTS_DIR / "Executive_Briefing_Lough_Neagh.pdf"
    reader = pypdf.PdfReader(str(p))
    assert len(reader.pages) == 4, (
        f"Executive Briefing must be strictly 4 pages, got {len(reader.pages)}"
    )


def test_technical_report_and_preprint_nonempty():
    """Verify Technical Report and Research Preprint compile cleanly to expected lengths."""
    tech = pypdf.PdfReader(str(OUTPUTS_DIR / "Lough_Neagh_Technical_Report_v1.0.pdf"))
    preprint = pypdf.PdfReader(str(OUTPUTS_DIR / "Lough_Neagh_Research_Preprint_v1.0.pdf"))
    assert 40 <= len(tech.pages) <= 65, f"Unexpected Technical Report page count: {len(tech.pages)}"
    assert 30 <= len(preprint.pages) <= 55, f"Unexpected Preprint page count: {len(preprint.pages)}"


def test_pdf_metadata_stripped_clean():
    """Verify all compiled PDFs have stripped metadata and zero personal/institutional leaks."""
    for pdf_path in sorted(OUTPUTS_DIR.glob("*.pdf")):
        reader = pypdf.PdfReader(str(pdf_path))
        meta = reader.metadata or {}
        # Ensure timestamps and software identifiers are absent
        for forbidden_key in ["/CreationDate", "/ModDate", "/Creator", "/Producer"]:
            val = meta.get(forbidden_key, "")
            assert not val, f"{pdf_path.name} still contains {forbidden_key}: {val}"
        # Check XMP metadata stream removed
        assert reader.xmp_metadata is None, f"{pdf_path.name} still contains XMP metadata"
        # Ensure clean author attribution
        assert meta.get("/Author") == EXPECTED_AUTHOR, (
            f"{pdf_path.name} has unexpected /Author: {meta.get('/Author')}"
        )
        # Scan metadata string for forbidden tokens
        meta_blob = " ".join(f"{k}:{v}" for k, v in meta.items()).lower()
        for tok in FORBIDDEN_METADATA_TOKENS:
            assert tok not in meta_blob, f"Forbidden token '{tok}' leaked in {pdf_path.name} metadata"


def test_github_pages_site_complete_and_clean():
    """Verify GitHub Pages docs/ site, relative assets, downloads, and zero trackers."""
    docs_dir = REPO_ROOT / "docs"
    assert (docs_dir / ".nojekyll").exists(), "docs/.nojekyll missing"
    index_html = (docs_dir / "index.html").read_text(encoding="utf-8")
    assert "Dr Dermot Kerr" in index_html
    assert "fonts.googleapis.com" not in index_html, "External Google Fonts should not be loaded"
    assert "googletagmanager" not in index_html, "External analytics must not be loaded"

    expected_figs = [
        "figure_01_tributary_loads.png",
        "figure_02_spatial_risk_overlay.png",
        "figure_03_crisis_catalyst_timeline.png",
        "figure_04_policy_and_subsidies.png",
        "figure_05_drinking_water_and_biodiversity.png",
        "figure_06_lake_recovery_scenarios.png",
        "figure_08_counter_argument_diagnostics.png",
    ]
    for fig in expected_figs:
        assert (docs_dir / "assets" / "figures" / fig).exists(), f"Missing docs figure: {fig}"

    expected_dls = [
        "Executive_Briefing_Lough_Neagh.pdf",
        "Lough_Neagh_Technical_Report_v1.0.pdf",
        "Lough_Neagh_Research_Preprint_v1.0.pdf",
        "Lough_Neagh_OSINT_Article_writeas.md",
    ]
    for dl in expected_dls:
        assert (docs_dir / "downloads" / dl).exists(), f"Missing docs download: {dl}"

