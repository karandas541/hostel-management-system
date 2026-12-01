"""
Generates Hostel_Management_System_Demo_Guide.pdf from docs/DEMONSTRATION_SEQUENCE.md
Contains the complete live viva demonstration order and scripts,
using ReportLab Platypus with numbered canvas and academic styling.
"""

import re
import os
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

BASE_DIR = Path("C:/Users/user/HostelManagementSystem").resolve()
SOURCE_MD = BASE_DIR / "docs" / "DEMONSTRATION_SEQUENCE.md"
OUTPUT_PDF = BASE_DIR / "Hostel_Management_System_Demo_Guide.pdf"

# Theme Colors
C_NAVY = colors.HexColor("#0B192C")
C_BLUE = colors.HexColor("#1E3E62")
C_TEAL = colors.HexColor("#008DDA")
C_AMBER = colors.HexColor("#D97706")
C_DARK = colors.HexColor("#0F172A")
C_MUTED = colors.HexColor("#475569")
C_LIGHT = colors.HexColor("#F8FAFC")
C_BORDER = colors.HexColor("#CBD5E1")

class DemoNumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_decorations(self, total_pages):
        if self._pageNumber == 1:
            return
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(C_MUTED)
        self.drawString(54, 11 * inch - 36, "HOSTEL MANAGEMENT SYSTEM — LIVE VIVA DEMONSTRATION SCRIPT")
        self.setStrokeColor(C_BORDER)
        self.setLineWidth(0.5)
        self.line(54, 11 * inch - 42, 8.5 * inch - 54, 11 * inch - 42)

        self.line(54, 45, 8.5 * inch - 54, 45)
        self.setFont("Helvetica", 8)
        self.drawString(54, 32, "Step-by-Step Live Walkthrough for University Examiners")
        page_str = f"Page {self._pageNumber} of {total_pages}"
        self.drawRightString(8.5 * inch - 54, 32, page_str)
        self.restoreState()

def clean_inline_md(text):
    text = text.replace('&', '&amp;')
    code_tokens = []
    def save_code(m):
        code_tokens.append(m.group(1).replace('<', '&lt;').replace('>', '&gt;'))
        return f"__CODE_TOKEN_{len(code_tokens)-1}__"

    text = re.sub(r'`([^`]+)`', save_code, text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'(?<![/\w])\*([^*]+)\*(?![/\w])', r'<i>\1</i>', text)
    for idx, code in enumerate(code_tokens):
        text = text.replace(f"__CODE_TOKEN_{idx}__", f'<font name="Courier" color="#0B192C"><b>{code}</b></font>')
    return text

def build_demo_pdf():
    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    base_styles = getSampleStyleSheet()

    styles = {
        "CoverTitle": ParagraphStyle(
            "CoverTitle", parent=base_styles["Normal"], fontName="Helvetica-Bold", fontSize=22, leading=26, textColor=C_NAVY, alignment=1, spaceAfter=6
        ),
        "CoverSubtitle": ParagraphStyle(
            "CoverSubtitle", parent=base_styles["Normal"], fontName="Helvetica", fontSize=12, leading=15, textColor=C_BLUE, alignment=1, spaceAfter=16
        ),
        "StepHeading": ParagraphStyle(
            "StepHeading", parent=base_styles["Normal"], fontName="Helvetica-Bold", fontSize=12, leading=16, textColor=C_NAVY, spaceBefore=10, spaceAfter=4, keepWithNext=True
        ),
        "BodyDark": ParagraphStyle(
            "BodyDark", parent=base_styles["Normal"], fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=C_DARK, spaceAfter=3
        ),
        "BulletItem": ParagraphStyle(
            "BulletItem", parent=base_styles["Normal"], fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=C_DARK, leftIndent=14, spaceAfter=2
        ),
        "NumberedItem": ParagraphStyle(
            "NumberedItem", parent=base_styles["Normal"], fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=C_DARK, leftIndent=14, spaceAfter=2
        ),
    }

    elements = []

    # ---------------------------------------------------------
    # COVER / HEADER
    # ---------------------------------------------------------
    elements.append(Spacer(1, 10))
    elements.append(Paragraph("HOSTEL MANAGEMENT SYSTEM (HMS)", styles["CoverTitle"]))
    elements.append(Paragraph("Live Viva Demonstration Sequence &amp; Examiner Walkthrough Script", styles["CoverSubtitle"]))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=C_TEAL, spaceAfter=12, spaceBefore=0))

    # Meta banner table
    meta = [
        [
            Paragraph("<b>Target Audience:</b> University Examiners", styles["BodyDark"]),
            Paragraph("<b>Format:</b> Step-by-Step Live Workflow", styles["BodyDark"]),
            Paragraph("<b>Total Steps:</b> Steps 0 through 7", styles["BodyDark"])
        ]
    ]
    t_meta = Table(meta, colWidths=[2.5 * inch, 2.7 * inch, 1.8 * inch])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), C_LIGHT),
        ('BOX', (0,0), (-1,-1), 1, C_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    elements.append(t_meta)
    elements.append(Spacer(1, 10))

    with open(SOURCE_MD, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    for line in lines:
        s = line.strip()
        if not s or s.startswith("# Final Project") or s.startswith("## Live Viva"):
            continue

        if s.startswith("### Step"):
            title = clean_inline_md(s[4:].strip())
            elements.append(Spacer(1, 6))
            elements.append(Paragraph(title, styles["StepHeading"]))
            elements.append(HRFlowable(width="100%", thickness=0.75, color=C_TEAL, spaceAfter=4, spaceBefore=2))
            continue

        if s.startswith(("- ", "* ")):
            b_text = clean_inline_md(s[2:].strip())
            elements.append(Paragraph(f"• {b_text}", styles["BulletItem"]))
            continue

        num_match = re.match(r'^(\d+)\.\s+(.*)$', s)
        if num_match:
            num = num_match.group(1)
            item_text = clean_inline_md(num_match.group(2).strip())
            elements.append(Paragraph(f"<b>{num}.</b> {item_text}", styles["NumberedItem"]))
            continue

        if s.startswith("---"):
            elements.append(Spacer(1, 4))
            elements.append(HRFlowable(width="100%", thickness=0.5, color=C_BORDER, spaceAfter=4, spaceBefore=2))
            continue

        elements.append(Paragraph(clean_inline_md(s), styles["BodyDark"]))

    doc.build(elements, canvasmaker=DemoNumberedCanvas)
    print(f"[SUCCESS] Demo Guide PDF generated: {OUTPUT_PDF}")

if __name__ == "__main__":
    build_demo_pdf()
