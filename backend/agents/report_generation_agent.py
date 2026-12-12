
import os
import re
from datetime import datetime
from html import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


def clean_filename(text):
    """Convert the research query into a safe filename."""
    text = re.sub(r"[^a-zA-Z0-9_-]", "_", text)
    return text[:50] or "research_report"


def generate_research_report(
    query,
    screening_stats,
    comparative_analysis,
    evidence_verification
):
    """
    Generate a PDF report using the outputs of previous agents.
    """

    # 1. Create reports folder
    base_dir = os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )

    reports_dir = os.path.join(
        base_dir,
        "generated_reports"
    )

    os.makedirs(reports_dir, exist_ok=True)

    # 2. Create PDF filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filename = (
        f"{clean_filename(query)}_{timestamp}.pdf"
    )

    file_path = os.path.join(
        reports_dir,
        filename
    )

    # 3. Create PDF document
    document = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=20,
        leading=25,
        alignment=TA_CENTER,
        spaceAfter=15
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=14,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        spaceAfter=6
    ))

    story = []

    def add_paragraph(text, style="ReportBody"):
        safe_text = escape(str(text)).replace("\n", "<br/>")
        story.append(
            Paragraph(safe_text, styles[style])
        )

    def add_section(title):
        story.append(
            Paragraph(title, styles["SectionHeading"])
        )

    def add_table(rows):
        table = Table(
            rows,
            colWidths=[2.1 * inch, 4.2 * inch],
            repeatRows=1
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#1E3A8A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F1F5F9")]),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
        ]))

        story.append(table)
        story.append(Spacer(1, 10))

    # 4. Report title
    story.append(
        Paragraph(
            "MediResearch AI",
            styles["ReportTitle"]
        )
    )

    add_paragraph(
        "Medical Research Analysis Report",
        "Heading2"
    )

    add_paragraph(f"Research Query: {query}")
    add_paragraph(
        f"Generated On: {datetime.now().strftime('%d-%m-%Y %H:%M')}"
    )

    # 5. Screening summary
    add_section("1. Research Screening Summary")

    screening_stats = screening_stats or {}

    screening_rows = [
        ["Metric", "Value"],
        ["Total Papers Retrieved",
         screening_stats.get("total_retrieved", 0)],
        ["Papers Screened",
         screening_stats.get("screened", 0)],
        ["Relevant Papers",
         screening_stats.get("relevant", 0)],
        ["Excluded Papers",
         screening_stats.get("excluded", 0)]
    ]

    add_table(screening_rows)

    # 6. Comparative analysis
    comparative_analysis = comparative_analysis or {}

    add_section("2. Comparative Analysis")

    add_paragraph(
        comparative_analysis.get(
            "executive_summary",
            "Comparative summary not available."
        )
    )

    add_section("Similarities")

    for item in comparative_analysis.get("similarities", []):
        add_paragraph(f"- {item}")

    add_section("Differences")

    for item in comparative_analysis.get("differences", []):
        add_paragraph(f"- {item}")

    # 7. Individual paper comparisons
    add_section("3. Individual Paper Analysis")

    paper_comparisons = comparative_analysis.get(
        "paper_comparisons", []
    )

    for index, paper in enumerate(paper_comparisons, start=1):

        add_paragraph(
            f"{index}. {paper.get('title', 'Title unavailable')}",
            "Heading3"
        )

        add_paragraph(
            f"PMID: {paper.get('pmid', 'Not available')}"
        )

        add_paragraph(
            f"Publication Year: {paper.get('year', 'Not available')}"
        )

        add_paragraph(
            f"Study Design: {paper.get('study_design', 'Not identified')}"
        )

        add_paragraph(
            f"Sample Size: {paper.get('sample_size', 'Not identified')}"
        )

        for field in [
            "objective",
            "methodology",
            "results",
            "limitations"
        ]:
            add_paragraph(
                f"{field.capitalize()}: "
                f"{paper.get(field, 'Not available')}"
            )

        add_paragraph(
            f"PubMed Link: {paper.get('url', 'Not available')}"
        )

        story.append(Spacer(1, 8))

    # 8. Research gaps
    add_section("4. Identified Research Gaps")

    research_gaps = comparative_analysis.get(
        "research_gaps", []
    )

    if research_gaps:
        for gap in research_gaps:
            add_paragraph(f"- {gap}")
    else:
        add_paragraph(
            "No research gaps were identified by the current "
            "automated checks."
        )

    # 9. Evidence verification
    add_section("5. Evidence Verification")

    evidence_verification = evidence_verification or {}

    add_paragraph(
        f"Overall Status: "
        f"{evidence_verification.get('overall_status', 'Not available')}"
    )

    add_paragraph(
        f"Total Papers Checked: "
        f"{evidence_verification.get('total_papers_checked', 0)}"
    )

    add_paragraph(
        f"Complete Papers: "
        f"{evidence_verification.get('complete_papers', 0)}"
    )

    add_paragraph(
        f"Papers Needing Review: "
        f"{evidence_verification.get('papers_needing_review', 0)}"
    )

    for warning in evidence_verification.get(
        "evidence_warnings", []
    ):
        add_paragraph(f"- {warning}")

    # 10. Important note
    add_section("6. Important Note")

    add_paragraph(
        "This report is generated automatically from PubMed "
        "records and rule-based analysis. Extracted information "
        "may be incomplete or approximate. Evidence completeness "
        "checks do not establish the scientific accuracy of claims. "
        "Researchers should review the original publications "
        "before drawing conclusions."
    )

    # 11. Generate PDF
    document.build(story)

    return {
        "message": "Research report generated successfully.",
        "filename": filename,
        "file_path": file_path
    }
