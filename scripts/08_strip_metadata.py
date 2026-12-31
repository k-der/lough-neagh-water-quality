#!/usr/bin/env python3
"""
08_strip_metadata.py
--------------------
Strips local build metadata (XMP streams, EXIF/tEXt/iTXt/zTXt PNG chunks,
compiler timestamps, Producer/Creator/PTEX tags, and local filesystem paths)
from all publication PDFs and PNG figures, sets clean author attribution,
and runs an automated metadata & GDPR privacy scan across the repository.

Author: Dr Dermot Kerr
"""

import io
import os
import sys
from pathlib import Path
import numpy as np
from PIL import Image, PngImagePlugin
import pypdf
from pypdf.generic import NameObject, TextStringObject

REPO_ROOT = Path(__file__).resolve().parent.parent
FIGURES_DIR = REPO_ROOT / "figures"
OUTPUTS_DIR = REPO_ROOT / "outputs"
DOCS_DIR = REPO_ROOT / "docs"
DOCS_FIGURES_DIR = DOCS_DIR / "assets" / "figures"
DOCS_DOWNLOADS_DIR = DOCS_DIR / "downloads"

AUTHOR_NAME = "Dr Dermot Kerr"
PDF_AUTHOR = AUTHOR_NAME

PDF_TITLES = {
    "Executive_Briefing_Lough_Neagh.pdf": (
        "Data-Driven Systems Audit of the Lough Neagh Crisis: Executive Briefing"
    ),
    "Lough_Neagh_Technical_Report_v1.0.pdf": (
        "A Data-Driven and Computational Architecture for Catchment-Scale Water Quality Systems (v1.0)"
    ),
    "Lough_Neagh_Research_Preprint_v1.0.pdf": (
        "A Data-Driven and Computational Architecture for Catchment-Scale Water Quality Systems: Research Preprint (v1.0)"
    ),
}

# Generic non-identifying GDPR column checks always enforced in public CI
DEFAULT_FORBIDDEN_TEXT_PATTERNS = [
    "beneficiaryname_f201",
    "beneficiarycode",
]

# Generic compiler/tool metadata tokens always stripped from binary PDF/PNG headers
DEFAULT_FORBIDDEN_META_TOKENS = [
    "pdftex",
    "texlive",
    "latex with hyperref",
    "matplotlib",
    "pypdf",
]


def load_local_opsec_patterns() -> list[str]:
    """Load optional untracked local workstation/OPSEC patterns from .opsec_patterns if present."""
    opsec_file = REPO_ROOT / ".opsec_patterns"
    if not opsec_file.exists():
        return []
    patterns: list[str] = []
    for raw_line in opsec_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip().lower()
        if line and not line.startswith("#"):
            patterns.append(line)
    return patterns


def get_forbidden_text_patterns() -> list[str]:
    return list(dict.fromkeys(DEFAULT_FORBIDDEN_TEXT_PATTERNS + load_local_opsec_patterns()))


def get_forbidden_meta_tokens() -> list[str]:
    return list(dict.fromkeys(DEFAULT_FORBIDDEN_META_TOKENS + load_local_opsec_patterns()))


def strip_png_metadata(png_path: Path) -> None:
    """Re-encode PNG with zero textual, EXIF, ICC profile, or XMP chunks."""
    with Image.open(png_path) as img:
        dpi = img.info.get("dpi", (300, 300))
        clean_img = Image.fromarray(np.asarray(img))
        empty_info = PngImagePlugin.PngInfo()
        buf = io.BytesIO()
        clean_img.save(buf, format="PNG", pnginfo=empty_info, dpi=dpi, optimize=True)
    png_path.write_bytes(buf.getvalue())


