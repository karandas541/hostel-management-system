"""
Professional 24-Slide PowerPoint Presentation Generator for:
TQM Hostel Management Enterprise
Presenter: Karan Das
Department of Computer Applications, Amrapali University, Haldwani, Uttarakhand
Review 1 (Setup & SRS) + Review 2 (CRUD & Core Features)

Includes newly integrated sections:
1. Stakeholder Identification & Governance Matrix
2. Voice of the Customer (VoC) to Critical-to-Quality (CTQ) Translation
3. SIPOC Macro Process Map (Suppliers, Inputs, Process, Outputs, Customers)
4. Entity-Relationship (ER) Diagram & Structural Schema Blueprint
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# --- COLOR PALETTE ---
C_BG_DARK = RGBColor(15, 23, 42)        # #0F172A Deep Slate
C_BG_LIGHT = RGBColor(248, 250, 252)    # #F8FAFC Clean Slate
C_CARD_BG = RGBColor(255, 255, 255)     # #FFFFFF Pure White
C_CARD_BORDER = RGBColor(226, 232, 240) # #E2E8F0 Soft Slate
C_INDIGO = RGBColor(79, 70, 229)        # #4F46E5 Primary Indigo
C_INDIGO_DARK = RGBColor(67, 56, 202)   # #4338CA Deep Indigo
C_INDIGO_LIGHT = RGBColor(238, 242, 255)# #EEF2FF Soft Indigo Tint
C_EMERALD = RGBColor(16, 185, 129)      # #10B981 Success / TQM
C_EMERALD_LIGHT = RGBColor(236, 253, 245)# #ECFDF5 Emerald Tint
C_AMBER = RGBColor(245, 158, 11)        # #F59E0B Warning
C_AMBER_LIGHT = RGBColor(254, 243, 199) # #FEF3C7 Amber Tint
C_ROSE = RGBColor(239, 68, 68)          # #EF4444 Danger
C_ROSE_LIGHT = RGBColor(254, 242, 242)  # #FEF2F2 Rose Tint
C_BLUE = RGBColor(37, 99, 235)          # #2563EB Blue
C_BLUE_LIGHT = RGBColor(239, 246, 255)  # #EFF6FF Blue Tint
C_TEXT_DARK = RGBColor(15, 23, 42)      # #0F172A Near Black
C_TEXT_BODY = RGBColor(51, 65, 85)      # #334155 Slate 700
C_TEXT_MUTED = RGBColor(100, 116, 139)  # #64748B Slate 500
C_TEXT_WHITE = RGBColor(255, 255, 255)  # White
C_TBL_HDR_BG = RGBColor(30, 41, 59)     # #1E293B Dark Table Header
C_TBL_ALT_BG = RGBColor(248, 250, 252)  # #F8FAFC Table Zebra Alternate

FONT_NAME = "Segoe UI"

# Screenshot paths
DIR_USER_MEDIA = r"C:\Users\user\.gemini\antigravity\brain\c4627dbe-5182-4870-b37e-3639485e5683\.user_uploaded"
IMG_DASHBOARD = os.path.join(DIR_USER_MEDIA, "media_1793362756403_cff91ad1.png")    # Owner Executive Command Center
IMG_STUDENT_DIR = os.path.join(DIR_USER_MEDIA, "media_1793361210370_a82743a1.png")  # Student Directory & Bed Allocation
IMG_MESS_MENU = os.path.join(DIR_USER_MEDIA, "media_1793366238474_1da4b1db.png")    # 7-Day Mess Menu Schedule
IMG_COMPLAINTS = os.path.join(DIR_USER_MEDIA, "media_1793368865091_e8795fde.png")   # Complaints & Support Tickets Desk
IMG_MAINTENANCE = os.path.join(DIR_USER_MEDIA, "media_1793361197015_5f008ce4.png")  # Hostel Facility & Valuation
IMG_ADD_STUDENT = os.path.join(DIR_USER_MEDIA, "media_1793332142371_26bf0cb1.png")  # Enrollment KYC Modal


def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    def set_slide_background(slide, color):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = color
        bg.line.fill.background()
        return bg

    def add_header(slide, review_tag, title_text, subtitle_text=None, is_dark=False):
        # Category Tag
        tag_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.45), Inches(2.7), Inches(0.35))
        tag_box.fill.solid()
        tag_box.fill.fore_color.rgb = C_INDIGO if is_dark else C_INDIGO_LIGHT
        tag_box.line.color.rgb = C_INDIGO
        tag_box.line.width = Pt(1)
        tf_tag = tag_box.text_frame
        tf_tag.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf_tag.margin_top = tf_tag.margin_bottom = tf_tag.margin_left = tf_tag.margin_right = 0
        p_tag = tf_tag.paragraphs[0]
        p_tag.text = review_tag.upper()
        p_tag.alignment = PP_ALIGN.CENTER
        p_tag.font.name = FONT_NAME
        p_tag.font.size = Pt(9.5)
        p_tag.font.bold = True
        p_tag.font.color.rgb = C_TEXT_WHITE if is_dark else C_INDIGO

        # Main Slide Title
        tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.85), Inches(11.73), Inches(0.65))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p_title = tf.paragraphs[0]
        p_title.text = title_text
        p_title.font.name = FONT_NAME
        p_title.font.size = Pt(22)
        p_title.font.bold = True
        p_title.font.color.rgb = C_TEXT_WHITE if is_dark else C_TEXT_DARK

        if subtitle_text:
            p_sub = tf.add_paragraph()
            p_sub.text = subtitle_text
            p_sub.font.name = FONT_NAME
            p_sub.font.size = Pt(10.5)
            p_sub.font.color.rgb = C_TEXT_MUTED if not is_dark else RGBColor(148, 163, 184)
            p_sub.space_before = Pt(3)

    def add_card(slide, left, top, width, height, fill_color=C_CARD_BG, border_color=C_CARD_BORDER, border_width=1):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = fill_color
        if border_color:
            card.line.color.rgb = border_color
            card.line.width = Pt(border_width)
        else:
            card.line.fill.background()
        return card

    # =========================================================================
    # SLIDE 1: TITLE SLIDE (Dark Premium Theme)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1, C_BG_DARK)

    bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.8), Inches(2.2), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_INDIGO
    bar.line.fill.background()

    t_box = s1.shapes.add_textbox(Inches(0.8), Inches(1.1), Inches(11.73), Inches(3.0))
    tf1 = t_box.text_frame
    tf1.word_wrap = True
    tf1.margin_left = tf1.margin_top = tf1.margin_right = tf1.margin_bottom = 0

    p = tf1.paragraphs[0]
    p.text = "TQM Hostel Management Enterprise"
    p.font.name = FONT_NAME
    p.font.size = Pt(34)
    p.font.bold = True
    p.font.color.rgb = C_TEXT_WHITE

    p = tf1.add_paragraph()
    p.text = "Comprehensive Project Evaluation: Review 1 (Setup & SRS) + Review 2 (CRUD & Core Features)"
    p.font.name = FONT_NAME
    p.font.size = Pt(16)
    p.font.color.rgb = RGBColor(199, 210, 254)
    p.space_before = Pt(8)

    p = tf1.add_paragraph()
    p.text = "Total Quality Management (TQM Q08) Driven Student Housing Administration & Safety Architecture"
    p.font.name = FONT_NAME
    p.font.size = Pt(12)
    p.font.color.rgb = RGBColor(148, 163, 184)
    p.space_before = Pt(6)

    pills = [
        ("Python 3.13", Inches(1.5), C_INDIGO_DARK),
        ("Flutter Skia (120 FPS)", Inches(2.4), C_INDIGO_DARK),
        ("SQLite WAL + ACID", Inches(2.0), C_INDIGO_DARK),
        ("IEEE Std 830 SRS", Inches(1.9), C_INDIGO_DARK),
        ("42/42 Tests Passing", Inches(2.1), C_EMERALD)
    ]
    cur_x = Inches(0.8)
    for text, pw, bg_col in pills:
        pill = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cur_x, Inches(4.3), pw, Inches(0.38))
        pill.fill.solid()
        pill.fill.fore_color.rgb = bg_col
        pill.line.fill.background()
        ptf = pill.text_frame
        ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
        ptf.margin_left = ptf.margin_top = ptf.margin_right = ptf.margin_bottom = 0
        pp = ptf.paragraphs[0]
        pp.text = text
        pp.alignment = PP_ALIGN.CENTER
        pp.font.name = FONT_NAME
        pp.font.size = Pt(9.5)
        pp.font.bold = True
        pp.font.color.rgb = C_TEXT_WHITE
        cur_x += pw + Inches(0.2)

    # Presenter Details Card (Clean & Prominent for Karan Das)
    add_card(s1, Inches(0.8), Inches(5.05), Inches(11.73), Inches(1.75), fill_color=RGBColor(30, 41, 59), border_color=RGBColor(51, 65, 85))
    ptb = s1.shapes.add_textbox(Inches(1.1), Inches(5.2), Inches(11.1), Inches(1.45))
    ptf2 = ptb.text_frame
    ptf2.word_wrap = True
    ptf2.margin_left = ptf2.margin_top = ptf2.margin_right = ptf2.margin_bottom = 0

    p = ptf2.paragraphs[0]
    p.text = "PRESENTER & ACADEMIC EVALUATION DETAILS"
    p.font.name = FONT_NAME
    p.font.size = Pt(10.5)
    p.font.bold = True
    p.font.color.rgb = C_EMERALD

    p = ptf2.add_paragraph()
    p.text = "👤 Karan Das  •  Student, Department of Computer Applications"
    p.font.name = FONT_NAME
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = C_TEXT_WHITE
    p.space_before = Pt(4)

    p = ptf2.add_paragraph()
    p.text = "Amrapali University, Haldwani, Uttarakhand  •  Review 1 (Setup & SRS) + Review 2 (CRUD & Core Features)"
    p.font.name = FONT_NAME
    p.font.size = Pt(11)
    p.font.color.rgb = RGBColor(203, 213, 225)
    p.space_before = Pt(4)

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT & OPERATIONAL BASELINE (Review 1)
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2, C_BG_LIGHT)
    add_header(s2, "Review 1 • Baseline & Problem Statement", "Hostel Operational Baseline & Root Problem Statement",
               "Identifying acute operational failure modes in traditional manual/paper-based student housing management")

    problems = [
        ("1. Uncontrolled Overbooking & Ghost Beds",
         C_ROSE,
         ["Physical capacity mismatch between paper registers and real room occupancy.",
          "High risk of assigning duplicate beds to multiple students (double allocation).",
          "Zero real-time visibility into floor-wise, room-wise bed availability for wardens.",
          "Baseline Fix: Poka-Yoke Automated Bed Allocation Engine with capacity hard-locks."]),
        ("2. Fee Arrears Leakage & Manual Cash Ledgers",
         C_AMBER,
         ["Mess and hostel dues accumulate unnoticed across academic trimesters.",
          "Manual handwritten paper receipts invite till variance and mathematical errors.",
          "Lost fee transaction slips delay reconciliation with university finance audits.",
          "Baseline Fix: Express Invoicing with instant UPI/Cash split and 100% balance zeroing."]),
        ("3. Grievance Redressal Black Hole",
         C_BLUE,
         ["Maintenance, plumbing, and electrical issues languish in suggestion boxes.",
          "No SLA tracking; wardens lack accountability and status updates for repair tickets.",
          "Living condition decay leads to severe student dissatisfaction and high churn.",
          "Baseline Fix: Closed-Loop Grievance Redressal Desk with real-time status transitions."]),
        ("4. Campus Security & Curfew Traceability",
         C_INDIGO,
         ["Unmonitored evening movements and forged paper night-signout registers.",
          "Absence of mandatory verified parent emergency contacts for rapid SOS alerts.",
          "Inability to audit student hostel presence during emergency headcount drills.",
          "Baseline Fix: Timestamped Student Movement Log & mandatory parent contact enforcement."])
    ]

    card_w = Inches(5.65)
    card_h = Inches(2.28)
    coords = [
        (Inches(0.8), Inches(1.65)),
        (Inches(6.88), Inches(1.65)),
        (Inches(0.8), Inches(4.15)),
        (Inches(6.88), Inches(4.15))
    ]

    for idx, (title, accent, bullets) in enumerate(problems):
        cx, cy = coords[idx]
        add_card(s2, cx, cy, card_w, card_h)
        strp = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, Inches(0.12), card_h)
        strp.fill.solid()
        strp.fill.fore_color.rgb = accent
        strp.line.fill.background()

        tb = s2.shapes.add_textbox(cx + Inches(0.25), cy + Inches(0.12), card_w - Inches(0.4), card_h - Inches(0.24))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_NAME
        p.font.size = Pt(11.5)
        p.font.bold = True
        p.font.color.rgb = accent

        for b in bullets:
            p = tf.add_paragraph()
            p.text = f"•  {b}"
            p.font.name = FONT_NAME
            p.font.size = Pt(8.8)
            p.font.color.rgb = C_TEXT_BODY
            p.space_before = Pt(2.5)

    add_card(s2, Inches(0.8), Inches(6.62), Inches(11.73), Inches(0.55), fill_color=C_INDIGO_LIGHT, border_color=C_INDIGO)
    btb = s2.shapes.add_textbox(Inches(1.0), Inches(6.68), Inches(11.3), Inches(0.42))
    btf = btb.text_frame
    btf.margin_left = btf.margin_top = btf.margin_right = btf.margin_bottom = 0
    bp = btf.paragraphs[0]
    bp.text = "CORE TQM TAKEAWAY: Replacing disconnected physical registers with an ACID-compliant digital system eliminates 100% of room overbookings and fee discrepancies."
    bp.font.name = FONT_NAME
    bp.font.size = Pt(9.5)
    bp.font.bold = True
    bp.font.color.rgb = C_INDIGO_DARK

    # =========================================================================
    # SLIDE 3: STAKEHOLDER IDENTIFICATION & GOVERNANCE MATRIX (NEW!)
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3, C_BG_LIGHT)
    add_header(s3, "Review 1 • Stakeholder Analysis", "Stakeholder Identification, Engagement & Power-Interest Matrix",
               "Systematic mapping of internal and external project stakeholders ensuring complete alignment across governance and operations")

    col_w = Inches(5.7)
    col_h = Inches(5.35)

    # Left: Mendelow's Power-Interest 2x2 Grid
    add_card(s3, Inches(0.8), Inches(1.65), col_w, col_h)
    stk_tb = s3.shapes.add_textbox(Inches(1.05), Inches(1.8), col_w - Inches(0.5), col_h - Inches(0.35))
    stk_tf = stk_tb.text_frame
    stk_tf.word_wrap = True
    stk_tf.margin_left = stk_tf.margin_top = stk_tf.margin_right = stk_tf.margin_bottom = 0

    p = stk_tf.paragraphs[0]
    p.text = "🎯 MENDELOW POWER-INTEREST GRID"
    p.font.name = FONT_NAME
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = C_INDIGO

    quadrants = [
        ("High Power / High Interest (Manage Closely)", C_ROSE,
         "Hostel Owner & Executive Management: Fiscal oversight, revenue run-rates, warden accountability, and overall safety liability."),
        ("High Power / Low Interest (Keep Satisfied)", C_AMBER,
         "University Registrar & Safety Regulators: Statutory compliance, audit inspection readiness, fire safety standards, and student welfare."),
        ("Low Power / High Interest (Keep Informed)", C_EMERALD,
         "Resident Students & Parents: Living conditions, verified bed allocations, mess food quality, and emergency SOS alerts."),
        ("Low Power / Low Interest (Monitor)", C_BLUE,
         "Mess Vendors & Maintenance Contractors: Timely supply vouchers, plumbing/electrical repair orders, and service settlements.")
    ]
    for q_title, q_col, q_desc in quadrants:
        p = stk_tf.add_paragraph()
        p.text = f"• {q_title}:"
        p.font.name = FONT_NAME
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = q_col
        p.space_before = Pt(5)

        p = stk_tf.add_paragraph()
        p.text = q_desc
        p.font.name = FONT_NAME
        p.font.size = Pt(8.8)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(1)

    # Right: Stakeholder Expectations & Value Enablers
    add_card(s3, Inches(6.83), Inches(1.65), col_w, col_h)
    exp_tb = s3.shapes.add_textbox(Inches(7.08), Inches(1.8), col_w - Inches(0.5), Inches(3.8))
    exp_tf = exp_tb.text_frame
    exp_tf.word_wrap = True
    exp_tf.margin_left = exp_tf.margin_top = exp_tf.margin_right = exp_tf.margin_bottom = 0

    p = exp_tf.paragraphs[0]
    p.text = "📋 STAKEHOLDER EXPECTATIONS & SYSTEM ENABLERS"
    p.font.name = FONT_NAME
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = C_EMERALD

    stk_rows = [
        ("Hostel Owner (Rajesh Sharma)", "Zero cash embezzlement, real-time operating margin view, and full warden staff oversight."),
        ("Hostel Wardens", "Elimination of double bed bookings, instant gate curfew logs, and streamlined maintenance ticketing."),
        ("Resident Students (Karan Das)", "Guaranteed bed availability, transparent 7-day mess menus, and sub-24h complaint redressal."),
        ("Parents & Guardians", "Assurance of student physical safety, zero unverified late leaves, and immediate parent SOS contact.")
    ]
    for role_name, expectation in stk_rows:
        p = exp_tf.add_paragraph()
        p.text = f"• {role_name}:"
        p.font.name = FONT_NAME
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = C_INDIGO_DARK
        p.space_before = Pt(5)

        p = exp_tf.add_paragraph()
        p.text = expectation
        p.font.name = FONT_NAME
        p.font.size = Pt(8.8)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(1)

    # Bottom ISO banner
    add_card(s3, Inches(7.08), Inches(5.75), col_w - Inches(0.5), Inches(1.05), fill_color=C_EMERALD_LIGHT, border_color=C_EMERALD)
    itb = s3.shapes.add_textbox(Inches(7.2), Inches(5.82), col_w - Inches(0.8), Inches(0.9))
    itf = itb.text_frame
    itf.word_wrap = True
    itf.margin_left = itf.margin_top = itf.margin_right = itf.margin_bottom = 0
    ip = itf.paragraphs[0]
    ip.text = "ISO 9001:2015 CLAUSE 4.2 COMPLIANCE: Understanding needs and expectations of interested parties. System guarantees traceability across student, parent, warden, and owner touchpoints."
    ip.font.name = FONT_NAME
    ip.font.size = Pt(8.8)
    ip.font.color.rgb = C_TEXT_DARK

    # =========================================================================
    # SLIDE 4: VOICE OF CUSTOMER (VOC) TO CRITICAL TO QUALITY (CTQ) (NEW!)
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4, C_BG_LIGHT)
    add_header(s4, "Review 1 • Voice of the Customer", "Voice of the Customer (VoC) to Critical-to-Quality (CTQ) Translation", 
               "Six Sigma & TQM methodology translating unstructured user feedback into measurable software engineering parameters")

    tbl_shape = s4.shapes.add_table(6, 4, Inches(0.8), Inches(1.65), Inches(11.73), Inches(5.35))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(2.2)
    tbl.columns[1].width = Inches(3.2)
    tbl.columns[2].width = Inches(3.1)
    tbl.columns[3].width = Inches(3.23)

    headers = ["Stakeholder Group", "Voice of Customer (VoC)", "Critical-to-Quality (CTQ) Parameter", "Implemented Technical Enabler"]
    for c, h in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_TBL_HDR_BG
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_NAME
        p.font.size = Pt(9.8)
        p.font.bold = True
        p.font.color.rgb = C_TEXT_WHITE
        p.alignment = PP_ALIGN.LEFT

    voc_rows = [
        ("Resident Student (Karan Das)",
         "\"I need my room water leaking tap fixed immediately without having to chase wardens for days.\"",
         "Grievance Redressal SLA ≤ 24 Hours with real-time status transitions.",
         "Digital Support Desk with priority tagging and automated warden notification alerts."),
        ("Parents & Guardians",
         "\"I want to be sure my child is safe in the hostel and I get notified during emergencies.\"",
         "100% Verified Parent Contact & Residential Address KYC coverage.",
         "Strict regex validation asserting valid 10-digit emergency phone before admission commit."),
        ("Hostel Wardens",
         "\"Paper registers confuse us and cause accidental double allocations of the same bed.\"",
         "Zero Duplicate Bed Allocations (0% Overbooking Error Rate).",
         "Poka-Yoke database constraint and UI hard-lock blocking full rooms (e.g. Room 106 Bed #2)."),
        ("Hostel Owner (Rajesh Sharma)",
         "\"I need 100% financial clarity on collected fees, operating expenses, and net profit without cash loss.\"",
         "100% Fee Reconciliation & Real-Time Net Operating Profit Tracking.",
         "Executive Command Center tracking ₹440,100 revenue, ₹292,200 expenses, and ₹147,900 net margin."),
        ("Dining & Mess Diners",
         "\"We never know what food is scheduled for today or if special dinner items are served.\"",
         "100% Weekly Dietary Transparency across all 4 meal slots.",
         "7-Day Mess Menu Hub (Breakfast/Lunch/Snacks/Dinner) with instant broadcast announcements.")
    ]

    for r_idx, row in enumerate(voc_rows, 1):
        bg = C_CARD_BG if r_idx % 2 == 1 else C_TBL_ALT_BG
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_NAME
            p.font.size = Pt(8.5)
            p.font.bold = (c_idx == 0)
            p.font.color.rgb = C_INDIGO_DARK if c_idx in [0, 2] else C_TEXT_BODY

    # =========================================================================
    # SLIDE 5: QUALITY OBJECTIVES ALIGNED WITH TQM PRINCIPLES (Review 1)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5, C_BG_LIGHT)
    add_header(s5, "Review 1 • Quality Objectives", "Quality Objectives Aligned with TQM Principles", 
               "Five core operational quality benchmarks engineered to uphold institutional Total Quality Management (TQM Q08)")

    objectives = [
        ("Objective 1: Zero Room Overbooking & Ghost Beds (Poka-Yoke)",
         "Process Quality: Implement hard capacity constraints within SQLite transactions. Prevent double-allocating any bed slot across all rooms and floors.",
         C_INDIGO),
        ("Objective 2: Sub-24 Hour Grievance Redressal SLA",
         "Customer Focus: Ensure all maintenance tickets (Plumbing, Electrical, WiFi) are acknowledged and resolved within 24 hours with status audit trails.",
         C_BLUE),
        ("Objective 3: 100% Automated Fee Ledger & Invoicing Reconciliation",
         "Fact-Based Decisions: Eliminate till variances and lost cash receipts by enforcing automated semester invoice generation with instant balance zeroing.",
         C_EMERALD),
        ("Objective 4: 100% Verified Parent Contact & Curfew Traceability",
         "Safety Assurance: Enforce strict student enrollment validation requiring 10-digit mobile numbers, emergency parent contacts, and address verification.",
         C_AMBER),
        ("Objective 5: 100% Statutory Audit Readiness & ISO 9001 Compliance",
         "Continuous Improvement: Maintain immutable SQLite audit logs, room inventory records, and 1-click CSV exports ready for university inspection.",
         C_ROSE)
    ]

    card_y = Inches(1.6)
    c_w = Inches(11.73)
    c_h = Inches(0.95)

    for idx, (title, desc, accent) in enumerate(objectives):
        add_card(s5, Inches(0.8), card_y, c_w, c_h)
        b = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), card_y, Inches(0.18), c_h)
        b.fill.solid()
        b.fill.fore_color.rgb = accent
        b.line.fill.background()

        tb = s5.shapes.add_textbox(Inches(1.15), card_y + Inches(0.1), c_w - Inches(0.4), c_h - Inches(0.2))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_NAME
        p.font.size = Pt(11.5)
        p.font.bold = True
        p.font.color.rgb = accent

        p = tf.add_paragraph()
        p.text = desc
        p.font.name = FONT_NAME
        p.font.size = Pt(9.3)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(3)

        card_y += Inches(1.08)

    # =========================================================================
    # SLIDE 6: SCOPE AND USER ROLES - 3-ROLE RBAC (Review 1)
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6, C_BG_LIGHT)
    add_header(s6, "Review 1 • Scope & Roles", "Scope and User Roles (Role-Based Access Control)", 
               "Strict privilege boundaries isolating executive owner governance, warden administrative authority, and student resident portal")

    col_w3 = Inches(3.72)
    col_gap = Inches(0.28)
    col_h = Inches(4.68)

    roles_data = [
        ("👑 HOSTEL OWNER (MAIN ADMIN)", C_INDIGO, [
            ("Executive Command Center", "High-level overview of revenue, occupancy, and quality metrics."),
            ("Financial Management", "Track ₹440,100 collections, ₹292,200 expenses, and net profit."),
            ("Operating Expense Ledger", "Manage 6 expense heads: Mess, Salaries, Electricity, Security, etc."),
            ("Warden Staff Oversight", "Add, monitor, and toggle Active/Inactive status of wardens."),
            ("Mess Menu Supervision", "Full access to weekly meal scheduling, recipes, and broadcast notices."),
            ("Facility Living Standards", "Inspect asset checklists, solar geysers, Wi-Fi, and quality ratings.")
        ]),
        ("👔 HOSTEL WARDEN (OPERATIONS)", C_BLUE, [
            ("Student Directory & KYC", "Enroll students with verified 10-digit phone, address & parent contact."),
            ("Room & Bed Allocations", "Assign rooms & bed numbers with Poka-Yoke overbooking hard-lock."),
            ("Fee Billing & Payments", "Issue semester invoices, record Cash/UPI payments, track balances."),
            ("Grievance Resolution Desk", "Operational ticket resolution; mark tickets resolved under sub-24h SLA."),
            ("Gate Attendance Logs", "Monitor daily in/out movement logs and curfew violations."),
            ("Statutory CSV Reports", "Generate 1-click tabular exports for university administration audits.")
        ]),
        ("🎓 RESIDENT STUDENT PORTAL", C_EMERALD, [
            ("Personal Resident Hub", "Inspect allocated room (e.g. Room 101, Bed #2) and roommate info."),
            ("Fee Invoices & Ledger", "Review invoiced fees, payment dates, receipts, and zero balance status."),
            ("Lodge Maintenance Tickets", "Report room issues (Plumbing, Wi-Fi, Electrical) with priority tags."),
            ("Ticket Resolution Tracker", "Monitor live status updates as warden works on reported complaints."),
            ("Daily Mess Menu", "Inspect daily 4-meal schedule (Breakfast, Lunch, Snacks, Dinner)."),
            ("TQM 1-5 Star Ratings", "Submit ratings and feedback to directly inform administration scorecards.")
        ])
    ]

    for idx, (title, accent, bullets) in enumerate(roles_data):
        rx = Inches(0.8) + idx * (col_w3 + col_gap)
        add_card(s6, rx, Inches(1.65), col_w3, col_h)
        
        rh = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, rx, Inches(1.65), col_w3, Inches(0.48))
        rh.fill.solid()
        rh.fill.fore_color.rgb = accent
        rh.line.fill.background()
        rtf = rh.text_frame
        rtf.vertical_anchor = MSO_ANCHOR.MIDDLE
        rtf.margin_left = rtf.margin_top = rtf.margin_right = rtf.margin_bottom = 0
        rp = rtf.paragraphs[0]
        rp.text = title
        rp.font.name = FONT_NAME
        rp.font.size = Pt(10.5)
        rp.font.bold = True
        rp.font.color.rgb = C_TEXT_WHITE
        rp.alignment = PP_ALIGN.CENTER

        rtb = s6.shapes.add_textbox(rx + Inches(0.15), Inches(2.2), col_w3 - Inches(0.3), col_h - Inches(0.6))
        rtf2 = rtb.text_frame
        rtf2.word_wrap = True
        rtf2.margin_left = rtf2.margin_top = rtf2.margin_right = rtf2.margin_bottom = 0

        for b_idx, (b_title, b_desc) in enumerate(bullets):
            p = rtf2.paragraphs[0] if b_idx == 0 else rtf2.add_paragraph()
            p.text = f"• {b_title}: {b_desc}"
            p.font.name = FONT_NAME
            p.font.size = Pt(8.5)
            p.font.color.rgb = C_TEXT_BODY
            p.space_before = Pt(3.5)

    add_card(s6, Inches(0.8), Inches(6.48), Inches(11.73), Inches(0.55), fill_color=C_CARD_BG, border_color=C_INDIGO)
    sectb = s6.shapes.add_textbox(Inches(1.0), Inches(6.53), Inches(11.3), Inches(0.42))
    sectf = sectb.text_frame
    sectf.margin_left = sectf.margin_top = sectf.margin_right = sectf.margin_bottom = 0
    secp = sectf.paragraphs[0]
    secp.text = "🔒 RBAC PRIVILEGE BOUNDARY: Role permissions are strictly verified at the service and session layer. Students cannot access warden or owner commands; owner holds full executive and fiscal authority."
    secp.font.name = FONT_NAME
    secp.font.size = Pt(9.0)
    secp.font.bold = True
    secp.font.color.rgb = C_INDIGO_DARK

    # =========================================================================
    # SLIDE 7: SIPOC MACRO PROCESS MAPPING (NEW!)
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7, C_BG_LIGHT)
    add_header(s7, "Review 1 • SIPOC Process Mapping", "SIPOC High-Level Macro Process Map (End-to-End)", 
               "Foundational Six Sigma process blueprint linking external suppliers and raw operational inputs to core value delivery")

    sipoc_cols = [
        ("S - SUPPLIERS", C_INDIGO, [
            "Student Applicants",
            "Parents & Guardians",
            "University Registrar",
            "Mess Grocery Vendors",
            "Maintenance Contractors",
            "Bank / UPI Gateways"
        ]),
        ("I - INPUTS", C_BLUE, [
            "Admission KYC Form",
            "Verified 10-Digit Mobile",
            "Emergency Parent Phone",
            "Semester Fee Dues",
            "Grievance Ticket Notes",
            "Biometric/Gate Movement"
        ]),
        ("P - PROCESS", C_AMBER, [
            "1. KYC Registration",
            "2. Bed Allocation Lock",
            "3. Fee Billing & Pay",
            "4. Gate Attendance Log",
            "5. Grievance SLA Desk",
            "6. 7-Day Mess Schedule"
        ]),
        ("O - OUTPUTS", C_EMERALD, [
            "Verified Resident Record",
            "Room 106 Bed #2 Slot",
            "Zero-Balance Fee Slip",
            "Curfew & Attendance Log",
            "Resolved Complaint SLA",
            "4 Daily Meal Offerings"
        ]),
        ("C - CUSTOMERS", C_ROSE, [
            "Resident Students",
            "Parents / Families",
            "Hostel Wardens",
            "Hostel Owner",
            "University Audit Board",
            "Campus Safety Inspectors"
        ])
    ]

    col_w_sip = Inches(2.18)
    gap_sip = Inches(0.21)

    for idx, (title, col, items) in enumerate(sipoc_cols):
        cx = Inches(0.8) + idx * (col_w_sip + gap_sip)
        add_card(s7, cx, Inches(1.65), col_w_sip, Inches(4.7))
        
        hb = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, Inches(1.65), col_w_sip, Inches(0.48))
        hb.fill.solid()
        hb.fill.fore_color.rgb = col
        hb.line.fill.background()
        htf = hb.text_frame
        htf.vertical_anchor = MSO_ANCHOR.MIDDLE
        htf.margin_left = htf.margin_top = htf.margin_right = htf.margin_bottom = 0
        hp = htf.paragraphs[0]
        hp.text = title
        hp.font.name = FONT_NAME
        hp.font.size = Pt(10.5)
        hp.font.bold = True
        hp.font.color.rgb = C_TEXT_WHITE
        hp.alignment = PP_ALIGN.CENTER

        tb = s7.shapes.add_textbox(cx + Inches(0.12), Inches(2.25), col_w_sip - Inches(0.24), Inches(3.9))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        for i_idx, itm in enumerate(items):
            p = tf.paragraphs[0] if i_idx == 0 else tf.add_paragraph()
            p.text = f"✔ {itm}"
            p.font.name = FONT_NAME
            p.font.size = Pt(8.8)
            p.font.color.rgb = C_TEXT_BODY
            p.space_before = Pt(6)

    # Bottom Process Principle banner
    add_card(s7, Inches(0.8), Inches(6.5), Inches(11.73), Inches(0.55), fill_color=C_CARD_BG, border_color=C_INDIGO)
    sptb = s7.shapes.add_textbox(Inches(1.0), Inches(6.55), Inches(11.3), Inches(0.42))
    sptf = sptb.text_frame
    sptf.margin_left = sptf.margin_top = sptf.margin_right = sptf.margin_bottom = 0
    spp = sptf.paragraphs[0]
    spp.text = "PROCESS GOVERNANCE: The SIPOC boundary establishes strict preconditions before code execution. Every input must pass business assertions before generating persistent outputs."
    spp.font.name = FONT_NAME
    spp.font.size = Pt(9.0)
    spp.font.bold = True
    spp.font.color.rgb = C_INDIGO_DARK

    # =========================================================================
    # SLIDE 8: MODULAR FOLDER ARCHITECTURE & SYSTEM BLUEPRINT (Review 1)
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8, C_BG_LIGHT)
    add_header(s8, "Review 1 • Modular Architecture", "Modular Folder Architecture & Separation of Concerns", 
               "Strict architectural blueprint guaranteeing separation between presentation, domain logic, and persistence")

    # Left: Folder tree
    add_card(s8, Inches(0.8), Inches(1.65), Inches(5.6), Inches(5.35), fill_color=RGBColor(30, 41, 59), border_color=RGBColor(51, 65, 85))
    tree_tb = s8.shapes.add_textbox(Inches(1.05), Inches(1.8), Inches(5.1), Inches(5.0))
    ttf = tree_tb.text_frame
    ttf.word_wrap = True
    ttf.margin_left = ttf.margin_top = ttf.margin_right = ttf.margin_bottom = 0
    
    tp = ttf.paragraphs[0]
    tp.text = "📁 ENTERPRISE REPOSITORY DIRECTORY TREE"
    tp.font.name = "Consolas"
    tp.font.size = Pt(10.5)
    tp.font.bold = True
    tp.font.color.rgb = C_EMERALD

    tree_lines = [
        "HostelManagementSystem/",
        "├── flet_views/            # Presentation Layer",
        "│   ├── dashboard_view.py       # Warden Operations HQ",
        "│   ├── owner_dashboard_view.py # Owner Financial HQ",
        "│   ├── student_dashboard_view.py # Resident Portal",
        "│   ├── students_view.py        # Student KYC/Master",
        "│   ├── rooms_view.py           # Bed Allocations",
        "│   ├── fees_view.py            # Billing & UPI",
        "│   ├── complaints_view.py      # Grievance SLA Desk",
        "│   ├── mess_menu_view.py       # 7-Day Meal Schedule",
        "│   ├── attendance_view.py      # Gate In/Out Log",
        "│   └── reports_view.py         # CSV Export Hub",
        "├── services/              # Domain Business Logic",
        "│   ├── student_service.py      # Validation & KYC",
        "│   ├── room_service.py         # Poka-Yoke Alloc",
        "│   ├── fee_service.py          # Invoice & Math",
        "│   ├── complaint_service.py    # Ticket Engine",
        "│   ├── mess_service.py         # Dietary Engine",
        "│   └── owner_service.py        # Financial Ledger",
        "├── database.py            # SQLite ACID & WAL Engine",
        "├── tests/                 # 42 Automated Pytest Cases",
        "└── app_flet.py            # 120 FPS Flutter/Skia Entry"
    ]
    for line in tree_lines:
        p = ttf.add_paragraph()
        p.text = line
        p.font.name = "Consolas"
        p.font.size = Pt(8.2)
        p.font.color.rgb = RGBColor(226, 232, 240)
        p.space_before = Pt(1.5)

    # Right: Golden Rule & Clean Vertically Stacked Blocks (ZERO OVERLAPPING)
    add_card(s8, Inches(6.65), Inches(1.65), Inches(5.88), Inches(5.35))
    
    rtb_title = s8.shapes.add_textbox(Inches(6.9), Inches(1.8), Inches(5.4), Inches(0.85))
    rtf_title = rtb_title.text_frame
    rtf_title.word_wrap = True
    rtf_title.margin_left = rtf_title.margin_top = rtf_title.margin_right = rtf_title.margin_bottom = 0

    rp = rtf_title.paragraphs[0]
    rp.text = "⭐ THE GOLDEN ARCHITECTURAL RULE"
    rp.font.name = FONT_NAME
    rp.font.size = Pt(13)
    rp.font.bold = True
    rp.font.color.rgb = C_INDIGO

    rp = rtf_title.add_paragraph()
    rp.text = "\"The screen must not talk to the database.\""
    rp.font.name = FONT_NAME
    rp.font.size = Pt(15)
    rp.font.bold = True
    rp.font.color.rgb = C_ROSE
    rp.space_before = Pt(3)

    dia = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(2.72), Inches(5.38), Inches(0.52))
    dia.fill.solid()
    dia.fill.fore_color.rgb = C_INDIGO_LIGHT
    dia.line.color.rgb = C_INDIGO
    dia.line.width = Pt(1)
    dtf = dia.text_frame
    dtf.vertical_anchor = MSO_ANCHOR.MIDDLE
    dtf.margin_left = dtf.margin_top = dtf.margin_right = dtf.margin_bottom = 0
    dp = dtf.paragraphs[0]
    dp.text = "UI View  ➔  Service Layer  ➔  Persistence (database.py)"
    dp.font.name = FONT_NAME
    dp.font.size = Pt(10.5)
    dp.font.bold = True
    dp.font.color.rgb = C_INDIGO_DARK
    dp.alignment = PP_ALIGN.CENTER

    rtb_body = s8.shapes.add_textbox(Inches(6.9), Inches(3.35), Inches(5.4), Inches(3.5))
    rtf_body = rtb_body.text_frame
    rtf_body.word_wrap = True
    rtf_body.margin_left = rtf_body.margin_top = rtf_body.margin_right = rtf_body.margin_bottom = 0

    principles = [
        ("Zero Raw SQL in UI Views", "No SQL queries reside inside view templates. All data access is mediated through typed service classes in services/."),
        ("Failure Isolation", "A presentation rendering error or user widget mishap cannot corrupt database state or bypass transactional boundaries."),
        ("100% Testability Without UI", "Business logic (e.g. room over-capacity assertion, fee calculations) is independently tested using pytest without booting the GUI."),
        ("Non-Destructive Migrations", "Schema updates (e.g., adding parent_phone and mess_menu) execute via backward-compatible ALTER TABLE scripts."),
        ("Clean Concurrency", "SQLite WAL (Write-Ahead Logging) allows concurrent read access while writes commit within sub-10ms transactional boundaries.")
    ]
    for idx, (title, desc) in enumerate(principles):
        p = rtf_body.paragraphs[0] if idx == 0 else rtf_body.add_paragraph()
        p.text = f"•  {title}: {desc}"
        p.font.name = FONT_NAME
        p.font.size = Pt(8.8)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(5)

    # =========================================================================
    # SLIDE 9: SOFTWARE REQUIREMENTS SPECIFICATION (Review 1)
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9, C_BG_LIGHT)
    add_header(s9, "Review 1 • SRS IEEE 830", "Software Requirements Specification (SRS) — IEEE Std 830", 
               "Systematic functional and non-functional requirements governing system behavior, integrity, and performance")

    # FR Box (Left)
    add_card(s9, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.35))
    fr_tb = s9.shapes.add_textbox(Inches(1.05), Inches(1.8), Inches(5.2), Inches(5.0))
    fr_tf = fr_tb.text_frame
    fr_tf.word_wrap = True
    fr_tf.margin_left = fr_tf.margin_top = fr_tf.margin_right = fr_tf.margin_bottom = 0

    p = fr_tf.paragraphs[0]
    p.text = "📋 CORE FUNCTIONAL REQUIREMENTS (FR-01 TO FR-10)"
    p.font.name = FONT_NAME
    p.font.size = Pt(11.5)
    p.font.bold = True
    p.font.color.rgb = C_INDIGO

    frs = [
        ("FR-01 (RBAC & Authentication)", "Role-based authentication isolating Owner, Warden, and Student resident accounts."),
        ("FR-02 (Student KYC & Validation)", "Student enrollment asserting mandatory 10-digit phone, parent contact, and address."),
        ("FR-03 (Bed Allocation & Capacity)", "Poka-Yoke prevention of room overbooking; hard-lock when room capacity reached."),
        ("FR-04 (Fee Billing & Invoicing)", "Automated fee generation, Cash/UPI payment processing, and balance zeroing."),
        ("FR-05 (Grievance Lifecycle)", "Ticket creation, category tagging, role-based status transitions (Pending -> Resolved)."),
        ("FR-06 (Gate Attendance Tracking)", "Digital timestamped Entry/Exit recording with curfew and leave status flags."),
        ("FR-07 (Mess Menu Scheduling)", "Weekly 7-day dietary offerings (Breakfast/Lunch/Snacks/Dinner) with broadcast alerts."),
        ("FR-08 (Operational KPI Dashboard)", "Real-time visual telemetry for occupancy rate, fee collections, and ticket health."),
        ("FR-09 (Statutory CSV Exports)", "1-click tabular export of student registers, bed ledgers, and fee accounts."),
        ("FR-10 (Dual-Theme & Accessibility)", "Instant Light/Dark mode toggling and keyboard shortcut navigation (F1).")
    ]
    for code, desc in frs:
        p = fr_tf.add_paragraph()
        p.text = f"• {code}: {desc}"
        p.font.name = FONT_NAME
        p.font.size = Pt(8.5)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(3)

    # NFR Box (Right) - Cleanly bounded so text stops before badge
    add_card(s9, Inches(6.83), Inches(1.65), Inches(5.7), Inches(5.35))
    nfr_tb = s9.shapes.add_textbox(Inches(7.08), Inches(1.8), Inches(5.2), Inches(3.8))
    nfr_tf = nfr_tb.text_frame
    nfr_tf.word_wrap = True
    nfr_tf.margin_left = nfr_tf.margin_top = nfr_tf.margin_right = nfr_tf.margin_bottom = 0

    p = nfr_tf.paragraphs[0]
    p.text = "⚡ NON-FUNCTIONAL REQUIREMENTS & STANDARDS"
    p.font.name = FONT_NAME
    p.font.size = Pt(11.5)
    p.font.bold = True
    p.font.color.rgb = C_EMERALD

    nfrs = [
        ("NFR-01 (Performance & Latency)", 
         "UI click latency <50ms; SQLite commit latency <10ms; hardware-accelerated 60-120 FPS rendering via Google Flutter Skia engine."),
        ("NFR-02 (ACID Reliability & Data Safety)", 
         "100% ACID compliant transactional commits with PRAGMA foreign_keys = ON; rollback on failed bed assignments or billing updates."),
        ("NFR-03 (Security & Data Isolation)", 
         "Role-based view boundaries preventing students from viewing peers' financial records, disciplinary notes, or personal contact info."),
        ("NFR-04 (Ergonomics & Usability)", 
         "Dual-theme visual palette engineered for 24/7 readability (crisp light mode by day, low-strain dark mode by night); F1 quick help."),
        ("NFR-05 (Maintainability & Verification)", 
         "100% service layer coverage by 42 automated pytest test cases executing in ~36 seconds for complete regression safety.")
    ]
    for code, desc in nfrs:
        p = nfr_tf.add_paragraph()
        p.text = f"• {code}: {desc}"
        p.font.name = FONT_NAME
        p.font.size = Pt(8.5)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(4)

    # Standard badge - Placed cleanly below nfr_tb (ZERO OVERLAP)
    add_card(s9, Inches(7.08), Inches(5.75), Inches(5.2), Inches(1.05), fill_color=C_EMERALD_LIGHT, border_color=C_EMERALD)
    stb = s9.shapes.add_textbox(Inches(7.2), Inches(5.82), Inches(4.96), Inches(0.9))
    stf = stb.text_frame
    stf.word_wrap = True
    stf.margin_left = stf.margin_top = stf.margin_right = stf.margin_bottom = 0
    sp = stf.paragraphs[0]
    sp.text = "IEEE STD 830-1998 COMPLIANCE: Formally structured requirement specifications ensuring verifiable traceability between academic design objectives and production code implementation."
    sp.font.name = FONT_NAME
    sp.font.size = Pt(8.8)
    sp.font.color.rgb = C_TEXT_DARK

    # =========================================================================
    # SLIDE 10: MODULES AND FEATURES OVERVIEW (Review 1)
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10, C_BG_LIGHT)
    add_header(s10, "Review 1 • System Modules", "Core Modules and Functional Architecture", 
               "Eight specialized, loosely coupled modules addressing the full spectrum of student housing operations")

    modules = [
        ("👥 Student KYC & Directory", "Comprehensive resident profile management, 10-digit phone verification, mandatory parent contacts, and address master.", C_INDIGO),
        ("🛏️ Rooms & Bed Allocations", "Physical room capacities, floor groupings, bed numbers, dynamic occupancy calculation, and overbooking locks.", C_BLUE),
        ("💳 Fee Billing & Invoicing", "Automated semester fee invoices, instant UPI/Cash split collection, dues ledger, and zero balance tracking.", C_EMERALD),
        ("🛠️ Grievance Redressal Desk", "Multi-category maintenance tickets (Plumbing, Electrical, WiFi), priority tags, status updates, and warden notes.", C_ROSE),
        ("🍽️ Weekly Mess Menu Hub", "7-Day meal management (Breakfast, Lunch, Snacks, Dinner) with day filtering and instant student broadcast notices.", C_AMBER),
        ("👑 Owner Financial Command", "Executive financial run-rate, expense heads (₹292k), net profit (₹147k), and warden staff management.", C_INDIGO),
        ("⏱️ Gate Attendance & Logs", "Daily entry/exit tracking, curfew violation flags, leave remarks, and historical audit trail for student safety.", C_BLUE),
        ("📑 Statutory CSV Reports", "One-click export of student registers, bed occupancy sheets, and financial ledgers for university compliance.", C_EMERALD)
    ]

    card_w = Inches(5.65)
    card_h = Inches(1.15)
    coords8 = [
        (Inches(0.8), Inches(1.65)),
        (Inches(6.88), Inches(1.65)),
        (Inches(0.8), Inches(2.95)),
        (Inches(6.88), Inches(2.95)),
        (Inches(0.8), Inches(4.25)),
        (Inches(6.88), Inches(4.25)),
        (Inches(0.8), Inches(5.55)),
        (Inches(6.88), Inches(5.55))
    ]

    for idx, (title, desc, accent) in enumerate(modules):
        cx, cy = coords8[idx]
        add_card(s10, cx, cy, card_w, card_h)
        b = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, Inches(0.12), card_h)
        b.fill.solid()
        b.fill.fore_color.rgb = accent
        b.line.fill.background()

        tb = s10.shapes.add_textbox(cx + Inches(0.22), cy + Inches(0.1), card_w - Inches(0.35), card_h - Inches(0.2))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_NAME
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = accent

        p = tf.add_paragraph()
        p.text = desc
        p.font.name = FONT_NAME
        p.font.size = Pt(8.8)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(3)

    # =========================================================================
    # SLIDE 11: DATABASE DESIGN & RELATIONAL DATA DICTIONARY (Review 1)
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_background(s11, C_BG_LIGHT)
    add_header(s11, "Review 1 • Database Architecture", "Database/System Design & Relational Data Dictionary", 
               "14 normalized relational entities enforcing referential integrity, foreign key constraints, and zero data redundancy")

    col_w = Inches(5.7)
    col_h = Inches(5.35)

    # Core Entities Card
    add_card(s11, Inches(0.8), Inches(1.65), col_w, col_h)
    tb1 = s11.shapes.add_textbox(Inches(1.05), Inches(1.8), col_w - Inches(0.5), col_h - Inches(0.35))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = tf1.margin_top = tf1.margin_right = tf1.margin_bottom = 0

    p = tf1.paragraphs[0]
    p.text = "🏛️ CORE RELATIONAL ENTITIES (TIER 1)"
    p.font.name = FONT_NAME
    p.font.size = Pt(11.5)
    p.font.bold = True
    p.font.color.rgb = C_INDIGO

    tier1 = [
        ("1. users", "id (PK), username (UNIQUE), password_hash, role ('admin'|'student'|'owner'), is_active, created_at"),
        ("2. students", "id (PK), student_id (UNIQUE), name, email, phone, course, branch, year, parent_name, parent_phone, address, status"),
        ("3. rooms", "id (PK), room_number (UNIQUE), floor, capacity, room_type, status ('Available'|'Occupied'|'Maintenance')"),
        ("4. room_allocations", "id (PK), student_id (FK), room_id (FK), bed_number, allocation_date, status ('Active'|'Vacated')"),
        ("5. fees", "id (PK), invoice_no (UNIQUE), student_id (FK), fee_type, amount, due_date, status ('Pending'|'Partial'|'Paid')"),
        ("6. fee_payments", "id (PK), fee_id (FK), student_id (FK), amount, payment_date, payment_method ('Cash'|'UPI'|'Bank'), ref_no"),
        ("7. complaints", "id (PK), student_id (FK), category ('Plumbing'|'WiFi'|'Electricity'), title, description, priority, status, created_at")
    ]
    for tbl_name, schema in tier1:
        p = tf1.add_paragraph()
        p.text = f"• {tbl_name}:"
        p.font.name = FONT_NAME
        p.font.size = Pt(9.0)
        p.font.bold = True
        p.font.color.rgb = C_INDIGO_DARK
        p.space_before = Pt(3.5)

        p = tf1.add_paragraph()
        p.text = f"   {schema}"
        p.font.name = "Consolas"
        p.font.size = Pt(8.0)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(1)

    # Compliance & Analytics Card
    add_card(s11, Inches(6.83), Inches(1.65), col_w, col_h)
    tb2 = s11.shapes.add_textbox(Inches(7.08), Inches(1.8), col_w - Inches(0.5), col_h - Inches(0.35))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0

    p = tf2.paragraphs[0]
    p.text = "📊 COMPLIANCE, FISCAL & TELEMETRY ENTITIES (TIER 2)"
    p.font.name = FONT_NAME
    p.font.size = Pt(11.5)
    p.font.bold = True
    p.font.color.rgb = C_EMERALD

    tier2 = [
        ("8. mess_menu", "id (PK), day_of_week, breakfast, lunch, snacks, dinner, updated_by (FK), updated_at"),
        ("9. hostel_expenses", "id (PK), title, amount, category ('Mess'|'Salaries'|'Electricity'|'Security'), expense_date, logged_by"),
        ("10. attendance", "id (PK), student_id (FK), date, entry_time, exit_time, status ('Present'|'Late'|'Leave'), remarks"),
        ("11. feedback", "id (PK), student_id (FK), category, rating (1-5 INTEGER), comments, submitted_at (ISO8601)"),
        ("12. notifications", "id (PK), user_id (FK), title, message, is_read, timestamp"),
        ("13. announcements", "id (PK), title, content, target_audience, created_by, created_at"),
        ("14. audit_log", "id (PK), user_id, action, entity_name, entity_id, timestamp, details (Immutable event stream)")
    ]
    for tbl_name, schema in tier2:
        p = tf2.add_paragraph()
        p.text = f"• {tbl_name}:"
        p.font.name = FONT_NAME
        p.font.size = Pt(9.0)
        p.font.bold = True
        p.font.color.rgb = C_EMERALD
        p.space_before = Pt(3.5)

        p = tf2.add_paragraph()
        p.text = f"   {schema}"
        p.font.name = "Consolas"
        p.font.size = Pt(8.0)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(1)

    # =========================================================================
    # SLIDE 12: ENTITY-RELATIONSHIP (ER) DIAGRAM & STRUCTURAL SCHEMA (NEW!)
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_background(s12, C_BG_LIGHT)
    add_header(s12, "Review 1 • ER Diagram & Schema", "Entity-Relationship (ER) Diagram & Relational Cardinality", 
               "Conceptual and logical schema blueprint defining primary-foreign key relationships, cardinalities, and referential integrity")

    # 4 Entity Cluster Cards laid out in a clean 2x2 diagrammatic layout
    er_clusters = [
        ("1. IDENTITY & AUTHENTICATION CLUSTER", C_INDIGO, [
            ("users (1) ── (1) students", "Credentials link: 1:1 mapping between login account and student enrollment."),
            ("users (1) ── (N) notifications", "Alert cascade: 1 user receives multiple personal notification events."),
            ("users (1) ── (N) audit_log", "Traceability: User actions link to immutable timestamped audit trail.")
        ], (Inches(0.8), Inches(1.65))),
        
        ("2. HOUSING & BED ALLOCATION CLUSTER", C_BLUE, [
            ("rooms (1) ── (N) room_allocations", "Physical layout: 1 room contains N bed slots (Capacity ceiling)."),
            ("students (1) ── (1) room_allocations", "Poka-Yoke constraint: 1 student occupies exactly 1 active bed."),
            ("rooms (1) ── (N) complaints", "Maintenance routing: Room assets link to open maintenance issues.")
        ], (Inches(6.88), Inches(1.65))),

        ("3. FINANCIAL LEDGER & INVOICING CLUSTER", C_EMERALD, [
            ("students (1) ── (N) fees", "Invoicing: 1 student receives semester invoices (Mess & Hostel dues)."),
            ("fees (1) ── (N) fee_payments", "Split tender: 1 invoice can be paid in installments (Cash / UPI / Bank)."),
            ("users (owner) (1) ── (N) hostel_expenses", "Operating costs: Owner logs multi-category operational expenditure.")
        ], (Inches(0.8), Inches(4.15))),

        ("4. LIVING OPERATIONS & COMPLIANCE CLUSTER", C_AMBER, [
            ("students (1) ── (N) complaints", "SLA tracking: 1 student logs multiple maintenance tickets with priority."),
            ("students (1) ── (N) attendance", "Gate logs: 1 student generates daily entry/exit curfew timestamps."),
            ("students (1) ── (N) feedback", "TQM loop: 1 student submits 1-5 star ratings informing scorecards.")
        ], (Inches(6.88), Inches(4.15)))
    ]

    card_w_er = Inches(5.65)
    card_h_er = Inches(2.28)

    for title, accent, relationships, (cx, cy) in er_clusters:
        add_card(s12, cx, cy, card_w_er, card_h_er)
        strp = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, Inches(0.12), card_h_er)
        strp.fill.solid()
        strp.fill.fore_color.rgb = accent
        strp.line.fill.background()

        tb = s12.shapes.add_textbox(cx + Inches(0.25), cy + Inches(0.12), card_w_er - Inches(0.4), card_h_er - Inches(0.24))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_NAME
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = accent

        for rel, desc in relationships:
            p = tf.add_paragraph()
            p.text = f"• {rel}:"
            p.font.name = "Consolas"
            p.font.size = Pt(8.8)
            p.font.bold = True
            p.font.color.rgb = C_INDIGO_DARK
            p.space_before = Pt(3)

            p = tf.add_paragraph()
            p.text = f"   {desc}"
            p.font.name = FONT_NAME
            p.font.size = Pt(8.2)
            p.font.color.rgb = C_TEXT_BODY
            p.space_before = Pt(1)

    # Bottom ER Schema Integrity Banner
    add_card(s12, Inches(0.8), Inches(6.62), Inches(11.73), Inches(0.55), fill_color=C_INDIGO_LIGHT, border_color=C_INDIGO)
    etb = s12.shapes.add_textbox(Inches(1.0), Inches(6.68), Inches(11.3), Inches(0.42))
    etf = etb.text_frame
    etf.margin_left = etf.margin_top = etf.margin_right = etf.margin_bottom = 0
    ep = etf.paragraphs[0]
    ep.text = "RELATIONAL INTEGRITY: PRAGMA foreign_keys = ON enforces cascade safety across all entities. Orphaned records, ghost beds, and unreferenced fee receipts are mathematically prohibited."
    ep.font.name = FONT_NAME
    ep.font.size = Pt(9.2)
    ep.font.bold = True
    ep.font.color.rgb = C_INDIGO_DARK

    # =========================================================================
    # SLIDE 13: CORE FEATURES ALIGNED WITH QUALITY GOALS (Review 2)
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    set_slide_background(s13, C_BG_LIGHT)
    add_header(s13, "Review 2 • TQM Quality Alignment", "Core Features Aligned with TQM Principles & Quality Goals", 
               "Explicit mapping linking operational software features directly to foundational Total Quality Management frameworks")

    tbl_shape = s13.shapes.add_table(9, 3, Inches(0.8), Inches(1.65), Inches(11.73), Inches(5.35))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(3.4)
    tbl.columns[1].width = Inches(4.1)
    tbl.columns[2].width = Inches(4.23)

    headers = ["Implemented Core System Feature", "Aligned TQM Quality Goal & Principle", "Measurable Operational Impact"]
    for c, h in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_TBL_HDR_BG
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_NAME
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = C_TEXT_WHITE
        p.alignment = PP_ALIGN.LEFT

    matrix_rows = [
        ("Poka-Yoke Bed Allocation Lock", "Zero Overbooking Defects (Shigeo Shingo)", "Eliminates duplicate bed assignment errors to exactly 0%."),
        ("Automated Fee Invoicing & Ledger", "Fact-Based Management (Joseph Juran)", "Guarantees 100% reconciliation between invoices and collected payments."),
        ("Closed-Loop Grievance Redressal Desk", "Continuous Improvement Cycle (W. Edwards Deming)", "Reduces maintenance complaint resolution turnaround to sub-24 hours."),
        ("Weekly 7-Day Mess Menu Scheduling", "Dietary Transparency & Quality Assurance", "Publishes 4 daily meal offerings with instant student broadcast notices."),
        ("Owner Executive Financial Command", "Cost of Quality & Fiscal Governance", "Real-time visibility into net margin (33.6%) and zero revenue leakage."),
        ("Digital Gate Movement & Curfew Logs", "Safety Quality Assurance & ISO 9001 Traceability", "100% audit readiness and instantaneous emergency headcount capability."),
        ("Mandatory Parent Contact & KYC Validation", "Poka-Yoke Input Error-Proofing", "Blocks incomplete registrations lacking address or verified 10-digit phones."),
        ("1-5 Star Student Feedback Loop", "Total Customer Focus (Philip Crosby Zero Defects)", "Sustains a 4.5/5.0 student satisfaction benchmark via direct accountability.")
    ]

    for r_idx, row in enumerate(matrix_rows, 1):
        bg = C_CARD_BG if r_idx % 2 == 1 else C_TBL_ALT_BG
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_NAME
            p.font.size = Pt(8.8)
            p.font.bold = (c_idx == 0)
            p.font.color.rgb = C_INDIGO_DARK if c_idx == 0 else C_TEXT_BODY

    # =========================================================================
    # SLIDE 14: DATABASE INTEGRATION: ACID, WAL & MIGRATIONS (Review 2)
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    set_slide_background(s14, C_BG_LIGHT)
    add_header(s14, "Review 2 • Database Integration", "Database Integration: ACID Transactions, WAL & Migrations", 
               "Robust backend persistence architecture guaranteeing zero corruption, non-blocking reads, and zero data loss")

    pillars = [
        ("1. ACID Transaction Integrity (Atomicity & Consistency)",
         "Complex workflows—such as registering a fee payment, updating pending dues, and writing to the audit log—execute inside an atomic transaction context. Any failure triggers an automatic ROLLBACK, ensuring the ledger is never in a half-committed state.",
         C_INDIGO),
        ("2. SQLite WAL (Write-Ahead Logging) Concurrency",
         "The engine enables PRAGMA journal_mode = WAL. Readers never block writers and writers never block readers. Background telemetry and metric queries execute concurrently while transactional updates commit in <10ms.",
         C_BLUE),
        ("3. Relational Foreign Keys & Cascades (Referential Integrity)",
         "PRAGMA foreign_keys = ON is strictly verified on every connection. Deleting or modifying a student or room automatically asserts dependency constraints, preventing orphaned bed records or dangling invoices.",
         C_EMERALD),
        ("4. Zero-Data-Loss Dynamic Migrations",
         "The database initialization routine dynamically executes ALTER TABLE statements (e.g. adding parent_phone and mess_menu to existing schemas). Upgrades apply seamlessly without wiping production records or test personas.",
         C_AMBER),
        ("5. Automated Integrity Checks & Snapshot Backups",
         "The system runs PRAGMA quick_check on startup to guarantee index and b-tree integrity. SQLite file snapshots preserve live state for rapid disaster recovery.",
         C_ROSE)
    ]

    card_y = Inches(1.6)
    c_w = Inches(11.73)
    c_h = Inches(0.95)

    for idx, (title, desc, accent) in enumerate(pillars):
        add_card(s14, Inches(0.8), card_y, c_w, c_h)
        b = s14.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), card_y, Inches(0.18), c_h)
        b.fill.solid()
        b.fill.fore_color.rgb = accent
        b.line.fill.background()

        tb = s14.shapes.add_textbox(Inches(1.15), card_y + Inches(0.08), c_w - Inches(0.4), c_h - Inches(0.16))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_NAME
        p.font.size = Pt(11.5)
        p.font.bold = True
        p.font.color.rgb = accent

        p = tf.add_paragraph()
        p.text = desc
        p.font.name = FONT_NAME
        p.font.size = Pt(9.0)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(2.5)

        card_y += Inches(1.08)

    # =========================================================================
    # SLIDE 15: CRUD OPERATIONS IMPLEMENTATION MATRIX (Review 2)
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    set_slide_background(s15, C_BG_LIGHT)
    add_header(s15, "Review 2 • CRUD Matrix", "CRUD Operations Implementation Matrix Across Entities", 
               "Systematic implementation of Create, Read, Update, and Delete capabilities governed by Role-Based Access Control")

    tbl_shape = s15.shapes.add_table(8, 6, Inches(0.8), Inches(1.65), Inches(11.73), Inches(5.35))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(2.73)
    tbl.columns[1].width = Inches(1.8)
    tbl.columns[2].width = Inches(1.8)
    tbl.columns[3].width = Inches(1.8)
    tbl.columns[4].width = Inches(1.8)
    tbl.columns[5].width = Inches(1.8)

    hdr = ["Entity / Domain", "Create (C)", "Read (R)", "Update (U)", "Delete (D)", "Role Permissions"]
    for c, h in enumerate(hdr):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_TBL_HDR_BG
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_NAME
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = C_TEXT_WHITE
        p.alignment = PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT

    crud_data = [
        ("Students & KYC Profiles", "Enroll student modal", "Directory & Search", "Edit contacts/parent", "Archive/Soft delete", "Warden / Owner"),
        ("Rooms & Bed Allocations", "Add room & bed slot", "Bed ledger / Floor view", "Reallocate bed", "Decommission room", "Warden / Owner"),
        ("Fees & Payment Invoices", "Generate semester fee", "Fee book & Receipts", "Record Cash/UPI pay", "Void invoice (Admin)", "Warden (CU) | Student (R)"),
        ("Grievance & Complaints", "Student submits ticket", "Complaint tracking list", "Warden status & notes", "Dismiss ticket", "Student (C) | Warden (U)"),
        ("Mess Menu Dietary Hub", "Publish daily schedule", "Inspect weekly meals", "Edit meal dishes", "Reset to defaults", "Owner & Warden (CRUD)"),
        ("Hostel Operating Expenses", "Add expense voucher", "Financial ledger view", "Recalculate margin", "Delete expense voucher", "Owner Only (CRUD)"),
        ("Gate Attendance & Logs", "Clock In/Out record", "Daily movement logs", "Correct entry record", "Admin purge (Archive)", "Warden (R) | Student (C)")
    ]

    for r_idx, row in enumerate(crud_data, 1):
        bg = C_CARD_BG if r_idx % 2 == 1 else C_TBL_ALT_BG
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_NAME
            p.font.size = Pt(8.8)
            p.font.bold = (c_idx == 0 or c_idx == 5)
            p.alignment = PP_ALIGN.CENTER if c_idx in [1, 2, 3, 4, 5] else PP_ALIGN.LEFT
            if c_idx == 5:
                p.font.color.rgb = C_INDIGO_DARK if "Owner" in val else C_EMERALD
            else:
                p.font.color.rgb = C_TEXT_DARK if c_idx == 0 else C_TEXT_BODY

    # =========================================================================
    # SLIDE 16: INITIAL UI & WORKSTATION INTERFACE DESIGN (Review 1 & 2)
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    set_slide_background(s16, C_BG_LIGHT)
    add_header(s16, "Review 1 & 2 • UI & Workstation Design", "Modern UI & Workstation Ergonomics", 
               "Google Flutter engine (Skia/Impeller) hardware-accelerated UI with dual theming and keyboard navigation")

    add_card(s16, Inches(0.8), Inches(1.65), Inches(5.6), Inches(5.35))
    tb_ui = s16.shapes.add_textbox(Inches(1.05), Inches(1.8), Inches(5.1), Inches(5.0))
    tf_ui = tb_ui.text_frame
    tf_ui.word_wrap = True
    tf_ui.margin_left = tf_ui.margin_top = tf_ui.margin_right = tf_ui.margin_bottom = 0

    p = tf_ui.paragraphs[0]
    p.text = "🎨 ERGONOMIC DESIGN HIGHLIGHTS"
    p.font.name = FONT_NAME
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = C_INDIGO

    ui_points = [
        ("Clean Dual Theming (Light & Dark)", 
         "Default crisp white theme tailored for high-contrast daytime administrative work, with an instant 1-click toggle to Slate Dark Mode for night warden shifts."),
        ("Google Flutter / Skia Engine (120 FPS)", 
         "Built using Flet with native Skia hardware acceleration. Zero frame drops, instantaneous table filtering, and silky-smooth dialog animations without web-lag."),
        ("F1 Keyboard Shortcuts & Accessibility", 
         "Dedicated F1 quick help modal, rapid tabular keyboard navigation, and interactive KPI cards that route directly to underlying functional modules."),
        ("Responsive Layout & Modal Ergonomics", 
         "Floating modal dialogues with real-time field validation, formatted currency Indian Rupee (₹) tickers, and status badges (Paid, Occupied, Resolved).")
    ]
    for title, desc in ui_points:
        p = tf_ui.add_paragraph()
        p.text = f"• {title}:"
        p.font.name = FONT_NAME
        p.font.size = Pt(9.8)
        p.font.bold = True
        p.font.color.rgb = C_INDIGO_DARK
        p.space_before = Pt(7)

        p = tf_ui.add_paragraph()
        p.text = desc
        p.font.name = FONT_NAME
        p.font.size = Pt(8.8)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(2)

    add_card(s16, Inches(6.65), Inches(1.65), Inches(5.88), Inches(5.35))
    if os.path.exists(IMG_DASHBOARD):
        s16.shapes.add_picture(IMG_DASHBOARD, Inches(6.8), Inches(1.8), Inches(5.58), Inches(3.14))
    
    add_card(s16, Inches(6.8), Inches(5.1), Inches(5.58), Inches(1.7), fill_color=C_INDIGO_LIGHT, border_color=C_INDIGO)
    ctb = s16.shapes.add_textbox(Inches(6.95), Inches(5.18), Inches(5.3), Inches(1.5))
    ctf = ctb.text_frame
    ctf.word_wrap = True
    ctf.margin_left = ctf.margin_top = ctf.margin_right = ctf.margin_bottom = 0
    cp = ctf.paragraphs[0]
    cp.text = "PRODUCED SCREEN: Owner Executive Command Center"
    cp.font.name = FONT_NAME
    cp.font.size = Pt(10)
    cp.font.bold = True
    cp.font.color.rgb = C_INDIGO_DARK

    bullets = [
        "Financial Run-Rate: ₹440,100 collected, ₹292,200 expenses, ₹147,900 net surplus.",
        "Bed Occupancy Valuation: 60.0% run-rate (9 of 15 beds allocated across 6 rooms).",
        "TQM Living Standards: 4.5/5.0 satisfaction with sub-24h grievance SLA active."
    ]
    for b in bullets:
        p = ctf.add_paragraph()
        p.text = f"✔  {b}"
        p.font.name = FONT_NAME
        p.font.size = Pt(8.5)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(2)

    # =========================================================================
    # SLIDE 17: MAIN SYSTEM WORKFLOW: END-TO-END PIPELINE (Review 2)
    # =========================================================================
    s17 = prs.slides.add_slide(blank_layout)
    set_slide_background(s17, C_BG_LIGHT)
    add_header(s17, "Review 2 • Main System Workflow", "Main System Workflow: End-to-End Student Lifecycle Pipeline", 
               "Five-stage operational pipeline illustrating the entire student lifecycle from intake to continuous quality feedback")

    stages = [
        ("STAGE 1", "Student KYC & Enrollment", 
         ["Student profile created in DB", "10-digit phone validated", "Mandatory parent contact", "Permanent address logged"],
         C_INDIGO),
        ("STAGE 2", "Smart Bed Allocation", 
         ["Select room & bed number", "Poka-Yoke capacity check", "Occupancy status toggled", "Prevent duplicate bed slots"],
         C_BLUE),
        ("STAGE 3", "Fee Billing & Invoicing", 
         ["Auto invoice generation", "Record UPI / Cash payment", "Instant balance zeroing", "Download official receipt"],
         C_EMERALD),
        ("STAGE 4", "Gate Movement & Log", 
         ["Entry/Exit scan recorded", "Curfew timestamp checked", "Late entry tag if overdue", "Emergency headcount ready"],
         C_AMBER),
        ("STAGE 5", "Grievance & Feedback", 
         ["Lodge maintenance ticket", "Warden updates & resolves", "Student rates 1-5 stars", "TQM score updated to 4.5"],
         C_ROSE)
    ]

    pipe_w = Inches(2.18)
    pipe_h = Inches(3.4)
    start_x = Inches(0.8)
    gap = Inches(0.21)

    for idx, (stg_num, stg_name, bullets, col) in enumerate(stages):
        cur_x = start_x + idx * (pipe_w + gap)
        add_card(s17, cur_x, Inches(1.65), pipe_w, pipe_h)
        
        hb = s17.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cur_x, Inches(1.65), pipe_w, Inches(0.45))
        hb.fill.solid()
        hb.fill.fore_color.rgb = col
        hb.line.fill.background()
        htf = hb.text_frame
        htf.vertical_anchor = MSO_ANCHOR.MIDDLE
        htf.margin_left = htf.margin_top = htf.margin_right = htf.margin_bottom = 0
        hp = htf.paragraphs[0]
        hp.text = stg_num
        hp.font.name = FONT_NAME
        hp.font.size = Pt(10.5)
        hp.font.bold = True
        hp.font.color.rgb = C_TEXT_WHITE
        hp.alignment = PP_ALIGN.CENTER

        tb = s17.shapes.add_textbox(cur_x + Inches(0.1), Inches(2.2), pipe_w - Inches(0.2), pipe_h - Inches(0.6))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = stg_name
        p.font.name = FONT_NAME
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = col
        p.alignment = PP_ALIGN.CENTER

        for b in bullets:
            p = tf.add_paragraph()
            p.text = f"• {b}"
            p.font.name = FONT_NAME
            p.font.size = Pt(8.5)
            p.font.color.rgb = C_TEXT_BODY
            p.space_before = Pt(3.5)

    add_card(s17, Inches(0.8), Inches(5.25), Inches(11.73), Inches(1.75), fill_color=RGBColor(30, 41, 59), border_color=RGBColor(51, 65, 85))
    ctb = s17.shapes.add_textbox(Inches(1.05), Inches(5.35), Inches(11.2), Inches(1.5))
    ctf = ctb.text_frame
    ctf.word_wrap = True
    ctf.margin_left = ctf.margin_top = ctf.margin_right = ctf.margin_bottom = 0

    p = ctf.paragraphs[0]
    p.text = "🔄 ARCHITECTURAL PIPELINE SUMMARY: HOW A USER ACTION TRAVELS"
    p.font.name = FONT_NAME
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = C_EMERALD

    travel_steps = [
        "1. Screen Event: Warden clicks 'Allocate Bed' or Student submits 'Lodge Grievance'.",
        "2. Service Authorization: Service verifies active session and validates role permissions.",
        "3. Business Assertions: System asserts room capacity limits or fee calculation bounds.",
        "4. Atomic SQLite Commit: Database executes commit inside a single transaction.",
        "5. Audit Logging & Telemetry: Append-only audit record written; live KPI dashboard counters update."
    ]
    for s in travel_steps:
        p = ctf.add_paragraph()
        p.text = s
        p.font.name = FONT_NAME
        p.font.size = Pt(9.0)
        p.font.color.rgb = RGBColor(226, 232, 240)
        p.space_before = Pt(2)

    # =========================================================================
    # SLIDE 18: TQM QUALITY ANALYTICS: PARETO & FISHBONE (Review 2)
    # =========================================================================
    s18 = prs.slides.add_slide(blank_layout)
    set_slide_background(s18, C_BG_LIGHT)
    add_header(s18, "Review 2 • TQM Quality Tools", "TQM Quality Analytics: Pareto (80/20) & Fishbone Analysis", 
               "Applying classical TQM diagnostic tools to prioritize complaint root causes and systemic process bottlenecks")

    col_w = Inches(5.7)
    col_h = Inches(5.35)

    add_card(s18, Inches(0.8), Inches(1.65), col_w, col_h)
    ptb = s18.shapes.add_textbox(Inches(1.05), Inches(1.8), col_w - Inches(0.5), Inches(3.8))
    ptf = ptb.text_frame
    ptf.word_wrap = True
    ptf.margin_left = ptf.margin_top = ptf.margin_right = ptf.margin_bottom = 0

    p = ptf.paragraphs[0]
    p.text = "📈 PARETO ROOT-CAUSE ANALYSIS (80/20 RULE)"
    p.font.name = FONT_NAME
    p.font.size = Pt(11.5)
    p.font.bold = True
    p.font.color.rgb = C_INDIGO

    pareto_items = [
        ("1. Plumbing & Water Supply Glitches (42%)", 
         "Leaking taps, low pressure. Addressed by automated complaint routing and proactive morning warden inspections."),
        ("2. WiFi & Campus Network Interruptions (28%)", 
         "Router dead zones on 2nd floor, bandwidth bottlenecks. Addressed by IT escalation ticketing and router reboots."),
        ("3. Mess Food Quality & Dining Grievances (18%)", 
         "Dietary variety, timing. Addressed by weekly mess menu publishing and student committee reviews."),
        ("4. Room Noise & Study Disruption (12%)", 
         "Late night corridor noise, study lamp faults. Addressed by digital curfew attendance logging and night rounds.")
    ]
    for title, desc in pareto_items:
        p = ptf.add_paragraph()
        p.text = f"• {title}:"
        p.font.name = FONT_NAME
        p.font.size = Pt(9.2)
        p.font.bold = True
        p.font.color.rgb = C_INDIGO_DARK
        p.space_before = Pt(4)

        p = ptf.add_paragraph()
        p.text = desc
        p.font.name = FONT_NAME
        p.font.size = Pt(8.5)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(1)

    add_card(s18, Inches(1.05), Inches(5.75), col_w - Inches(0.5), Inches(1.05), fill_color=C_INDIGO_LIGHT, border_color=C_INDIGO)
    pitb = s18.shapes.add_textbox(Inches(1.2), Inches(5.82), col_w - Inches(0.8), Inches(0.9))
    pitf = pitb.text_frame
    pitf.word_wrap = True
    pitf.margin_left = pitf.margin_top = pitf.margin_right = pitf.margin_bottom = 0
    pip = pitf.paragraphs[0]
    pip.text = "KEY TQM INSIGHT: Resolving the top 2 error categories (Plumbing + WiFi) eliminates 70% of all resident grievances and directly lifts student satisfaction above 4.5/5.0."
    pip.font.name = FONT_NAME
    pip.font.size = Pt(8.8)
    pip.font.bold = True
    pip.font.color.rgb = C_INDIGO_DARK

    add_card(s18, Inches(6.83), Inches(1.65), col_w, col_h)
    ftb = s18.shapes.add_textbox(Inches(7.08), Inches(1.8), col_w - Inches(0.5), col_h - Inches(0.35))
    ftf = ftb.text_frame
    ftf.word_wrap = True
    ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0

    p = ftf.paragraphs[0]
    p.text = "🐟 FISHBONE (ISHIKAWA) 5M ROOT-CAUSE BREAKDOWN"
    p.font.name = FONT_NAME
    p.font.size = Pt(11.5)
    p.font.bold = True
    p.font.color.rgb = C_ROSE

    fish_items = [
        ("People (Staff & Residents)", 
         "Wardens overwhelmed by unstructured verbal complaints; students unaware of proper curfew logging procedures."),
        ("Process (Operational Workflow)", 
         "Lack of SLA escalation tracking; manual paper receipts resulting in untracked fee arrears and delayed cash reconciliation."),
        ("Machine / Equipment", 
         "Aging plumbing valves, outdated electrical switches, and router dead zones across higher residential wings."),
        ("Data & Integrity", 
         "Missing emergency parent contact numbers; paper night registers prone to proxy signatures and illegible writing."),
        ("Measurement & Environment", 
         "Absence of quantitative grievance turnaround metrics; high monsoon humidity causing recurrent electrical tripping.")
    ]
    for category, desc in fish_items:
        p = ftf.add_paragraph()
        p.text = f"• {category}:"
        p.font.name = FONT_NAME
        p.font.size = Pt(9.2)
        p.font.bold = True
        p.font.color.rgb = C_ROSE
        p.space_before = Pt(4)

        p = ftf.add_paragraph()
        p.text = desc
        p.font.name = FONT_NAME
        p.font.size = Pt(8.5)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(1)

    # =========================================================================
    # SLIDE 19: TQM QUALITY GOVERNANCE: FMEA & DEMING PDCA (Review 2)
    # =========================================================================
    s19 = prs.slides.add_slide(blank_layout)
    set_slide_background(s19, C_BG_LIGHT)
    add_header(s19, "Review 2 • Quality Governance", "TQM Quality Governance: FMEA Risk Matrix & Deming PDCA", 
               "Proactive failure prevention using Failure Mode & Effects Analysis coupled with closed-loop Deming quality cycles")

    tbl_shape = s19.shapes.add_table(5, 6, Inches(0.8), Inches(1.65), Inches(11.73), Inches(2.6))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(2.8)
    tbl.columns[1].width = Inches(1.1)
    tbl.columns[2].width = Inches(1.1)
    tbl.columns[3].width = Inches(1.1)
    tbl.columns[4].width = Inches(1.1)
    tbl.columns[5].width = Inches(4.53)

    fmea_hdr = ["Potential Failure Mode", "Sev (S)", "Occ (O)", "Det (D)", "RPN", "Corrective Poka-Yoke & Action Taken"]
    for c, h in enumerate(fmea_hdr):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_TBL_HDR_BG
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_NAME
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = C_TEXT_WHITE
        p.alignment = PP_ALIGN.CENTER if c in [1, 2, 3, 4] else PP_ALIGN.LEFT

    fmea_rows = [
        ("Room Bed Over-Allocation", "9", "2", "2", "36", "Hard database capacity constraint and UI overbooking lock."),
        ("Fee Arrears Revenue Leakage", "8", "4", "3", "96", "Automated invoice calculation, UPI split, and real-time dues ticker."),
        ("Untracked Late Curfew Entry", "7", "4", "2", "56", "Digital timestamped gate log with automated late-entry flag."),
        ("Unresolved Maintenance Hazard", "10", "2", "2", "40", "Sub-24h complaint SLA tracking with urgent warden escalation.")
    ]

    for r_idx, row in enumerate(fmea_rows, 1):
        bg = C_CARD_BG if r_idx % 2 == 1 else C_TBL_ALT_BG
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_NAME
            p.font.size = Pt(8.8)
            p.font.bold = (c_idx in [0, 4])
            p.alignment = PP_ALIGN.CENTER if c_idx in [1, 2, 3, 4] else PP_ALIGN.LEFT
            if c_idx == 4:
                p.font.color.rgb = C_ROSE if int(val) >= 50 else C_AMBER
            else:
                p.font.color.rgb = C_TEXT_DARK if c_idx == 0 else C_TEXT_BODY

    add_card(s19, Inches(0.8), Inches(4.45), Inches(11.73), Inches(2.55))
    pdca_tb = s19.shapes.add_textbox(Inches(1.05), Inches(4.55), Inches(11.2), Inches(2.35))
    ptf2 = pdca_tb.text_frame
    ptf2.word_wrap = True
    ptf2.margin_left = ptf2.margin_top = ptf2.margin_right = ptf2.margin_bottom = 0

    p = ptf2.paragraphs[0]
    p.text = "🔁 DEMING PDCA CONTINUOUS IMPROVEMENT CYCLE"
    p.font.name = FONT_NAME
    p.font.size = Pt(11.5)
    p.font.bold = True
    p.font.color.rgb = C_EMERALD

    pdca_steps = [
        ("PLAN", "Identify excessive complaint turnaround times and room allocation bottlenecks from warden logs.", C_INDIGO),
        ("DO", "Deploy automated Poka-Yoke bed allocation constraints and digital grievance ticketing with category routing.", C_BLUE),
        ("CHECK", "Monitor monthly complaint resolution rates (currently 100%) and aggregated 1-5 star feedback ratings (4.5/5.0).", C_AMBER),
        ("ACT", "Standardize sub-24h resolution SLAs as institutional policy; trigger preventive maintenance prior to exams.", C_EMERALD)
    ]
    for tag, desc, col in pdca_steps:
        p = ptf2.add_paragraph()
        p.text = f"• {tag}: {desc}"
        p.font.name = FONT_NAME
        p.font.size = Pt(8.8)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(3.5)

    p = ptf2.add_paragraph()
    p.text = "🔄 CLOSED-LOOP QUALITY FEEDBACK: Student reviews dynamically recalculate satisfaction tickers on the warden dashboard, establishing continuous quality accountability."
    p.font.name = FONT_NAME
    p.font.size = Pt(8.8)
    p.font.bold = True
    p.font.color.rgb = C_EMERALD
    p.space_before = Pt(5)

    # =========================================================================
    # SLIDE 20: WORKING APPLICATION SETUP & VERIFICATION (Review 2)
    # =========================================================================
    s20 = prs.slides.add_slide(blank_layout)
    set_slide_background(s20, C_BG_LIGHT)
    add_header(s20, "Review 2 • Working Application Setup", "Working Application Setup, Verification & Test Personas", 
               "Reproducible execution commands, automated test suite verification, and role-based test credentials")

    col_w = Inches(5.7)
    col_h = Inches(5.35)

    add_card(s20, Inches(0.8), Inches(1.65), col_w, col_h)
    tb_set = s20.shapes.add_textbox(Inches(1.05), Inches(1.8), col_w - Inches(0.5), col_h - Inches(0.35))
    tf_set = tb_set.text_frame
    tf_set.word_wrap = True
    tf_set.margin_left = tf_set.margin_top = tf_set.margin_right = tf_set.margin_bottom = 0

    p = tf_set.paragraphs[0]
    p.text = "🚀 APPLICATION LAUNCH & VERIFICATION"
    p.font.name = FONT_NAME
    p.font.size = Pt(11.5)
    p.font.bold = True
    p.font.color.rgb = C_INDIGO

    setup_steps = [
        ("1. Automated Test Suite (Quality Proof)",
         "Command: pytest tests/\nResult: 42 passed in ~36.0 seconds (100% green).\nValidates: Full end-to-end workflows, capacity locks, fee math, owner executive ledger, mess menu, and role credentials."),
        ("2. Desktop Application Entrypoint",
         "Command: python app_flet.py  (or  python main.py)\nEngine: Boots Google Flutter / Skia hardware-accelerated desktop window at 120 FPS."),
        ("3. Database Auto-Migration & Integrity",
         "Engine: Automatically creates and migrates SQLite database database/hostel.db with foreign keys and WAL journal mode enabled."),
        ("4. Zero External Server Dependencies",
         "Architecture: Fully self-contained native Python stack; zero cloud lock-in, enabling secure offline campus deployment.")
    ]
    for title, desc in setup_steps:
        p = tf_set.add_paragraph()
        p.text = f"• {title}:"
        p.font.name = FONT_NAME
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = C_INDIGO_DARK
        p.space_before = Pt(5)

        p = tf_set.add_paragraph()
        p.text = desc
        p.font.name = "Consolas" if "Command" in desc else FONT_NAME
        p.font.size = Pt(8.5)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(1)

    add_card(s20, Inches(6.83), Inches(1.65), col_w, col_h)
    tb_pers = s20.shapes.add_textbox(Inches(7.08), Inches(1.8), col_w - Inches(0.5), col_h - Inches(0.35))
    tf_pers = tb_pers.text_frame
    tf_pers.word_wrap = True
    tf_pers.margin_left = tf_pers.margin_top = tf_pers.margin_right = tf_pers.margin_bottom = 0

    p = tf_pers.paragraphs[0]
    p.text = "🔑 WORKSTATION PERSONAS & CREDENTIALS"
    p.font.name = FONT_NAME
    p.font.size = Pt(11.5)
    p.font.bold = True
    p.font.color.rgb = C_EMERALD

    personas = [
        ("👑 Hostel Owner (Main Admin)", "owner", "owner123",
         "Executive Command Center: Full financial analytics (₹440,100 revenue, ₹147,900 profit), operating expense ledger, warden staff toggle, and mess menu supervision."),
        ("👔 Hostel Warden (Operations Admin)", "admin", "admin123",
         "Operational Console: Student directory KYC, room & bed allocation, fee collection, complaint ticket resolution, and weekly meal schedule publishing."),
        ("🎓 Resident Student (Karan Das)", "STU006", "password123",
         "Resident Portal (Room 101 Bed #2): Personal fee ledger, lodge maintenance complaints, daily mess menu inspection, gate movement, and 5-star ratings.")
    ]
    for role, user, pwd, scope in personas:
        p = tf_pers.add_paragraph()
        p.text = f"• {role}"
        p.font.name = FONT_NAME
        p.font.size = Pt(9.8)
        p.font.bold = True
        p.font.color.rgb = C_EMERALD
        p.space_before = Pt(5)

        p = tf_pers.add_paragraph()
        p.text = f"   Credentials: Username: {user}  |  Password: {pwd}"
        p.font.name = "Consolas"
        p.font.size = Pt(8.8)
        p.font.bold = True
        p.font.color.rgb = C_TEXT_DARK
        p.space_before = Pt(1)

        p = tf_pers.add_paragraph()
        p.text = f"   {scope}"
        p.font.name = FONT_NAME
        p.font.size = Pt(8.5)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(1)

    # =========================================================================
    # SLIDE 21: DEMONSTRATION - PART 1: STUDENT DIRECTORY & SMART ALLOCATION
    # =========================================================================
    s21 = prs.slides.add_slide(blank_layout)
    set_slide_background(s21, C_BG_LIGHT)
    add_header(s21, "Review 2 • Live Demonstration (Part 1)", "Demonstration: Student Directory & Bed Allocation", 
               "Walkthrough of student enrollment KYC, 10-digit phone validation, and Poka-Yoke room capacity hard-locks")

    col_w1 = Inches(5.8)
    col_w2 = Inches(5.8)

    phases_part1 = [
        ("Phase 1: Student KYC & Directory Management",
         "Open Student Directory. Demonstrate strict KYC validation asserting 10-digit student phone, mandatory parent emergency contact, and permanent residential address before DB commit.",
         C_INDIGO),
        ("Phase 2: Smart Bed Allocation & Capacity Hard-Lock",
         "Allocate resident to Room 106 (Bed #2). Show real-time capacity calculation and Poka-Yoke hard-lock blocking overbooking beyond room limits (zero duplicate bed allocation).",
         C_BLUE),
        ("Phase 3: Automated Invoicing & Fee Ledger",
         "Demonstrate automated semester fee generation with instant UPI/Cash split collection, dues ledger recalculation, and 100% balance zeroing (₹0.00).",
         C_EMERALD)
    ]

    card_y = Inches(1.65)
    c_h = Inches(1.58)

    for idx, (title, desc, accent) in enumerate(phases_part1):
        add_card(s21, Inches(0.8), card_y, col_w1, c_h)
        b = s21.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), card_y, Inches(0.14), c_h)
        b.fill.solid()
        b.fill.fore_color.rgb = accent
        b.line.fill.background()

        tb = s21.shapes.add_textbox(Inches(1.05), card_y + Inches(0.1), col_w1 - Inches(0.35), c_h - Inches(0.2))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_NAME
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = accent

        p = tf.add_paragraph()
        p.text = desc
        p.font.name = FONT_NAME
        p.font.size = Pt(8.8)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(4)

        card_y += Inches(1.72)

    # Right Column: High-Res Screenshot with Exact 16:9 Aspect Ratio (NO SQUISHING)
    add_card(s21, Inches(6.83), Inches(1.65), col_w2, Inches(5.25))
    if os.path.exists(IMG_STUDENT_DIR):
        s21.shapes.add_picture(IMG_STUDENT_DIR, Inches(6.93), Inches(1.75), Inches(5.6), Inches(3.12))
    
    add_card(s21, Inches(6.93), Inches(5.02), Inches(5.6), Inches(1.75), fill_color=C_INDIGO_LIGHT, border_color=C_INDIGO)
    cap1 = s21.shapes.add_textbox(Inches(7.05), Inches(5.1), Inches(5.36), Inches(1.58))
    cap1_tf = cap1.text_frame
    cap1_tf.word_wrap = True
    cap1_tf.margin_left = cap1_tf.margin_top = cap1_tf.margin_right = cap1_tf.margin_bottom = 0
    p1 = cap1_tf.paragraphs[0]
    p1.text = "PRODUCED SCREEN: Student Directory & Bed Allocation"
    p1.font.name = FONT_NAME
    p1.font.size = Pt(10)
    p1.font.bold = True
    p1.font.color.rgb = C_INDIGO_DARK

    cap1_bullets = [
        "Room & Bed Specifics: Displays Room 106 Bed #2, Room 101 Bed #2, Room 102 Bed #3.",
        "Verified Parent Contacts: Enforces valid 10-digit emergency contact coverage for SOS.",
        "Active Search & Live Filtering: Filter residents by student name, ID code, or course."
    ]
    for b in cap1_bullets:
        p = cap1_tf.add_paragraph()
        p.text = f"✔  {b}"
        p.font.name = FONT_NAME
        p.font.size = Pt(8.5)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(2)

    # =========================================================================
    # SLIDE 22: DEMONSTRATION - PART 2: OWNER EXECUTIVE COMMAND CENTER
    # =========================================================================
    s22 = prs.slides.add_slide(blank_layout)
    set_slide_background(s22, C_BG_LIGHT)
    add_header(s22, "Review 2 • Live Demonstration (Part 2)", "Demonstration: Executive Financial Command Center", 
               "Walkthrough of fiscal governance, operating expense distribution, and institutional living quality standards")

    phases_part2 = [
        ("Phase 4: Executive Revenue & Cash Flow Telemetry",
         "Inspect executive command dashboard: Total Fee Revenue ₹440,100 (100% invoiced collections), Operating Expenses ₹292,200, and Net Operating Profit ₹147,900 (33.6% net margin).",
         C_INDIGO),
        ("Phase 5: Operating Expenditure Distribution Ledger",
         "Track 6 expense heads: Staff Salaries ₹145,000 (49.6%), Mess & Dining ₹75,000 (25.7%), Electricity & Water ₹32,400 (11.1%), and Security Guards ₹18,500 (6.3%).",
         C_AMBER),
        ("Phase 6: Living Standards & TQM Safety Engine",
         "Inspect quality scorecards maintaining 4.5/5.0 student satisfaction, sub-24h grievance SLA, and Poka-Yoke bed double-allocation constraints across all 6 rooms.",
         C_EMERALD)
    ]

    card_y = Inches(1.65)
    for idx, (title, desc, accent) in enumerate(phases_part2):
        add_card(s22, Inches(0.8), card_y, col_w1, c_h)
        b = s22.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), card_y, Inches(0.14), c_h)
        b.fill.solid()
        b.fill.fore_color.rgb = accent
        b.line.fill.background()

        tb = s22.shapes.add_textbox(Inches(1.05), card_y + Inches(0.1), col_w1 - Inches(0.35), c_h - Inches(0.2))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_NAME
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = accent

        p = tf.add_paragraph()
        p.text = desc
        p.font.name = FONT_NAME
        p.font.size = Pt(8.8)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(4)

        card_y += Inches(1.72)

    add_card(s22, Inches(6.83), Inches(1.65), col_w2, Inches(5.25))
    if os.path.exists(IMG_DASHBOARD):
        s22.shapes.add_picture(IMG_DASHBOARD, Inches(6.93), Inches(1.75), Inches(5.6), Inches(3.12))
    
    add_card(s22, Inches(6.93), Inches(5.02), Inches(5.6), Inches(1.75), fill_color=C_EMERALD_LIGHT, border_color=C_EMERALD)
    cap2 = s22.shapes.add_textbox(Inches(7.05), Inches(5.1), Inches(5.36), Inches(1.58))
    cap2_tf = cap2.text_frame
    cap2_tf.word_wrap = True
    cap2_tf.margin_left = cap2_tf.margin_top = cap2_tf.margin_right = cap2_tf.margin_bottom = 0
    p2 = cap2_tf.paragraphs[0]
    p2.text = "PRODUCED SCREEN: Executive Command Center & Finances"
    p2.font.name = FONT_NAME
    p2.font.size = Pt(10)
    p2.font.bold = True
    p2.font.color.rgb = C_EMERALD

    cap2_bullets = [
        "Executive Revenue Tickers: ₹440,100 collected across 6 active hostel rooms.",
        "Expenditure Ledger: Real-time calculation of net margin (33.6% return on fees).",
        "TQM Living Standards: Sub-24h grievance SLA and verified parent emergency contact."
    ]
    for b in cap2_bullets:
        p = cap2_tf.add_paragraph()
        p.text = f"✔  {b}"
        p.font.name = FONT_NAME
        p.font.size = Pt(8.5)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(2)

    # =========================================================================
    # SLIDE 23: DEMONSTRATION - PART 3: MESS MENU & GRIEVANCE SUPPORT DESK
    # =========================================================================
    s23 = prs.slides.add_slide(blank_layout)
    set_slide_background(s23, C_BG_LIGHT)
    add_header(s23, "Review 2 • Live Demonstration (Part 3)", "Demonstration: Mess Menu Schedule & Grievance SLA Desk", 
               "Walkthrough of 7-day dietary scheduling, role-based ticket resolution, and living standard compliance")

    phases_part3 = [
        ("Phase 7: Weekly 7-Day Mess Menu Management",
         "Inspect dining schedule with interactive day cards (Monday to Sunday) covering Breakfast, Lunch, Snacks, and Dinner. Update Friday meals and dispatch broadcast notifications to all students.",
         C_INDIGO),
        ("Phase 8: Role-Based Grievance Support Desk",
         "Student submits maintenance ticket (#011 Plumbing). Owner view displays 'Warden Action Pending' with 'Notify Warden' button. Warden reviews and clicks 'Mark Resolved' under sub-24h SLA.",
         C_AMBER),
        ("Phase 9: Living Standards & Asset Maintenance",
         "Review hostel asset checklist (solar geysers, 500 Mbps Wi-Fi, fire extinguishers) and track 4.5/5.0 student quality rating to ensure zero living standard degradation.",
         C_EMERALD)
    ]

    card_y = Inches(1.65)
    for idx, (title, desc, accent) in enumerate(phases_part3):
        add_card(s23, Inches(0.8), card_y, col_w1, c_h)
        b = s23.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), card_y, Inches(0.14), c_h)
        b.fill.solid()
        b.fill.fore_color.rgb = accent
        b.line.fill.background()

        tb = s23.shapes.add_textbox(Inches(1.05), card_y + Inches(0.1), col_w1 - Inches(0.35), c_h - Inches(0.2))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_NAME
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = accent

        p = tf.add_paragraph()
        p.text = desc
        p.font.name = FONT_NAME
        p.font.size = Pt(8.8)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(4)

        card_y += Inches(1.72)

    add_card(s23, Inches(6.83), Inches(1.65), col_w2, Inches(5.25))
    if os.path.exists(IMG_MESS_MENU):
        s23.shapes.add_picture(IMG_MESS_MENU, Inches(6.93), Inches(1.75), Inches(5.6), Inches(3.12))
    
    add_card(s23, Inches(6.93), Inches(5.02), Inches(5.6), Inches(1.75), fill_color=C_INDIGO_LIGHT, border_color=C_INDIGO)
    cap3 = s23.shapes.add_textbox(Inches(7.05), Inches(5.1), Inches(5.36), Inches(1.58))
    cap3_tf = cap3.text_frame
    cap3_tf.word_wrap = True
    cap3_tf.margin_left = cap3_tf.margin_top = cap3_tf.margin_right = cap3_tf.margin_bottom = 0
    p3 = cap3_tf.paragraphs[0]
    p3.text = "PRODUCED SCREEN: Weekly Mess Menu Dietary Schedule"
    p3.font.name = FONT_NAME
    p3.font.size = Pt(10)
    p3.font.bold = True
    p3.font.color.rgb = C_INDIGO_DARK

    cap3_bullets = [
        "7-Day Meal Schedule: Breakfast (7:30 AM), Lunch (12:30 PM), Snacks, and Dinner.",
        "Interactive Day Cards: Friday highlighted with current offerings; editable by wardens.",
        "Student Broadcast Alerts: Changes dispatch automated notifications to all student portals."
    ]
    for b in cap3_bullets:
        p = cap3_tf.add_paragraph()
        p.text = f"✔  {b}"
        p.font.name = FONT_NAME
        p.font.size = Pt(8.5)
        p.font.color.rgb = C_TEXT_BODY
        p.space_before = Pt(2)

    # =========================================================================
    # SLIDE 24: CONCLUSION & THANK YOU
    # =========================================================================
    s24 = prs.slides.add_slide(blank_layout)
    set_slide_background(s24, C_BG_DARK)

    bar = s24.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.8), Inches(2.2), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_EMERALD
    bar.line.fill.background()

    tb = s24.shapes.add_textbox(Inches(0.8), Inches(1.1), Inches(11.73), Inches(3.0))
    tf24 = tb.text_frame
    tf24.word_wrap = True
    tf24.margin_left = tf24.margin_top = tf24.margin_right = tf24.margin_bottom = 0

    p = tf24.paragraphs[0]
    p.text = "Thank You!"
    p.font.name = FONT_NAME
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = C_TEXT_WHITE

    p = tf24.add_paragraph()
    p.text = "TQM Hostel Management Enterprise System"
    p.font.name = FONT_NAME
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = RGBColor(199, 210, 254)
    p.space_before = Pt(8)

    p = tf24.add_paragraph()
    p.text = "Review 1 (Setup & SRS) + Review 2 (CRUD & Core Features) — 100% Evaluation Criteria Satisfied"
    p.font.name = FONT_NAME
    p.font.size = Pt(13)
    p.font.color.rgb = C_EMERALD
    p.space_before = Pt(8)

    add_card(s24, Inches(0.8), Inches(3.6), Inches(11.73), Inches(2.2), fill_color=RGBColor(30, 41, 59), border_color=RGBColor(51, 65, 85))
    atb = s24.shapes.add_textbox(Inches(1.1), Inches(3.75), Inches(11.1), Inches(1.9))
    atf = atb.text_frame
    atf.word_wrap = True
    atf.margin_left = atf.margin_top = atf.margin_right = atf.margin_bottom = 0

    p = atf.paragraphs[0]
    p.text = "PROJECT DELIVERABLE SUMMARY & ACADEMIC ALIGNMENT"
    p.font.name = FONT_NAME
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = C_EMERALD

    summary_bullets = [
        "Review 1 Setup & SRS: IEEE 830 functional/non-functional specs, modular MVC architecture, 14-table relational data dictionary, VoC, SIPOC, and ER diagram.",
        "Review 2 CRUD & Core Features: Working Flutter/Flet app, complete role-based CRUD matrix, ACID transaction integrity, and migration subsystem.",
        "TQM Quality Tooling: Pareto 80/20 analysis, Ishikawa Fishbone, FMEA risk matrix (RPN), and Deming PDCA continuous improvement cycle.",
        "Verified Test Proof: 42/42 automated pytest test cases passing in ~36 seconds with 100% success across all modules."
    ]
    for b in summary_bullets:
        p = atf.add_paragraph()
        p.text = f"✔  {b}"
        p.font.name = FONT_NAME
        p.font.size = Pt(9.5)
        p.font.color.rgb = RGBColor(226, 232, 240)
        p.space_before = Pt(5)

    ftb = s24.shapes.add_textbox(Inches(0.8), Inches(6.1), Inches(11.73), Inches(0.8))
    fp = ftb.text_frame.paragraphs[0]
    fp.text = "👤 Presenter: Karan Das  •  Department of Computer Applications, Amrapali University, Haldwani, Uttarakhand  •  Open for Viva Q&A"
    fp.font.name = FONT_NAME
    fp.font.size = Pt(12)
    fp.font.bold = True
    fp.font.color.rgb = RGBColor(148, 163, 184)

    # Save presentation
    primary_filename = "Hostel_Management_System_Karan_Das_Presentation.pptx"
    alt_filename1 = "Hostel_Management_System_Karan_Das_Review1_Review2.pptx"
    alt_filename2 = "Hostel_Management_System_Review1_Review2.pptx"
    
    saved_files = []
    for fname in [primary_filename, alt_filename1, alt_filename2]:
        try:
            prs.save(fname)
            saved_files.append(fname)
            print(f"Successfully generated/updated: {fname} ({len(prs.slides)} slides)")
        except PermissionError:
            print(f"File '{fname}' is currently locked/opened by another program (e.g. PowerPoint). Skipped saving to this specific file.")
        except Exception as e:
            print(f"Failed to save {fname}: {e}")

    if not saved_files:
        emergency_file = "Hostel_Management_Karan_Das_Latest.pptx"
        prs.save(emergency_file)
        print(f"Saved to emergency file: {emergency_file}")


if __name__ == "__main__":
    create_presentation()
