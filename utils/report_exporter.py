"""
Utilities for exporting bug detection reports to local files (PDF, text).
"""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Dict

from fpdf import FPDF


def _ensure_reports_dir() -> Path:
    reports_dir = Path("reports")
    reports_dir.mkdir(parents=True, exist_ok=True)
    return reports_dir


def _sanitize_for_pdf(text: str) -> str:
    """
    FPDF only supports latin-1. Replace unsupported characters gracefully.
    """
    return text.encode("latin-1", "replace").decode("latin-1")


def export_report_files(report_text: str, summary: str = "") -> Dict[str, str]:
    """
    Create both TXT and PDF versions of the report locally.

    Returns:
        dict containing paths to the generated files.
    """
    reports_dir = _ensure_reports_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = f"bug_report_{timestamp}"

    txt_path = reports_dir / f"{base_name}.txt"
    pdf_path = reports_dir / f"{base_name}.pdf"

    # Write plain text copy
    with open(txt_path, "w", encoding="utf-8") as txt_file:
        if summary:
            txt_file.write(f"{summary}\n{'=' * 70}\n\n")
        txt_file.write(report_text)

    # Create PDF using FPDF
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", size=11)

    heading = summary if summary else "Bug Detection Report"
    pdf.multi_cell(0, 8, _sanitize_for_pdf(heading))
    pdf.ln(4)

    for line in report_text.splitlines():
        pdf.multi_cell(0, 6, _sanitize_for_pdf(line))

    pdf.output(str(pdf_path))

    return {
        "txt": str(txt_path),
        "pdf": str(pdf_path),
    }


