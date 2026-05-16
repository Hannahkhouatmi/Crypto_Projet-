"""Génère le rapport PDF détaillé du projet.

Le script utilise ReportLab quand il est installé. Un fallback PDF minimal sans
dépendance permet de livrer le rapport même sur une machine fraîche.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "technical_report.md"
OUTPUT = ROOT / "docs" / "rapport_crypto_suite.pdf"


def build_pdf() -> Path:
    try:
        return _build_reportlab_pdf()
    except ModuleNotFoundError:
        return _build_minimal_pdf()


def _build_reportlab_pdf() -> Path:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

    text = SOURCE.read_text(encoding="utf-8")
    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
    )
    styles = getSampleStyleSheet()
    title = ParagraphStyle(
        "CyberTitle",
        parent=styles["Heading1"],
        fontSize=22,
        textColor=colors.HexColor("#00A884"),
        spaceAfter=18,
    )
    heading = ParagraphStyle(
        "CyberHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#0B3D4A"),
        spaceBefore=12,
        spaceAfter=8,
    )
    body = ParagraphStyle("CyberBody", parent=styles["Normal"], fontSize=10, leading=14)
    story = [
        Paragraph("Crypto Suite - Rapport technique détaillé", title),
        Paragraph("Application desktop de cryptographie appliquée, sécurité offensive pédagogique et benchmarks.", body),
        Spacer(1, 0.5 * cm),
    ]
    for line in text.splitlines():
        if line.startswith("# "):
            continue
        if line.startswith("## "):
            story.append(Paragraph(line[3:], heading))
        elif line.strip():
            safe = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            story.append(Paragraph(safe, body))
            story.append(Spacer(1, 0.15 * cm))
    story.append(PageBreak())
    story.append(Paragraph("Annexe - Arborescence cible", heading))
    tree = """
crypto_suite/main.py<br/>
crypto_suite/gui/dashboard.py<br/>
crypto_suite/classical, symmetric, asymmetric, hashing, signatures<br/>
crypto_suite/attacks, benchmarks, secure_app<br/>
crypto_suite/docs/uml.md, docs/technical_report.md
"""
    story.append(Paragraph(tree, body))
    doc.build(story)
    return OUTPUT


def _escape_pdf_text(value: str) -> str:
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _ascii(value: str) -> str:
    import unicodedata

    return unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()


def _build_minimal_pdf() -> Path:
    source = SOURCE.read_text(encoding="utf-8")
    lines = [
        "Crypto Suite - Rapport technique detaille",
        "Application desktop de cryptographie appliquee, attaques pedagogiques et benchmarks.",
        "",
    ]
    for line in source.splitlines():
        if line.startswith("# "):
            continue
        clean = line.replace("## ", "").strip()
        if clean:
            lines.append(_ascii(clean))
        else:
            lines.append("")

    page_lines = 42
    pages = [lines[i : i + page_lines] for i in range(0, len(lines), page_lines)]
    objects: list[bytes] = []
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    kids = " ".join(f"{3 + i * 2} 0 R" for i in range(len(pages)))
    objects.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode())

    for index, page in enumerate(pages):
        page_obj = 3 + index * 2
        content_obj = page_obj + 1
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            f"/Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >> "
            f"/Contents {content_obj} 0 R >>".encode()
        )
        content_lines = ["BT", "/F1 11 Tf", "50 800 Td", "14 TL"]
        for line in page:
            content_lines.append(f"({_escape_pdf_text(line[:95])}) Tj")
            content_lines.append("T*")
        content_lines.append("ET")
        stream = "\n".join(content_lines).encode("latin-1", errors="replace")
        objects.append(b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream")

    output = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(output))
        output.extend(f"{number} 0 obj\n".encode())
        output.extend(obj)
        output.extend(b"\nendobj\n")
    xref = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n".encode())
    output.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode())
    output.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    )
    OUTPUT.write_bytes(bytes(output))
    return OUTPUT


if __name__ == "__main__":
    print(build_pdf())
