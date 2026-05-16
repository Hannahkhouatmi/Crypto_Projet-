"""Export de résultats (TXT, PDF)."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def export_txt(path: Path, title: str, content: str) -> Path:
    """Exporte un rapport texte."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    header = f"=== {title} ===\nGénéré le {datetime.now():%Y-%m-%d %H:%M:%S}\n\n"
    path.write_text(header + content, encoding="utf-8")
    return path


def export_pdf(
    path: Path,
    title: str,
    sections: list[tuple[str, str]],
    subtitle: Optional[str] = None,
) -> Path:
    """
    Exporte un document PDF structuré.

    Args:
        path: Chemin de sortie.
        title: Titre principal.
        sections: Liste de (titre_section, contenu).
        subtitle: Sous-titre optionnel.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#00d4aa"),
        spaceAfter=12,
    )
    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#1a1a2e"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
    )

    story = [
        Paragraph(title.replace("&", "&amp;"), title_style),
    ]
    if subtitle:
        story.append(Paragraph(subtitle.replace("&", "&amp;"), body_style))
        story.append(Spacer(1, 0.5 * cm))

    for section_title, body in sections:
        story.append(Paragraph(section_title.replace("&", "&amp;"), heading_style))
        for para in body.split("\n\n"):
            if para.strip():
                safe = para.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                story.append(Paragraph(safe.replace("\n", "<br/>"), body_style))
                story.append(Spacer(1, 0.2 * cm))

    doc.build(story)
    return path
