import io
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from datetime import datetime


def generate_pdf_report(df, analysis, narrative: str) -> bytes:
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm,
    )

    styles = getSampleStyleSheet()
    accent = colors.HexColor("#6C63FF")
    dark   = colors.HexColor("#0F0F1A")

    title_style = ParagraphStyle(
        "Title", parent=styles["Title"],
        fontName="Helvetica-Bold", fontSize=24,
        textColor=dark, spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "Sub", parent=styles["Normal"],
        fontName="Helvetica", fontSize=10,
        textColor=colors.HexColor("#888888"), spaceAfter=16,
    )
    section_style = ParagraphStyle(
        "Section", parent=styles["Normal"],
        fontName="Helvetica-Bold", fontSize=11,
        textColor=accent, spaceBefore=14, spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "Body", parent=styles["Normal"],
        fontName="Helvetica", fontSize=9,
        leading=14, textColor=dark,
    )
    cell_style = ParagraphStyle(
        "Cell", parent=styles["Normal"],
        fontName="Helvetica", fontSize=8,
        textColor=dark,
    )

    story = []

    # Header
    story.append(Paragraph("DataLens AI", title_style))
    story.append(Paragraph(
        f"Exploratory Data Analysis Report · Generated {datetime.now().strftime('%B %d, %Y at %H:%M')}",
        subtitle_style,
    ))
    story.append(HRFlowable(width="100%", thickness=1, color=accent))
    story.append(Spacer(1, 12))

    # Overview stats
    story.append(Paragraph("DATASET OVERVIEW", section_style))
    overview_data = [
        ["Metric", "Value"],
        ["Rows", f"{analysis.shape[0]:,}"],
        ["Columns", str(analysis.shape[1])],
        ["Numeric columns", str(len(analysis.numeric_cols))],
        ["Categorical columns", str(len(analysis.categorical_cols))],
        ["Columns with missing values", str(len(analysis.missing_summary))],
        ["Duplicate rows", str(analysis.duplicate_rows)],
        ["Memory usage", f"{analysis.memory_mb} MB"],
    ]
    t = Table(overview_data, colWidths=[9*cm, 7*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,0), accent),
        ("TEXTCOLOR",   (0,0), (-1,0), colors.white),
        ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 9),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#F7F7FF"), colors.white]),
        ("GRID",        (0,0), (-1,-1), 0.5, colors.HexColor("#DDDDDD")),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
        ("TOPPADDING",  (0,0), (-1,-1), 6),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
    ]))
    story.append(t)
    story.append(Spacer(1, 12))

    # Descriptive stats table
    if analysis.descriptive_stats:
        story.append(Paragraph("DESCRIPTIVE STATISTICS", section_style))
        cols_header = ["Column", "Mean", "Median", "Std Dev", "Min", "Max"]
        stat_rows   = [cols_header]
        for col, s in list(analysis.descriptive_stats.items())[:15]:
            stat_rows.append([
                col[:20],
                str(s["mean"]), str(s["median"]),
                str(s["std"]),  str(s["min"]),  str(s["max"]),
            ])
        t2 = Table(stat_rows, colWidths=[4.5*cm, 2.5*cm, 2.5*cm, 2.5*cm, 2.5*cm, 2.5*cm])
        t2.setStyle(TableStyle([
            ("BACKGROUND",  (0,0), (-1,0), dark),
            ("TEXTCOLOR",   (0,0), (-1,0), colors.white),
            ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE",    (0,0), (-1,-1), 8),
            ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#F7F7FF"), colors.white]),
            ("GRID",        (0,0), (-1,-1), 0.4, colors.HexColor("#DDDDDD")),
            ("BOTTOMPADDING", (0,0), (-1,-1), 5),
            ("TOPPADDING",  (0,0), (-1,-1), 5),
            ("LEFTPADDING", (0,0), (-1,-1), 6),
        ]))
        story.append(t2)
        story.append(Spacer(1, 12))

    # Missing values
    if analysis.missing_summary:
        story.append(Paragraph("DATA QUALITY — MISSING VALUES", section_style))
        mv_rows = [["Column", "Missing Count", "Missing %"]]
        for col, info in analysis.missing_summary.items():
            mv_rows.append([col[:25], str(info["count"]), f"{info['pct']}%"])
        t3 = Table(mv_rows, colWidths=[9*cm, 5*cm, 3*cm])
        t3.setStyle(TableStyle([
            ("BACKGROUND",  (0,0), (-1,0), colors.HexColor("#E74C3C")),
            ("TEXTCOLOR",   (0,0), (-1,0), colors.white),
            ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE",    (0,0), (-1,-1), 9),
            ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#FFF5F5"), colors.white]),
            ("GRID",        (0,0), (-1,-1), 0.4, colors.HexColor("#DDDDDD")),
            ("BOTTOMPADDING", (0,0), (-1,-1), 5),
            ("TOPPADDING",  (0,0), (-1,-1), 5),
            ("LEFTPADDING", (0,0), (-1,-1), 8),
        ]))
        story.append(t3)
        story.append(Spacer(1, 12))

    # AI Narrative
    if narrative:
        story.append(HRFlowable(width="100%", thickness=1, color=accent))
        story.append(Spacer(1, 8))
        story.append(Paragraph("AI-GENERATED DATA STORY", section_style))
        for para in narrative.split("\n\n"):
            if para.strip():
                story.append(Paragraph(para.strip(), body_style))
                story.append(Spacer(1, 8))

    doc.build(story)
    buffer.seek(0)
    return buffer.read()
