"""
Generate MAXIMIZED Word (.docx) and Print-Ready PDF (.pdf) Project Reports
in the exact TQM Hostel Management Enterprise format (Review 1 + Review 2),
expanded to include ALL 12 Role Dashboards, all 15 Stakeholder Groups,
complete VoC-to-CTQ matrices, CRUD across all 12 domains, all diagrams,
TQM analytics charts, and ALL 12 live captured desktop screenshots.
"""

from pathlib import Path
from PIL import Image as PILImage

from docx import Document
from docx.shared import Inches as DocxInches, Pt as DocxPt, RGBColor as DocxRGB
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from reportlab.lib import colors as rl_colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
    Image as RLImage, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_DOCX = BASE_DIR / "TQM_Hostel_Management_Enterprise_Report.docx"
OUT_PDF = BASE_DIR / "TQM_Hostel_Management_Enterprise_Report.pdf"
OUT_DOCX_COMPLETE = BASE_DIR / "TQM_Hostel_Management_Enterprise_Report_Complete.docx"
OUT_PDF_COMPLETE = BASE_DIR / "TQM_Hostel_Management_Enterprise_Report_Complete.pdf"

SCREENSHOTS_DIR = BASE_DIR / "assets" / "tqm_screenshots"
CHARTS_DIR = BASE_DIR / "assets" / "tqm_charts"
DIAGRAMS_DIR = BASE_DIR / "assets" / "diagrams"

META = {
    "title": "TQM Hostel Management Enterprise",
    "subtitle": "Comprehensive Project Evaluation: Review 1 (Setup & SRS) + Review 2 (CRUD & All 12 Dashboards)",
    "tagline": "Total Quality Management (TQM Q08) Driven Multi-Department Student Housing Administration & Safety Architecture",
    "presenter": "Karan Das",
    "role": "Student, Department of Computer Applications",
    "university": "Amrapali University, Haldwani, Uttarakhand",
    "stack": "Python 3.13.1 | Flet 1.0.5 (Flutter Skia 120 FPS) | SQLite WAL + ACID | IEEE Std 830 SRS | Standalone Windows x64 EXE",
    "metrics_line": "70 SQLite Tables | 12 Role Dashboards | 27 Active Users | 151/151 Pytest Cases Passing | Rs. 602,800 Revenue | Rs. 414,900 Net Profit (68.8% Margin)",
}

TOC_ROWS = [
    ["1", "Cover Page, Certificate, Declaration, Acknowledgement & Abstract", "Front Matter"],
    ["2", "Hostel Operational Baseline & Root Problem Statement", "Review 1"],
    ["3", "Stakeholder Analysis: Mendelow Grid & All 15 Stakeholder Profiles", "Review 1"],
    ["4", "Complete Voice of Customer (VoC) to CTQ Matrix (All 12+ Stakeholders)", "Review 1"],
    ["5", "Quality Objectives Aligned with TQM Principles (TQM Q08)", "Review 1"],
    ["6", "Scope and User Roles (Complete 12-Role RBAC Privilege Matrix)", "Review 1"],
    ["7", "SIPOC High-Level Macro Process Map (End-to-End 12-Dept Flow)", "Review 1"],
    ["8", "Modular Folder Architecture, Golden Rule & UML Use Case Architecture", "Review 1"],
    ["9", "Software Requirements Specification (IEEE Std 830 SRS: FR-01 to FR-12)", "Review 1"],
    ["10", "Core Modules, 70-Table ER Diagram & DFD Level 0, 1, 2", "Review 1"],
    ["11", "Core Features Aligned with TQM Principles & Quality Goals", "Review 2"],
    ["12", "Database Integration: ACID Transactions, WAL & Migrations", "Review 2"],
    ["13", "Complete 12-Domain CRUD Operations Implementation Matrix", "Review 2"],
    ["14", "Workstation Ergonomics & Visual Gallery of All 12 Live Dashboards", "Review 2"],
    ["15", "Main System Workflow & Cross-Department Workflows (A to H)", "Review 2"],
    ["16", "TQM Diagnostics: Pareto (80/20) & Ishikawa Fishbone 5M Analysis", "Review 2"],
    ["17", "TQM Governance: FMEA Risk Matrix & Deming PDCA Cycle", "Review 2"],
    ["18", "Application Setup, 151/151 Pytest Proof & All 12 Test Personas", "Review 2"],
    ["19", "Live Demonstration Walkthrough (Phases 1 to 9 with Screenshots)", "Demo Proof"],
    ["20", "Conclusion & Academic Deliverable Alignment Summary", "Summary"],
]

STAKEHOLDERS_FULL = [
    ["1. Hostel Owner\n(Main Admin)", "Rajesh Sharma\n(owner)", "Zero cash leakage, exact P&L margin, full cross-department control, capex approval.", "Views Rs. 602.8k rev / Rs. 187.9k exp / Rs. 414.9k profit (68.8%), 12-Dept Hub, approves Maint >Rs. 2.5k & PO >Rs. 5k."],
    ["2. Chief Warden\n(Operations Admin)", "Karan Das\n(karan)", "Zero room overbooking, unified 11-department oversight, leave & curfew control.", "24-route Central Control Centre uniting 11 depts, approves leaves -> QR Gatepass, converts complaints to WOs."],
    ["3. Resident Student\n(Primary Beneficiary)", "Harshit Dobal (STU005)\nKaran Das (STU006)", "Confirmed bed slot, clear fee receipts, sub-24h repairs, transparent 7-day mess menu.", "Inspects Room 106 Bed #2, pays/downloads fee receipts, logs complaints, applies leaves, submits 1-5 star ratings."],
    ["4. Parent / Guardian\n(Family Safety)", "Bhupal Singh Dobal\n(parent)", "Real-time child safety whereabouts, verified gate logs, clear fee balance visibility.", "Tracks 'In Campus' status, 12 verified check-ins, Rs. 150 due, daily biometric logs & submits home leave consent."],
    ["5. Finance Accountant\n(Cashier Desk)", "Ramesh Verma\n(accountant)", "Zero till math variance, instant sequential receipts, rapid overdue defaulter follow-up.", "Assesses Rs. 715,450 fees, collects Rs. 602,800 (84.3% recovery), tracks Rs. 112,650 pending across 10 defaulters."],
    ["6. Security Guard\n(Main Gate Desk)", "Ram Singh, Shyam Lal,\nMahendra Pal (guard)", "Instant biometric/outpass checks, visitor register & automated night curfew alerts.", "Runs Express Gate Movement Scanner (10 in campus, 2 active visitors), enforces 9 PM-6 AM Night Curfew Watchlist."],
    ["7. Mess Manager\n(Head Chef)", "Suresh Rawat\n(mess)", "Exact daily expected diner headcounts, 7-day menu scheduling, zero pantry stockouts.", "Tracks 10 expected diners, 9 pantry items, special diets, 4.4/5.0 mess rating & pushes 1-click menu broadcasts."],
    ["8. Receptionist\n(Front Desk)", "Pooja Negi\n(receptionist)", "Structured admission lead pipeline, live vacant bed view, visitor appointments & parcels.", "Tracks 6 leads (#1-#6), logs courier parcels, schedules appointments & links emergency contact directory."],
    ["9. Maintenance Supv.\n(Facility Ops)", "Anil Bisht\n(maint_supervisor)", "Prioritized facility work orders, technician scheduling & repair cost accountability.", "Manages 16 work orders (10 active, 5 fixed), 4/4 technicians, Rs. 3,200 cost & triggers >Rs. 2,500 Owner gates."],
    ["10. Housekeeping Mgr.\n(Hygiene & Linen)", "Geeta Devi\n(housekeeping)", "Automated room-turnover signals on allocation, daily sanitation rosters & audits.", "Manages 28 scheduled cleaning tasks (3 done, 25 queued), sustains 4.7/5.0 hygiene score & room readiness checks."],
    ["11. HR Manager\n(Workforce & Payroll)", "Vikram Sethi\n(hr_manager)", "Daily staff attendance telemetry, 24/7 shift coverage & confidential payroll ledgers.", "Oversees 17 staff (16 on duty), Rs. 134,000 monthly payroll commit, 4.6/5.0 performance index (masked from Warden)."],
    ["12. Inventory Manager\n(Central Store)", "Manish Rawat\n(inventory)", "Safety-stock alerts, vendor tracking, stock issuance & gated PO procurement.", "Tracks 7 SKUs (Rs. 111,640 stock value), 17 active POs, 4 approved vendors; gates POs >Rs. 5,000 to Owner."],
    ["13. Medical Officer &\nCounselor", "Dr. Neha Pant (doctor)\nSunita Joshi (counselor)", "Clinic hours visibility, medical leave verification & student welfare escalation.", "Active DB accounts integrated with staff directory (clinic 16:00-19:00) & student wellness alerts."],
    ["14. Transport Mgr. &\nVendor Partners", "Harish Chandra (transport)\nHaldwani Sanitary (vendor)", "Campus shuttle schedules, verified purchase order execution & bill settlements.", "Integrated DB accounts linked with store vendor directory (4 approved partners) & transport operations."],
    ["15. Safety Regulators &\nUniv. Registrar", "District Fire & Safety\nInspectorate (inspector)", "Statutory ISO 9001 audit trails, fire extinguisher stock & emergency readiness.", "Verifies ABC Fire Extinguisher stock (SAF-401: 8 units), immutable audit_log & 1-click CSV/PDF reports."],
]