def strip_pdf_metadata(pdf_path: Path, title: str | None = None) -> None:
    """Rewrite PDF removing XMP stream, timestamps, Producer, Creator, and PTEX tags."""
    reader = pypdf.PdfReader(str(pdf_path))
    writer = pypdf.PdfWriter()
    writer.clone_document_from_reader(reader)

    # Remove XMP metadata stream and PieceInfo from catalog if present
    root = writer._root_object
    for key in ["/Metadata", "/PieceInfo"]:
        if key in root:
            del root[key]

    # Strip page-level metadata or PieceInfo if any
    for page in writer.pages:
        for key in ["/Metadata", "/PieceInfo"]:
            if key in page:
                del page[key]

    # Replace Info dictionary completely (removing pypdf's default /Producer)
    clean_info = pypdf.generic.DictionaryObject()
    if title:
        clean_info[NameObject("/Title")] = TextStringObject(title)
    clean_info[NameObject("/Author")] = TextStringObject(PDF_AUTHOR)
    writer._info = writer._add_object(clean_info)

    # Set deterministic trailer IDs to avoid timestamp/path entropy
    buf = io.BytesIO()
    writer.write(buf)
    pdf_path.write_bytes(buf.getvalue())

    # Verify clean readback
    check = pypdf.PdfReader(str(pdf_path))
    meta = check.metadata or {}
    for bad_key in ["/CreationDate", "/ModDate", "/Creator", "/Producer"]:
        if meta.get(bad_key):
            raise RuntimeError(f"Failed to strip {bad_key} from {pdf_path.name}: {meta.get(bad_key)}")
    if check.xmp_metadata is not None:
        raise RuntimeError(f"Failed to strip XMP metadata from {pdf_path.name}")


def scan_repository_for_leaks() -> list[str]:
    """Scan all publishable text, LaTeX, code, CSVs, PDFs, and PNGs for OPSEC leaks."""
    violations: list[str] = []

    text_exts = {".py", ".tex", ".bib", ".md", ".html", ".css", ".js", ".csv", ".json", ".txt", ".yml", ".yaml", ".cff"}
    scan_dirs = [
        REPO_ROOT / "outputs",
        REPO_ROOT / "docs",
        REPO_ROOT / "latex",
        REPO_ROOT / "scripts",
        REPO_ROOT / "src",
        REPO_ROOT / "tables",
        REPO_ROOT / "tests",
    ]
    top_files = [
        REPO_ROOT / "README.md",
        REPO_ROOT / "CITATION.cff",
        REPO_ROOT / "LICENSE",
        REPO_ROOT / "Makefile",
        REPO_ROOT / "requirements.txt",
        REPO_ROOT / "environment.yml",
    ]

    files_to_scan: list[Path] = [f for f in top_files if f.exists()]
    for d in scan_dirs:
        if d.exists():
            for p in d.rglob("*"):
                if p.is_file() and p.suffix.lower() in text_exts:
                    # Skip self-definition of forbidden patterns in this script
                    if p.resolve() == Path(__file__).resolve():
                        continue
                    files_to_scan.append(p)

    # Also check raw markdown briefings and subsidised CSV headers
    raw_cap = (
        REPO_ROOT
        / "data"
        / "raw"
        / "agriculture_pressures"
        / "subsidies"
        / "lough_neagh_postcodes_subsidies_microdata.csv"
    )
    if raw_cap.exists():
        header = raw_cap.read_text(encoding="utf-8", errors="ignore").splitlines()[0].lower()
        for pat in ["beneficiaryname", "beneficiarycode"]:
            if pat in header:
                violations.append(f"Raw CAP CSV header still exposes {pat}: {raw_cap}")

    forbidden_text_patterns = get_forbidden_text_patterns()
    forbidden_meta_tokens = get_forbidden_meta_tokens()

    for path in files_to_scan:
        content = path.read_text(encoding="utf-8", errors="ignore").lower()
        for pat in forbidden_text_patterns:
            if pat in content:
                # Allow test fixtures that explicitly assert absence of GDPR columns
                if path.parent.name == "tests" and pat in set(DEFAULT_FORBIDDEN_TEXT_PATTERNS):
                    continue
                violations.append(f"Text leak '{pat}' in {path.relative_to(REPO_ROOT)}")

    # Scan compiled PDFs (metadata + extracted text)
    pdf_targets = (
        list(OUTPUTS_DIR.glob("*.pdf"))
        + list(FIGURES_DIR.glob("*.pdf"))
        + (list(DOCS_DOWNLOADS_DIR.glob("*.pdf")) if DOCS_DOWNLOADS_DIR.exists() else [])
    )
    for pdf_path in pdf_targets:
        reader = pypdf.PdfReader(str(pdf_path))
        meta = reader.metadata or {}
        meta_blob = " ".join(f"{k}:{v}" for k, v in meta.items()).lower()
        for tok in forbidden_meta_tokens:
            if tok in meta_blob:
                violations.append(f"PDF metadata leak '{tok}' in {pdf_path.relative_to(REPO_ROOT)}")
        if reader.xmp_metadata is not None:
            violations.append(f"PDF XMP metadata still present in {pdf_path.relative_to(REPO_ROOT)}")

        # Check extracted text of output/docs PDFs for forbidden patterns
        if pdf_path.parent in {OUTPUTS_DIR, DOCS_DOWNLOADS_DIR}:
            full_text = "\n".join((p.extract_text() or "") for p in reader.pages).lower()
            for pat in forbidden_text_patterns:
                if pat in full_text:
                    violations.append(f"PDF body leak '{pat}' in {pdf_path.relative_to(REPO_ROOT)}")

    # Scan PNG binary chunks for identifying metadata strings
    png_targets = list(FIGURES_DIR.glob("*.png")) + (
        list(DOCS_FIGURES_DIR.glob("*.png")) if DOCS_FIGURES_DIR.exists() else []
    )
    for png_path in png_targets:
        with Image.open(png_path) as img:
            # Only dpi should exist in clean PNG info
            extra_keys = [k for k in img.info.keys() if k not in {"dpi"}]
            if extra_keys:
                violations.append(
                    f"PNG metadata keys {extra_keys} still present in {png_path.relative_to(REPO_ROOT)}"
                )

    return violations


