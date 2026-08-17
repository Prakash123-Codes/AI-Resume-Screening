"""
report_generator.py
--------------------
Builds a downloadable PDF report summarizing the resume-vs-job-description
match results, using ReportLab.
"""

from datetime import datetime
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def _bullet_list(items, style):
    if not items:
        items = ["None detected."]
    return ListFlowable(
        [ListItem(Paragraph(item, style)) for item in items],
        bulletType="bullet",
    )


def generate_report(match_result, candidate_name: str = "Candidate", job_title: str = "Target Role") -> bytes:
    """
    Build a PDF report from a MatchResult object and return the raw
    PDF bytes (suitable for st.download_button).
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleStyle", parent=styles["Title"], textColor=colors.HexColor("#1f2937")
    )
    heading_style = ParagraphStyle(
        "HeadingStyle", parent=styles["Heading2"], textColor=colors.HexColor("#4338ca"),
        spaceBefore=14, spaceAfter=6,
    )
    body_style = styles["BodyText"]

    story = []

    story.append(Paragraph("AI Resume Screening Report", title_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        f"Candidate: <b>{candidate_name}</b> &nbsp;|&nbsp; Target Role: <b>{job_title}</b>",
        body_style,
    ))
    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", body_style
    ))
    story.append(Spacer(1, 12))

    # Score summary table
    score_data = [
        ["Metric", "Score"],
        ["Overall Match Score", f"{match_result.match_score}%"],
        ["Semantic Similarity", f"{match_result.semantic_similarity}%"],
        ["Skill Overlap", f"{match_result.skill_overlap_ratio}%"],
        ["ATS Compatibility (est.)", f"{match_result.ats_score}%"],
    ]
    table = Table(score_data, colWidths=[9 * cm, 5 * cm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4338ca")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f4f6")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(table)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Matching Skills", heading_style))
    story.append(_bullet_list(match_result.matching_skills, body_style))

    story.append(Paragraph("Missing Skills", heading_style))
    story.append(_bullet_list(match_result.missing_skills, body_style))

    story.append(Paragraph("Strengths", heading_style))
    story.append(_bullet_list(match_result.strengths, body_style))

    story.append(Paragraph("Weaknesses", heading_style))
    story.append(_bullet_list(match_result.weaknesses, body_style))

    story.append(Paragraph("Improvement Suggestions", heading_style))
    story.append(_bullet_list(match_result.suggestions, body_style))

    story.append(Spacer(1, 16))
    story.append(Paragraph(
        "<i>Note: The ATS score is a heuristic approximation based on common "
        "parseability signals. It does not reflect the exact scoring logic of "
        "any specific commercial Applicant Tracking System.</i>",
        body_style,
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