VOC_CTQ_ALL = [
    ["1. Hostel Owner", "\"I need 100% financial clarity on revenue, 8 expense heads & net profit without leakages.\"", "100% P&L Reconciliation + High-Value Expense Gates.", "Owner Command Center (Rs. 602.8k / Rs. 187.9k / Rs. 414.9k) + >Rs. 2.5k/>Rs. 5k approval gates."],
    ["2. Chief Warden", "\"Paper registers cause duplicate bed bookings and force me to chase 11 separate staff desks.\"", "0% Bed Overbooking + Single-Screen 11-Dept Hub.", "Poka-Yoke capacity lock + Warden Central Control Centre uniting 11 departments."],
    ["3. Resident Student", "\"I need my room leaking tap fixed within 24h and transparent fee & mess records.\"", "Grievance SLA <= 24h + Complete Resident Portal.", "Student Portal (Room 106 Bed #2, receipts, ticket tracker, 7-day menu, 1-5 star ratings)."],
    ["4. Parent / Guardian", "\"I want real-time certainty my child is inside campus and must approve leaves before exit.\"", "100% Verified Parent SOS + Leave Consent Lock.", "10-digit regex SOS check + Parent Portal whereabouts ('In Campus', 12 check-ins) & leave consent."],
    ["5. Finance Accountant", "\"Handwritten fee slips cause till variance and hide overdue student balances.\"", "100% Sequential Receipt Audit + Zero Variance.", "Accountant Cashier Desk (Rs. 715.4k assessed, 84.3% collected, 10 defaulters, CSV export)."],
    ["6. Security Guard", "\"Manual night registers get forged and overdue student outpasses are missed at the gate.\"", "100% Timestamped Gate Log + Curfew Alerting.", "Express Biometric/Outpass Scanner + Active Visitors (2) + Night Curfew (9 PM-6 AM) alert."],
    ["7. Mess Manager", "\"Without approved leave counts, the kitchen over-cooks food and students miss menu updates.\"", "Real-Time Diner Sync + 100% Weekly Menu Visibility.", "Mess Command Desk (10 expected diners, 9 pantry items, 4.4/5 rating, 1-click menu broadcast)."],
    ["8. Receptionist", "\"Enquiry calls get lost in notebooks and we lack live vacant bed visibility during tours.\"", "100% Lead Pipeline + Live Room Bed Sync.", "Reception Desk (6 leads, visitor appointments, parcel desk, real-time room availability)."],
    ["9. Maintenance Supv.", "\"Verbal complaints get forgotten and technician repair expenditures go unaudited.\"", "100% Ticket-to-Work-Order Traceability + Cost Gate.", "Maintenance Desk (16 WOs, 4/4 techs ready, Rs. 3,200 cost) + >Rs. 2,500 Owner gate."],
    ["10. Housekeeping Mgr.", "\"Cleaning staff learn about room allocations or checkouts too late for room readiness.\"", "Automated Room-Turnover Trigger on Every Allocation.", "Housekeeping Desk (28 tasks, 4.7/5 hygiene) auto-notified via workflow_on_room_allocated."],
    ["11. HR Manager", "\"Tracking 17 employees' shifts and leaves risks exposing confidential salary figures.\"", "100% Roster Attendance + Strict Salary Confidentiality.", "HR Command (17 staff, Rs. 134k payroll, 4.6/5 appraisal) masking wages from Warden via RBAC."],
    ["12. Inventory Manager", "\"Critical cleaning/safety supplies run dry and large vendor orders lack formal Owner approval.\"", "Zero Safety Stockouts + Automated PO Routing.", "Central Store (7 SKUs, Rs. 111.6k value, 17 POs, 4 vendors) + >Rs. 5,000 Owner gate."],
    ["13. Regulators & Vendors", "\"Auditors require immutable evidence trails and fire safety stock readiness.\"", "100% ISO 9001 Audit Readiness + Verified PO Refs.", "Tamper-evident audit_log, safety inventory tracking (SAF-401) & sequential PO numbering."],
]

DASHBOARD_GALLERY = [
    ("1. Hostel Owner Executive Command Center", "owner (Rajesh Sharma)", "owner_command.png",
     "Needs & Role: Main Admin overseeing fiscal health, net margin, staff oversight & expenditure approvals. Live Metrics: Rs. 602,800 Revenue, Rs. 187,900 Expenses (8 Heads), Rs. 414,900 Net Profit (68.8% Margin), 32.3% Bed Occupancy (10/31 Beds), live active visitor escalations."),
    ("2. Chief Warden Central Control Centre", "karan (Karan Das)", "warden_hub.png",
     "Needs & Role: Daily operations hub uniting 11 hostel departments in one interface without re-login. Live Metrics: 32.3% Occupancy, 7 Inside / 1 Outside, 3 Curfew Violations, 2 Open Maintenance Tickets, Leave->QR Gatepass workflow & Directive dispatch (Payroll masked)."),
    ("3. Resident Student Portal", "STU005 (Harshit Singh Dobal)", "student_portal.png",
     "Needs & Role: Self-service living hub for bed status, fee receipts, maintenance tickets, attendance & 1-5 star ratings. Live Metrics: Room 106 Bed #2 (Floor 2), Rs. 150 Fee Due (Rs. 75,100 paid), 13 logged grievances & complete academic KYC profile."),
    ("4. Parent & Guardian Transparency Hub", "parent (Bhupal Singh Dobal)", "parent_portal.png",
     "Needs & Role: Family peace-of-mind tracking ward attendance, curfew safety, fees & home leave approvals. Live Metrics: Ward STU005 'In Campus', 100% Verified (12 Check-ins), Rs. 150 Fee Due, Home Leave history, Daily Biometric Gatepass Logs & Warden Helpline."),
    ("5. Accountant Financial Cashier Desk", "accountant (Ramesh Verma)", "accountant_desk.png",
     "Needs & Role: Zero-variance fee collection, instant sequential receipts & overdue defaulter follow-up. Live Metrics: Rs. 715,450 Total Assessed, Rs. 602,800 Collected (84.3% recovery), Rs. 112,650 Pending Dues across 10 defaulters, Express Collect & CSV export."),
    ("6. Main Gate Security Command Desk", "guard (Ram Singh)", "security_desk.png",
     "Needs & Role: Campus perimeter control via biometric gate scanning, visitor passes & night curfew enforcement. Live Metrics: 10 In Campus, 0 Outside, 2 Active Visitors in Campus, Night Curfew Active (9 PM-6 AM) & automated parent entry/exit notifications."),
    ("7. Mess & Dining Command Desk", "mess (Suresh Rawat)", "mess_menu.png",
     "Needs & Role: Dining quality, 7-day meal menu publishing, headcount sync & grocery pantry tracking. Live Metrics: 10 Expected Diners, Dinner Serving Now, 9 Pantry Items Tracked, 4.4/5.0 Mess Rating across 4 verified reviews & 1-click Broadcast Menu Notice."),
    ("8. Front Desk & Reception Desk", "receptionist (Pooja Negi)", "receptionist_desk.png",
     "Needs & Role: Admission enquiry pipeline, visitor appointment scheduling, courier parcel desk & room check. Live Metrics: 6 Total Leads (#1-#6), Courier & Parcel tracking, Live Room Availability sync & Campus Emergency Contact Directory."),
    ("9. Maintenance & Technical Desk", "maint_supervisor (Anil Bisht)", "maintenance_desk.png",
     "Needs & Role: Facility work order triage, technician roster scheduling & preventive maintenance. Live Metrics: 16 Total Work Orders (10 Active, 5 Fixed), 4/4 Available Technicians Ready, Rs. 3,200 Cumulative Repair Cost & >Rs. 2,500 Owner gate integration."),
    ("10. Housekeeping & Hygiene Command Desk", "housekeeping (Geeta Devi)", "housekeeping_desk.png",
     "Needs & Role: Daily sanitation scheduling, common-area checklists & automated post-allocation room readiness. Live Metrics: 28 Scheduled Tasks (3 Done, 25 Pending), 4.7/5.0 Hygiene Rating from supervisory audits & 0 Open Hygiene Complaints."),
    ("11. HR & Workforce Command Desk", "hr_manager (Vikram Sethi)", "hr_desk.png",
     "Needs & Role: Complete employee directory, biometric staff attendance, shift rosters, leaves & payroll. Live Metrics: 17 Total Staff, 16 On Duty Today, 0 On Leave, Rs. 134,000 Monthly Payroll Commit & 4.6/5.0 Staff Appraisal Index (confidential salaries protected)."),
    ("12. Central Store & Inventory Desk", "inventory (Manish Rawat)", "inventory_desk.png",
     "Needs & Role: Store asset SKU tracking, minimum safety-stock alerts, stock issuance & vendor PO procurement. Live Metrics: 7 Tracked SKUs (Rs. 111,640 Stock Valuation), 0 Low-Stock Alerts, 17 Active Purchase Orders, 4 Approved Vendors & >Rs. 5,000 Owner gate."),
]


