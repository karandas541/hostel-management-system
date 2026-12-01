"""
Generate MAXIMIZED TQM_Hostel_Management_Enterprise_Presentation.pptx (34 Slides)
Exact TQM Review 1 + Review 2 Format, expanded to cover ALL 12 Role Dashboards &
all 15 Stakeholder Groups with exhaustive Roles, VoC, CTQ, Needs, Enablers,
CRUD, Workflows, Diagrams, Charts, and Live Screenshots for every dashboard.
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_PPTX = BASE_DIR / "TQM_Hostel_Management_Enterprise_Presentation.pptx"
SCREENSHOTS_DIR = BASE_DIR / "assets" / "tqm_screenshots"
CHARTS_DIR = BASE_DIR / "assets" / "tqm_charts"
DIAGRAMS_DIR = BASE_DIR / "assets" / "diagrams"

# Executive TQM Palette
NAVY = RGBColor(15, 31, 61)
PRIMARY = RGBColor(30, 58, 138)
TEAL = RGBColor(13, 148, 136)
AMBER = RGBColor(217, 119, 6)
RED = RGBColor(220, 38, 38)
GREEN = RGBColor(16, 185, 129)
PURPLE = RGBColor(124, 58, 237)
BG_SLATE = RGBColor(248, 250, 252)
WHITE = RGBColor(255, 255, 255)
TEXT_DARK = RGBColor(15, 23, 42)
TEXT_MUTED = RGBColor(71, 85, 105)
BORDER = RGBColor(203, 213, 225)
SOFT_BLUE = RGBColor(239, 246, 255)
SOFT_TEAL = RGBColor(240, 253, 250)
SOFT_AMBER = RGBColor(255, 251, 235)
SOFT_RED = RGBColor(254, 242, 242)
SOFT_GREEN = RGBColor(236, 253, 245)


def add_bg(slide, color=BG_SLATE):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = color
    bg.line.fill.background()
    return bg


def add_header(slide, title, subtitle, tag="TQM HOSTEL MANAGEMENT ENTERPRISE", slide_num=None):
    add_bg(slide, BG_SLATE)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.05), Inches(13.333), Inches(0.05))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = AMBER
    stripe.line.fill.background()

    tb_tag = slide.shapes.add_textbox(Inches(0.5), Inches(0.08), Inches(10.0), Inches(0.25))
    p = tb_tag.text_frame.paragraphs[0]
    p.text = tag.upper()
    p.font.size = Pt(9)
    p.font.bold = True
    p.font.color.rgb = RGBColor(251, 191, 36)

    tb_title = slide.shapes.add_textbox(Inches(0.5), Inches(0.30), Inches(12.2), Inches(0.42))
    tf = tb_title.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(19.5)
    p.font.bold = True
    p.font.color.rgb = WHITE

    tb_sub = slide.shapes.add_textbox(Inches(0.5), Inches(0.72), Inches(12.2), Inches(0.28))
    tf = tb_sub.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = subtitle
    p.font.size = Pt(10.2)
    p.font.color.rgb = RGBColor(203, 213, 225)

    f_box = slide.shapes.add_textbox(Inches(0.5), Inches(7.16), Inches(10.8), Inches(0.25))
    fp = f_box.text_frame.paragraphs[0]
    fp.text = "Karan Das  •  Department of Computer Applications, Amrapali University, Haldwani, Uttarakhand  •  TQM Q08 (12-Role ERP)"
    fp.font.size = Pt(8.5)
    fp.font.color.rgb = TEXT_MUTED

    if slide_num is not None:
        s_box = slide.shapes.add_textbox(Inches(11.6), Inches(7.16), Inches(1.2), Inches(0.25))
        sp = s_box.text_frame.paragraphs[0]
        sp.text = f"Slide {slide_num}"
        sp.alignment = PP_ALIGN.RIGHT
        sp.font.size = Pt(8.5)
        sp.font.bold = True
        sp.font.color.rgb = PRIMARY


def add_card(slide, x, y, w, h, fill=WHITE, border_color=BORDER, radius=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    card = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius:
        card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = fill
    if border_color:
        card.line.color.rgb = border_color
        card.line.width = Pt(1)
    else:
        card.line.fill.background()
    return card


def add_text_lines(slide, x, y, w, h, lines, default_size=9.5, default_color=TEXT_DARK, line_spacing=1.14):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    for i, item in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(2.5)
        if isinstance(item, tuple):
            text, bold, size, color = item
            p.text = text
            p.font.bold = bold
            p.font.size = Pt(size)
            p.font.color.rgb = color
        else:
            p.text = item
            p.font.size = Pt(default_size)
            p.font.color.rgb = default_color
    return tb


def add_table(slide, x, y, w, h, headers, rows, col_widths=None, font_size=8.6):
    table_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    table = table_shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            table.columns[i].width = Inches(cw)

    for c_idx, head in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = head
        p.font.bold = True
        p.font.size = Pt(font_size + 0.5)
        p.font.color.rgb = WHITE

    for r_idx, row in enumerate(rows):
        bg = WHITE if r_idx % 2 == 0 else RGBColor(241, 245, 249)
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.size = Pt(font_size)
            p.font.bold = (c_idx == 0)
            p.font.color.rgb = PRIMARY if c_idx == 0 else TEXT_DARK
    return table_shape


def add_banner_note(slide, y, text, bg=NAVY, fg=WHITE):
    add_card(slide, 0.5, y, 12.333, 0.44, fill=bg, border_color=None, radius=True)
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(y + 0.08), Inches(12.0), Inches(0.3))
    p = tb.text_frame.paragraphs[0]
    p.text = text
    p.font.size = Pt(9.3)
    p.font.bold = True
    p.font.color.rgb = fg


def add_dashboard_pair_slide(prs, blank, slide_num, tag, title, subtitle, left_info, right_info):
    slide = prs.slides.add_slide(blank)
    add_header(slide, title, subtitle, tag, slide_num)
    for col_idx, info in enumerate([left_info, right_info]):
        x = 0.5 if col_idx == 0 else 6.75
        w = 6.08
        role_title, badge_txt, accent, soft_bg, img_name, bullets = info
        add_card(slide, x, 1.24, w, 5.80, fill=WHITE, border_color=accent)
        add_card(slide, x, 1.24, w, 0.42, fill=soft_bg, border_color=None, radius=False)
        add_text_lines(slide, x + 0.12, 1.29, 3.8, 0.32, [(role_title, True, 11.0, accent)])
        pill = add_card(slide, x + 3.95, 1.30, 2.02, 0.29, fill=accent, border_color=None, radius=True)
        tb = slide.shapes.add_textbox(Inches(x + 3.95), Inches(1.32), Inches(2.02), Inches(0.25))
        p = tb.text_frame.paragraphs[0]
        p.text = badge_txt
        p.alignment = PP_ALIGN.CENTER
        p.font.size = Pt(8.0)
        p.font.bold = True
        p.font.color.rgb = WHITE

        img_p = SCREENSHOTS_DIR / img_name
        if img_p.exists():
            slide.shapes.add_picture(str(img_p), Inches(x + 0.14), Inches(1.74), width=Inches(5.80))

        add_text_lines(slide, x + 0.14, 4.96, 5.80, 2.02, bullets, default_size=8.6, line_spacing=1.12)


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    sn = 1

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    add_bg(s1, NAVY)
    acc = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.22), Inches(7.5))
    acc.fill.solid()
    acc.fill.fore_color.rgb = AMBER
    acc.line.fill.background()

    add_card(s1, 0.7, 0.65, 11.933, 6.2, fill=WHITE, border_color=AMBER, radius=True)
    badges = ["Python 3.13.1", "Flutter Skia (120 FPS)", "SQLite WAL + ACID", "IEEE Std 830 SRS", "12-Role ERP (27 Users)", "151/151 Pytest Verified"]
    bx = 1.05
    for idx, b in enumerate(badges):
        col = [PRIMARY, TEAL, GREEN, AMBER, PURPLE, NAVY][idx]
        add_card(s1, bx, 1.0, 1.82, 0.36, fill=col, border_color=None, radius=True)
        tb = s1.shapes.add_textbox(Inches(bx), Inches(1.04), Inches(1.82), Inches(0.28))
        p = tb.text_frame.paragraphs[0]
        p.text = b
        p.alignment = PP_ALIGN.CENTER
        p.font.size = Pt(8.3)
        p.font.bold = True
        p.font.color.rgb = WHITE
        bx += 1.9

    tb1 = s1.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(11.333), Inches(1.6))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    p1.text = "TQM Hostel Management Enterprise"
    p1.alignment = PP_ALIGN.CENTER
    p1.font.size = Pt(36)
    p1.font.bold = True
    p1.font.color.rgb = NAVY

    p2 = tf1.add_paragraph()
    p2.text = "Comprehensive Project Evaluation: Review 1 (Setup & SRS) + Review 2 (CRUD & All 12 Dashboards)"
    p2.alignment = PP_ALIGN.CENTER
    p2.font.size = Pt(16)
    p2.font.bold = True
    p2.font.color.rgb = TEAL
    p2.space_before = Pt(8)

    p3 = tf1.add_paragraph()
    p3.text = "Total Quality Management (TQM Q08) Driven Multi-Department Student Housing Administration & Safety Architecture"
    p3.alignment = PP_ALIGN.CENTER
    p3.font.size = Pt(12.5)
    p3.font.color.rgb = TEXT_MUTED
    p3.space_before = Pt(8)

    add_card(s1, 1.1, 3.82, 11.133, 2.45, fill=SOFT_BLUE, border_color=BORDER, radius=True)
    add_text_lines(s1, 1.38, 3.98, 10.6, 2.15, [
        ("PRESENTER & ACADEMIC EVALUATION DETAILS", True, 10.5, AMBER),
        ("Presenter:  Karan Das  •  Student, Department of Computer Applications", True, 14, NAVY),
        ("Institution:  Amrapali University, Haldwani, Uttarakhand", True, 12.5, PRIMARY),
        ("Evaluation Coverage:  All 12 Role-Based Dashboards + 15 Stakeholder Groups + Full VoC-to-CTQ + Cross-Dept ERP", False, 10.8, TEXT_DARK),
        ("Verified Live Metrics:  70 SQLite Tables  |  27 Active Users  |  ₹602,800 Revenue  |  ₹414,900 Net Profit (68.8%)  |  151/151 Tests", True, 10.3, TEAL),
    ])
    sn += 1

    # =========================================================================
    # SLIDE 2: OPERATIONAL BASELINE & ROOT PROBLEM STATEMENT
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Hostel Operational Baseline & Root Problem Statement",
               "Identifying acute operational failure modes in traditional manual/paper-based student housing management",
               "REVIEW 1 • PROBLEM FRAMING", sn); sn += 1
    probs = [
        ("1. Uncontrolled Overbooking & Ghost Beds", RED, SOFT_RED, [
            "• Physical capacity mismatch between paper registers and real room occupancy.",
            "• High risk of assigning duplicate beds to multiple students (double allocation).",
            "• Zero real-time visibility into floor-wise availability for wardens & receptionists.",
            "• Baseline Fix: Poka-Yoke Automated Bed Allocation Engine + Housekeeping turnover alert.",
        ]),
        ("2. Fee Arrears Leakage & Manual Cash Ledgers", AMBER, SOFT_AMBER, [
            "• Mess and hostel dues accumulate unnoticed across academic semesters.",
            "• Handwritten paper receipts invite till variance and mathematical errors.",
            "• Delayed reconciliation across Accountant desk & Owner financial audits.",
            "• Baseline Fix: Express Invoicing with UPI/Cash/Bank/Card split & sequential receipts.",
        ]),
        ("3. Grievance Redressal & Maintenance Black Hole", PRIMARY, SOFT_BLUE, [
            "• Plumbing (60%), electrical (15%), and Wi-Fi issues languish without SLA tracking.",
            "• No technician dispatch accountability, preventive schedules, or cost gates.",
            "• Living condition decay hurts resident satisfaction and parent trust.",
            "• Baseline Fix: Closed-Loop Grievance -> Work Order Desk with >₹2,500 Owner approval.",
        ]),
        ("4. Campus Security, HR & Store Blindspots", TEAL, SOFT_TEAL, [
            "• Forged paper night registers, missing parent SOS contacts & unlogged parcels.",
            "• Manual kitchen headcounts causing food wastage; unmonitored store low-stock SKUs.",
            "• No unified shift roster or attendance tracking for wardens, guards & kitchen staff.",
            "• Baseline Fix: QR Gatepasses, Pantry/Store SKU alerts, HR attendance & 12-Dept ERP.",
        ]),
    ]
    for (title, accent, bg, lines), (cx, cy) in zip(probs, [(0.5, 1.28), (6.75, 1.28), (0.5, 3.92), (6.75, 3.92)]):
        add_card(s2, cx, cy, 6.08, 2.48, fill=WHITE, border_color=BORDER)
        add_card(s2, cx, cy, 6.08, 0.42, fill=bg, border_color=None, radius=False)
        add_text_lines(s2, cx + 0.14, cy + 0.07, 5.8, 0.3, [(title, True, 11.2, accent)])
        add_text_lines(s2, cx + 0.15, cy + 0.50, 5.75, 1.85, lines, default_size=9.5)
    add_banner_note(s2, 6.56, "CORE TQM TAKEAWAY: Replacing disconnected registers across all 12 hostel departments with an ACID-compliant ERP eliminates overbookings & fee leakage.")

    # =========================================================================
    # SLIDE 3: STAKEHOLDER ANALYSIS — MENDELOW POWER-INTEREST GRID
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Stakeholder Identification & Mendelow Power-Interest Matrix",
               "Comprehensive mapping of all 15 internal, operational, and external hostel stakeholders under ISO 9001:2015 Clause 4.2",
               "REVIEW 1 • STAKEHOLDER ANALYSIS", sn); sn += 1

    add_card(s3, 0.5, 1.28, 7.2, 5.1, fill=WHITE, border_color=BORDER)
    add_text_lines(s3, 0.68, 1.38, 6.8, 0.32, [("MENDELOW POWER-INTEREST GRID (ALL 15 HOSTEL STAKEHOLDERS)", True, 11.2, NAVY)])
    quads = [
        (0.68, 1.80, "HIGH POWER / HIGH INTEREST (Manage Closely)", RED, SOFT_RED,
         "• Hostel Owner (Rajesh Sharma): Net profit, approvals (>₹2.5k/>₹5k).\n• Chief Warden (Karan Das): 11-Dept Central Control Centre.\n• Accountant & HR Manager: Cash reconciliation & payroll governance."),
        (4.15, 1.80, "HIGH POWER / LOW INTEREST (Keep Satisfied)", AMBER, SOFT_AMBER,
         "• University Registrar & District Safety Inspectorate (Authority): Statutory compliance, fire/hygiene audits, immutable audit_log & CSV exports.\n• Medical Officer (Dr. Neha Pant): Clinic health & emergency escalations."),
        (0.68, 4.08, "LOW POWER / HIGH INTEREST (Keep Informed)", PRIMARY, SOFT_BLUE,
         "• Resident Students (STU005–STU014) & Parents (Bhupal Singh): Bed slot safety, curfew logs, leave consent, 7-day mess menu, sub-24h SLA.\n• Student Welfare Counselor (Sunita Joshi): Student wellbeing alerts."),
        (4.15, 4.08, "LOW POWER / LOW INTEREST (Monitor & Coordinate)", TEAL, SOFT_TEAL,
         "• Security Guards, Mess Mgr, Receptionist, Maintenance Supv., Housekeeping Mgr, Inventory Mgr, Transport Mgr & Approved Vendors (Haldwani Sanitary Works): Daily SLAs, stock & rosters."),
    ]
    for qx, qy, qt, qc, qbg, qtxt in quads:
        add_card(s3, qx, qy, 3.38, 2.15, fill=qbg, border_color=qc)
        add_text_lines(s3, qx + 0.10, qy + 0.08, 3.18, 2.0, [(qt, True, 8.8, qc), (qtxt, False, 8.5, TEXT_DARK)])

    add_card(s3, 7.88, 1.28, 4.95, 5.1, fill=WHITE, border_color=BORDER)
    add_text_lines(s3, 8.05, 1.38, 4.6, 4.85, [
        ("DATABASE-VERIFIED STAKEHOLDER DIRECTORY (27 USERS)", True, 10.5, NAVY),
        ("• Executive & Governance (2):", True, 9.5, AMBER),
        ("  Owner (owner), Chief Warden/Admin (karan)", False, 8.8, TEXT_DARK),
        ("• Resident & Family (10):", True, 9.5, PRIMARY),
        ("  9 Student Logins (STU005–STU013) + Parent Portal (parent)", False, 8.8, TEXT_DARK),
        ("• Departmental Command Staff (11):", True, 9.5, TEAL),
        ("  Accountant (accountant), Guards (guard/guard2/guard3), Mess (mess), Receptionist (receptionist), Maint Supv (maint_supervisor), Housekeeping (housekeeping), HR (hr_manager), Inventory (inventory)", False, 8.8, TEXT_DARK),
        ("• Extended Campus Ecosystem (4):", True, 9.5, PURPLE),
        ("  Medical Officer (doctor), Transport Mgr (transport), Counselor (counselor), Vendor (vendor), Safety Regulator (inspector)", False, 8.8, TEXT_DARK),
    ])
    add_banner_note(s3, 6.56, "ISO 9001:2015 CLAUSE 4.2: Every stakeholder group has dedicated role boundaries, accountability metrics, and verifiable digital touchpoints.", bg=TEAL)

    # =========================================================================
    # SLIDE 4: STAKEHOLDER NEEDS, ROLES & EXPECTATIONS MATRIX (PART 1: 1-6)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "Comprehensive Stakeholder Needs, Roles & Expectations (Roles 1 to 6)",
               "Detailed role breakdown for Executive, Academic Resident, Family, Finance, and Security dashboards",
               "REVIEW 1 • STAKEHOLDER PROFILES (1/2)", sn); sn += 1
    add_table(s4, 0.5, 1.28, 12.333, 5.72,
              ["Stakeholder / Role", "Persona & Account", "Primary Operational Needs", "Core System Responsibilities & Enablers"],
              [
                  ["1. Hostel Owner\n(Main Admin)", "Rajesh Sharma\n(owner)", "Zero cash leakage, exact P&L margin, cross-dept oversight, spending control.", "Views ₹602.8k rev / ₹187.9k exp / ₹414.9k profit, manages 12-Dept Hub, approves Maint >₹2.5k & POs >₹5k."],
                  ["2. Chief Warden\n(Operations Admin)", "Karan Das\n(karan)", "Zero overbooking, 11-dept visibility without juggling logins, curfew discipline.", "Operates 11-Dept Control Centre, approves leaves -> QR Gatepass, converts complaints to WOs, allocates beds."],
                  ["3. Resident Student\n(Beneficiary)", "Harshit Dobal (STU005) / Karan Das (STU006)", "Confirmed bed slot, transparent fees, fast room repairs, daily mess menu.", "Inspects Room 106 Bed #2, downloads fee receipts, logs complaints, applies leaves, submits 1-5 star ratings."],
                  ["4. Parent / Guardian\n(Family Watch)", "Bhupal Singh Dobal\n(parent)", "Real-time child safety whereabouts, verified gate logs, clear fee dues.", "Tracks live 'In Campus' status, 12 check-ins, ₹150 fee due, daily biometric logs & applies home leave consent."],
                  ["5. Finance Accountant\n(Cashier Desk)", "Ramesh Verma\n(accountant)", "Zero math errors, instant sequential receipts, instant defaulter tracking.", "Assesses ₹715,450 fees, collects ₹602,800 (UPI/Cash/Card/Bank), tracks ₹112,650 dues across 10 defaulters."],
                  ["6. Campus Guard\n(Main Gate Security)", "Ram Singh, Shyam Lal,\nMahendra Pal (guard)", "Instant in/out verification, visitor logs, automatic night curfew monitoring.", "Runs biometric/barcode Gate Scanner, logs active visitors (2 in campus), tracks outpasses (9 PM–6 AM curfew)."],
              ],
              col_widths=[1.75, 1.85, 3.35, 5.383], font_size=8.8)

    # =========================================================================
    # SLIDE 5: STAKEHOLDER NEEDS, ROLES & EXPECTATIONS MATRIX (PART 2: 7-15)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "Comprehensive Stakeholder Needs, Roles & Expectations (Roles 7 to 12 + Partners)",
               "Detailed role breakdown for Dining, Front Desk, Facility Maintenance, Housekeeping, HR, Inventory & Regulators",
               "REVIEW 1 • STAKEHOLDER PROFILES (2/2)", sn); sn += 1
    add_table(s5, 0.5, 1.28, 12.333, 5.72,
              ["Stakeholder / Role", "Persona & Account", "Primary Operational Needs", "Core System Responsibilities & Enablers"],
              [
                  ["7. Mess Manager\n(Head Chef)", "Suresh Rawat\n(mess)", "Exact daily diner headcounts, 7-day menu scheduling, zero pantry stockouts.", "Tracks 10 expected diners, 9 pantry items, 4.4/5.0 mess rating, special diets & broadcasts menu alerts."],
                  ["8. Receptionist\n(Front Desk)", "Pooja Negi\n(receptionist)", "Clean enquiry pipeline, real-time vacant bed visibility, parcel tracking.", "Logs 6 admission leads, manages visitor appointments, courier parcels desk & emergency phone directory."],
                  ["9. Maintenance Supv.\n(Facility Ops)", "Anil Bisht\n(maint_supervisor)", "Prioritized work orders, technician scheduling, repair cost accountability.", "Manages 16 work orders (10 active, 5 fixed), 4/4 technicians, ₹3,200 repair cost & preventive schedules."],
                  ["10. Housekeeping Mgr.\n(Hygiene & Linen)", "Geeta Devi\n(housekeeping)", "Automated room-turnover signals, daily cleaning rosters, hygiene audits.", "Tracks 28 cleaning tasks, 4.7/5.0 hygiene score, room readiness inspection after student bed allocation."],
                  ["11. HR Manager\n(Workforce & Payroll)", "Vikram Sethi\n(hr_manager)", "Daily staff biometric attendance, shift coverage, confidential payroll.", "Governs 17 staff (16 active today), ₹134,000 monthly payroll commit, 4.6/5.0 performance index & leaves."],
                  ["12. Inventory Mgr.\n(Central Store)", "Manish Rawat\n(inventory)", "Safety-stock alerts, vendor tracking, gated Purchase Order procurement.", "Tracks 7 SKUs (₹111,640 stock value), 17 POs, 4 vendors; triggers Owner approval for POs > ₹5,000."],
                  ["13-15. Medical, Transport,\nCounselor, Vendor & Reg.", "Dr. Neha, Harish, Sunita, Sanitary Works, Fire Insp.", "Emergency health logs, safe transport, vendor POs, ISO 9001 compliance.", "Integrated DB accounts & audit trails supporting clinic hours, compliance inspections & supply chain."],
              ],
              col_widths=[1.85, 1.85, 3.25, 5.383], font_size=8.5)

    # =========================================================================
    # SLIDE 6: VoC TO CTQ TRANSLATION — PART 1 (ROLES 1 TO 6)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "Voice of the Customer (VoC) to Critical-to-Quality (CTQ) — Part 1 (Roles 1–6)",
               "Translating direct feedback from Owner, Warden, Student, Parent, Accountant & Security Guard into engineering CTQs",
               "REVIEW 1 • VoC TO CTQ MATRIX (1/2)", sn); sn += 1
    add_table(s6, 0.5, 1.28, 12.333, 5.72,
              ["Stakeholder Group", "Voice of Customer (VoC)", "Critical-to-Quality (CTQ) Parameter", "Implemented Technical Enabler"],
              [
                  ["Hostel Owner\n(Rajesh Sharma)", "\"I need exact clarity on collected fees, operating expenses & net profit without leakages.\"", "100% P&L Reconciliation + Mandatory High-Value Approval Gates.", "Owner Command Center (₹602.8k rev, ₹187.9k exp, ₹414.9k profit) + >₹2.5k/>₹5k gates."],
                  ["Chief Warden\n(Karan Das)", "\"Paper registers cause duplicate bed bookings and force me to chase 11 separate staff desks.\"", "0% Bed Overbooking Rate + Unified Single-Sign-On Ops Hub.", "Poka-Yoke SQLite capacity lock + Warden Central Control Centre uniting 11 departments."],
                  ["Resident Student\n(Harshit / Karan)", "\"I want my leaking room tap fixed quickly and transparent mess & fee records.\"", "Grievance SLA <= 24h + 100% Self-Service Digital Ledger.", "Student Portal with Room 106 Bed #2 card, receipt status, ticket SLA & 1-5 star rating."],
                  ["Parent / Guardian\n(Bhupal Singh)", "\"I must know my child is safely inside campus and approve leaves before exit.\"", "100% Verified Parent SOS KYC + Mandatory Leave Consent Check.", "10-digit regex phone lock + Parent Portal live whereabouts & biometric gatepass feed."],
                  ["Accountant\n(Ramesh Verma)", "\"Manual receipt slips cause daily cash variance and overdue fee confusion.\"", "100% Sequential Receipt Traceability + Zero Math Variance.", "Accountant Cashier Desk with INV-0083 tracking, UPI/Cash split & 1-click CSV export."],
                  ["Security Guard\n(Ram Singh)", "\"Night paper registers get forged and overdue outpasses go unnoticed at gate.\"", "100% Timestamped Gate Traceability + Automated Curfew Alert.", "Express Gate Movement Scanner + Active Visitor tracker + Night Curfew (9 PM–6 AM) alerts."],
              ],
              col_widths=[1.9, 3.5, 3.1, 3.833], font_size=8.8)

    # =========================================================================
    # SLIDE 7: VoC TO CTQ TRANSLATION — PART 2 (ROLES 7 TO 12 + REGULATORS)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "Voice of the Customer (VoC) to Critical-to-Quality (CTQ) — Part 2 (Roles 7–12+)",
               "Translating direct feedback from Mess, Reception, Maintenance, Housekeeping, HR, Inventory & Regulators into CTQs",
               "REVIEW 1 • VoC TO CTQ MATRIX (2/2)", sn); sn += 1
    add_table(s7, 0.5, 1.28, 12.333, 5.72,
              ["Stakeholder Group", "Voice of Customer (VoC)", "Critical-to-Quality (CTQ) Parameter", "Implemented Technical Enabler"],
              [
                  ["Mess Manager\n(Suresh Rawat)", "\"Without exact student leave counts, kitchen over-cooks food and students miss updates.\"", "Real-Time Meal Headcount Sync + 100% Weekly Menu Visibility.", "Mess Command Desk showing 10 expected diners, 9 pantry items & 1-click menu broadcasts."],
                  ["Receptionist\n(Pooja Negi)", "\"Parents call asking bed availability and admission enquiry follow-ups get lost.\"", "100% Lead Pipeline Capture + Live Bed Availability Sync.", "Reception Desk tracking 6 leads, appointments, parcels & instant vacant bed lookup."],
                  ["Maintenance Supv.\n(Anil Bisht)", "\"Verbal repair complaints are forgotten and technician repair costs aren't audited.\"", "100% Ticket-to-Work-Order Conversion + Technician Roster Tracking.", "Maintenance Desk (16 WOs, 4/4 technicians, ₹3,200 cost) + >₹2,500 Owner escalation."],
                  ["Housekeeping Mgr.\n(Geeta Devi)", "\"We find out too late that a student vacated or was newly assigned a room.\"", "Automated Room-Turnover Notification on Every Bed Change.", "Housekeeping Desk (28 tasks, 4.7/5.0 hygiene) auto-notified via workflow_on_room_allocated."],
                  ["HR Manager\n(Vikram Sethi)", "\"Tracking 17 employees' shifts, leaves & salaries across sheets risks privacy leaks.\"", "100% Roster Attendance Visibility + Strict Payroll Confidentiality.", "HR Command (17 staff, ₹134k payroll) masking salaries from Warden via RBAC."],
                  ["Inventory Mgr.\n(Manish Rawat)", "\"Sanitary/safety items run out unexpectedly and big purchases need formal Owner sign-off.\"", "Zero Safety-Stock Stockouts + Automated PO Approval Routing.", "Central Store (7 SKUs, ₹111.6k value, 17 POs, 4 vendors) + >₹5,000 Owner gate."],
                  ["Regulators & Vendors\n(Fire / Sanitary)", "\"Audit inspections need immutable logs and vendors need formal PO documentation.\"", "100% ISO 9001 Audit Readiness + Verified PO Reference Numbers.", "Tamper-evident audit_log table, CSV/PDF reports & sequential PO numbering."],
              ],
              col_widths=[1.95, 3.45, 3.1, 3.833], font_size=8.4)

    # =========================================================================
    # SLIDE 8: QUALITY OBJECTIVES ALIGNED WITH TQM PRINCIPLES
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "Quality Objectives Aligned with TQM Principles (TQM Q08)",
               "Five institutional quality benchmarks engineered across all 12 hostel operational departments",
               "REVIEW 1 • TQM QUALITY OBJECTIVES", sn); sn += 1
    objs = [
        ("Objective 1: Zero Room Overbooking & Ghost Beds (Poka-Yoke)", "Process Quality", PRIMARY,
         "Enforce transactional capacity locks across all 12 rooms (31 beds). Trigger automatic Housekeeping turnover alerts on every bed change."),
        ("Objective 2: Sub-24 Hour Grievance Redressal SLA", "Customer Focus", TEAL,
         "Convert complaints (Plumbing 60%, Electrical 15%, Wi-Fi 10%) into Work Orders across 4/4 technicians with >₹2,500 Owner cost gating."),
        ("Objective 3: 100% Automated Fee Ledger & Expense Reconciliation", "Fact-Based Decisions", GREEN,
         "Track ₹715,450 invoiced, ₹602,800 collected (84.3% recovery), ₹112,650 dues, ₹187,900 expenses (8 heads) & ₹414,900 net profit (68.8%)."),
        ("Objective 4: 100% Verified Parent KYC, Gatepass & Staff Hygiene", "Safety Assurance", AMBER,
         "Enforce 10-digit student/parent phones, Guardian leave consent, biometric QR gatepasses, 4.7/5.0 housekeeping score & masked HR payroll."),
        ("Objective 5: 100% Statutory Audit Readiness & ISO 9001 Compliance", "Continuous Improvement", PURPLE,
         "Maintain immutable audit_log trails across 70 SQLite tables, Owner approval_history, automated backups & 151/151 passing pytest checks."),
    ]
    oy = 1.30
    for title, principle, col, desc in objs:
        add_card(s8, 0.5, oy, 12.333, 1.05, fill=WHITE, border_color=BORDER)
        add_card(s8, 0.65, oy + 0.16, 2.25, 0.72, fill=col, border_color=None, radius=True)
        add_text_lines(s8, 0.70, oy + 0.32, 2.15, 0.4, [(principle.upper(), True, 9.2, WHITE)])
        add_text_lines(s8, 3.08, oy + 0.10, 9.55, 0.88, [(title, True, 11.5, NAVY), (desc, False, 9.8, TEXT_DARK)])
        oy += 1.15

    # =========================================================================
    # SLIDE 9: SCOPE & USER ROLES (COMPLETE 12-ROLE RBAC MATRIX)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "Scope & User Roles: 12-Role RBAC Privilege Matrix",
               "Strict authorization isolation enforced by utils/role_access.py & utils/authorization.py across 26 Owner & 24 Warden routes",
               "REVIEW 1 • ROLE-BASED ACCESS CONTROL", sn); sn += 1
    add_table(s9, 0.5, 1.26, 12.333, 5.75,
              ["#", "Role Name", "Sidebar Routes", "Authorized Capabilities", "Explicit RBAC Restrictions"],
              [
                  ["1", "Hostel Owner", "26 Routes", "Full P&L, Expenses, 12-Dept Hub, User Mgmt, >₹2.5k/>₹5k Approvals, Emergency", "Single-hostel scope; all approvals logged in audit_log"],
                  ["2", "Chief Warden (Admin)", "24 Routes", "11-Dept Hub, Checklist, Tasks, Leave->Gatepass, Bed Alloc, Directives", "Payroll salaries masked; cannot alter bank ledger or Owner gates"],
                  ["3", "Resident Student", "9 Routes", "Profile, Room/Bed view, Fee Receipts, Complaints, Attendance, Mess Menu, Feedback", "Cannot view peer students' fees, complaints, or staff data"],
                  ["4", "Accountant", "6 Routes", "Fee Assessment, Payment Collect (UPI/Cash/Bank/Card), Defaulters, CSV Ledger", "Cannot modify staff payroll, room capacities, or system settings"],
                  ["5", "Parent / Guardian", "6 Routes", "Ward Safety Status, Check-in Logs, Fee Receipts, Mess Menu, Leave Consent", "Scoped strictly to linked ward (STU005); read-only on hostel ops"],
                  ["6", "Security Guard", "6 Routes", "Biometric Gate Scanner, Active Outpass Watchlist, Visitor Log, SOS Alerts", "Cannot edit student fees, room capacities, or expense ledgers"],
                  ["7", "Mess Manager", "8 Routes", "Today's Kitchen, 7-Day Menu Planner, Pantry Stock, Headcounts, Staff Shifts", "Cannot edit student fee ledgers or non-kitchen store POs"],
                  ["8", "Receptionist", "8 Routes", "Admission Enquiries, Visitor Appointments, Room Availability, Parcels, Directory", "Cannot finalize fee settlements or override room locks"],
                  ["9", "Maintenance Supv.", "8 Routes", "Work Orders, 4/4 Technicians, Preventive Schedules, Repair Costs, Complaints", "Repairs > ₹2,500 require Owner approval before execution"],
                  ["10", "Housekeeping Mgr.", "7 Routes", "Cleaning Schedules, Task Checklists, Cleanliness Complaints, Hygiene Audits", "Cannot alter financial or disciplinary records"],
                  ["11", "HR Manager", "7 Routes", "17 Employee Directory, Staff Attendance, Leave Requests, Payroll & Wages", "Only HR & Owner can view confidential employee salaries"],
                  ["12", "Inventory Manager", "8 Routes", "Central Store (7 SKUs), Purchase Orders, Vendors (4), Stock Issuance, Alerts", "Purchase Orders > ₹5,000 gated to Owner authorization"],
              ],
              col_widths=[0.4, 1.75, 1.05, 4.8, 4.333], font_size=8.0)

    # =========================================================================
    # SLIDE 10: SIPOC HIGH-LEVEL MACRO PROCESS MAP
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "SIPOC High-Level Macro Process Map (End-to-End 12-Dept Flow)",
               "Six Sigma macro process blueprint linking all suppliers and operational inputs to verified customer deliverables",
               "REVIEW 1 • SIX SIGMA SIPOC", sn); sn += 1
    sipoc = [
        ("S • SUPPLIERS", PRIMARY, [
            "• Student Applicants", "• Parents & Guardians", "• Front Desk Leads",
            "• Mess Grocery Vendors", "• Maint. & Store Vendors", "• UPI / Bank Gateways", "• HR Staff & Regulators",
        ]),
        ("I • INPUTS", TEAL, [
            "• Admission KYC Form", "• 10-Digit Mobile & SOS", "• Semester Fee Dues",
            "• Repair & Hygiene Tickets", "• Biometric Gate Scans", "• Pantry & Store SKUs", "• Staff Shift Logs",
        ]),
        ("P • PROCESS", NAVY, [
            "• 1. Reception Lead -> KYC", "• 2. Poka-Yoke Bed Lock", "• 3. Billing & Receipts",
            "• 4. QR Gate & Curfew", "• 5. Grievance -> Work Order", "• 6. Mess, HR & PO Gates",
        ]),
        ("O • OUTPUTS", GREEN, [
            "• Verified Resident KYC", "• Room 106 Bed #2 Slot", "• Sequential Receipt #",
            "• Curfew & Visitor Log", "• Resolved WO & Hygiene", "• ₹414.9k Profit KPIs", "• ISO 9001 Audit Trail",
        ]),
        ("C • CUSTOMERS", AMBER, [
            "• Resident Students", "• Parents / Families", "• Chief Warden",
            "• Hostel Owner", "• Dept Supervisors (8)", "• University Registrar", "• Fire/Safety Inspectors",
        ]),
    ]
    sx = 0.5
    for stitle, scol, sitems in sipoc:
        add_card(s10, sx, 1.30, 2.34, 5.65, fill=WHITE, border_color=BORDER)
        add_card(s10, sx, 1.30, 2.34, 0.50, fill=scol, border_color=None, radius=False)
        tb = s10.shapes.add_textbox(Inches(sx + 0.08), Inches(1.40), Inches(2.18), Inches(0.32))
        p = tb.text_frame.paragraphs[0]
        p.text = stitle
        p.alignment = PP_ALIGN.CENTER
        p.font.size = Pt(10.2)
        p.font.bold = True
        p.font.color.rgb = WHITE
        add_text_lines(s10, sx + 0.14, 1.94, 2.06, 4.85, sitems, default_size=9.5, line_spacing=1.28)
        sx += 2.50

    # =========================================================================
    # SLIDE 11: MODULAR ARCHITECTURE & SEPARATION OF CONCERNS
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "Modular Folder Architecture & Separation of Concerns",
               "Strict 3-tier layered codebase isolating Flet presentation, Python domain services, RBAC middleware & SQLite persistence",
               "REVIEW 1 • SOFTWARE ARCHITECTURE", sn); sn += 1
    add_card(s11, 0.5, 1.28, 5.7, 5.72, fill=NAVY, border_color=PRIMARY)
    tree_txt = (
        "HostelManagementSystem/\n"
        "├── flet_views/               # 24 Presentation Views (Skia)\n"
        "│   ├── dashboard_view.py         # Unified Sidebar & Role Router\n"
        "│   ├── owner_dashboard_view.py   # Owner 12-Dept Executive HQ\n"
        "│   ├── warden_dashboard_view.py  # Warden 11-Dept Control Centre\n"
        "│   ├── student / parent / accountant / guard / mess / ...\n"
        "│   └── receptionist / maintenance / housekeeping / hr / inventory\n"
        "├── services/                 # 20+ Domain Service Modules\n"
        "│   ├── owner_service.py          # P&L, Expenses, Approvals\n"
        "│   ├── warden_service.py         # Cross-Dept Workflows A-H\n"
        "│   ├── erp_integration_service.py# Dept Signals & Thresholds\n"
        "│   └── fee / room / student / guard / mess / hr / inventory ...\n"
        "├── utils/                    # authorization.py & role_access.py\n"
        "├── database.py               # SQLite WAL + ACID (70 Tables)\n"
        "├── tests/                    # 151 Automated Pytest Cases\n"
        "└── main.py                   # Entrypoint & --verify CLI"
    )
    add_text_lines(s11, 0.68, 1.40, 5.4, 5.48, [(tree_txt, False, 8.9, RGBColor(226, 232, 240))], line_spacing=1.18)

    add_card(s11, 6.42, 1.28, 6.41, 5.72, fill=WHITE, border_color=BORDER)
    sys_img = DIAGRAMS_DIR / "system_architecture.png"
    if sys_img.exists():
        s11.shapes.add_picture(str(sys_img), Inches(6.55), Inches(1.40), width=Inches(6.15))
    add_card(s11, 6.58, 5.48, 6.08, 1.38, fill=SOFT_AMBER, border_color=AMBER)
    add_text_lines(s11, 6.72, 5.56, 5.82, 1.22, [
        ("GOLDEN ARCHITECTURAL RULE: \"The screen must not talk to the database.\"", True, 10.2, AMBER),
        ("UI View -> Service Layer -> Authorization Guard -> database.py (SQLite WAL).", True, 9.5, NAVY),
        ("Zero raw SQL inside flet_views/; 100% headless business logic verification via 151 pytest tests.", False, 9.0, TEXT_DARK),
    ])

    # =========================================================================
    # SLIDE 12: IEEE STD 830 SRS
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "Software Requirements Specification (SRS) — IEEE Std 830",
               "Comprehensive functional and non-functional specifications spanning all 12 hostel operational roles",
               "REVIEW 1 • IEEE STD 830 SRS", sn); sn += 1
    add_card(s12, 0.5, 1.28, 6.2, 5.72, fill=WHITE, border_color=BORDER)
    add_text_lines(s12, 0.68, 1.38, 5.85, 5.5, [
        ("FUNCTIONAL REQUIREMENTS (FR-01 TO FR-12)", True, 11.2, PRIMARY),
        ("• FR-01 (12-Role RBAC Auth): bcrypt hashing + 24h TTL tokens across 27 active accounts.", False, 9.1, TEXT_DARK),
        ("• FR-02 (Student & Reception KYC): 10-digit phone, parent SOS & lead pipeline tracking.", False, 9.1, TEXT_DARK),
        ("• FR-03 (Poka-Yoke Bed Lock): Capacity lock + Housekeeping room-turnover notification.", False, 9.1, TEXT_DARK),
        ("• FR-04 (Fee Ledger & Receipts): ₹715.4k billing, UPI/Cash/Card split & sequential slips.", False, 9.1, TEXT_DARK),
        ("• FR-05 (Grievance -> Work Order): Technician assignment & >₹2,500 Owner escalation.", False, 9.1, TEXT_DARK),
        ("• FR-06 (Gatepass & Curfew): Biometric gate scanner, visitor logs & leave-to-gatepass sync.", False, 9.1, TEXT_DARK),
        ("• FR-07 (Mess Menu & Pantry): 7-day planner, 10-diner headcount, 9 SKUs & broadcasts.", False, 9.1, TEXT_DARK),
        ("• FR-08 (Store & PO Gating): 7 central store SKUs, low-stock alerts & >₹5,000 Owner gate.", False, 9.1, TEXT_DARK),
        ("• FR-09 (HR Attendance & Payroll): 17 staff shift rosters + Warden payroll salary masking.", False, 9.1, TEXT_DARK),
        ("• FR-10 (Owner & Warden Hubs): 12-Dept & 11-Dept command centres without re-login.", False, 9.1, TEXT_DARK),
        ("• FR-11/12 (Reports & Backup): CSV/PDF exports, Light/Dark mode & timestamped DB backups.", False, 9.1, TEXT_DARK),
    ], line_spacing=1.16)

    add_card(s12, 6.88, 1.28, 5.95, 5.72, fill=WHITE, border_color=BORDER)
    add_text_lines(s12, 7.06, 1.38, 5.6, 5.5, [
        ("NON-FUNCTIONAL REQUIREMENTS & STANDARDS", True, 11.2, TEAL),
        ("• NFR-01 (Performance & FPS):", True, 9.8, NAVY),
        ("  60-120 FPS hardware-accelerated Flutter Skia UI (Flet 1.0.5); <10ms SQLite WAL commits.", False, 9.2, TEXT_DARK),
        ("• NFR-02 (ACID Reliability & Foreign Keys):", True, 9.8, NAVY),
        ("  PRAGMA foreign_keys = ON across 70 tables with atomic ROLLBACK; 0 FK violations.", False, 9.2, TEXT_DARK),
        ("• NFR-03 (RBAC Privacy & Segregation):", True, 9.8, NAVY),
        ("  Confidential HR salaries masked for Warden; Bank Reconciliation locked to Accountant/Owner.", False, 9.2, TEXT_DARK),
        ("• NFR-04 (Offline Standalone Packaging):", True, 9.8, NAVY),
        ("  Zero cloud dependencies; standalone Windows x64 HostelERP.exe (20.05 MB) + ZIP (194.3 MB).", False, 9.2, TEXT_DARK),
        ("• NFR-05 (Automated Verification):", True, 9.8, NAVY),
        ("  151/151 pytest unit, RBAC & workflow tests passing in 63.45s + --verify CLI self-check.", False, 9.2, TEXT_DARK),
    ], line_spacing=1.2)

    # =========================================================================
    # SLIDE 13: CORE MODULES (ALL 12 ERP DEPARTMENTS)
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    add_header(s13, "Core Modules & 12-Department Functional Architecture",
               "Twelve interconnected operational desks uniting hostel administration, security, dining, facility & finance",
               "REVIEW 1 • SYSTEM MODULES", sn); sn += 1
    mods = [
        ("1. Owner Command HQ", "₹602.8k rev, ₹187.9k exp, ₹414.9k profit, 12-dept hub & >₹2.5k/>₹5k gates.", AMBER),
        ("2. Warden Control Centre", "11-dept daily ops hub, curfew priorities, leave->gatepass & directives.", PRIMARY),
        ("3. Student Resident Hub", "Room 106 Bed #2 allocation, fee ledger, tickets, menu & 4.5/5.0 ratings.", TEAL),
        ("4. Parent Transparency", "Linked ward tracking, 100% check-ins, ₹150 due & home leave consent.", GREEN),
        ("5. Accountant Cashier", "₹715.4k assessed, 84.3% recovery, 10 defaulters & sequential receipts.", PRIMARY),
        ("6. Main Gate Security", "Biometric scanner, 9 PM-6 AM night curfew, outpass watchlist & visitors.", RED),
        ("7. Mess & Dining Desk", "10 diners, 7-day menu planner, 9 pantry items & 4.4/5.0 mess rating.", AMBER),
        ("8. Reception Front Desk", "6 admission leads, visitor appointments, parcel desk & vacant beds.", TEAL),
        ("9. Maintenance & Techs", "16 work orders, 4/4 technicians, preventive schedules & ₹3,200 cost.", NAVY),
        ("10. Housekeeping Desk", "28 daily cleaning tasks, room readiness & 4.7/5.0 hygiene score.", GREEN),
        ("11. HR & Staff Ops", "17 staff directory, 16 active today, ₹134k payroll & 4.6/5.0 appraisal.", PURPLE),
        ("12. Inventory & Store", "7 SKUs (₹111,640 valuation), 17 active POs, 4 approved vendors.", NAVY),
    ]
    mx, my = 0.5, 1.30
    for idx, (mtitle, mdesc, mcol) in enumerate(mods):
        add_card(s13, mx, my, 2.94, 1.72, fill=WHITE, border_color=BORDER)
        add_card(s13, mx, my, 2.94, 0.36, fill=mcol, border_color=None, radius=False)
        add_text_lines(s13, mx + 0.1, my + 0.05, 2.74, 0.28, [(mtitle, True, 9.6, WHITE)])
        add_text_lines(s13, mx + 0.12, my + 0.45, 2.70, 1.15, [(mdesc, False, 9.1, TEXT_DARK)])
        if (idx + 1) % 4 == 0:
            mx = 0.5
            my += 1.90
        else:
            mx += 3.13

    # =========================================================================
    # SLIDE 14: ER DIAGRAM & DFD / USE CASE ARCHITECTURE
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    add_header(s14, "Relational Database Design & Data Flow Diagrams (70 Tables)",
               "Normalized SQLite relational model paired with Context DFD & UML Use Case Architecture",
               "REVIEW 1 • ER & DFD DESIGN", sn); sn += 1
    add_card(s14, 0.5, 1.26, 6.25, 5.74, fill=WHITE, border_color=BORDER)
    er_img = DIAGRAMS_DIR / "er_diagram.png"
    if er_img.exists():
        s14.shapes.add_picture(str(er_img), Inches(0.58), Inches(1.42), width=Inches(6.08))
    add_text_lines(s14, 0.68, 5.65, 5.9, 1.25, [
        ("ENTITY-RELATIONSHIP SUMMARY (70 SQLITE TABLES)", True, 10, NAVY),
        ("Core: users (27), students (10), rooms (12), room_allocations, fees, payments, complaints (20), feedback.", False, 8.8, TEXT_DARK),
        ("ERP: hostel_expenses, visitor_logs (33), student_leaves (6), qr_gate_passes, facility_maintenance (16), housekeeping_tasks (28), inventory_items (7), purchase_orders (17), audit_log.", False, 8.8, TEXT_DARK),
    ])

    add_card(s14, 6.92, 1.26, 5.91, 5.74, fill=WHITE, border_color=BORDER)
    dfd0 = DIAGRAMS_DIR / "dfd_level_0.png"
    ucd = DIAGRAMS_DIR / "use_case_diagram.png"
    if dfd0.exists():
        s14.shapes.add_picture(str(dfd0), Inches(7.15), Inches(1.36), width=Inches(4.30))
    if ucd.exists():
        s14.shapes.add_picture(str(ucd), Inches(7.15), Inches(4.18), width=Inches(3.90))
    add_text_lines(s14, 11.45, 1.50, 1.32, 5.2, [
        ("DFD L0 & UML", True, 9.5, PRIMARY),
        ("Context DFD & Use-Case boundaries across all 12 roles.", False, 8.5, TEXT_MUTED),
    ])

    # =========================================================================
    # SLIDE 15: CORE FEATURES ALIGNED WITH TQM PRINCIPLES
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    add_header(s15, "Core Features Aligned with TQM Principles & Quality Goals",
               "Direct traceability from implemented 12-department software controls to Total Quality Management pillars",
               "REVIEW 2 • TQM ALIGNMENT", sn); sn += 1
    add_table(s15, 0.5, 1.28, 12.333, 5.72,
              ["Implemented ERP Feature & Module", "Aligned TQM Quality Goal & Principle", "Measurable Operational Impact"],
              [
                  ["Poka-Yoke Bed Allocation Lock (Rooms)", "Zero Defects / Poka-Yoke (Shigeo Shingo)", "Eliminates duplicate bed errors to 0% across 12 rooms (31 beds)."],
                  ["Accountant Cashier & Fee Ledger", "Fact-Based Management (Joseph Juran)", "Reconciles ₹715,450 assessed vs. ₹602,800 collected (84.3% recovery)."],
                  ["Owner Executive Command & Approvals", "Cost of Quality & Fiscal Governance", "Real-time ₹414,900 net profit (68.8% margin) + >₹2.5k/>₹5k expenditure gates."],
                  ["Warden 11-Dept Central Control Centre", "Cross-Functional Process Integration", "Unifies 11 departments in 1 UI; dispatches directives & QR gatepasses."],
                  ["Complaint -> Work Order SLA Desk", "PDCA Continuous Improvement (Deming)", "Tracks 16 work orders across 4/4 technicians; isolates 75% Plumbing+Electrical."],
                  ["7-Day Mess & Pantry Stock Hub", "Dietary Transparency & Zero Stockout", "Tracks 10 diners, 9 pantry items & sustains 4.4/5.0 mess quality rating."],
                  ["Housekeeping Turnover & Hygiene Audits", "Standardized Work & Sanitation QA", "Auto-scheduled room readiness across 28 tasks achieving 4.7/5.0 hygiene score."],
                  ["Guard Gate Scanner & Parent KYC", "Safety Assurance & ISO 9001 Traceability", "Verified biometric check-ins (12 logs), night curfew alerts & 100% SOS KYC."],
                  ["HR Shift Roster & Store PO Control", "Employee Empowerment & Supply Quality", "Tracks 17 staff (4.6/5.0 score) & ₹111,640 store stock across 4 approved vendors."],
              ],
              col_widths=[3.6, 3.7, 5.033], font_size=8.6)

    # =========================================================================
    # SLIDE 16: DATABASE INTEGRATION: ACID, WAL & MIGRATIONS
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    add_header(s16, "Database Integration: ACID Transactions, WAL & Migrations",
               "Embedded SQLite persistence layer supporting 70 tables, non-blocking concurrent reads & snapshot recovery",
               "REVIEW 2 • DATABASE ENGINEERING", sn); sn += 1
    db_cards = [
        ("1. ACID Transaction Integrity (Atomicity & Consistency)",
         "Multi-table workflows (fee payment + invoice update + receipt generation + audit_log) execute inside single atomic commits with automatic ROLLBACK on error."),
        ("2. SQLite WAL (Write-Ahead Logging) Concurrency",
         "PRAGMA journal_mode = WAL enables non-blocking reads across all 12 live dashboard scorecards while transactional writes complete in <10ms."),
        ("3. Strict Relational Foreign Keys (0 Violations Verified)",
         "PRAGMA foreign_keys = ON enforced across all 70 tables. Verified via PRAGMA foreign_key_check (0 errors) and PRAGMA integrity_check ('ok')."),
        ("4. Zero-Data-Loss Dynamic Schema Migrations",
         "Startup inspects PRAGMA table_info dynamically and applies non-destructive ALTER TABLE / CREATE TABLE IF NOT EXISTS migrations without losing existing data."),
        ("5. Automated Integrity Self-Check & Backup Engine",
         "Includes 1-click timestamped database snapshots in database/backups/ plus CLI diagnostic `HostelERP.exe --verify` checking all 12 role logins."),
    ]
    dy = 1.28
    for dtitle, ddesc in db_cards:
        add_card(s16, 0.5, dy, 12.333, 1.04, fill=WHITE, border_color=BORDER)
        add_card(s16, 0.5, dy, 0.14, 1.04, fill=PRIMARY, border_color=None, radius=False)
        add_text_lines(s16, 0.78, dy + 0.08, 11.85, 0.88, [(dtitle, True, 11.2, NAVY), (ddesc, False, 9.6, TEXT_DARK)])
        dy += 1.14

    # =========================================================================
    # SLIDE 17: COMPLETE 12-DOMAIN CRUD MATRIX
    # =========================================================================
    s17 = prs.slides.add_slide(blank)
    add_header(s17, "Complete CRUD Operations Matrix Across All 12 ERP Domains",
               "End-to-end Create, Read, Update & Delete governance enforced via role-based service authorization",
               "REVIEW 2 • CRUD IMPLEMENTATION", sn); sn += 1
    add_table(s17, 0.5, 1.26, 12.333, 5.75,
              ["Entity / Department", "Create (C)", "Read (R)", "Update (U)", "Delete (D)", "Authorized Roles"],
              [
                  ["Students & KYC", "Enroll modal / Reception", "Directory & search", "Edit KYC & parent SOS", "Archive / deactivate", "Warden, Owner, Reception"],
                  ["Rooms & Beds", "Create room & slots", "Bed matrix / floor", "Reallocate / vacate", "Decommission room", "Warden, Owner"],
                  ["Fees & Receipts", "Assign fee invoice", "Ledger & receipts", "Collect UPI/Cash/Card", "Void invoice", "Accountant, Owner (CRUD); Student/Parent (R)"],
                  ["Complaints & WOs", "Submit ticket / WO", "SLA tracking console", "Assign tech & resolve", "Dismiss ticket", "Student (C); Warden/Maint (U); Owner (>₹2.5k)"],
                  ["Mess & Pantry", "Add meal / stock SKU", "7-day menu & stock", "Edit daily dishes", "Delete SKU / slot", "Mess Mgr, Warden, Owner"],
                  ["Hostel Expenses", "Record voucher", "8-head ledger", "Recalculate P&L", "Delete voucher", "Owner Only (CRUD)"],
                  ["Security & Passes", "Visitor / QR gatepass", "Curfew & outpass", "Mark check-out", "Archive gate logs", "Guard, Warden, Owner"],
                  ["Reception & Parcels", "Log enquiry / parcel", "Leads & appointments", "Update lead status", "Close / hand over", "Receptionist, Warden, Owner"],
                  ["Housekeeping Tasks", "Schedule room clean", "Daily roster & audit", "Verify cleaned", "Cancel task", "Housekeeping, Warden, Owner"],
                  ["HR & Payroll", "Onboard staff profile", "Directory & shifts", "Mark attend / salary", "Deactivate account", "HR Mgr, Owner (Warden masked)"],
                  ["Inventory & POs", "Add SKU / Create PO", "Stock & vendor list", "Issue stock / approve PO", "Remove SKU", "Inventory Mgr (CU); Owner (>₹5k PO)"],
              ],
              col_widths=[1.85, 1.95, 1.85, 2.05, 1.70, 2.933], font_size=8.0)

    # =========================================================================
    # SLIDES 18-23: ALL 12 LIVE DASHBOARD SHOWCASES (2-UP PER SLIDE!)
    # =========================================================================
    add_dashboard_pair_slide(
        prs, blank, sn,
        "ALL 12 DASHBOARDS SHOWCASE (1/6) • EXECUTIVE & OPERATIONS GOVERNANCE",
        "Dashboard Showcase 1 & 2: Hostel Owner & Chief Warden Control Centres",
        "Centralized top-tier governance linking all 12 hostel departments with live telemetry & RBAC boundaries",
        ("1. Hostel Owner Executive Command", "owner • Rajesh Sharma", AMBER, SOFT_AMBER, "owner_command.png", [
            "• Role & Needs: Main Admin needing 100% cash clarity, P&L margin & capex approvals.",
            "• Live KPIs: ₹602,800 Revenue, ₹187,900 Expenses (8 Heads), ₹414,900 Net Profit (68.8%).",
            "• VoC->CTQ: Real-time reconciliation + mandatory >₹2,500 maint & >₹5,000 PO gates.",
            "• Controls: 26 Routes, 12-Dept Hub, User Mgmt, Critical Visitor Escalations.",
        ]),
        ("2. Chief Warden Central Control Centre", "karan • Chief Warden", PRIMARY, SOFT_BLUE, "warden_hub.png", [
            "• Role & Needs: Daily hostel operations control uniting 11 desks in one UI.",
            "• Live KPIs: 32.3% Occupancy (10/31 Beds), 7 Inside, 1 Outside, 3 Curfew Alerts.",
            "• VoC->CTQ: Poka-Yoke bed lock + leave-to-gatepass sync + Complaint->WO triage.",
            "• RBAC Guard: Confidential HR payroll masked; cannot alter bank ledger.",
        ]),
    ); sn += 1

    add_dashboard_pair_slide(
        prs, blank, sn,
        "ALL 12 DASHBOARDS SHOWCASE (2/6) • RESIDENT & FAMILY PORTALS",
        "Dashboard Showcase 3 & 4: Resident Student & Parent Transparency Portals",
        "Empowering students and parents with self-service bed/fee transparency, gatepass feeds, and 1-5 star feedback",
        ("3. Resident Student Portal", "STU005 • Harshit Dobal", TEAL, SOFT_TEAL, "student_portal.png", [
            "• Role & Needs: Resident needing confirmed bed, clear dues, fast repairs & mess menu.",
            "• Live KPIs: Room 106 Bed #2 (Floor 2), ₹150 Due (₹75,100 paid), 13 logged tickets.",
            "• VoC->CTQ: Sub-24h Grievance Desk, 7-day mess menu & 1-5 star rating loop (4.5/5).",
            "• Isolation: Strictly scoped to own profile, room & fee receipts.",
        ]),
        ("4. Parent & Guardian Transparency Hub", "parent • Bhupal Singh", GREEN, SOFT_GREEN, "parent_portal.png", [
            "• Role & Needs: Family assurance on ward's physical safety, attendance & fee status.",
            "• Live KPIs: Ward STU005 'In Campus', 100% Verified (12 check-ins), ₹150 fee due.",
            "• VoC->CTQ: Mandatory 10-digit SOS phone + Home Leave Consent & biometric gate log.",
            "• Controls: Direct Warden Helpline (Karan Das) & instant safety alert notifications.",
        ]),
    ); sn += 1

    add_dashboard_pair_slide(
        prs, blank, sn,
        "ALL 12 DASHBOARDS SHOWCASE (3/6) • FINANCE & CAMPUS SECURITY",
        "Dashboard Showcase 5 & 6: Accountant Cashier Desk & Main Gate Security",
        "Eliminating fee ledger variance and securing campus perimeter with biometric outpass & curfew tracking",
        ("5. Accountant Financial Cashier Desk", "accountant • Ramesh Verma", PRIMARY, SOFT_BLUE, "accountant_desk.png", [
            "• Role & Needs: Zero till variance, sequential receipts & instant defaulter lookup.",
            "• Live KPIs: ₹715,450 Assessed, ₹602,800 Collected (84.3%), ₹112,650 Pending (10 students).",
            "• VoC->CTQ: Express Collect Fee modal (UPI/Cash/Bank/Card) + INV-0083 tracking.",
            "• Exports: 1-click CSV statutory financial ledger export.",
        ]),
        ("6. Main Gate Security Command Desk", "guard • Ram Singh", RED, SOFT_RED, "security_desk.png", [
            "• Role & Needs: Instant gate check-in/out scanning & automated night curfew control.",
            "• Live KPIs: 10 In Campus, 0 Outside, 2 Active Visitors, Night Curfew (9 PM–6 AM).",
            "• VoC->CTQ: Express Biometric/Outpass Scanner alerts parents immediately on entry/exit.",
            "• Controls: Outside Watchlist, Visitor/Delivery Log & Handover SOS.",
        ]),
    ); sn += 1

    add_dashboard_pair_slide(
        prs, blank, sn,
        "ALL 12 DASHBOARDS SHOWCASE (4/6) • DINING & FRONT DESK RECEPTION",
        "Dashboard Showcase 7 & 8: Mess & Dining Command Desk & Front Desk Reception",
        "Aligning kitchen headcounts & pantry stock with resident dietary needs and admissions enquiry intake",
        ("7. Mess & Dining Command Desk", "mess • Suresh Rawat", AMBER, SOFT_AMBER, "mess_menu.png", [
            "• Role & Needs: Accurate expected diner counts, 7-day meal schedule & pantry stock.",
            "• Live KPIs: 10 Expected Diners, Dinner active, 9 Pantry Items, 4.4/5.0 Mess Rating.",
            "• VoC->CTQ: 1-click Broadcast Menu Notice + Special Fasting/Medical diet tracking.",
            "• Controls: 7-Day Menu Planner, Dining Reviews & Kitchen Staff Shifts.",
        ]),
        ("8. Front Desk & Reception Desk", "receptionist • Pooja Negi", TEAL, SOFT_TEAL, "receptionist_desk.png", [
            "• Role & Needs: Structured admission enquiry pipeline, visitor scheduling & parcels.",
            "• Live KPIs: 6 Total Leads logged (#1–#6), Courier & Parcel Desk, Live Room Check.",
            "• VoC->CTQ: Captures prospective student KYC before routing admissions to Warden.",
            "• Controls: Enquiries, Visitor Appointments, Room Availability & Emergency Dir.",
        ]),
    ); sn += 1

    add_dashboard_pair_slide(
        prs, blank, sn,
        "ALL 12 DASHBOARDS SHOWCASE (5/6) • FACILITY MAINTENANCE & HOUSEKEEPING",
        "Dashboard Showcase 9 & 10: Maintenance Technical Desk & Housekeeping Command",
        "Driving sub-24h repair SLAs and automated post-allocation room sanitation inspections",
        ("9. Maintenance & Technical Desk", "maint_supervisor • Anil Bisht", NAVY, SOFT_BLUE, "maintenance_desk.png", [
            "• Role & Needs: Tracked facility work orders, technician dispatch & repair cost control.",
            "• Live KPIs: 16 Work Orders (10 Active, 5 Fixed), 4/4 Technicians Ready, ₹3,200 Cost.",
            "• VoC->CTQ: Ticket-to-WO conversion + preventive asset schedules + >₹2.5k Owner gate.",
            "• Controls: Active WOs (TKT-CMP-33), Technician Roster & Cost Analysis.",
        ]),
        ("10. Housekeeping & Hygiene Command", "housekeeping • Geeta Devi", GREEN, SOFT_GREEN, "housekeeping_desk.png", [
            "• Role & Needs: Daily sanitation rosters, common-area checklists & turnover alerts.",
            "• Live KPIs: 28 Scheduled Tasks (3 Done, 25 Queue), 4.7/5.0 Hygiene Rating, 0 Open.",
            "• VoC->CTQ: Auto-scheduled room readiness tasks triggered on every student allocation.",
            "• Controls: Daily Cleaning Roster, Verify Cleaned workflow & Inspection Scorecard.",
        ]),
    ); sn += 1

    add_dashboard_pair_slide(
        prs, blank, sn,
        "ALL 12 DASHBOARDS SHOWCASE (6/6) • HR WORKFORCE & CENTRAL INVENTORY",
        "Dashboard Showcase 11 & 12: HR Workforce Command & Central Store Inventory",
        "Ensuring 24/7 hostel shift coverage with protected payroll alongside safety-stock store procurement",
        ("11. HR & Workforce Command", "hr_manager • Vikram Sethi", PURPLE, SOFT_BLUE, "hr_desk.png", [
            "• Role & Needs: Unified directory of 17 hostel staff, shift coverage & payroll ledger.",
            "• Live KPIs: 17 Staff, 16 Active Today, ₹134,000 Payroll Commit, 4.6/5.0 Performance.",
            "• VoC->CTQ: Tracks Medical Officer, Guard & Tech shifts with confidential salary RBAC.",
            "• RBAC Guard: Monthly salaries masked from Warden view ('Confidential').",
        ]),
        ("12. Central Store & Inventory Desk", "inventory • Manish Rawat", PRIMARY, SOFT_TEAL, "inventory_desk.png", [
            "• Role & Needs: Track general & safety stock, vendor directory & gated PO procurement.",
            "• Live KPIs: 7 SKUs (₹111,640 Stock Value), 0 Low-Stock Alerts, 17 POs, 4 Vendors.",
            "• VoC->CTQ: Monitors ABC Fire Extinguishers & Disinfectants + >₹5,000 Owner PO gate.",
            "• Controls: SKU Issuance, Vendor Directory & Low-Stock Reorder Desk.",
        ]),
    ); sn += 1

    # =========================================================================
    # SLIDE 24: MAIN SYSTEM WORKFLOW & CROSS-DEPARTMENT PIPELINES
    # =========================================================================
    s24 = prs.slides.add_slide(blank)
    add_header(s24, "Main System Workflow: Student Lifecycle & Cross-Department Gates",
               "Five-stage operational lifecycle connected to 8 cross-department ERP workflows (A–H) and automated notifications",
               "REVIEW 2 • OPERATIONAL WORKFLOWS", sn); sn += 1
    stages = [
        ("STAGE 1", "Reception &\nStudent KYC", ["• Lead in Reception", "• 10-digit phone check", "• Parent SOS logged", "• Admitted to Warden"], PRIMARY),
        ("STAGE 2", "Poka-Yoke\nBed & Hygiene", ["• Select room & bed #", "• Capacity hard-lock", "• Duplicate blocked", "• Housekeeping alerted"], TEAL),
        ("STAGE 3", "Accountant\nFee & Receipts", ["• Invoice assessed", "• UPI/Cash/Card split", "• Instant receipt #", "• Owner P&L updated"], GREEN),
        ("STAGE 4", "Warden Leave\n& QR Gatepass", ["• Parent consent verify", "• Warden approval", "• QR Gatepass auto-sent", "• Guard scan & curfew"], AMBER),
        ("STAGE 5", "Grievance SLA\n& TQM Loop", ["• Ticket -> Work Order", "• >₹2.5k Owner Gate", "• Sub-24h resolved", "• 4.5/5.0 scorecard"], PURPLE),
    ]
    stx = 0.5
    for snum, stit, slines, scol in stages:
        add_card(s24, stx, 1.28, 2.34, 3.00, fill=WHITE, border_color=BORDER)
        add_card(s24, stx, 1.28, 2.34, 0.72, fill=scol, border_color=None, radius=False)
        add_text_lines(s24, stx + 0.08, 1.33, 2.18, 0.62, [(snum, True, 8.5, RGBColor(226, 232, 240)), (stit, True, 10.2, WHITE)])
        add_text_lines(s24, stx + 0.12, 2.10, 2.10, 2.08, slines, default_size=9.1, line_spacing=1.25)
        stx += 2.50

    add_card(s24, 0.5, 4.46, 12.333, 2.54, fill=WHITE, border_color=NAVY)
    add_text_lines(s24, 0.7, 4.56, 11.9, 2.34, [
        ("ARCHITECTURAL EXECUTION PIPELINE & CROSS-DEPARTMENT WORKFLOWS (A TO H)", True, 10.8, NAVY),
        ("UI Event -> Session Token Check -> require_role() RBAC -> Business Assertions -> Atomic SQLite Commit -> Audit Log & Alerts", True, 9.5, PRIMARY),
        ("• Workflow A & E (Maintenance Gate): Complaint converts to Work Order; cost > ₹2,500 inserts approval_history & alerts Owner.", False, 9.2, TEXT_DARK),
        ("• Workflow B (Leave -> Security): Warden leave approval (with parent consent) auto-issues qr_gate_passes token to Security Guard.", False, 9.2, TEXT_DARK),
        ("• Workflow C (Allocation -> Hygiene): Room allocation triggers workflow_on_room_allocated alerting Housekeeping Manager.", False, 9.2, TEXT_DARK),
        ("• Workflow D, F, G & H (Procurement, Directives & HR): POs > ₹5,000 require Owner sign-off; Warden dispatches Mess/Hygiene tasks; Payroll stays masked.", False, 9.2, TEXT_DARK),
    ])

    # =========================================================================
    # SLIDE 25: TQM ANALYTICS: PARETO & FISHBONE
    # =========================================================================
    s25 = prs.slides.add_slide(blank)
    add_header(s25, "TQM Quality Analytics: Pareto (80/20) & Fishbone Analysis",
               "Data-driven quality diagnostics generated directly from live SQLite complaint telemetry (n=20)",
               "REVIEW 2 • TQM DIAGNOSTICS", sn); sn += 1
    add_card(s25, 0.5, 1.28, 6.05, 4.85, fill=WHITE, border_color=BORDER)
    p_img = CHARTS_DIR / "pareto_complaints.png"
    if p_img.exists():
        s25.shapes.add_picture(str(p_img), Inches(0.58), Inches(1.48), width=Inches(5.88))

    add_card(s25, 6.75, 1.28, 6.08, 4.85, fill=WHITE, border_color=BORDER)
    f_img = CHARTS_DIR / "ishikawa_fishbone.png"
    if f_img.exists():
        s25.shapes.add_picture(str(f_img), Inches(6.82), Inches(1.58), width=Inches(5.94))
    add_banner_note(s25, 6.30, "KEY TQM INSIGHT: Plumbing (60%) + Electrical (15%) = 75% of complaints; resolving top 2 vital causes sustains 4.5/5.0 student satisfaction.", bg=PRIMARY)

    # =========================================================================
    # SLIDE 26: TQM GOVERNANCE: FMEA & DEMING PDCA
    # =========================================================================
    s26 = prs.slides.add_slide(blank)
    add_header(s26, "TQM Quality Governance: FMEA Risk Matrix & Deming PDCA",
               "Proactive Failure Mode & Effects Analysis paired with closed-loop Deming PDCA quality management",
               "REVIEW 2 • FMEA & PDCA GOVERNANCE", sn); sn += 1
    add_table(s26, 0.5, 1.28, 6.65, 2.65,
              ["Potential Failure Mode", "S", "O", "D", "RPN", "Corrective Poka-Yoke & Action"],
              [
                  ["Fee Arrears Leakage", "8", "4", "3", "96 -> 8", "Auto invoice, UPI split & Accountant ledger"],
                  ["Untracked Late Curfew", "7", "4", "2", "56 -> 10", "QR gatepass + Security curfew watchlist alert"],
                  ["Unresolved Maint. Hazard", "10", "2", "2", "40 -> 10", "Sub-24h Work Order SLA + >₹2.5k Owner gate"],
                  ["Room Bed Over-Allocation", "9", "2", "2", "36 -> 4", "SQLite capacity lock + Housekeeping turnover"],
              ],
              col_widths=[1.95, 0.42, 0.42, 0.42, 0.85, 2.59], font_size=8.4)
    add_card(s26, 0.5, 4.08, 6.65, 2.88, fill=WHITE, border_color=TEAL)
    add_text_lines(s26, 0.66, 4.18, 6.3, 2.7, [
        ("DEMING PDCA CONTINUOUS IMPROVEMENT CYCLE", True, 10.5, TEAL),
        ("• PLAN: Identify plumbing (60%) bottlenecks & overdue dues from live telemetry.", False, 9.2, TEXT_DARK),
        ("• DO: Enforce Poka-Yoke locks, 11-Dept Warden Control & automated Work Orders.", False, 9.2, TEXT_DARK),
        ("• CHECK: Audit 68.8% net margin, 4.5/5.0 student, 4.4/5.0 mess & 4.7/5.0 hygiene scores.", False, 9.2, TEXT_DARK),
        ("• ACT: Standardize sub-24h SLAs, >₹2.5k/>₹5k gates & preventive maintenance.", False, 9.2, TEXT_DARK),
    ])

    add_card(s26, 7.32, 1.28, 5.51, 5.68, fill=WHITE, border_color=BORDER)
    fmea_chart = CHARTS_DIR / "fmea_rpn_chart.png"
    if fmea_chart.exists():
        s26.shapes.add_picture(str(fmea_chart), Inches(7.42), Inches(1.45), width=Inches(5.31))
    add_card(s26, 7.45, 4.45, 5.25, 2.35, fill=SOFT_GREEN, border_color=GREEN)
    add_text_lines(s26, 7.60, 4.58, 4.95, 2.1, [
        ("QUANTIFIED RISK REDUCTION IMPACT", True, 10.5, GREEN),
        ("• Fee Leakage Risk Reduced by 91.7% (RPN 96 -> 8)", True, 9.4, NAVY),
        ("• Bed Over-Allocation Reduced by 88.9% (RPN 36 -> 4)", True, 9.4, NAVY),
        ("• Curfew Blindspot Reduced by 82.1% (RPN 56 -> 10)", True, 9.4, NAVY),
        ("• Closed-loop student, mess & hygiene ratings dynamically update Executive Scorecards.", False, 8.9, TEXT_DARK),
    ])

    # =========================================================================
    # SLIDE 27: APPLICATION SETUP, 151/151 PYTEST & ALL 12 TEST PERSONAS
    # =========================================================================
    s27 = prs.slides.add_slide(blank)
    add_header(s27, "Working Application Setup, 151/151 Pytest Proof & All 12 Test Personas",
               "Reproducible commands, complete automated test suite validation, standalone EXE packaging & verified login accounts",
               "REVIEW 2 • VERIFICATION & CREDENTIALS", sn); sn += 1
    add_card(s27, 0.5, 1.28, 4.85, 5.72, fill=WHITE, border_color=BORDER)
    add_text_lines(s27, 0.68, 1.38, 4.5, 5.5, [
        ("EXECUTION & QUALITY PROOF", True, 11, NAVY),
        ("1. Automated Pytest Suite:", True, 9.8, PRIMARY),
        ("   python -m pytest tests/ -q", True, 9.0, TEAL),
        ("   151 passed in 63.45s (100%)", True, 9.4, GREEN),
        ("2. Desktop & EXE Launch:", True, 9.8, PRIMARY),
        ("   python main.py / run_desktop.bat", False, 8.9, TEXT_DARK),
        ("   dist/HostelERP/HostelERP.exe (20.05 MB)", True, 8.9, TEXT_DARK),
        ("   HostelERP.exe --verify -> 12/12 OK", True, 8.9, TEAL),
        ("3. DB Integrity & Packaging:", True, 9.8, PRIMARY),
        ("   70 SQLite tables | WAL mode", False, 8.9, TEXT_DARK),
        ("   PRAGMA integrity_check: ok", False, 8.9, TEXT_DARK),
        ("   HostelERP_v2.0.0_Windows_x64.zip", False, 8.9, TEXT_DARK),
    ])
    add_table(s27, 5.50, 1.28, 7.333, 5.72,
              ["Role", "Username", "Password", "Live Evaluated Persona & Dashboard"],
              [
                  ["Owner", "owner", "owner123", "Rajesh Sharma — Executive P&L & Approvals"],
                  ["Chief Warden", "karan", "admin123", "Karan Das — 11-Dept Control Centre"],
                  ["Student", "STU005 / STU006", "student123 / password123", "Harshit (Rm 106 #2) / Karan (Rm 101 #2)"],
                  ["Accountant", "accountant", "accountant123", "Ramesh Verma — ₹715.4k Cashier Desk"],
                  ["Parent", "parent", "parent123", "Bhupal Singh Dobal — Ward STU005 Safety"],
                  ["Security Guard", "guard", "guard123", "Ram Singh — Gate Scanner & Curfew"],
                  ["Mess Manager", "mess", "mess123", "Suresh Rawat — 7-Day Menu & Pantry"],
                  ["Receptionist", "receptionist", "receptionist123", "Pooja Negi — 6 Leads & Parcel Desk"],
                  ["Maintenance", "maint_supervisor", "maint123", "Anil Bisht — 16 WOs & 4 Technicians"],
                  ["Housekeeping", "housekeeping", "housekeeping123", "Geeta Devi — 28 Tasks & 4.7/5 Hygiene"],
                  ["HR Manager", "hr_manager", "hr_manager123", "Vikram Sethi — 17 Staff & ₹134k Payroll"],
                  ["Inventory Mgr", "inventory", "inventory123", "Manish Rawat — 7 SKUs & 17 POs"],
              ],
              col_widths=[1.25, 1.45, 1.35, 3.283], font_size=7.9)

    # =========================================================================
    # SLIDE 28: DEMO 1 — STUDENT DIRECTORY & BED ALLOCATION
    # =========================================================================
    s28 = prs.slides.add_slide(blank)
    add_header(s28, "Demonstration 1: Student Directory & Poka-Yoke Bed Allocation",
               "Phases 1 to 3: Resident KYC verification, exact bed slot tracking & semester fee ledger synchronization",
               "LIVE DEMONSTRATION • PHASES 1 TO 3", sn); sn += 1
    px = 0.5
    for pt, pd in [
        ("Phase 1: Student KYC Master", "Validates 10-digit student mobile, mandatory parent SOS contact & address."),
        ("Phase 2: Poka-Yoke Bed Lock", "Shows Room 106 Bed #2, Room 101 Bed #2; blocks duplicate allocations."),
        ("Phase 3: Fee & Hygiene Sync", "Links admissions directly to Accountant invoicing & Housekeeping turnover."),
    ]:
        add_card(s28, px, 1.26, 3.98, 1.18, fill=WHITE, border_color=BORDER)
        add_text_lines(s28, px + 0.12, 1.32, 3.74, 1.05, [(pt, True, 10.0, PRIMARY), (pd, False, 8.9, TEXT_DARK)])
        px += 4.175
    add_card(s28, 0.5, 2.56, 8.75, 4.46, fill=WHITE, border_color=PRIMARY)
    sd_img = SCREENSHOTS_DIR / "student_directory.png"
    if sd_img.exists():
        s28.shapes.add_picture(str(sd_img), Inches(0.58), Inches(2.64), width=Inches(8.58))
    add_card(s28, 9.42, 2.56, 3.41, 4.46, fill=SOFT_BLUE, border_color=PRIMARY)
    add_text_lines(s28, 9.56, 2.70, 3.12, 4.2, [
        ("PRODUCED SCREEN PROOF", True, 10.5, NAVY),
        ("✔ 10 Active Enrolled Residents:", True, 9.2, TEAL),
        ("  STU005 HARSHIT (Room 106 Bed #2), STU006 Karan Das (Room 101 Bed #2), STU007 Nitin Rawat (Room 102 Bed #3).", False, 8.7, TEXT_DARK),
        ("✔ Instant Search & Actions:", True, 9.2, TEAL),
        ("  Filter by name, ID or course + 1-click Profile, Password Reset, Bed Swap & Archive.", False, 8.7, TEXT_DARK),
    ])

    # =========================================================================
    # SLIDE 29: DEMO 2 — EXECUTIVE FINANCIAL COMMAND CENTER
    # =========================================================================
    s29 = prs.slides.add_slide(blank)
    add_header(s29, "Demonstration 2: Owner Executive Financial Command Center",
               "Phases 4 to 6: Live collections (₹602.8k), 8-head expenditure ledger (₹187.9k), net profit (₹414.9k) & escalations",
               "LIVE DEMONSTRATION • PHASES 4 TO 6", sn); sn += 1
    px = 0.5
    for pt, pd in [
        ("Phase 4: Revenue Telemetry", "₹602,800 collected out of ₹715,450 invoiced; ₹112,650 dues monitored."),
        ("Phase 5: 8-Head Expense Ledger", "Mess (₹65k), Salaries (₹45k), Electricity/Water (₹32.4k), Maint (₹36.7k)."),
        ("Phase 6: Profit & Escalations", "₹414,900 net profit (68.8% margin) + live unlogged visitor alerts."),
    ]:
        add_card(s29, px, 1.26, 3.98, 1.18, fill=WHITE, border_color=BORDER)
        add_text_lines(s29, px + 0.12, 1.32, 3.74, 1.05, [(pt, True, 10.0, AMBER), (pd, False, 8.9, TEXT_DARK)])
        px += 4.175
    add_card(s29, 0.5, 2.56, 8.75, 4.46, fill=WHITE, border_color=AMBER)
    ow_img = SCREENSHOTS_DIR / "owner_command.png"
    if ow_img.exists():
        s29.shapes.add_picture(str(ow_img), Inches(0.58), Inches(2.64), width=Inches(8.58))
    add_card(s29, 9.42, 2.56, 3.41, 4.46, fill=SOFT_AMBER, border_color=AMBER)
    fin_chart = CHARTS_DIR / "financial_overview_chart.png"
    if fin_chart.exists():
        s29.shapes.add_picture(str(fin_chart), Inches(9.50), Inches(2.66), width=Inches(3.25))
    add_text_lines(s29, 9.54, 4.24, 3.15, 2.6, [
        ("LIVE P&L BREAKDOWN", True, 10, NAVY),
        ("✔ Collected Revenue: ₹602,800", True, 9.1, GREEN),
        ("✔ Operating Expenses: ₹187,900", True, 9.1, AMBER),
        ("✔ Net Operating Profit: ₹414,900", True, 9.1, PRIMARY),
        ("✔ Margin: 68.8% | Beds: 10/31", True, 9.1, TEAL),
        ("✔ Live visitor bottlenecks flagged at top.", False, 8.7, TEXT_DARK),
    ])

    # =========================================================================
    # SLIDE 30: DEMO 3 — MESS MENU & GRIEVANCE SLA DESK
    # =========================================================================
    s30 = prs.slides.add_slide(blank)
    add_header(s30, "Demonstration 3: Mess & Dining Command Desk + Grievance SLA",
               "Phases 7 to 9: Live diner headcounts, 7-day menu planner, pantry inventory & closed-loop quality ratings",
               "LIVE DEMONSTRATION • PHASES 7 TO 9", sn); sn += 1
    px = 0.5
    for pt, pd in [
        ("Phase 7: Daily & 7-Day Kitchen", "10 Expected Diners, Dinner active (08:00-09:45 PM), 4 daily meal slots."),
        ("Phase 8: Pantry & Diet Control", "9 Pantry SKUs tracked with zero stockouts + special fasting/medical diets."),
        ("Phase 9: Quality Scorecards", "4.4/5.0 Mess Rating & 4.5/5.0 Student Satisfaction synced to Owner."),
    ]:
        add_card(s30, px, 1.26, 3.98, 1.18, fill=WHITE, border_color=BORDER)
        add_text_lines(s30, px + 0.12, 1.32, 3.74, 1.05, [(pt, True, 10.0, TEAL), (pd, False, 8.9, TEXT_DARK)])
        px += 4.175
    add_card(s30, 0.5, 2.56, 8.75, 4.46, fill=WHITE, border_color=TEAL)
    mm_img = SCREENSHOTS_DIR / "mess_menu.png"
    if mm_img.exists():
        s30.shapes.add_picture(str(mm_img), Inches(0.58), Inches(2.64), width=Inches(8.58))
    add_card(s30, 9.42, 2.56, 3.41, 4.46, fill=SOFT_TEAL, border_color=TEAL)
    add_text_lines(s30, 9.56, 2.70, 3.12, 4.2, [
        ("PRODUCED SCREEN PROOF", True, 10.5, NAVY),
        ("✔ Kitchen Service Verified:", True, 9.2, TEAL),
        ("  Shift chefs active, filtered water verified & Target 10 Diners across meals.", False, 8.7, TEXT_DARK),
        ("✔ Broadcast Menu Notices:", True, 9.2, TEAL),
        ("  Instant 1-click dietary notifications pushed to Student & Parent dashboards.", False, 8.7, TEXT_DARK),
    ])

    # =========================================================================
    # SLIDE 31: THANK YOU & DELIVERABLE SUMMARY
    # =========================================================================
    s31 = prs.slides.add_slide(blank)
    add_bg(s31, NAVY)
    acc2 = s31.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.22), Inches(7.5))
    acc2.fill.solid()
    acc2.fill.fore_color.rgb = AMBER
    acc2.line.fill.background()

    add_card(s31, 0.8, 0.75, 11.733, 6.0, fill=WHITE, border_color=AMBER, radius=True)
    add_text_lines(s31, 1.2, 1.00, 10.9, 1.2, [
        ("Thank You!", True, 36, NAVY),
        ("TQM Hostel Management Enterprise  •  Complete 12-Role Desktop ERP", True, 17, TEAL),
    ])
    add_card(s31, 1.2, 2.35, 10.9, 3.1, fill=SOFT_BLUE, border_color=BORDER)
    add_text_lines(s31, 1.45, 2.48, 10.4, 2.85, [
        ("PROJECT DELIVERABLE SUMMARY & ACADEMIC ALIGNMENT", True, 11.2, AMBER),
        ("✔ Review 1 Setup & SRS: IEEE 830 specs, 15-Stakeholder Mendelow Grid, Complete 12-Role VoC->CTQ, SIPOC, ER & DFD.", True, 9.8, NAVY),
        ("✔ Review 2 CRUD & 12 Dashboards: Live Flet/Flutter Skia 120 FPS app with all 12 Role Dashboards & 70 SQLite WAL tables.", True, 9.8, NAVY),
        ("✔ Cross-Dept ERP Controls: Owner Command, Warden 11-Dept Hub, >₹2,500/>₹5,000 approval gates & payroll masking.", True, 9.8, NAVY),
        ("✔ TQM Quality Tooling: Pareto 80/20 (60% Plumbing), Ishikawa 5M Fishbone, FMEA Risk Reduction & Deming PDCA.", True, 9.8, NAVY),
        ("✔ Verified Proof: 151/151 pytest cases passing in 63.45s + Standalone Windows x64 HostelERP.exe (20.05 MB).", True, 9.8, GREEN),
    ], line_spacing=1.24)
    add_text_lines(s31, 1.2, 5.70, 10.9, 0.85, [
        ("Presenter:  Karan Das  •  Department of Computer Applications, Amrapali University, Haldwani, Uttarakhand", True, 12.2, PRIMARY),
        ("Live Database Footprint:  70 SQLite Tables | 12 Roles | 27 Users | ₹602,800 Revenue | ₹414,900 Net Profit (68.8% Margin)", False, 10.2, TEXT_MUTED),
    ])

    OUT_PPTX_COMPLETE = BASE_DIR / "TQM_Hostel_Management_Enterprise_Presentation_Complete.pptx"
    prs.save(str(OUT_PPTX_COMPLETE))
    print(f"[SUCCESS] Generated MAXIMIZED Presentation: {OUT_PPTX_COMPLETE} ({len(prs.slides)} slides)")
    try:
        prs.save(str(OUT_PPTX))
        print(f"[SUCCESS] Also updated: {OUT_PPTX}")
    except PermissionError:
        print(f"[INFO] {OUT_PPTX.name} is currently open in PowerPoint; use {OUT_PPTX_COMPLETE.name}!")


if __name__ == "__main__":
    build_presentation()
