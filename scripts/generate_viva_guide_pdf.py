"""
Generates Hostel_Management_System_Viva_Guide.pdf from docs/VIVA_PREPARATION_GUIDE.md
Contains all 45 questions and answers with professional academic typography,
numbered canvas, running headers, and category sections.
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
SOURCE_MD = BASE_DIR / "docs" / "VIVA_PREPARATION_GUIDE.md"
OUTPUT_PDF = BASE_DIR / "Hostel_Management_System_Viva_Guide.pdf"

# Theme Colors
C_NAVY = colors.HexColor("#0B192C")
C_BLUE = colors.HexColor("#1E3E62")
C_TEAL = colors.HexColor("#008DDA")
C_AMBER = colors.HexColor("#D97706")
C_DARK = colors.HexColor("#0F172A")
C_MUTED = colors.HexColor("#475569")
C_LIGHT = colors.HexColor("#F8FAFC")
C_BORDER = colors.HexColor("#CBD5E1")
C_QA_BG = colors.HexColor("#F1F5F9")

class VivaNumberedCanvas(canvas.Canvas):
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
        self.drawString(54, 11 * inch - 36, "HOSTEL MANAGEMENT SYSTEM — B.TECH TECHNICAL VIVA DEFENSE GUIDE")
        self.setStrokeColor(C_BORDER)
        self.setLineWidth(0.5)
        self.line(54, 11 * inch - 42, 8.5 * inch - 54, 11 * inch - 42)

        self.line(54, 45, 8.5 * inch - 54, 45)
        self.setFont("Helvetica", 8)
        self.drawString(54, 32, "45 Essential Oral Examination Questions & Answers | Fast-Review Format")
        page_str = f"Page {self._pageNumber} of {total_pages}"
        self.drawRightString(8.5 * inch - 54, 32, page_str)
        self.restoreState()

def clean_inline_md(text):
    text = text.replace('&', '&amp;')
    # Replace inline code first
    code_tokens = []
    def save_code(m):
        code_tokens.append(m.group(1).replace('<', '&lt;').replace('>', '&gt;'))
        return f"__CODE_TOKEN_{len(code_tokens)-1}__"

    text = re.sub(r'`([^`]+)`', save_code, text)
    # Bold
    text = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text)
    # Italic - only match when preceded and followed by non-slash characters
    text = re.sub(r'(?<![/\w])\*([^*]+)\*(?![/\w])', r'<i>\1</i>', text)
    # Restore code
    for idx, code in enumerate(code_tokens):
        text = text.replace(f"__CODE_TOKEN_{idx}__", f'<font name="Courier" color="#0B192C"><b>{code}</b></font>')
    return text

def build_viva_pdf():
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
            "CoverTitle", parent=base_styles["Normal"], fontName="Helvetica-Bold", fontSize=24, leading=28, textColor=C_NAVY, alignment=1, spaceAfter=8
        ),
        "CoverSubtitle": ParagraphStyle(
            "CoverSubtitle", parent=base_styles["Normal"], fontName="Helvetica", fontSize=13, leading=16, textColor=C_BLUE, alignment=1, spaceAfter=20
        ),
        "SectionH1": ParagraphStyle(
            "SectionH1", parent=base_styles["Normal"], fontName="Helvetica-Bold", fontSize=14, leading=18, textColor=C_NAVY, spaceBefore=12, spaceAfter=6, keepWithNext=True
        ),
        "QuestionText": ParagraphStyle(
            "QuestionText", parent=base_styles["Normal"], fontName="Helvetica-Bold", fontSize=10, leading=14, textColor=C_BLUE, spaceBefore=4, spaceAfter=2, keepWithNext=True
        ),
        "AnswerText": ParagraphStyle(
            "AnswerText", parent=base_styles["Normal"], fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=C_DARK, spaceAfter=4
        ),
        "BulletItem": ParagraphStyle(
            "BulletItem", parent=base_styles["Normal"], fontName="Helvetica", fontSize=9, leading=13, textColor=C_DARK, leftIndent=12, spaceAfter=2
        ),
    }

    elements = []

    # ---------------------------------------------------------
    # COVER / HEADER BANNER
    # ---------------------------------------------------------
    elements.append(Spacer(1, 15))
    elements.append(Paragraph("B.TECH TECHNICAL VIVA DEFENSE &amp; EXAMINATION GUIDE", styles["CoverTitle"]))
    elements.append(Paragraph("Hostel Management System — 45 Anticipated Oral Viva Questions &amp; Answers", styles["CoverSubtitle"]))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=C_TEAL, spaceAfter=15, spaceBefore=0))

    # Meta banner table
    meta = [
        [
            Paragraph("<b>Candidate:</b> Karan Das", styles["AnswerText"]),
            Paragraph("<b>Focus:</b> FastAPI, React 18, SQLite WAL, RBAC, TQM", styles["AnswerText"]),
            Paragraph("<b>Total Questions:</b> 45 Q&amp;As", styles["AnswerText"])
        ]
    ]
    t_meta = Table(meta, colWidths=[2.2 * inch, 3.4 * inch, 1.4 * inch])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), C_LIGHT),
        ('BOX', (0,0), (-1,-1), 1, C_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    elements.append(t_meta)
    elements.append(Spacer(1, 15))

    with open(SOURCE_MD, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    for line in lines:
        s = line.strip()
        if not s or s.startswith("# B.Tech") or s.startswith("## Hostel"):
            continue

        if s.startswith("## "):
            title = clean_inline_md(s[3:].strip())
            elements.append(Spacer(1, 8))
            elements.append(Paragraph(title, styles["SectionH1"]))
            elements.append(HRFlowable(width="100%", thickness=0.75, color=C_TEAL, spaceAfter=6, spaceBefore=2))
            continue

        if s.startswith("### Q"):
            q_text = clean_inline_md(s[4:].strip())
            elements.append(Spacer(1, 4))
            elements.append(Paragraph(f"<b>Q: {q_text}</b>", styles["QuestionText"]))
            continue

        if s.startswith("**Answer:**"):
            a_text = clean_inline_md(s[11:].strip())
            elements.append(Paragraph(f"<b>Answer:</b> {a_text}", styles["AnswerText"]))
            elements.append(Spacer(1, 2))
            continue

        if s.startswith(("- ", "* ")):
            b_text = clean_inline_md(s[2:].strip())
            elements.append(Paragraph(f"• {b_text}", styles["BulletItem"]))
            continue

        if s.startswith("---"):
            elements.append(Spacer(1, 3))
            elements.append(HRFlowable(width="100%", thickness=0.5, color=C_BORDER, spaceAfter=4, spaceBefore=2))
            continue

        elements.append(Paragraph(clean_inline_md(s), styles["AnswerText"]))

    doc.build(elements, canvasmaker=VivaNumberedCanvas)
    print(f"[SUCCESS] Viva Guide PDF generated: {OUTPUT_PDF}")

if __name__ == "__main__":
    build_viva_pdf()