def scaled_size_for_pdf(img_path: Path, max_w_inch: float = 6.5, max_h_inch: float = 3.8):
    with PILImage.open(img_path) as im:
        w, h = im.size
    ratio = h / w
    out_w = max_w_inch
    out_h = out_w * ratio
    if out_h > max_h_inch:
        out_h = max_h_inch
        out_w = out_h / ratio
    return out_w * inch, out_h * inch


# =============================================================================
# DOCX HELPERS & BUILDER
# =============================================================================
def set_cell_bg(cell, hex_col):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_col}"/>'))


def set_cell_pad(cell, top=75, bottom=75, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for tag, val in [("w:top", top), ("w:bottom", bottom), ("w:left", left), ("w:right", right)]:
        n = OxmlElement(tag)
        n.set(qn("w:w"), str(val))
        n.set(qn("w:type"), "dxa")
        tcMar.append(n)
    tcPr.append(tcMar)


def docx_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = DocxPt(14 if level > 1 else 18)
    p.paragraph_format.space_after = DocxPt(5)
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Calibri"
    if level == 1:
        r.font.size = DocxPt(15.5)
        r.font.color.rgb = DocxRGB(15, 31, 61)
    elif level == 2:
        r.font.size = DocxPt(12.5)
        r.font.color.rgb = DocxRGB(30, 58, 138)
    else:
        r.font.size = DocxPt(10.5)
        r.font.color.rgb = DocxRGB(13, 148, 136)
    return p


def docx_p(doc, text, bold_prefix="", space_after=5):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = DocxPt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rp = p.add_run(bold_prefix)
        rp.bold = True
        rp.font.name = "Calibri"
        rp.font.size = DocxPt(10.5)
        rp.font.color.rgb = DocxRGB(15, 31, 61)
    if text:
        rt = p.add_run(text)
        rt.font.name = "Calibri"
        rt.font.size = DocxPt(10.5)
        rt.font.color.rgb = DocxRGB(30, 41, 59)
    return p


def docx_table(doc, headers, rows):
    t = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for c_i, h in enumerate(headers):
        cell = t.rows[0].cells[c_i]
        set_cell_bg(cell, "0F1F3D")
        set_cell_pad(cell)
        r = cell.paragraphs[0].add_run(h)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = DocxPt(9.0)
        r.font.color.rgb = DocxRGB(255, 255, 255)
    for r_i, row in enumerate(rows):
        bg = "FFFFFF" if r_i % 2 == 0 else "F1F5F9"
        for c_i, val in enumerate(row):
            cell = t.rows[r_i + 1].cells[c_i]
            set_cell_bg(cell, bg)
            set_cell_pad(cell)
            r = cell.paragraphs[0].add_run(str(val).replace("Rs. ", "₹"))
            r.font.name = "Calibri"
            r.font.size = DocxPt(8.7)
            r.bold = (c_i == 0)
            r.font.color.rgb = DocxRGB(30, 58, 138) if c_i == 0 else DocxRGB(15, 23, 42)
    doc.add_paragraph().paragraph_format.space_after = DocxPt(4)


def docx_image(doc, path: Path, caption: str, width_in: float = 6.2):
    if not path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = DocxPt(5)
    p.paragraph_format.space_after = DocxPt(2)
    p.add_run().add_picture(str(path), width=DocxInches(width_in))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = DocxPt(8)
    rc = cp.add_run(caption)
    rc.italic = True
    rc.font.name = "Calibri"
    rc.font.size = DocxPt(9.0)
    rc.font.color.rgb = DocxRGB(71, 85, 105)


def build_docx():
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = DocxInches(0.8)
        sec.bottom_margin = DocxInches(0.8)
        sec.left_margin = DocxInches(0.8)
        sec.right_margin = DocxInches(0.8)
        hdr = sec.header.paragraphs[0]
        hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        rh = hdr.add_run("TQM Hostel Management Enterprise  |  Complete 12-Role ERP Report (Review 1 + Review 2)")
        rh.font.size = DocxPt(8.5)
        rh.font.color.rgb = DocxRGB(100, 116, 139)

    # 1. Cover Page
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = DocxPt(36)
    r = p.add_run("COMPREHENSIVE PROJECT EVALUATION REPORT\nReview 1 (Setup & SRS) + Review 2 (CRUD & All 12 Role Dashboards)\n\n")
    r.bold = True
    r.font.size = DocxPt(12)
    r.font.color.rgb = DocxRGB(217, 119, 6)

    pt = doc.add_paragraph()
    pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rt = pt.add_run(f"{META['title']}\n")
    rt.bold = True
    rt.font.size = DocxPt(26)
    rt.font.color.rgb = DocxRGB(15, 31, 61)
    rs = pt.add_run(f"{META['tagline']}\n\n")
    rs.bold = True
    rs.font.size = DocxPt(12.5)
    rs.font.color.rgb = DocxRGB(13, 148, 136)

    pm = doc.add_paragraph()
    pm.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pm.paragraph_format.space_before = DocxPt(20)
    rm = pm.add_run(
        f"Technology Stack:\n{META['stack']}\n\n"
        f"Verified Implementation Metrics:\n{META['metrics_line'].replace('Rs. ', '₹')}\n\n\n"
        f"Submitted By:\n{META['presenter']}\n{META['role']}\n{META['university']}\n"
    )
    rm.font.size = DocxPt(11.5)
    rm.font.color.rgb = DocxRGB(30, 41, 59)
    doc.add_page_break()

    # Certificate, Declaration, Acknowledgement, Abstract
    docx_heading(doc, "1. CERTIFICATE, DECLARATION, ACKNOWLEDGEMENT & ABSTRACT", 1)
    docx_heading(doc, "Certificate", 2)
    docx_p(doc,
        f"This certifies that the project report entitled '{META['title']}' submitted by {META['presenter']} "
        f"({META['role']}, {META['university']}) for Review 1 (Setup & SRS) and Review 2 (CRUD & Core Features) evaluation "
        "represents authentic software engineering work built under Total Quality Management (TQM Q08) methodology and validated across all "
        "12 role-based dashboards, 70 SQLite tables, 27 active database accounts, and 151 automated pytest test cases (100% passing)."
    )
    docx_p(doc, "\n___________________________                    ___________________________\nProject Supervisor                                         Head of Department (DCA)", space_after=10)

    docx_heading(doc, "Declaration & Acknowledgement", 2)
    docx_p(doc,
        f"I, {META['presenter']}, declare that this project implementation in Python 3.13.1, Flet Desktop 1.0.5 (Flutter Skia), and SQLite 3 WAL "
        f"is original work. I express sincere gratitude to the faculty of the Department of Computer Applications, {META['university']}, for guiding "
        "the TQM Q08 quality frameworks (Mendelow Grid, VoC-CTQ, SIPOC, Pareto, Ishikawa, FMEA, Deming PDCA) and full-stack ERP verification."
    )

    docx_heading(doc, "Abstract", 2)
    docx_p(doc,
        "Conventional manual hostel management suffers from room overbooking, fee arrears leakage, untraceable grievance delays, weak night curfew accountability, "
        "disjointed dining headcounts, and unmonitored store stockouts. TQM Hostel Management Enterprise resolves these operational bottlenecks via an ACID-compliant "
        "native desktop ERP built with Python 3.13.1, Flet 1.0.5 (120 FPS Flutter Skia engine), and SQLite Write-Ahead Logging across 70 relational tables.\n\n"
        "Serving 12 distinct role-based dashboards (Owner, Chief Warden, Student, Parent, Accountant, Security Guard, Mess Manager, Receptionist, Maintenance Supervisor, "
        "Housekeeping Manager, HR Manager, and Inventory Manager) plus extended Medical, Transport, Counselor, Vendor, and Regulatory stakeholders, the platform enforces "
        "Poka-Yoke capacity locks, verified 10-digit parent KYC, ₹602,800 collected revenue (₹414,900 net profit / 68.8% margin), >₹2,500 maintenance & >₹5,000 PO "
        "Owner approval gates, confidential HR salary masking, and 151/151 passing automated pytest tests."
    )
    doc.add_page_break()

    docx_heading(doc, "TABLE OF CONTENTS", 1)
    docx_table(doc, ["Sec.", "Report Section Title", "Evaluation Phase"], TOC_ROWS)
    doc.add_page_break()

    # Section 2
    docx_heading(doc, "2. HOSTEL OPERATIONAL BASELINE & ROOT PROBLEM STATEMENT", 1)
    docx_p(doc, "Traditional manual hostel registers create critical operational vulnerabilities across all 12 hostel departments:")
    docx_table(doc,
        ["Failure Mode", "Legacy Manual Risk & Impacted Stakeholders", "Implemented TQM Baseline Enabler"],
        [
            ["1. Uncontrolled Overbooking & Ghost Beds", "Duplicate bed slots & missing availability info for Wardens, Receptionists & Housekeeping.", "Poka-Yoke Automated Bed Allocation Engine + Housekeeping turnover alert."],
            ["2. Fee Arrears Leakage & Cash Variance", "Lost handwritten fee slips impacting Accountants, Students, Parents & Hostel Owner.", "Express Invoicing, UPI/Cash/Card/Bank split, sequential receipts & CSV audit."],
            ["3. Grievance & Facility Repair Black Hole", "Lost plumbing/electrical tickets lacking SLA accountability for Students & Maintenance.", "Closed-Loop Grievance -> Work Order Desk + technician dispatch + >₹2.5k Owner gate."],
            ["4. Security, Dining, HR & Store Blindspots", "Forged night logs, missing SOS contacts, inaccurate kitchen headcounts, store stockouts & payroll leaks.", "Biometric/QR Gate Scanner, 10-digit SOS KYC, Mess headcount sync, SKU safety thresholds & masked HR payroll."],
        ]
    )

    # Section 3
    docx_heading(doc, "3. STAKEHOLDER ANALYSIS: MENDELOW GRID & ALL 15 STAKEHOLDER PROFILES", 1)
    docx_p(doc, "In compliance with ISO 9001:2015 Clause 4.2 (Understanding the Needs and Expectations of Interested Parties), every hostel stakeholder is mapped by Power, Interest, Operational Needs, and Digital Enablers:")
    docx_table(doc, ["Stakeholder / Role", "Persona & Account", "Primary Operational Needs", "Core System Responsibilities & Enablers"], STAKEHOLDERS_FULL)

    # Section 4
    docx_heading(doc, "4. COMPLETE VOICE OF CUSTOMER (VoC) TO CTQ MATRIX (ALL 12+ STAKEHOLDERS)", 1)
    docx_p(doc, "Six Sigma & TQM methodology translating qualitative Voice of Customer requirements from every dashboard stakeholder into measurable CTQ targets:")
    docx_table(doc, ["Stakeholder Group", "Voice of Customer (VoC)", "Critical-to-Quality (CTQ)", "Implemented Technical Enabler"], VOC_CTQ_ALL)

    # Section 5
    docx_heading(doc, "5. QUALITY OBJECTIVES ALIGNED WITH TQM PRINCIPLES (TQM Q08)", 1)
    for pfx, txt in [
        ("Objective 1 (Process Quality — Poka-Yoke): ", "Zero room overbooking across 12 rooms (31 beds) with automatic Housekeeping readiness turnover triggers."),
        ("Objective 2 (Customer Focus — Sub-24h SLA): ", "100% Complaint-to-Work-Order conversion across 4/4 technicians maintaining 4.5/5.0 student & 4.4/5.0 mess satisfaction."),
        ("Objective 3 (Fact-Based Management — Reconciliation): ", "100% digital reconciliation across ₹715,450 invoiced, ₹602,800 collected (84.3%), ₹187,900 expenses & ₹414,900 profit (68.8%)."),
        ("Objective 4 (Safety & Hygiene Assurance — ISO 9001): ", "100% verified 10-digit parent SOS KYC, QR Gatepasses, 9 PM–6 AM curfew logs, 4.7/5.0 housekeeping score & protected HR payroll."),
        ("Objective 5 (Continuous Improvement — Governance): ", "Immutable audit_log across 70 tables, Owner approval gates (>₹2,500 maint / >₹5,000 PO), backups & 151/151 passing tests."),
    ]:
        docx_p(doc, txt, bold_prefix=pfx)

    # Section 6
    docx_heading(doc, "6. SCOPE AND USER ROLES (COMPLETE 12-ROLE RBAC PRIVILEGE MATRIX)", 1)
    docx_table(doc,
        ["#", "Role Name", "Routes", "Authorized Operations", "Explicit RBAC Isolation & Guards"],
        [
            ["1", "Hostel Owner", "26", "Full P&L, 8-head Expenses, 12-Dept Hub, Users, Approvals, Emergency", "Single-hostel ERP; all approvals logged in approval_history."],
            ["2", "Chief Warden (Admin)", "24", "11-Dept Hub, Checklist, Tasks, Leave->Gatepass, Bed Alloc, Directives", "Payroll salaries masked ('Confidential'); cannot alter bank ledger."],
            ["3", "Resident Student", "9", "Profile, Room/Bed, Fee Receipts, Complaints, Attendance, Mess, Feedback", "Isolated strictly to own records; cannot inspect peers."],
            ["4", "Accountant", "6", "Fee Assessment, Payment Collect, Defaulters, CSV Financial Ledger", "Cannot modify room capacities, payroll, or system settings."],
            ["5", "Parent / Guardian", "6", "Ward Safety Status, Check-ins, Fee Balance, Mess Menu, Leave Consent", "Scoped strictly to linked ward (STU005); read-only on hostel ops."],
            ["6", "Security Guard", "6", "Gate Scanner, Active Outpass Watchlist, Visitor Log, Curfew Alerts", "Cannot view or edit fee ledgers or HR records."],
            ["7", "Mess Manager", "8", "Kitchen Desk, 7-Day Menu Planner, Pantry Stock, Headcounts, Staff Shifts", "Scoped strictly to dining/pantry; cannot modify fee billing."],
            ["8", "Receptionist", "8", "Admission Enquiries, Appointments, Room Availability, Parcels, Directory", "Cannot approve leaves, collect fees, or alter room locks."],
            ["9", "Maintenance Supv.", "8", "Work Orders, 4/4 Technicians, Preventive Schedules, Costs, Complaints", "Work Orders > ₹2,500 require Owner authorization."],
            ["10", "Housekeeping Mgr.", "7", "Cleaning Schedules, Task Checklists, Cleanliness Complaints, Audits", "Cannot view financial ledgers or disciplinary files."],
            ["11", "HR Manager", "7", "17 Employee Directory, Staff Attendance, Leaves, Payroll & Wages", "Only HR & Owner access confidential salary columns."],
            ["12", "Inventory Manager", "8", "Central Store (7 SKUs), Purchase Orders, Vendors (4), Stock Movement", "Purchase Orders > ₹5,000 require Owner authorization."],
        ]
    )

    # Section 7
    docx_heading(doc, "7. SIPOC HIGH-LEVEL MACRO PROCESS MAP (END-TO-END)", 1)
    docx_table(doc,
        ["Suppliers", "Inputs", "Process (End-to-End)", "Outputs", "Customers"],
        [[
            "Student Applicants\nParents & Guardians\nReception Leads\nMess & Store Vendors\nMaint. Contractors\nUPI / Bank Gateways\nHR & Regulators",
            "Admission KYC Form\n10-Digit Mobile & SOS\nSemester Fee Dues\nRepair & Hygiene Tickets\nBiometric Gate Scans\nPantry & Store SKUs",
            "1. Reception Lead -> KYC\n2. Poka-Yoke Bed Lock\n3. Fee Billing & Pay\n4. QR Gate & Curfew\n5. Grievance -> Work Order\n6. Mess, HR & PO Gates",
            "Verified Student Profile\nRoom 106 Bed #2 Slot\nSequential Receipt #\nCurfew & Visitor Log\nResolved WO & Hygiene\nRs. 414.9k Profit KPIs",
            "Resident Students\nParents / Families\nChief Warden\nHostel Owner\n8 Dept Managers\nUniversity Audit Board"
        ]]
    )

    # Section 8
    docx_heading(doc, "8. MODULAR ARCHITECTURE, GOLDEN RULE & USE CASE DIAGRAM", 1)
    docx_p(doc, "\"The screen must not talk to the database.\" Every view in flet_views/ (24 files) invokes services/ modules validated by utils/authorization.py before touching database.py (70 SQLite WAL tables).", bold_prefix="Golden Architectural Rule: ")
    docx_image(doc, DIAGRAMS_DIR / "system_architecture.png", "Figure 1: 3-Tier Native Desktop ERP System Architecture", 6.2)
    docx_image(doc, DIAGRAMS_DIR / "use_case_diagram.png", "Figure 2: Multi-Role UML Use Case Diagram", 6.0)

    # Section 9 & 10
    docx_heading(doc, "9. SOFTWARE REQUIREMENTS SPECIFICATION (IEEE STD 830)", 1)
    docx_table(doc,
        ["ID Range", "Requirement Specification Summary"],
        [
            ["FR-01 to FR-04", "12-role bcrypt auth + 24h TTL tokens; 10-digit KYC & parent SOS; Poka-Yoke bed locks + Housekeeping alerts; Automated invoicing & UPI/Cash/Bank/Card receipts."],
            ["FR-05 to FR-08", "Grievance -> Work Order conversion (>₹2.5k Owner gate); Biometric/QR Gatepass & curfew logs; 7-day Mess Menu & pantry; Store SKUs & PO >₹5k Owner gate."],
            ["FR-09 to FR-12", "17-staff HR attendance & masked payroll; 12-Dept Owner Hub & 11-Dept Warden Hub; CSV/PDF statutory exports; Light/Dark mode & timestamped DB backups."],
            ["NFR-01 to NFR-05", "120 FPS Flutter Skia UI (<10ms SQLite WAL commit); ACID foreign keys (0 violations); strict RBAC privacy masking; offline HostelERP.exe; 151/151 pytest pass."],
        ]
    )

    docx_heading(doc, "10. CORE MODULES, 70-TABLE ER DIAGRAM & DFD LEVEL 0, 1, 2", 1)
    docx_p(doc, "The database architecture integrates 70 SQLite tables connecting user/resident identities, rooms, allocations, fees, receipts, grievances, maintenance work orders, housekeeping checklists, gatepasses, visitor logs, mess schedules, HR staff profiles, store inventory, purchase orders, approvals, and immutable audit trails.")
    docx_image(doc, DIAGRAMS_DIR / "er_diagram.png", "Figure 3: Relational Entity-Relationship (ER) Diagram", 6.2)
    docx_image(doc, DIAGRAMS_DIR / "dfd_level_0.png", "Figure 4: Level-0 Context Data Flow Diagram", 5.8)
    docx_image(doc, DIAGRAMS_DIR / "dfd_level_1.png", "Figure 5: Level-1 Departmental Data Flow Diagram", 6.0)
    docx_image(doc, DIAGRAMS_DIR / "dfd_level_2.png", "Figure 6: Level-2 Transactional Workflow Data Flow Diagram", 5.8)

    # Section 11, 12, 13
    docx_heading(doc, "11. CORE FEATURES ALIGNED WITH TQM PRINCIPLES & 12. ACID/WAL DATABASE", 1)
    docx_p(doc, "Every operational module directly realizes TQM theory: Poka-Yoke (Shingo) prevents bed double-allocation; Fact-Based Management (Juran) tracks ₹602,800 revenue and ₹187,900 expenses; Continuous Improvement (Deming PDCA) governs 16 facility work orders and 28 housekeeping tasks; Total Customer Focus (Crosby) ties 4.5/5.0 student, 4.4/5.0 mess, and 4.7/5.0 hygiene scores to live Owner scorecards. SQLite WAL concurrency and atomic rollbacks ensure zero data loss across all 70 tables.")

    docx_heading(doc, "13. COMPLETE 12-DOMAIN CRUD OPERATIONS MATRIX", 1)
    docx_table(doc,
        ["Entity / Domain", "Create (C)", "Read (R)", "Update (U)", "Delete (D)", "RBAC Permissions"],
        [
            ["Students & KYC", "Enroll modal / Reception", "Directory & search", "Edit KYC & parent SOS", "Archive / deactivate", "Warden, Owner, Reception"],
            ["Rooms & Beds", "Add room & slots", "Bed matrix / floor", "Reallocate / vacate", "Decommission room", "Warden, Owner"],
            ["Fees & Receipts", "Assign fee invoice", "Ledger & receipts", "Collect UPI/Cash/Card", "Void invoice", "Accountant, Owner (CRUD); Student/Parent (R)"],
            ["Complaints & WOs", "Submit ticket / WO", "SLA tracking console", "Assign tech & resolve", "Dismiss ticket", "Student (C); Warden/Maint (U); Owner (>₹2.5k)"],
            ["Mess & Pantry", "Publish meal / SKU", "7-day menu & stock", "Edit daily meal items", "Delete SKU / slot", "Mess Mgr, Warden, Owner"],
            ["Hostel Expenses", "Record voucher", "8-head ledger", "Recalculate margin", "Delete voucher", "Owner Only (CRUD)"],
            ["Security & Passes", "Visitor / QR gatepass", "Curfew & outpass", "Mark check-out", "Archive logs", "Guard, Warden, Owner"],
            ["Reception & Parcels", "Log lead / parcel", "Pipeline & parcels", "Update lead status", "Close / hand over", "Receptionist, Warden, Owner"],
            ["Housekeeping Tasks", "Schedule cleaning", "Daily roster & audits", "Verify cleaned", "Cancel task", "Housekeeping, Warden, Owner"],
            ["HR & Payroll", "Onboard staff", "17-staff directory", "Mark attend / salary", "Deactivate account", "HR Mgr, Owner (Warden masked)"],
            ["Inventory & POs", "Add SKU / Create PO", "Stock & 4 vendors", "Issue / approve PO", "Remove SKU", "Inventory Mgr (CU); Owner (>₹5k PO)"],
        ]
    )

    # Section 14: ALL 12 DASHBOARDS GALLERY
    docx_heading(doc, "14. WORKSTATION ERGONOMICS & ALL 12 LIVE DASHBOARDS SHOWCASE", 1)
    docx_p(doc, "Powered by Flet 1.0.5 (120 FPS Flutter Skia engine) with dual Light/Dark themes and keyboard accessibility, below are live desktop screenshots and operational profiles of ALL 12 Role-Based Dashboards:")
    for idx, (dtitle, acct, img_file, summary) in enumerate(DASHBOARD_GALLERY, 1):
        docx_heading(doc, f"14.{idx} {dtitle} ({acct})", 2)
        docx_p(doc, summary)
        docx_image(doc, SCREENSHOTS_DIR / img_file, f"Figure {6 + idx}: Live Desktop Screen — {dtitle}", 6.0)

    # Section 15: Workflows
    docx_heading(doc, "15. MAIN SYSTEM WORKFLOW & CROSS-DEPARTMENT WORKFLOWS (A TO H)", 1)
    docx_p(doc, "1. Workflow A & E (Complaint -> Work Order & Owner Gate): Student complaints convert to Work Orders; repairs > ₹2,500 log approval_history and alert Owner.")
    docx_p(doc, "2. Workflow B (Leave -> Security Gatepass): Warden verifies parent consent, approves leave, and auto-generates qr_gate_passes token for Security Guard.")
    docx_p(doc, "3. Workflow C (Bed Allocation -> Housekeeping): Room allocation automatically triggers workflow_on_room_allocated alerting Housekeeping Manager.")
    docx_p(doc, "4. Workflow D, F, G & H (Procurement, Directives & HR Privacy): Purchase requisitions > ₹5,000 require Owner sign-off; Warden dispatches Mess/Hygiene tasks while HR payroll salaries remain masked.")

    # Section 16 & 17: TQM Diagnostics & Governance
    docx_heading(doc, "16. TQM DIAGNOSTICS: PARETO (80/20) & ISHIKAWA FISHBONE 5M", 1)
    docx_p(doc, "Live SQLite complaint telemetry (n=20) confirms Plumbing (12 = 60%) and Electrical (3 = 15%) represent 75% of all maintenance friction, guiding targeted preventive maintenance.")
    docx_image(doc, CHARTS_DIR / "pareto_complaints.png", "Figure 19: Live Pareto (80/20) Root-Cause Chart from SQLite Complaints (n=20)", 5.8)
    docx_image(doc, CHARTS_DIR / "ishikawa_fishbone.png", "Figure 20: Ishikawa (Fishbone) 5M Root-Cause Diagram", 6.1)

    docx_heading(doc, "17. TQM GOVERNANCE: FMEA RISK MATRIX & DEMING PDCA CYCLE", 1)
    docx_table(doc,
        ["Failure Mode", "Sev (S)", "Occ (O)", "Det (D)", "Before -> After RPN", "Corrective Poka-Yoke & System Action"],
        [
            ["Fee Arrears Leakage", "8", "4", "3", "96 -> 8 (-91.7%)", "Automated semester invoicing, UPI split & Accountant ledger"],
            ["Untracked Late Curfew", "7", "4", "2", "56 -> 10 (-82.1%)", "QR gatepasses, biometric scanner & Security curfew alerts"],
            ["Unresolved Maint. Hazard", "10", "2", "2", "40 -> 10 (-75.0%)", "Sub-24h Work Order SLA & >₹2,500 Owner escalation"],
            ["Room Bed Over-Allocation", "9", "2", "2", "36 -> 4 (-88.9%)", "SQLite transactional capacity lock & Housekeeping alerts"],
        ]
    )
    docx_image(doc, CHARTS_DIR / "fmea_rpn_chart.png", "Figure 21: FMEA Risk Priority Number (RPN) Before vs. After Chart", 5.6)

    # Section 18 & 19 & 20
    docx_heading(doc, "18. APPLICATION SETUP, 151/151 PYTEST PROOF & ALL 12 TEST PERSONAS", 1)
    docx_p(doc, "Automated Regression Verification: `python -m pytest tests/ -q` executed 151 tests across all 12 roles and workflows with 151 passed in 63.45s (100% green). Packaged executable `dist/HostelERP/HostelERP.exe` (20.05 MB) passed `--verify` across all 12 roles.")
    docx_table(doc,
        ["Role", "Username", "Password", "Verified Live Persona & Account Scope"],
        [
            ["Owner", "owner", "owner123", "Rajesh Sharma — Executive P&L, 12-Dept Hub, Approvals"],
            ["Chief Warden", "karan", "admin123", "Karan Das — 11-Dept Central Control Centre"],
            ["Resident Student", "STU005 / STU006", "student123 / password123", "Harshit Dobal (Rm 106 #2) / Karan Das (Rm 101 #2)"],
            ["Accountant", "accountant", "accountant123", "Ramesh Verma — ₹715.4k Assessed, Express Cashier Desk"],
            ["Parent / Guardian", "parent", "parent123", "Bhupal Singh Dobal — Linked Ward STU005 Safety"],
            ["Security Guard", "guard", "guard123", "Ram Singh — Gate Scanner, Curfew & Visitor Log"],
            ["Mess Manager", "mess", "mess123", "Suresh Rawat — 7-Day Menu, 10 Diners, Pantry Stock"],
            ["Receptionist", "receptionist", "receptionist123", "Pooja Negi — 6 Leads, Appointments & Parcels"],
            ["Maintenance Supv.", "maint_supervisor", "maint123", "Anil Bisht — 16 Work Orders & 4/4 Technicians"],
            ["Housekeeping Mgr.", "housekeeping", "housekeeping123", "Geeta Devi — 28 Cleaning Tasks & 4.7/5 Hygiene"],
            ["HR Manager", "hr_manager", "hr_manager123", "Vikram Sethi — 17 Staff & ₹134,000 Monthly Payroll"],
            ["Inventory Manager", "inventory", "inventory123", "Manish Rawat — 7 Store SKUs & 17 Active POs"],
        ]
    )

    docx_heading(doc, "19. LIVE DEMONSTRATION WALKTHROUGH (PHASES 1 TO 9)", 1)
    docx_p(doc, "Demonstrating Student Directory KYC & Poka-Yoke bed allocations (Phases 1–3), Owner Executive Cash Flow & 8-Head Expense Analysis (Phases 4–6), and Mess Menu & Grievance Quality Loops (Phases 7–9):")
    docx_image(doc, SCREENSHOTS_DIR / "student_directory.png", "Figure 22: Live Demo Phase 1-3 — Student Directory & Poka-Yoke Bed Allocation", 6.0)
    docx_image(doc, CHARTS_DIR / "financial_overview_chart.png", "Figure 23: Live Financial Cash Flow & 8-Head Operating Expense Breakdown", 5.9)

    docx_heading(doc, "20. CONCLUSION & ACADEMIC DELIVERABLE ALIGNMENT", 1)
    docx_p(doc,
        f"TQM Hostel Management Enterprise unites Review 1 (IEEE Std 830 SRS, 15-Stakeholder Mendelow Grid, 12-Role VoC-to-CTQ, SIPOC, ER & DFD Levels 0-2) "
        f"and Review 2 (12-Role Desktop ERP, 70-table SQLite WAL database, complete CRUD across all 12 departments, Pareto/Fishbone/FMEA/PDCA analytics, and 151/151 passing automated tests) "
        f"for {META['university']}."
    )

    doc.save(str(OUT_DOCX_COMPLETE))
    print(f"[SUCCESS] Generated MAXIMIZED DOCX Report: {OUT_DOCX_COMPLETE}")
    try:
        doc.save(str(OUT_DOCX))
        print(f"[SUCCESS] Also updated: {OUT_DOCX}")
    except PermissionError:
        print(f"[INFO] {OUT_DOCX.name} is open; use {OUT_DOCX_COMPLETE.name}.")


# =============================================================================
# REPORTLAB PDF BUILDER
# =============================================================================
C_NAVY = rl_colors.HexColor("#0F1F3D")
C_PRIMARY = rl_colors.HexColor("#1E3A8A")
C_TEAL = rl_colors.HexColor("#0D9488")
C_AMBER = rl_colors.HexColor("#D97706")
C_DARK = rl_colors.HexColor("#0F172A")
C_MUTED = rl_colors.HexColor("#475569")
C_BORDER = rl_colors.HexColor("#CBD5E1")
C_ALT = rl_colors.HexColor("#F1F5F9")


class TQMNumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_pages = []

    def showPage(self):
        self._saved_pages.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved_pages)
        for state in self._saved_pages:
            self.__dict__.update(state)
            self._draw_chrome(total)
            super().showPage()
        super().save()

    def _draw_chrome(self, total_pages):
        if self._pageNumber == 1:
            return
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(C_MUTED)
        self.drawString(50, 11 * inch - 34, "TQM HOSTEL MANAGEMENT ENTERPRISE  |  COMPLETE 12-ROLE ERP REPORT (REVIEW 1 + REVIEW 2)")
        self.setStrokeColor(C_BORDER)
        self.setLineWidth(0.6)
        self.line(50, 11 * inch - 40, 8.5 * inch - 50, 11 * inch - 40)
        self.line(50, 42, 8.5 * inch - 50, 42)
        self.setFont("Helvetica", 8)
        self.drawString(50, 29, "Karan Das  •  Department of Computer Applications  •  Amrapali University, Haldwani, Uttarakhand")
        self.drawRightString(8.5 * inch - 50, 29, f"Page {self._pageNumber} of {total_pages}")
        self.restoreState()


