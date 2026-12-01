"""
Generate College-Level Academic Presentation (PPTX) for Hostel Management System.
30 Widescreen (16:9) slides covering architecture, all 12 roles, database, testing, and deployment.
"""

import os
import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_PPTX = os.path.join(BASE_DIR, "Hostel_Management_System_Presentation.pptx")
DIAGRAMS_DIR = os.path.join(BASE_DIR, "assets", "diagrams")

# Color Palette
COLOR_PRIMARY = RGBColor(30, 62, 98)       # Deep Navy Blue #1E3E62
COLOR_SECONDARY = RGBColor(0, 106, 103)   # Deep Teal #006A67
COLOR_ACCENT = RGBColor(217, 119, 6)      # Amber/Gold #D97706
COLOR_BG_LIGHT = RGBColor(248, 250, 252)  # Light Slate Background #F8FAFC
COLOR_TEXT_DARK = RGBColor(30, 41, 59)    # Dark Charcoal #1E293B
COLOR_TEXT_MUTED = RGBColor(100, 116, 139)# Muted Gray #64748B
COLOR_WHITE = RGBColor(255, 255, 255)
COLOR_CARD_BORDER = RGBColor(226, 232, 240)
COLOR_SUCCESS = RGBColor(16, 185, 129)

def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6] # completely blank layout

    def add_header(slide, title_text, category_text="HOSTEL MANAGEMENT SYSTEM - ACADEMIC PROJECT PRESENTATION"):
        # Top banner background
        top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.15))
        top_bar.fill.solid()
        top_bar.fill.fore_color.rgb = COLOR_PRIMARY
        top_bar.line.fill.background()

        # Gold accent line below header
        accent_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.15), Inches(13.333), Inches(0.06))
        accent_bar.fill.solid()
        accent_bar.fill.fore_color.rgb = COLOR_ACCENT
        accent_bar.line.fill.background()

        # Category/Tracker text
        cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.12), Inches(11.7), Inches(0.3))
        cat_tf = cat_box.text_frame
        cat_tf.word_wrap = True
        cat_p = cat_tf.paragraphs[0]
        cat_p.text = category_text.upper()
        cat_p.font.size = Pt(9.5)
        cat_p.font.bold = True
        cat_p.font.color.rgb = COLOR_ACCENT

        # Title text
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.38), Inches(11.7), Inches(0.65))
        title_tf = title_box.text_frame
        title_tf.word_wrap = True
        title_p = title_tf.paragraphs[0]
        title_p.text = title_text
        title_p.font.size = Pt(22)
        title_p.font.bold = True
        title_p.font.color.rgb = COLOR_WHITE

        # Footer
        footer_box = slide.shapes.add_textbox(Inches(0.8), Inches(7.1), Inches(11.7), Inches(0.3))
        ft_tf = footer_box.text_frame
        ft_p = ft_tf.paragraphs[0]
        ft_p.text = "Hostel Management System (12-Role Desktop ERP) | Department of Computer Science & Engineering | Academic Year 2025-26"
        ft_p.font.size = Pt(9)
        ft_p.font.color.rgb = COLOR_TEXT_MUTED

    # -------------------------------------------------------------
    # SLIDE 1: TITLE SLIDE
    # -------------------------------------------------------------
    slide1 = prs.slides.add_slide(blank_layout)
    bg1 = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = COLOR_PRIMARY
    bg1.line.fill.background()

    # Center card
    card1 = slide1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(1.0), Inches(10.933), Inches(5.5))
    card1.fill.solid()
    card1.fill.fore_color.rgb = COLOR_WHITE
    card1.line.color.rgb = COLOR_ACCENT
    card1.line.width = Pt(2)

    # Title inside card
    tbox = slide1.shapes.add_textbox(Inches(1.6), Inches(1.3), Inches(10.133), Inches(2.2))
    ttf = tbox.text_frame
    ttf.word_wrap = True
    tp1 = ttf.paragraphs[0]
    tp1.text = "HOSTEL MANAGEMENT SYSTEM"
    tp1.alignment = PP_ALIGN.CENTER
    tp1.font.size = Pt(34)
    tp1.font.bold = True
    tp1.font.color.rgb = COLOR_PRIMARY

    tp2 = ttf.add_paragraph()
    tp2.text = "A Complete Multi-Role Desktop Enterprise Resource Planning (ERP) System"
    tp2.alignment = PP_ALIGN.CENTER
    tp2.font.size = Pt(17)
    tp2.font.bold = True
    tp2.font.color.rgb = COLOR_SECONDARY

    tp3 = ttf.add_paragraph()
    tp3.text = "Built with Python 3.13, Flet 1.0.5 Desktop Canvas Engine & SQLite 3 (WAL Mode)"
    tp3.alignment = PP_ALIGN.CENTER
    tp3.font.size = Pt(13)
    tp3.font.color.rgb = COLOR_TEXT_MUTED

    # Metadata columns inside card
    col1 = slide1.shapes.add_textbox(Inches(1.8), Inches(3.7), Inches(4.5), Inches(2.4))
    ctf1 = col1.text_frame
    ctf1.word_wrap = True
    cp1 = ctf1.paragraphs[0]
    cp1.text = "PROJECT METRICS & HIGHLIGHTS"
    cp1.font.size = Pt(13)
    cp1.font.bold = True
    cp1.font.color.rgb = COLOR_PRIMARY

    highlights = [
        "• 12 Fully Isolated Role-Based Dashboards",
        "• 47 Relational SQLite Tables with Foreign Keys",
        "• 126 Automated Unit & Integration Tests (100% Passing)",
        "• 104 Interactive UI Views & Master-Detail Panels",
        "• Standalone Windows x64 Distribution (No Python Req.)"
    ]
    for h in highlights:
        p = ctf1.add_paragraph()
        p.text = h
        p.font.size = Pt(11)
        p.font.color.rgb = COLOR_TEXT_DARK

    col2 = slide1.shapes.add_textbox(Inches(6.8), Inches(3.7), Inches(4.9), Inches(2.4))
    ctf2 = col2.text_frame
    ctf2.word_wrap = True
    cp2 = ctf2.paragraphs[0]
    cp2.text = "ACADEMIC INFORMATION"
    cp2.font.size = Pt(13)
    cp2.font.bold = True
    cp2.font.color.rgb = COLOR_PRIMARY

    acad_info = [
        "Degree: Bachelor of Technology (B.Tech)",
        "Department: Computer Science & Engineering",
        "Subject: Major Capstone Project Examination",
        "Academic Year: 2025 - 2026",
        "Architecture: 3-Tier Native Client-Database Desktop ERP"
    ]
    for a in acad_info:
        p = ctf2.add_paragraph()
        p.text = a
        p.font.size = Pt(11)
        p.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 2: PROJECT OVERVIEW & PROBLEM STATEMENT
    # -------------------------------------------------------------
    slide2 = prs.slides.add_slide(blank_layout)
    add_header(slide2, "Project Overview & Problem Statement", "1. INTRODUCTION & MOTIVATION")

    # Card 1: Problem Statement
    c1 = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(5.6), Inches(5.2))
    c1.fill.solid()
    c1.fill.fore_color.rgb = COLOR_WHITE
    c1.line.color.rgb = COLOR_CARD_BORDER
    c1_tf = c1.text_frame
    c1_tf.word_wrap = True
    p = c1_tf.paragraphs[0]
    p.text = "THE PROBLEM IN CONVENTIONAL HOSTELS"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY

    problems = [
        ("Disjointed Paper Logbooks: ", "Gate entries, visitor records, and asset issuances rely on vulnerable physical registers."),
        ("Reconciliation Inefficiencies: ", "Manual fee collection and mess bill accounting require days of cross-verification."),
        ("Lack of Cross-Department Sync: ", "Maintenance breakdowns, room vacancies, and student leaves are isolated in communication silos."),
        ("Security & Oversight Gaps: ", "Absence of real-time curfew tracking, audit trails, and multi-actor accountability."),
        ("Unsuitable Web Solutions: ", "Heavy cloud SaaS platforms impose recurring subscription costs and fail during internet blackouts.")
    ]
    for title, desc in problems:
        p = c1_tf.add_paragraph()
        p.text = "• " + title + desc
        p.font.size = Pt(10.5)
        p.font.color.rgb = COLOR_TEXT_DARK

    # Card 2: Proposed Solution
    c2 = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(1.5), Inches(5.6), Inches(5.2))
    c2.fill.solid()
    c2.fill.fore_color.rgb = COLOR_WHITE
    c2.line.color.rgb = COLOR_CARD_BORDER
    c2_tf = c2.text_frame
    c2_tf.word_wrap = True
    p = c2_tf.paragraphs[0]
    p.text = "THE PROPOSED DESKTOP ERP SOLUTION"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLOR_SECONDARY

    solutions = [
        ("Unified Local Database: ", "A single relational SQLite 3 engine operating in Write-Ahead Logging (WAL) mode for concurrency."),
        ("12 Dedicated Operational Roles: ", "Granular access tailored strictly to the organizational hierarchy without overlap."),
        ("Zero Subscription Costs: ", "100% free and open-source stack (Python, Flet, SQLite) with no paid cloud APIs."),
        ("High-Performance Desktop GUI: ", "Flutter-backed native rendering canvas delivering smooth 60 FPS transitions."),
        ("Standalone Distribution: ", "Compiled into an independent Windows x64 binary requiring zero pre-installed runtime dependencies.")
    ]
    for title, desc in solutions:
        p = c2_tf.add_paragraph()
        p.text = "• " + title + desc
        p.font.size = Pt(10.5)
        p.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 3: PROJECT OBJECTIVES & KEY DELIVERABLES
    # -------------------------------------------------------------
    slide3 = prs.slides.add_slide(blank_layout)
    add_header(slide3, "Project Objectives & Technical Scope", "2. SPECIFICATIONS & SCOPE")

    boxes_data = [
        ("Granular Role Isolation", "Implement 12 independent dashboards enforcing strict Role-Based Access Control (RBAC) preventing horizontal privilege escalation.", COLOR_PRIMARY),
        ("Automated Fee & Mess Billing", "Automate term invoice generation, payment receipts, balance tracking, and mess meal consumption accounting.", COLOR_SECONDARY),
        ("Digital Hostel Operations", "Digitize room allocation, gate visitor verification, asset issuance, maintenance tickets, and staff leave approvals.", COLOR_ACCENT),
        ("Relational Integrity", "Construct 47 normalized SQLite tables enforcing foreign key constraints, unique indexing, and automated triggers.", COLOR_PRIMARY),
        ("Auditability & Safety", "Provide immutable audit trail logging, real-time notification dispatch, and single-click database backup/restore.", COLOR_SECONDARY),
        ("Standalone Deployment", "Package the entire runtime into a standalone Windows executable with isolated local persistence.", COLOR_ACCENT)
    ]

    for i, (head, body, col) in enumerate(boxes_data):
        row = i // 3
        col_idx = i % 3
        x = Inches(0.8 + col_idx * 3.95)
        y = Inches(1.6 + row * 2.65)
        w = Inches(3.7)
        h = Inches(2.4)

        box = slide3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        box.fill.solid()
        box.fill.fore_color.rgb = COLOR_WHITE
        box.line.color.rgb = col
        box.line.width = Pt(1.5)

        btf = box.text_frame
        btf.word_wrap = True
        bp1 = btf.paragraphs[0]
        bp1.text = head
        bp1.font.size = Pt(13)
        bp1.font.bold = True
        bp1.font.color.rgb = col

        bp2 = btf.add_paragraph()
        bp2.text = body
        bp2.font.size = Pt(10.5)
        bp2.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 4: SYSTEM ARCHITECTURE
    # -------------------------------------------------------------
    slide4 = prs.slides.add_slide(blank_layout)
    add_header(slide4, "3-Tier System Architecture", "3. SYSTEM DESIGN")

    # Left: diagram
    diag_path = os.path.join(DIAGRAMS_DIR, "system_architecture.png")
    if os.path.exists(diag_path):
        slide4.shapes.add_picture(diag_path, Inches(0.8), Inches(1.5), width=Inches(6.8))

    # Right: description card
    rc = slide4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.8), Inches(1.5), Inches(4.7), Inches(5.2))
    rc.fill.solid()
    rc.fill.fore_color.rgb = COLOR_WHITE
    rc.line.color.rgb = COLOR_CARD_BORDER
    rtf = rc.text_frame
    rtf.word_wrap = True
    rp1 = rtf.paragraphs[0]
    rp1.text = "ARCHITECTURAL TIERS"
    rp1.font.size = Pt(14)
    rp1.font.bold = True
    rp1.font.color.rgb = COLOR_PRIMARY

    tiers = [
        ("Tier 1: Presentation (Flet 1.0.5)", "Flutter C++ rendering engine embedding native widgets, responsive layouts, data tables, and dynamic dialogs running locally at 60 FPS."),
        ("Tier 2: Business Logic (Python 3.13)", "11 modular services handling authentication, RBAC authorization, transaction validation, PDF receipts, and audit trail dispatch."),
        ("Tier 3: Persistence (SQLite 3 WAL)", "Local ACID-compliant relational storage with 47 normalized tables, WAL concurrency mode, and automated atomic backup engine.")
    ]
    for th, tb in tiers:
        p = rtf.add_paragraph()
        p.text = th
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = COLOR_SECONDARY
        p2 = rtf.add_paragraph()
        p2.text = tb
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 5: TECHNOLOGY STACK & JUSTIFICATION
    # -------------------------------------------------------------
    slide5 = prs.slides.add_slide(blank_layout)
    add_header(slide5, "Technology Stack & Technical Justification", "4. TECHNOLOGY SELECTION")

    techs = [
        ("Python 3.13.1", "Core Programming Language", [
            "Modern, robust standard library with high productivity",
            "Enhanced execution speed and memory management",
            "Cross-platform compatibility and extensive packaging support"
        ]),
        ("Flet Desktop 1.0.5", "UI Framework & Canvas Engine", [
            "Native Flutter desktop client rendering without HTML/CSS bloat",
            "Pythonic state management and event-driven architecture",
            "Rich Material Design 3 components, tabs, cards, and modal dialogs"
        ]),
        ("SQLite 3 (WAL)", "Embedded Database Engine", [
            "Zero-configuration, zero-administration embedded database",
            "Write-Ahead Logging (WAL) enables concurrent readers and writers",
            "ACID-compliant transactions with immediate durability on disk"
        ]),
        ("PyInstaller 6.17", "Windows Packaging Toolchain", [
            "Compiles source code and Flutter client into standalone executable",
            "Bundles runtime DLLs and assets into clean deployment folder",
            "Ensures isolated AppData execution preventing permission errors"
        ])
    ]

    for i, (tech_name, tech_sub, bullets) in enumerate(techs):
        row = i // 2
        col_idx = i % 2
        x = Inches(0.8 + col_idx * 5.95)
        y = Inches(1.6 + row * 2.65)
        w = Inches(5.7)
        h = Inches(2.4)

        box = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        box.fill.solid()
        box.fill.fore_color.rgb = COLOR_WHITE
        box.line.color.rgb = COLOR_PRIMARY
        box.line.width = Pt(1.5)

        btf = box.text_frame
        btf.word_wrap = True
        bp1 = btf.paragraphs[0]
        bp1.text = tech_name
        bp1.font.size = Pt(14)
        bp1.font.bold = True
        bp1.font.color.rgb = COLOR_PRIMARY

        bp2 = btf.add_paragraph()
        bp2.text = tech_sub
        bp2.font.size = Pt(11)
        bp2.font.bold = True
        bp2.font.color.rgb = COLOR_ACCENT

        for b in bullets:
            bp = btf.add_paragraph()
            bp.text = "• " + b
            bp.font.size = Pt(10)
            bp.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 6: 12-ROLE RBAC ACCESS CONTROL MATRIX
    # -------------------------------------------------------------
    slide6 = prs.slides.add_slide(blank_layout)
    add_header(slide6, "Role-Based Access Control (RBAC) Architecture", "5. SECURITY & ACCESS CONTROL")

    # Table of roles
    rows, cols = 13, 4
    left, top, width, height = Inches(0.8), Inches(1.5), Inches(11.733), Inches(5.3)
    table_shape = slide6.shapes.add_table(rows, cols, left, top, width, height)
    tbl = table_shape.table
    tbl.columns[0].width = Inches(0.6)
    tbl.columns[1].width = Inches(2.3)
    tbl.columns[2].width = Inches(2.0)
    tbl.columns[3].width = Inches(6.833)

    headers = ["#", "Role Name", "Default Login", "Access Scope & Primary Operations"]
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_PRIMARY
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = COLOR_WHITE

    roles_data = [
        ("1", "Administrator", "karan", "Complete system control, user provisioning, database backup, system configuration, audit logs"),
        ("2", "Hostel Owner", "owner", "Executive KPIs, revenue tracking, room occupancy analytics, staff payroll oversight, reports"),
        ("3", "Student", "STU005", "Personal profile, assigned room details, fee dues/receipts, digital leave requests, complaints"),
        ("4", "Accountant", "accountant", "Fee structure setup, student invoicing, payment processing, outstanding dues, financial export"),
        ("5", "Parent", "parent", "Ward profile monitoring, fee payment status, gate entry/exit notifications, leave status"),
        ("6", "Security Guard", "guard", "Real-time gate pass verification, visitor check-in/out, night curfew monitoring, incident logs"),
        ("7", "Mess Manager", "mess", "Weekly meal planning, daily meal attendance marking, perishable kitchen inventory, supplier bills"),
        ("8", "Receptionist", "receptionist", "Admission inquiry management, new student registration, visitor registration, parcel delivery"),
        ("9", "Maintenance Supervisor", "maint_supervisor", "Maintenance ticket triage, technician assignment, breakdown repairs, preventive logs"),
        ("10", "Housekeeping Manager", "housekeeping", "Daily room inspection checklists, cleaning schedules, sanitation chemical inventory"),
        ("11", "HR Manager", "hr_manager", "Staff employee onboarding, attendance tracking, monthly payroll generation, staff leave approvals"),
        ("12", "Inventory Manager", "inventory", "Non-mess hostel assets, procurement purchase orders, minimum stock alerts, issuance tracking")
    ]

    for i, row in enumerate(roles_data):
        for j, val in enumerate(row):
            cell = tbl.cell(i+1, j)
            if (i+1) % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLOR_BG_LIGHT
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLOR_WHITE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(9.5)
            p.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDES 7 - 18: DEDICATED SLIDES FOR ALL 12 ROLES
    # -------------------------------------------------------------
    role_slides_info = [
        ("Administrator Dashboard", "Role 1: Executive IT & Governance", "karan", [
            ("User Provisioning & RBAC: ", "Create, update, deactivate users across all 12 operational roles with encrypted credentials."),
            ("System Configuration: ", "Modify hostel master parameters including institution name, academic term dates, and policy rules."),
            ("Database Backup & Recovery: ", "Execute on-demand hot SQLite database backups and verified point-in-time restoration."),
            ("Global System Audit Trail: ", "Filter immutable security event logs by timestamp, user, action type, and affected table entity."),
            ("Broadcast Notifications: ", "Publish urgent hostel-wide announcements to all students, parents, and administrative staff.")
        ]),
        ("Hostel Owner Dashboard", "Role 2: Executive Financial & Asset Oversight", "owner", [
            ("Executive KPI Dashboard: ", "High-level summary cards displaying real-time revenue, occupancy rate, and pending maintenance."),
            ("Financial Aggregation: ", "Monthly revenue collection vs operational expenses, mess food costs, and staff payroll."),
            ("Occupancy Heatmaps: ", "Floor-wise and block-wise occupancy distribution highlighting vacant beds for revenue optimization."),
            ("Staff & Asset Auditing: ", "Review overall workforce distribution, asset valuations, and vendor expenditure ledgers."),
            ("Comprehensive Reports: ", "Export high-level operational and financial summary reports in Excel/CSV formats.")
        ]),
        ("Student Dashboard", "Role 3: Resident Student Portal", "STU005", [
            ("Personalized Resident Profile: ", "View student enrollment info, emergency contacts, blood group, and allocated hostel room."),
            ("Fee & Mess Dues Tracker: ", "Check pending semester fee installments, mess dues, and download digitally generated receipts."),
            ("Digital Outing & Leave Pass: ", "Submit electronic gate leave applications with departure time, destination, and reason."),
            ("Complaint Ticketing: ", "Log electrical, plumbing, carpentry, or cleanliness complaints and track real-time resolution stages."),
            ("Daily Mess Menu & Notices: ", "Inspect weekly meal schedule and receive alerts regarding exams, curfew timings, and events.")
        ]),
        ("Accountant Dashboard", "Role 4: Financial Accounting & Billing", "accountant", [
            ("Fee Master Structure Setup: ", "Configure annual and semester fee schedules categorized by room type and course discipline."),
            ("Student Invoicing & Demands: ", "Batch generate student fee invoices linked to unique student registration numbers."),
            ("Payment Collection & Receipts: ", "Process cash, UPI, bank transfer payments and instantly render verifiable PDF receipts."),
            ("Defaulter Management: ", "Generate overdue fee notices and automated reminders for students with pending balances."),
            ("Financial Ledger & Reconciliation: ", "Export daily collection ledgers and monthly balance sheets for institutional accounting.")
        ]),
        ("Parent Dashboard", "Role 5: Guardian Oversight & Tracking", "parent", [
            ("Ward Academic & Hostel Profile: ", "Access verified academic department, semester, room number, and warden contact."),
            ("Attendance & Curfew Monitoring: ", "Real-time visibility into gate entry/exit timestamps and hostel curfew compliance."),
            ("Leave Application Status: ", "Monitor status of student leave applications approved by wardens or security supervisors."),
            ("Fee Payment Verification: ", "Inspect historical fee payments, outstanding dues, and download verified digital receipts."),
            ("Hostel Incident Reports: ", "Receive official notices regarding disciplinary warnings or emergency medical alerts.")
        ]),
        ("Security Guard Dashboard", "Role 6: Gatehouse & Access Control", "guard", [
            ("Digital Gate Pass Verification: ", "Scan and verify approved student gate passes with instant status check (In / Out)."),
            ("Visitor Logbook Management: ", "Register visiting parents, contractors, and guests with contact numbers, photo ID, and purpose."),
            ("Night Curfew Enforcement: ", "Automated late-entry flagging for students returning after designated hostel curfew limits."),
            ("Parcel & Delivery Receiving: ", "Log courier deliveries arriving at the main gate and assign unique parcel claim tokens."),
            ("Emergency Panic Alerting: ", "Trigger instant security alert broadcasts to warden and administrator during incidents.")
        ]),
        ("Mess Manager Dashboard", "Role 7: Dining Hall & Kitchen Operations", "mess", [
            ("Weekly Meal Schedule Setup: ", "Manage scheduled breakfast, lunch, snacks, and dinner menus across the 7-day academic cycle."),
            ("Daily Meal Attendance Tracker: ", "Record meal counts to forecast daily raw food requirements and prevent meal wastage."),
            ("Perishable Kitchen Stock: ", "Track stock levels of grains, dairy, cooking oil, and vegetables with expiry alerts."),
            ("Supplier Invoicing & POs: ", "Generate purchase orders for local wholesale suppliers and record receipt deliveries."),
            ("Student Special Diet Requests: ", "Log medical dietary requirements and fasting preferences for resident students.")
        ]),
        ("Receptionist Dashboard", "Role 8: Front Desk & Admissions", "receptionist", [
            ("Hostel Inquiry Management: ", "Capture prospective student/parent inquiries, contact details, and follow-up schedules."),
            ("New Student Onboarding: ", "Collect initial registration forms, parent authorizations, and identity verification proofs."),
            ("Visitor Reception & Passes: ", "Issue physical visitor badges with designated host resident and visiting hour limits."),
            ("Parcel Delivery Desk: ", "Notify students when courier packages arrive and record recipient digital signatures upon pickup."),
            ("Notice Board Management: ", "Post daily announcements, visiting hour policies, and upcoming hostel events on the portal.")
        ]),
        ("Maintenance Supervisor Dashboard", "Role 9: Facility & Asset Maintenance", "maint_supervisor", [
            ("Maintenance Ticket Dispatch: ", "View student/staff breakdown reports categorized by plumbing, electrical, carpentry, HVAC."),
            ("Technician Assignment: ", "Assign dedicated in-house technicians or external contractors with priority deadlines."),
            ("Preventive Maintenance Logs: ", "Schedule recurring inspections for water purifiers, DG sets, geysers, and fire extinguishers."),
            ("Spare Parts Requisition: ", "Request plumbing fittings, electrical fixtures, and hardware from the inventory store."),
            ("Resolution SLA Verification: ", "Record completed repair verification and capture user satisfaction feedback ratings.")
        ]),
        ("Housekeeping Manager Dashboard", "Role 10: Sanitation & Hygiene Control", "housekeeping", [
            ("Daily Room Cleaning Checklist: ", "Assign daily hostel room and corridor cleaning duties to housekeeping custodial staff."),
            ("Sanitization & Hygiene Audits: ", "Inspect washrooms, dining halls, common rooms, and log sanitation quality compliance scores."),
            ("Cleaning Consumables Stock: ", "Manage supplies of disinfectants, detergents, mops, trash bags, and protective gloves."),
            ("Pest Control Scheduling: ", "Maintain quarterly fumigation, termite treatment, and rodent control schedules."),
            ("Staff Shift Management: ", "Organize morning and evening housekeeping duty shifts and monitor floor attendance.")
        ]),
        ("HR Manager Dashboard", "Role 11: Human Resources & Payroll", "hr_manager", [
            ("Staff Employee Directory: ", "Maintain personnel records, qualifications, KYC identity documents, and designated roles."),
            ("Staff Attendance Logging: ", "Track daily punch-in/out, biometric logs, and shift compliance for all non-academic staff."),
            ("Monthly Payroll Processing: ", "Calculate basic salaries, overtime allowances, deductions, and generate monthly payslips."),
            ("Staff Leave Applications: ", "Review and approve/reject casual, medical, and privilege leave requests from hostel staff."),
            ("Performance & Conduct Reviews: ", "Log annual appraisals, disciplinary warnings, and staff service certifications.")
        ]),
        ("Inventory Manager Dashboard", "Role 12: Assets & Store Management", "inventory", [
            ("Fixed Asset Registry: ", "Catalog hostel furniture, mattresses, study tables, air coolers, CCTV cameras, and electrical assets."),
            ("Stock Issuance Tracking: ", "Record issuance of room keys, sports equipment, linen, and staff uniforms against student/staff IDs."),
            ("Low Stock & Reorder Alerts: ", "Automated threshold notifications when consumable stock drops below safe buffer levels."),
            ("Vendor & Supplier Catalog: ", "Maintain vendor contact records, quotation comparisons, and procurement history."),
            ("Asset Audit & Scrap Disposal: ", "Conduct annual physical stock verification and manage write-off of damaged property.")
        ])
    ]

    for role_title, role_sub, default_user, features in role_slides_info:
        s = prs.slides.add_slide(blank_layout)
        add_header(s, role_title, "6. ROLE-BASED SUBSYSTEMS")

        # Left overview card
        c_left = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(3.8), Inches(5.2))
        c_left.fill.solid()
        c_left.fill.fore_color.rgb = COLOR_PRIMARY
        c_left.line.fill.background()
        cl_tf = c_left.text_frame
        cl_tf.word_wrap = True
        p1 = cl_tf.paragraphs[0]
        p1.text = role_sub.upper()
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = COLOR_ACCENT

        p2 = cl_tf.add_paragraph()
        p2.text = role_title
        p2.font.size = Pt(18)
        p2.font.bold = True
        p2.font.color.rgb = COLOR_WHITE

        p3 = cl_tf.add_paragraph()
        p3.text = f"\nDefault Credentials:\nUsername: {default_user}\nRole Privilege: Exclusive"
        p3.font.size = Pt(11)
        p3.font.color.rgb = COLOR_BG_LIGHT

        p4 = cl_tf.add_paragraph()
        p4.text = "\nAccess Control Policy:\nStrictly isolated views. All backend queries enforce role verification before executing data transactions."
        p4.font.size = Pt(10)
        p4.font.color.rgb = COLOR_CARD_BORDER

        # Right features card
        c_right = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.9), Inches(1.5), Inches(7.6), Inches(5.2))
        c_right.fill.solid()
        c_right.fill.fore_color.rgb = COLOR_WHITE
        c_right.line.color.rgb = COLOR_CARD_BORDER
        cr_tf = c_right.text_frame
        cr_tf.word_wrap = True
        rp1 = cr_tf.paragraphs[0]
        rp1.text = "CORE FUNCTIONALITIES & OPERATIONAL WORKFLOWS"
        rp1.font.size = Pt(13)
        rp1.font.bold = True
        rp1.font.color.rgb = COLOR_PRIMARY

        for f_title, f_desc in features:
            p = cr_tf.add_paragraph()
            p.text = "• " + f_title + f_desc
            p.font.size = Pt(10.5)
            p.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 19: DATABASE DESIGN & SCHEMA ARCHITECTURE
    # -------------------------------------------------------------
    slide19 = prs.slides.add_slide(blank_layout)
    add_header(slide19, "Relational Database Design & Schema Architecture", "7. DATABASE DESIGN")

    er_path = os.path.join(DIAGRAMS_DIR, "er_diagram.png")
    if os.path.exists(er_path):
        slide19.shapes.add_picture(er_path, Inches(0.8), Inches(1.5), width=Inches(6.8))

    d_card = slide19.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.8), Inches(1.5), Inches(4.7), Inches(5.2))
    d_card.fill.solid()
    d_card.fill.fore_color.rgb = COLOR_WHITE
    d_card.line.color.rgb = COLOR_CARD_BORDER
    dtf = d_card.text_frame
    dtf.word_wrap = True
    dp1 = dtf.paragraphs[0]
    dp1.text = "DATABASE SCHEMA METRICS"
    dp1.font.size = Pt(14)
    dp1.font.bold = True
    dp1.font.color.rgb = COLOR_PRIMARY

    db_points = [
        ("47 Relational Tables: ", "Normalized to 3NF eliminating data redundancy while preserving referential integrity."),
        ("Write-Ahead Logging (WAL): ", "Enables concurrent multi-view reads and sequential atomic writes without database locks."),
        ("Strict Foreign Keys: ", "PRAGMA foreign_keys = ON enforced across all relational junctions (0 violations)."),
        ("Indexed Query Lookups: ", "Unique composite indices on student roll numbers, user credentials, and room allocations."),
        ("Dynamic Backup Engine: ", "On-the-fly hot database backups using SQLite Online Backup API with zero system downtime.")
    ]
    for dh, db in db_points:
        p = dtf.add_paragraph()
        p.text = "• " + dh + db
        p.font.size = Pt(10)
        p.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 20: DATA FLOW ARCHITECTURE (DFD LEVEL 0, 1 & 2)
    # -------------------------------------------------------------
    slide20 = prs.slides.add_slide(blank_layout)
    add_header(slide20, "Data Flow Architecture (DFD Levels 0, 1 & 2)", "8. DATA FLOW DIAGRAMS")

    dfd_path = os.path.join(DIAGRAMS_DIR, "dfd_level_1.png")
    if os.path.exists(dfd_path):
        slide20.shapes.add_picture(dfd_path, Inches(0.8), Inches(1.5), width=Inches(6.8))

    dfd_card = slide20.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.8), Inches(1.5), Inches(4.7), Inches(5.2))
    dfd_card.fill.solid()
    dfd_card.fill.fore_color.rgb = COLOR_WHITE
    dfd_card.line.color.rgb = COLOR_CARD_BORDER
    dfd_tf = dfd_card.text_frame
    dfd_tf.word_wrap = True
    dfd_p1 = dfd_tf.paragraphs[0]
    dfd_p1.text = "DATA FLOW DECOMPOSITION"
    dfd_p1.font.size = Pt(14)
    dfd_p1.font.bold = True
    dfd_p1.font.color.rgb = COLOR_PRIMARY

    dfd_points = [
        ("DFD Level 0 (Context Level): ", "Models the single central Hostel Management System interacting with 12 external entities and gate terminals."),
        ("DFD Level 1 (Subsystems): ", "Decomposes operations into 8 core processes: Auth, Admissions, Billing, Mess, Facilities, Gate, HR, Auditing."),
        ("DFD Level 2 (Detailed Flow): ", "Elaborates the Admission & Room Allocation lifecycle from student inquiry to room key issuance."),
        ("Data Stores: ", "8 centralized logical data stores representing users, residents, billing, facilities, security, and audit ledgers.")
    ]
    for dh, db in dfd_points:
        p = dfd_tf.add_paragraph()
        p.text = "• " + dh + db
        p.font.size = Pt(10)
        p.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 21: USE CASE & ACTOR INTERACTIONS
    # -------------------------------------------------------------
    slide21 = prs.slides.add_slide(blank_layout)
    add_header(slide21, "Use Case Diagram & Actor Interactions", "9. USE CASE MODELING")

    uc_path = os.path.join(DIAGRAMS_DIR, "use_case_diagram.png")
    if os.path.exists(uc_path):
        slide21.shapes.add_picture(uc_path, Inches(0.8), Inches(1.5), width=Inches(6.8))

    uc_card = slide21.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.8), Inches(1.5), Inches(4.7), Inches(5.2))
    uc_card.fill.solid()
    uc_card.fill.fore_color.rgb = COLOR_WHITE
    uc_card.line.color.rgb = COLOR_CARD_BORDER
    uc_tf = uc_card.text_frame
    uc_tf.word_wrap = True
    uc_p1 = uc_tf.paragraphs[0]
    uc_p1.text = "USE CASE SPECIFICATIONS"
    uc_p1.font.size = Pt(14)
    uc_p1.font.bold = True
    uc_p1.font.color.rgb = COLOR_PRIMARY

    uc_points = [
        ("12 Distinct Actors: ", "Primary human stakeholders spanning administrative, operational, guardian, and resident roles."),
        ("Unified Authentication: ", "All use cases <<include>> login authentication and cryptographic token validation."),
        ("Cross-Role Handshakes: ", "Admission workflow connects Receptionist -> Admin -> Accountant -> Student in a sequential chain."),
        ("Maintenance Escalation: ", "Student creates ticket -> Supervisor dispatches technician -> Inventory manager issues spares."),
        ("Security Gate Passes: ", "Student applies -> Warden/Admin approves -> Guard scans and validates at physical gate.")
    ]
    for uh, ub in uc_points:
        p = uc_tf.add_paragraph()
        p.text = "• " + uh + ub
        p.font.size = Pt(10)
        p.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 22: SECURITY, AUTHENTICATION & AUDIT TRAIL
    # -------------------------------------------------------------
    slide22 = prs.slides.add_slide(blank_layout)
    add_header(slide22, "Security Architecture & Audit Trail", "10. APPLICATION SECURITY")

    sec_cards = [
        ("Password Hashing & Salt", "BCrypt Cryptographic Protection", [
            "All passwords stored as salted cryptographic hashes",
            "Resistant to rainbow table and brute-force dictionary attacks",
            "Automated fallback to SHA-256 for backward compatibility"
        ], COLOR_PRIMARY),
        ("Role Authorization Gates", "Strict Horizontal & Vertical RBAC", [
            "Every backend service verifies active user session and role",
            "Dashboard navigation enforces view-level authorization filters",
            "Prevents unauthorized URL tampering or state injections"
        ], COLOR_SECONDARY),
        ("SQL Injection Immunity", "100% Parameterized SQLite Queries", [
            "All SQL executions use parameterized '?' binding placeholders",
            "Zero string concatenation or raw interpolation of user inputs",
            "Compliant with OWASP Top 10 data validation standards"
        ], COLOR_ACCENT),
        ("Immutable Audit Trail", "Centralized Event Logging Engine", [
            "Records timestamp, user ID, role, action, and target entity",
            "Captures financial edits, student deletions, and privilege changes",
            "Exportable to CSV/Excel for regulatory and compliance review"
        ], COLOR_PRIMARY)
    ]

    for i, (head, sub, bullets, col) in enumerate(sec_cards):
        row = i // 2
        col_idx = i % 2
        x = Inches(0.8 + col_idx * 5.95)
        y = Inches(1.6 + row * 2.65)
        w = Inches(5.7)
        h = Inches(2.4)

        box = slide22.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        box.fill.solid()
        box.fill.fore_color.rgb = COLOR_WHITE
        box.line.color.rgb = col
        box.line.width = Pt(1.5)

        btf = box.text_frame
        btf.word_wrap = True
        bp1 = btf.paragraphs[0]
        bp1.text = head
        bp1.font.size = Pt(13)
        bp1.font.bold = True
        bp1.font.color.rgb = col

        bp2 = btf.add_paragraph()
        bp2.text = sub
        bp2.font.size = Pt(10.5)
        bp2.font.bold = True
        bp2.font.color.rgb = COLOR_TEXT_MUTED

        for b in bullets:
            bp = btf.add_paragraph()
            bp.text = "• " + b
            bp.font.size = Pt(10)
            bp.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 23: CENTRAL NOTIFICATION & REAL-TIME ALERTS
    # -------------------------------------------------------------
    slide23 = prs.slides.add_slide(blank_layout)
    add_header(slide23, "Central Notification System & Real-Time Alerts", "11. MESSAGING & NOTIFICATIONS")

    # 3 Column Layout
    col_w = Inches(3.7)
    gap = Inches(0.26)

    notif_data = [
        ("Multi-Category Dispatch", "System categorizes alerts into Fee Dues, Admissions, Maintenance, Complaints, Inventory, and Leave.", [
            "Category-based color indicators",
            "Targeted role-specific delivery",
            "Read/Unread status tracking",
            "High priority banner popups"
        ], COLOR_PRIMARY),
        ("Automated Event Triggers", "System events automatically dispatch real-time alerts across affected operational roles.", [
            "Student pays fee -> Accountant alerted",
            "Complaint logged -> Supervisor notified",
            "Stock below threshold -> Manager alerted",
            "Leave approved -> Guard receives gate pass"
        ], COLOR_SECONDARY),
        ("Notification Center UI", "Users access an interactive notification panel from the top app navigation bar.", [
            "Single-click 'Mark All as Read'",
            "Detailed timestamp & sender preview",
            "Search and filter by category",
            "Persistent history stored in SQLite"
        ], COLOR_ACCENT)
    ]

    for i, (title, desc, items, col) in enumerate(notif_data):
        x = Inches(0.8 + i * (col_w + gap))
        box = slide23.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.6), col_w, Inches(5.1))
        box.fill.solid()
        box.fill.fore_color.rgb = COLOR_WHITE
        box.line.color.rgb = col
        box.line.width = Pt(1.5)

        btf = box.text_frame
        btf.word_wrap = True
        p1 = btf.paragraphs[0]
        p1.text = title
        p1.font.size = Pt(14)
        p1.font.bold = True
        p1.font.color.rgb = col

        p2 = btf.add_paragraph()
        p2.text = desc + "\n"
        p2.font.size = Pt(11)
        p2.font.color.rgb = COLOR_TEXT_MUTED

        for item in items:
            p = btf.add_paragraph()
            p.text = "• " + item
            p.font.size = Pt(10.5)
            p.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 24: TESTING, QA & AUTOMATED VERIFICATION RESULTS
    # -------------------------------------------------------------
    slide24 = prs.slides.add_slide(blank_layout)
    add_header(slide24, "Quality Assurance & Automated Test Results", "12. TESTING & VERIFICATION")

    # Big Metrics Banner
    m_box = slide24.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(11.733), Inches(1.3))
    m_box.fill.solid()
    m_box.fill.fore_color.rgb = COLOR_PRIMARY
    m_box.line.fill.background()
    mtf = m_box.text_frame
    mtf.word_wrap = True
    mp = mtf.paragraphs[0]
    mp.text = "126 AUTOMATED TESTS PASSED (100% SUCCESS RATE) | 0 REGRESSIONS | 0 UI ERROR BANNERS"
    mp.alignment = PP_ALIGN.CENTER
    mp.font.size = Pt(16)
    mp.font.bold = True
    mp.font.color.rgb = COLOR_WHITE

    # 3 Detail Cards Below
    test_cards = [
        ("Unit & Service Tests", "87 Test Cases", [
            "Authentication & credential verification",
            "Role authorization matrix gates",
            "Fee calculation & invoice generation",
            "Mess attendance & stock deduction math",
            "Audit trail logging triggers"
        ]),
        ("Integration & DB Tests", "39 Test Cases", [
            "Complete multi-role handshakes",
            "SQLite foreign key cascades & unique indices",
            "WAL mode read/write concurrency",
            "Database backup & restore integrity",
            "Safe recovery from interrupted operations"
        ]),
        ("GUI Audit & Role Matrix", "104 Views Verified", [
            "All 12 role dashboards manually & auto tested",
            "Zero Flet crash or unhandled exceptions",
            "Responsive layout across 1280x800 - 1920x1080",
            "Clean modal dialogs, date pickers, dropdowns",
            "Verified on Windows 10 & Windows 11"
        ])
    ]

    for i, (head, sub, bullets) in enumerate(test_cards):
        x = Inches(0.8 + i * 3.95)
        box = slide24.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(3.0), Inches(3.7), Inches(3.7))
        box.fill.solid()
        box.fill.fore_color.rgb = COLOR_WHITE
        box.line.color.rgb = COLOR_CARD_BORDER
        btf = box.text_frame
        btf.word_wrap = True
        bp1 = btf.paragraphs[0]
        bp1.text = head
        bp1.font.size = Pt(13)
        bp1.font.bold = True
        bp1.font.color.rgb = COLOR_PRIMARY

        bp2 = btf.add_paragraph()
        bp2.text = sub + "\n"
        bp2.font.size = Pt(11)
        bp2.font.bold = True
        bp2.font.color.rgb = COLOR_SUCCESS

        for b in bullets:
            bp = btf.add_paragraph()
            bp.text = "• " + b
            bp.font.size = Pt(9.5)
            bp.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 25: STANDALONE WINDOWS PACKAGING & DISTRIBUTION
    # -------------------------------------------------------------
    slide25 = prs.slides.add_slide(blank_layout)
    add_header(slide25, "Standalone Windows Packaging & Distribution", "13. PACKAGING & DEPLOYMENT")

    # Left Card: Packaging Specs
    p_left = slide25.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(5.6), Inches(5.2))
    p_left.fill.solid()
    p_left.fill.fore_color.rgb = COLOR_WHITE
    p_left.line.color.rgb = COLOR_CARD_BORDER
    pl_tf = p_left.text_frame
    pl_tf.word_wrap = True
    p = pl_tf.paragraphs[0]
    p.text = "PYINSTALLER ONEDIR BUILD ARCHITECTURE"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY

    pack_specs = [
        ("Toolchain: ", "PyInstaller 6.17 on Python 3.13.1 (64-bit Windows)."),
        ("Output Target: ", "dist/HostelERP/HostelERP.exe (Standalone executable)."),
        ("Bundled Assets: ", "Flutter client desktop binaries, Material icons, default assets, sample database."),
        ("No Python Needed: ", "Runs out-of-the-box on clean Windows 10/11 machines without requiring Python, Git, or PIP."),
        ("Distribution Package: ", "Packaged into dist/HostelERP_v2.0.0_Windows_x64.zip (190.9 MB) ready for deployment.")
    ]
    for ph, pb in pack_specs:
        p = pl_tf.add_paragraph()
        p.text = "• " + ph + pb
        p.font.size = Pt(10.5)
        p.font.color.rgb = COLOR_TEXT_DARK

    # Right Card: AppData Persistence
    p_right = slide25.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(1.5), Inches(5.6), Inches(5.2))
    p_right.fill.solid()
    p_right.fill.fore_color.rgb = COLOR_WHITE
    p_right.line.color.rgb = COLOR_CARD_BORDER
    pr_tf = p_right.text_frame
    pr_tf.word_wrap = True
    p = pr_tf.paragraphs[0]
    p.text = "SAFE RUNTIME PERSISTENCE & RESOURCE RESOLUTION"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = COLOR_SECONDARY

    persist_specs = [
        ("Dynamic Path Resolution: ", "Uses sys._MEIPASS detection when frozen to reliably locate bundled icon assets and schemas."),
        ("Writable AppData Storage: ", "Writable database automatically lives in %APPDATA%/HostelERP/database/hostel.db."),
        ("No Temporary Data Loss: ", "Never stores writable tables in PyInstaller temporary scratch directories (_MEIxxxx)."),
        ("Crash Logging System: ", "Uncaught exceptions write full tracebacks to crash_debug.log for instant troubleshooting."),
        ("Hot Backup Protection: ", "Single-click database backups are safely stored in AppData/HostelERP/backups/.")
    ]
    for ph, pb in persist_specs:
        p = pr_tf.add_paragraph()
        p.text = "• " + ph + pb
        p.font.size = Pt(10.5)
        p.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 26: LIVE DEMONSTRATION WORKFLOW SEQUENCE
    # -------------------------------------------------------------
    slide26 = prs.slides.add_slide(blank_layout)
    add_header(slide26, "Live System Demonstration Workflow Sequence", "14. DEMONSTRATION PLAN")

    steps_data = [
        ("Step 1: Admin Login & System Health", "Authenticate as 'karan'. Inspect global occupancy stats, user accounts, and execute a verified database backup.", COLOR_PRIMARY),
        ("Step 2: Admission & Room Allocation", "Switch to Receptionist ('receptionist'). Register prospective student 'Aarav Sharma' and assign Room B-204.", COLOR_SECONDARY),
        ("Step 3: Fee Invoicing & Payment", "Login as Accountant ('accountant'). Generate semester fee invoice and process partial cash payment with PDF receipt.", COLOR_ACCENT),
        ("Step 4: Resident Student Portal", "Login as Student ('STU005'). View allocated room, check fee receipt, and submit a digital weekend leave pass.", COLOR_PRIMARY),
        ("Step 5: Gate Pass & Security Verification", "Switch to Security Guard ('guard'). Verify student gate pass, mark departure, and register visiting guardian.", COLOR_SECONDARY),
        ("Step 6: Maintenance Resolution & Audit", "Login as Supervisor ('maint_supervisor'). Assign plumbing work order and review immutable system audit log.", COLOR_ACCENT)
    ]

    for i, (head, desc, col) in enumerate(steps_data):
        row = i // 3
        col_idx = i % 3
        x = Inches(0.8 + col_idx * 3.95)
        y = Inches(1.6 + row * 2.65)
        w = Inches(3.7)
        h = Inches(2.4)

        box = slide26.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        box.fill.solid()
        box.fill.fore_color.rgb = COLOR_WHITE
        box.line.color.rgb = col
        box.line.width = Pt(1.5)

        btf = box.text_frame
        btf.word_wrap = True
        bp1 = btf.paragraphs[0]
        bp1.text = head
        bp1.font.size = Pt(12)
        bp1.font.bold = True
        bp1.font.color.rgb = col

        bp2 = btf.add_paragraph()
        bp2.text = desc
        bp2.font.size = Pt(10)
        bp2.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 27: COMPARATIVE ANALYSIS (CONVENTIONAL VS HMS ERP)
    # -------------------------------------------------------------
    slide27 = prs.slides.add_slide(blank_layout)
    add_header(slide27, "Comparative Analysis: Conventional vs Proposed ERP", "15. COMPARATIVE ANALYSIS")

    rows, cols = 7, 3
    left, top, width, height = Inches(0.8), Inches(1.5), Inches(11.733), Inches(5.2)
    tbl_shape = slide27.shapes.add_table(rows, cols, left, top, width, height)
    tbl2 = tbl_shape.table
    tbl2.columns[0].width = Inches(2.5)
    tbl2.columns[1].width = Inches(4.6)
    tbl2.columns[2].width = Inches(4.633)

    c_headers = ["Operational Parameter", "Conventional / Legacy Approach", "Hostel Management System (HMS ERP)"]
    for j, h in enumerate(c_headers):
        cell = tbl2.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_PRIMARY
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = COLOR_WHITE

    comp_data = [
        ("Data Storage & Persistence", "Physical paper registers and fragmented Excel spreadsheets prone to damage and loss.", "Centralized 47-table SQLite database in WAL mode with instant automated backups."),
        ("Access Security & Privacy", "Open book registers visible to everyone; zero privilege controls or role restrictions.", "Strict 12-role RBAC; passwords protected with BCrypt cryptographic hashing."),
        ("Fee & Receipt Processing", "Manual paper receipts; multiple days needed to reconcile cash, bank, and dues.", "Instant digital invoicing, automated outstanding balance calculation, and PDF receipts."),
        ("Hostel Security & Gate Pass", "Paper gate passes easily forged or lost; lack of real-time curfew compliance tracking.", "Digital gate pass verification, automated overdue curfew flagging, and visitor audit logs."),
        ("Operational Visibility", "Information isolated in departmental silos (warden, mess, security, accounts).", "Cross-department notification center and immutable audit trail capturing all changes."),
        ("Deployment & Recurring Cost", "Expensive cloud SaaS requiring recurring subscriptions and high-speed internet.", "Zero license cost; 100% offline desktop application packaged in a single standalone EXE.")
    ]

    for i, row in enumerate(comp_data):
        for j, val in enumerate(row):
            cell = tbl2.cell(i+1, j)
            if (i+1) % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLOR_BG_LIGHT
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLOR_WHITE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(9.5)
            p.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 28: FUTURE ENHANCEMENTS & ROADMAP
    # -------------------------------------------------------------
    slide28 = prs.slides.add_slide(blank_layout)
    add_header(slide28, "Future Enhancements & Scalability Roadmap", "16. FUTURE ROADMAP")

    roadmap_items = [
        ("Biometric & RFID Integration", "Hardware integration with USB/Ethernet fingerprint readers and RFID smart cards for instant gate check-in.", COLOR_PRIMARY),
        ("Automated SMS & WhatsApp Gateways", "Integration with transactional SMS gateways (e.g. Twilio) to dispatch automated leave approvals to parents.", COLOR_SECONDARY),
        ("Multi-Hostel Distributed Sync", "Extending the SQLite replication engine to sync with a central PostgreSQL cloud server for multi-campus chains.", COLOR_ACCENT),
        ("AI-Powered Mess Forecasting", "Applying machine learning predictive models on meal attendance to forecast kitchen grocery consumption.", COLOR_PRIMARY),
        ("Cross-Platform Mobile App", "Compiling the Flet/Flutter UI layer into Android and iOS native mobile apps for resident students and parents.", COLOR_SECONDARY),
        ("Payment Gateway Integration", "Direct integration with Razorpay/UPI APIs allowing students to pay semester fees directly within the portal.", COLOR_ACCENT)
    ]

    for i, (head, desc, col) in enumerate(roadmap_items):
        row = i // 3
        col_idx = i % 3
        x = Inches(0.8 + col_idx * 3.95)
        y = Inches(1.6 + row * 2.65)
        w = Inches(3.7)
        h = Inches(2.4)

        box = slide28.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        box.fill.solid()
        box.fill.fore_color.rgb = COLOR_WHITE
        box.line.color.rgb = col
        box.line.width = Pt(1.5)

        btf = box.text_frame
        btf.word_wrap = True
        bp1 = btf.paragraphs[0]
        bp1.text = head
        bp1.font.size = Pt(13)
        bp1.font.bold = True
        bp1.font.color.rgb = col

        bp2 = btf.add_paragraph()
        bp2.text = desc
        bp2.font.size = Pt(10.5)
        bp2.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 29: CONCLUSION & PROJECT SUMMARY
    # -------------------------------------------------------------
    slide29 = prs.slides.add_slide(blank_layout)
    add_header(slide29, "Project Conclusion & Technical Summary", "17. CONCLUSION")

    c_box = slide29.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(11.733), Inches(5.2))
    c_box.fill.solid()
    c_box.fill.fore_color.rgb = COLOR_WHITE
    c_box.line.color.rgb = COLOR_PRIMARY
    c_box.line.width = Pt(2)
    ctf = c_box.text_frame
    ctf.word_wrap = True

    p = ctf.paragraphs[0]
    p.text = "SUMMARY OF PROJECT ACHIEVEMENTS"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY

    concl_points = [
        ("Complete ERP Implementation: ", "Successfully designed and deployed a comprehensive 12-role desktop ERP encompassing academic admissions, room inventory, accounting, kitchen management, security, facilities, and staff payroll."),
        ("Modern Native Technology: ", "Leveraged Python 3.13 and Flet Desktop 1.0.5 with Flutter canvas rendering to deliver a responsive, clean, high-framerate desktop user experience with zero cloud dependencies."),
        ("Rock-Solid Data Integrity: ", "Architected 47 normalized SQLite relational tables operating in WAL mode with 100% parameterization, zero foreign key violations, and atomic hot backup functionality."),
        ("Rigorously Verified & Tested: ", "Achieved a 100% automated test pass rate across 126 unit/integration tests with zero UI error banners and full end-to-end CRUD verification."),
        ("Production Standalone Release: ", "Engineered a self-contained Windows executable and clean distribution package ready for immediate institutional adoption.")
    ]

    for ch, cb in concl_points:
        p = ctf.add_paragraph()
        p.text = "• " + ch + cb
        p.font.size = Pt(11)
        p.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 30: QUESTIONS & ANSWERS / THANK YOU
    # -------------------------------------------------------------
    slide30 = prs.slides.add_slide(blank_layout)
    bg30 = slide30.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg30.fill.solid()
    bg30.fill.fore_color.rgb = COLOR_PRIMARY
    bg30.line.fill.background()

    card30 = slide30.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(2.0), Inches(1.2), Inches(9.333), Inches(5.1))
    card30.fill.solid()
    card30.fill.fore_color.rgb = COLOR_WHITE
    card30.line.color.rgb = COLOR_ACCENT
    card30.line.width = Pt(2)

    c30_tf = card30.text_frame
    c30_tf.word_wrap = True
    p = c30_tf.paragraphs[0]
    p.text = "\nTHANK YOU!"
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY

    p2 = c30_tf.add_paragraph()
    p2.text = "HOSTEL MANAGEMENT SYSTEM (12-ROLE DESKTOP ERP)"
    p2.alignment = PP_ALIGN.CENTER
    p2.font.size = Pt(16)
    p2.font.bold = True
    p2.font.color.rgb = COLOR_SECONDARY

    p3 = c30_tf.add_paragraph()
    p3.text = "\nQuestions & Technical Discussion"
    p3.alignment = PP_ALIGN.CENTER
    p3.font.size = Pt(22)
    p3.font.bold = True
    p3.font.color.rgb = COLOR_ACCENT

    p4 = c30_tf.add_paragraph()
    p4.text = "\nDepartment of Computer Science & Engineering\nB.Tech Major Capstone Project Examination (Academic Year 2025 - 2026)"
    p4.alignment = PP_ALIGN.CENTER
    p4.font.size = Pt(12)
    p4.font.color.rgb = COLOR_TEXT_MUTED

    # Save presentation
    prs.save(OUTPUT_PPTX)
    print(f"[SUCCESS] Saved Academic Presentation: {OUTPUT_PPTX}")
    print(f"Total Slides: {len(prs.slides)}")
    print(f"File Size: {os.path.getsize(OUTPUT_PPTX) / 1024:.1f} KB")

if __name__ == "__main__":
    create_presentation()
