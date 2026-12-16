from datetime import datetime
from pathlib import Path
import re

import markdown
from fpdf import FPDF


def markdown_to_pdf(markdown_text: str, filename: str | None = None) -> Path:
    """Render Markdown text as a PDF in the project-root ``reports`` directory."""
    project_root = next(
        (parent for parent in Path(__file__).resolve().parents if (parent / "pyproject.toml").is_file()),
        None,
    )
    if project_root is None:
        raise FileNotFoundError("Could not find the project root (pyproject.toml).")

    reports_dir = project_root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    if filename is None:
        filename = f"incident-report-{datetime.now():%Y%m%d-%H%M%S}.pdf"
    elif not filename.lower().endswith(".pdf"):
        filename = f"{filename}.pdf"

    # Keep the output directly inside reports/ and prevent path traversal.
    filename = re.sub(r"[^A-Za-z0-9._-]+", "-", Path(filename).name).strip(".-")
    if not filename:
        raise ValueError("filename must contain at least one valid character")

    html = markdown.markdown(markdown_text, extensions=["tables", "fenced_code"])
    if hasattr(FPDF, "write_html"):
        pdf = FPDF()
    else:
        # PyFPDF 1.7.x provides HTML rendering through this mixin; fpdf2
        # provides write_html directly on FPDF.
        from fpdf import HTMLMixin

        class HTMLPDF(FPDF, HTMLMixin):
            pass

        pdf = HTMLPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.write_html(html)

    output_path = reports_dir / filename
    pdf.output(str(output_path))
    return output_path