def _pdf_safe(txt):
    return str(txt).replace("₹", "Rs. ").replace("—", "-").replace("•", "-").replace(">=", "&gt;=").replace("<=", "&lt;=")


def build_pdf_file(target_path: Path):
    doc = SimpleDocTemplate(
        str(target_path),
        pagesize=letter,
        leftMargin=0.68 * inch,
        rightMargin=0.68 * inch,
        topMargin=0.72 * inch,
        bottomMargin=0.68 * inch,
        title=META["title"],
        author=META["presenter"],
    )
    styles = getSampleStyleSheet()
    st_cover_tag = ParagraphStyle("CTag", parent=styles["Normal"], alignment=1, fontName="Helvetica-Bold", fontSize=11, textColor=C_AMBER, spaceAfter=12)
    st_cover_title = ParagraphStyle("CTitle", parent=styles["Normal"], alignment=1, fontName="Helvetica-Bold", fontSize=25, leading=30, textColor=C_NAVY, spaceAfter=10)
    st_cover_sub = ParagraphStyle("CSub", parent=styles["Normal"], alignment=1, fontName="Helvetica-Bold", fontSize=12.5, leading=17, textColor=C_TEAL, spaceAfter=14)
    st_cover_body = ParagraphStyle("CBody", parent=styles["Normal"], alignment=1, fontName="Helvetica", fontSize=10.5, leading=15, textColor=C_DARK)
    st_h1 = ParagraphStyle("H1", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=13.5, leading=17, textColor=C_NAVY, spaceBefore=12, spaceAfter=5, keepWithNext=True)
    st_h2 = ParagraphStyle("H2", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=C_PRIMARY, spaceBefore=9, spaceAfter=3, keepWithNext=True)
    st_body = ParagraphStyle("Body", parent=styles["Normal"], fontName="Helvetica", fontSize=9.4, leading=13.2, textColor=C_DARK, spaceAfter=4)
    st_cap = ParagraphStyle("Cap", parent=styles["Normal"], alignment=1, fontName="Helvetica-Oblique", fontSize=8.4, textColor=C_MUTED, spaceBefore=2, spaceAfter=8)
    st_tbl_hdr = ParagraphStyle("TH", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.0, leading=10.5, textColor=rl_colors.white)
    st_tbl_cell = ParagraphStyle("TC", parent=styles["Normal"], fontName="Helvetica", fontSize=7.8, leading=10.5, textColor=C_DARK)
    st_tbl_cell_b = ParagraphStyle("TCB", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=7.8, leading=10.5, textColor=C_PRIMARY)

    def pdf_table(headers, rows, widths):
        data = [[Paragraph(_pdf_safe(h), st_tbl_hdr) for h in headers]]
        for r in rows:
            data.append([Paragraph(_pdf_safe(c).replace("\n", "<br/>"), st_tbl_cell_b if i == 0 else st_tbl_cell) for i, c in enumerate(r)])
        t = Table(data, colWidths=[w * inch for w in widths], repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), C_NAVY),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [rl_colors.white, C_ALT]),
            ("GRID", (0, 0), (-1, -1), 0.45, C_BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]))
        return t

    def pdf_img(path: Path, caption: str, max_w: float = 6.5, max_h: float = 3.55):
        if not path.exists():
            return []
        w, h = scaled_size_for_pdf(path, max_w, max_h)
        return [KeepTogether([Spacer(1, 3), RLImage(str(path), width=w, height=h), Paragraph(caption, st_cap)])]

    story = []

    # Cover Page
    story.append(Spacer(1, 0.7 * inch))
    story.append(Paragraph("COMPREHENSIVE PROJECT EVALUATION REPORT<br/>REVIEW 1 (SETUP &amp; SRS) + REVIEW 2 (CRUD &amp; ALL 12 ROLE DASHBOARDS)", st_cover_tag))
    story.append(Paragraph(META["title"], st_cover_title))
    story.append(Paragraph(META["tagline"], st_cover_sub))
    story.append(HRFlowable(width="80%", thickness=1.5, color=C_AMBER, spaceBefore=6, spaceAfter=18))
    story.append(Paragraph(f"<b>Technology Stack:</b><br/>{META['stack']}", st_cover_body))
    story.append(Spacer(1, 14))
    story.append(Paragraph(f"<b>Verified Implementation Footprint:</b><br/>{META['metrics_line']}", st_cover_body))
    story.append(Spacer(1, 0.85 * inch))
    story.append(Paragraph(f"<b>Submitted By:</b><br/><b>{META['presenter']}</b><br/>{META['role']}<br/>{META['university']}", st_cover_body))
    story.append(PageBreak())

    # 1. Front Matter
    story.append(Paragraph("1. CERTIFICATE, DECLARATION, ACKNOWLEDGEMENT &amp; ABSTRACT", st_h1))
    story.append(Paragraph("Certificate", st_h2))
    story.append(Paragraph(
        f"This certifies that the project report entitled <b>{META['title']}</b> submitted by <b>{META['presenter']}</b> "
        f"({META['role']}, {META['university']}) for Review 1 &amp; Review 2 evaluation represents authentic software engineering work "
        "validated across all 12 role dashboards, 70 SQLite tables, 27 database accounts, and 151/151 passing pytest tests.",
        st_body
    ))
    story.append(Paragraph("Declaration &amp; Acknowledgement", st_h2))
    story.append(Paragraph(
        f"I, {META['presenter']}, declare this implementation in Python 3.13.1, Flet Desktop 1.0.5, and SQLite WAL is original work. "
        f"I sincerely thank the faculty of the Department of Computer Applications, {META['university']}, for guiding the TQM Q08 engineering framework.",
        st_body
    ))
    story.append(Paragraph("Abstract", st_h2))
    story.append(Paragraph(
        "Manual hostel registers suffer from overbooking, fee leakage, untracked maintenance delays, weak night curfew tracking, "
        "inaccurate kitchen headcounts, and store stockouts. TQM Hostel Management Enterprise resolves these via an ACID-compliant native desktop ERP "
        "in Python 3.13.1, Flet 1.0.5 (120 FPS Flutter Skia), and SQLite WAL across 70 tables and 12 Role Dashboards. Verified live figures confirm "
        "Rs. 602,800 collected revenue, Rs. 187,900 expenses (8 heads), Rs. 414,900 net profit (68.8% margin), 4.5/5.0 student rating, 4.7/5.0 hygiene score, and 151/151 passing tests.",
        st_body
    ))
    story.append(Paragraph("Table of Contents", st_h2))
    story.append(pdf_table(["Sec.", "Section Title", "Phase"], TOC_ROWS, [0.55, 5.25, 1.3]))
    story.append(PageBreak())

    # 2. Baseline Problem Statement
    story.append(Paragraph("2. HOSTEL OPERATIONAL BASELINE &amp; ROOT PROBLEM STATEMENT", st_h1))
    story.append(pdf_table(
        ["Failure Mode", "Legacy Manual Risk & Impacted Stakeholders", "Implemented TQM Baseline Fix"],
        [
            ["1. Overbooking & Ghost Beds", "Duplicate bed allocations impacting Wardens, Receptionists & Housekeeping.", "Poka-Yoke Automated Bed Lock + Housekeeping turnover alert."],
            ["2. Fee Arrears Leakage", "Handwritten slips causing till variance for Accountants, Parents & Owner.", "Express Invoicing, UPI/Cash/Card split & sequential receipts."],
            ["3. Grievance Black Hole", "Lost plumbing/electrical tickets for Students & Maintenance Supervisors.", "Closed-Loop Grievance -> Work Order Desk + >Rs. 2,500 Owner gate."],
            ["4. Security, Mess & HR Gaps", "Forged night logs, kitchen over-cooking, store stockouts & salary leaks.", "Biometric Gate Scanner, Mess headcount sync, SKU safety & masked HR payroll."],
        ],
        [1.7, 2.65, 2.75]
    ))

    # 3. Complete 15-Stakeholder Matrix
    story.append(Paragraph("3. STAKEHOLDER ANALYSIS: MENDELOW GRID &amp; ALL 15 STAKEHOLDER PROFILES", st_h1))
    story.append(Paragraph("Every internal, operational, family, vendor, and regulatory stakeholder mapped under ISO 9001:2015 Clause 4.2:", st_body))
    story.append(pdf_table(
        ["Stakeholder / Role", "Persona & Account", "Primary Operational Needs", "Core System Responsibilities & Enablers"],
        STAKEHOLDERS_FULL,
        [1.25, 1.25, 2.0, 2.6]
    ))
    story.append(PageBreak())

    # 4. Complete VoC -> CTQ Matrix
    story.append(Paragraph("4. COMPLETE VOICE OF CUSTOMER (VoC) TO CTQ MATRIX (ALL 12+ STAKEHOLDERS)", st_h1))
    story.append(pdf_table(
        ["Stakeholder Group", "Voice of Customer (VoC)", "CTQ Parameter", "Implemented Technical Enabler"],
        VOC_CTQ_ALL,
        [1.25, 2.15, 1.55, 2.15]
    ))

    # 5. Quality Objectives
    story.append(Paragraph("5. QUALITY OBJECTIVES ALIGNED WITH TQM PRINCIPLES (TQM Q08)", st_h1))
    story.append(Paragraph(
        "<b>Obj 1 (Poka-Yoke):</b> 0% duplicate bed errors across 12 rooms (31 beds). <b>Obj 2 (Customer Focus):</b> Sub-24h Grievance SLA & 4.5/5.0 rating. "
        "<b>Obj 3 (Fact-Based Decisions):</b> 100% reconciliation across Rs. 715,450 invoiced, Rs. 602,800 collected & Rs. 414,900 net profit (68.8%). "
        "<b>Obj 4 (Safety Assurance):</b> 100% 10-digit parent SOS KYC, QR Gatepasses, 4.7/5.0 housekeeping & masked payroll. <b>Obj 5 (ISO 9001):</b> 70-table audit trail & 151/151 pytest proof.",
        st_body
    ))

    # 6. 12-Role RBAC & 7. SIPOC
    story.append(Paragraph("6. SCOPE &amp; 12-ROLE RBAC PRIVILEGE MATRIX + 7. SIPOC PROCESS MAP", st_h1))
    story.append(pdf_table(
        ["Role", "Routes", "Authorized Capabilities", "RBAC Isolation & Restrictions"],
        [
            ["1. Owner (owner)", "26", "Full P&L, 8-head Expenses, 12-Dept Hub, Approvals, Emergency", "All approvals audited; single-hostel scope"],
            ["2. Chief Warden (karan)", "24", "11-Dept Control Centre, Leaves->QR Pass, Beds, Directives", "HR payroll masked; cannot alter bank ledger"],
            ["3. Student (STU005)", "9", "Profile, Room 106 Bed #2, Receipts, Tickets, Menu, Feedback", "Strictly isolated to own account"],
            ["4. Accountant", "6", "Rs. 715.4k Billing, UPI/Cash/Card Collect, Defaulters, CSV", "Cannot modify rooms or HR payroll"],
            ["5. Parent", "6", "Ward STU005 Safety, Check-ins, Dues, Mess, Leave Consent", "Scoped to linked ward only; read-only ops"],
            ["6. Security Guard", "6", "Biometric Gate Scanner, Outpass Watchlist, Visitors, Curfew", "Cannot edit fees or HR salaries"],
            ["7. Mess Manager", "8", "10 Diners, 7-Day Menu Planner, Pantry SKUs, Kitchen Shifts", "Scoped to dining/pantry only"],
            ["8. Receptionist", "8", "6 Admission Leads, Visitor Appointments, Parcels, Rooms", "Cannot settle fees or override locks"],
            ["9. Maintenance Supv.", "8", "16 Work Orders, 4/4 Technicians, Preventive Schedules, Costs", "Repairs > Rs. 2,500 gated to Owner"],
            ["10. Housekeeping Mgr.", "7", "28 Cleaning Tasks, Turnover Alerts, 4.7/5 Hygiene Audits", "Cannot view finance or discipline logs"],
            ["11. HR Manager", "7", "17 Staff Directory, Attendance, Leaves, Rs. 134k Payroll", "Only HR & Owner view salaries"],
            ["12. Inventory Mgr.", "8", "7 SKUs (Rs. 111.6k), 17 POs, 4 Vendors, Safety-Stock Alerts", "POs > Rs. 5,000 gated to Owner"],
        ],
        [1.3, 0.55, 2.9, 2.35]
    ))
    story.append(Spacer(1, 6))
    story.append(pdf_table(
        ["Suppliers", "Inputs", "Process", "Outputs", "Customers"],
        [[
            "Students, Parents, Reception, Mess & Store Vendors, Contractors, UPI, Regulators",
            "KYC Form, 10-Digit Phone & SOS, Dues, Repair/Hygiene Tickets, Gate Scans, SKUs",
            "1. KYC -> 2. Bed Lock -> 3. Billing -> 4. QR Gate -> 5. Grievance WO -> 6. Mess/HR/PO",
            "Verified KYC, Rm 106 #2, Receipt #, Curfew Log, Resolved WO, Rs. 414.9k Profit",
            "Students, Parents, Warden, Owner, 8 Dept Managers, Registrar"
        ]],
        [1.4, 1.4, 1.55, 1.45, 1.3]
    ))

    # 8-10 Architecture, SRS, ER, DFD
    story.append(Paragraph("8. ARCHITECTURE, 9. IEEE 830 SRS &amp; 10. RELATIONAL ER / DFD DESIGN", st_h1))
    story.append(Paragraph(
        "<b>Golden Architectural Rule:</b> \"The screen must not talk to the database.\" All 24 Flet views route through services/ and RBAC guards in utils/authorization.py before committing to 70 SQLite WAL tables.",
        st_body
    ))
    story.extend(pdf_img(DIAGRAMS_DIR / "system_architecture.png", "Figure 1: 3-Tier Native Desktop ERP System Architecture", 6.3, 3.4))
    story.extend(pdf_img(DIAGRAMS_DIR / "use_case_diagram.png", "Figure 2: Multi-Role UML Use Case Diagram", 6.0, 3.4))
    story.extend(pdf_img(DIAGRAMS_DIR / "er_diagram.png", "Figure 3: Relational Entity-Relationship (ER) Diagram", 6.3, 3.5))
    story.extend(pdf_img(DIAGRAMS_DIR / "dfd_level_0.png", "Figure 4: Level-0 Context Data Flow Diagram", 5.8, 3.2))
    story.extend(pdf_img(DIAGRAMS_DIR / "dfd_level_1.png", "Figure 5: Level-1 Departmental Data Flow Diagram", 6.2, 3.4))
    story.extend(pdf_img(DIAGRAMS_DIR / "dfd_level_2.png", "Figure 6: Level-2 Transactional Workflow Data Flow Diagram", 6.0, 3.2))

    # 11-13 TQM Alignment, DB, CRUD
    story.append(Paragraph("11. TQM ALIGNMENT, 12. ACID/WAL DATABASE &amp; 13. COMPLETE 12-DOMAIN CRUD MATRIX", st_h1))
    story.append(pdf_table(
        ["Domain", "Create (C)", "Read (R)", "Update (U)", "Delete (D)", "Authorized Roles"],
        [
            ["Students & KYC", "Enroll / Reception", "Directory & search", "Edit KYC / SOS", "Soft archive", "Warden, Owner, Reception"],
            ["Rooms & Beds", "Add room & slots", "Bed matrix", "Reallocate bed", "Decommission", "Warden, Owner"],
            ["Fees & Receipts", "Assign invoice", "Ledger & slips", "UPI/Cash/Card pay", "Void invoice", "Accountant, Owner (CRUD)"],
            ["Complaints & WOs", "Submit ticket/WO", "SLA console", "Assign tech/resolve", "Dismiss", "Student (C); Warden/Maint (U)"],
            ["Mess & Pantry", "Add meal / SKU", "7-day menu/stock", "Edit dishes", "Remove SKU", "Mess Mgr, Warden, Owner"],
            ["Hostel Expenses", "Add voucher", "8-head ledger", "Recalculate P&L", "Delete voucher", "Owner Only"],
            ["Security & Passes", "Visitor / QR Pass", "Curfew & outpass", "Check-out", "Archive log", "Guard, Warden, Owner"],
            ["Reception/Housekeep", "Enquiry / Clean", "Leads / Roster", "Update / Verify", "Close task", "Reception / Housekeep / Warden"],
            ["HR & Inventory", "Staff / SKU / PO", "17 Staff / 7 SKUs", "Attend / Issue / PO", "Deactivate", "HR / Inventory / Owner (>Rs. 5k)"],
        ],
        [1.2, 1.15, 1.1, 1.2, 0.95, 1.5]
    ))

    # 14. ALL 12 LIVE DASHBOARDS SHOWCASE
    story.append(PageBreak())
    story.append(Paragraph("14. WORKSTATION ERGONOMICS &amp; ALL 12 LIVE ROLE DASHBOARDS SHOWCASE", st_h1))
    story.append(Paragraph("Live 120 FPS Flutter/Skia screenshots, stakeholder needs, and verified telemetry across all 12 role-based dashboards:", st_body))
    for idx, (dtitle, acct, img_file, summary) in enumerate(DASHBOARD_GALLERY, 1):
        block = [
            Paragraph(f"14.{idx} {dtitle} ({acct})", st_h2),
            Paragraph(_pdf_safe(summary), st_body),
        ]
        img_p = SCREENSHOTS_DIR / img_file
        if img_p.exists():
            w, h = scaled_size_for_pdf(img_p, 6.2, 3.35)
            block.append(RLImage(str(img_p), width=w, height=h))
            block.append(Paragraph(f"Figure {6 + idx}: Live Desktop Screen - {dtitle}", st_cap))
        story.append(KeepTogether(block))

    # 15-17 Workflows & TQM Analytics
    story.append(Paragraph("15. CROSS-DEPARTMENT WORKFLOWS (A TO H) &amp; 16-17. TQM ANALYTICS (PARETO / ISHIKAWA / FMEA / PDCA)", st_h1))
    story.append(Paragraph(
        "Cross-department ERP automation links Complaint->Work Order (>Rs. 2,500 Owner gate), Leave->QR Gatepass->Security, Room Allocation->Housekeeping turnover, "
        "and Store POs (>Rs. 5,000 Owner gate). Live complaint Pareto (n=20) proves Plumbing (60%) + Electrical (15%) drive 75% of friction; FMEA Poka-Yoke cut Fee Leakage RPN by 91.7% (96->8) and Bed Over-Allocation RPN by 88.9% (36->4).",
        st_body
    ))
    story.extend(pdf_img(CHARTS_DIR / "pareto_complaints.png", "Figure 19: Live Pareto (80/20) Complaint Root-Cause Chart", 6.0, 3.2))
    story.extend(pdf_img(CHARTS_DIR / "ishikawa_fishbone.png", "Figure 20: Ishikawa (Fishbone) 5M Root-Cause Diagram", 6.3, 3.2))
    story.extend(pdf_img(CHARTS_DIR / "fmea_rpn_chart.png", "Figure 21: FMEA Risk Priority Number (RPN) Reduction Chart", 5.9, 3.1))

    # 18-20 Verification, Demos & Conclusion
    story.append(Paragraph("18. SETUP, 151/151 PYTEST VERIFICATION, 19. DEMOS &amp; 20. CONCLUSION", st_h1))
    story.append(Paragraph(
        "<i>python -m pytest tests/ -q</i> passed <b>151/151 tests in 63.45s</b>. Standalone <i>HostelERP.exe</i> (20.05 MB) passed <i>--verify</i> across all 12 role logins (owner, karan, STU005, parent, accountant, guard, mess, receptionist, maint_supervisor, housekeeping, hr_manager, inventory).",
        st_body
    ))
    story.extend(pdf_img(SCREENSHOTS_DIR / "student_directory.png", "Figure 22: Live Demo Phase 1-3 - Student Directory & Poka-Yoke Bed Allocation", 6.3, 3.3))
    story.extend(pdf_img(CHARTS_DIR / "financial_overview_chart.png", "Figure 23: Live Cash Flow & 8-Head Operating Expense Breakdown", 6.1, 3.0))

    story.append(Paragraph("20. Conclusion", st_h2))
    story.append(Paragraph(
        f"TQM Hostel Management Enterprise delivers 100% of Review 1 (IEEE Std 830 SRS, 15-Stakeholder Mendelow Grid, 12-Role VoC-CTQ, SIPOC, ER &amp; DFD Levels 0-2) "
        f"and Review 2 (All 12 Live Role Dashboards, ACID/WAL 70-table database, complete CRUD, Pareto/Fishbone/FMEA/PDCA analytics, and 151/151 passing automated tests) for {META['university']}.",
        st_body
    ))

    doc.build(story, canvasmaker=TQMNumberedCanvas)
    print(f"[SUCCESS] Generated MAXIMIZED PDF Report: {target_path}")


def build_pdf():
    build_pdf_file(OUT_PDF_COMPLETE)
    try:
        build_pdf_file(OUT_PDF)
    except PermissionError:
        print(f"[INFO] {OUT_PDF.name} is open; use {OUT_PDF_COMPLETE.name}.")


if __name__ == "__main__":
    build_docx()
    build_pdf()