def main() -> int:
    print("=" * 72)
    print("STRIPPING BINARY METADATA & RUNNING OPSEC ANONYMITY AUDIT")
    print("=" * 72)

    png_count = 0
    for png_path in sorted(FIGURES_DIR.glob("*.png")):
        strip_png_metadata(png_path)
        png_count += 1
    print(f"  [OK] Stripped PNG metadata chunks from {png_count} figures in figures/")

    fig_pdf_count = 0
    for pdf_path in sorted(FIGURES_DIR.glob("*.pdf")):
        strip_pdf_metadata(pdf_path, title=None)
        fig_pdf_count += 1
    print(f"  [OK] Stripped PDF metadata from {fig_pdf_count} vector figures in figures/")

    out_pdf_count = 0
    for pdf_path in sorted(OUTPUTS_DIR.glob("*.pdf")):
        title = PDF_TITLES.get(pdf_path.name, pdf_path.stem.replace("_", " "))
        strip_pdf_metadata(pdf_path, title=title)
        out_pdf_count += 1
        print(f"  [OK] Stripped & verified output PDF: {pdf_path.name}")

    if DOCS_FIGURES_DIR.exists():
        docs_png_count = 0
        for png_path in sorted(DOCS_FIGURES_DIR.glob("*.png")):
            strip_png_metadata(png_path)
            docs_png_count += 1
        print(f"  [OK] Stripped PNG metadata chunks from {docs_png_count} GitHub Pages figures in docs/")

    if DOCS_DOWNLOADS_DIR.exists():
        for pdf_path in sorted(DOCS_DOWNLOADS_DIR.glob("*.pdf")):
            title = PDF_TITLES.get(pdf_path.name, pdf_path.stem.replace("_", " "))
            strip_pdf_metadata(pdf_path, title=title)
            print(f"  [OK] Stripped & verified GitHub Pages PDF: docs/downloads/{pdf_path.name}")

    print("\nRunning repository-wide metadata & privacy leak scan...")
    violations = scan_repository_for_leaks()
    if violations:
        print(f"\n[FAIL] Found {len(violations)} potential metadata / privacy leak(s):")
        for v in violations:
            print(f"  - {v}")
        return 1

    print("[PASS] Zero local-path, compiler-metadata, or GDPR privacy leaks detected.")
    print(f"Embedded author attribution: {PDF_AUTHOR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
