"""
Generates high-resolution academic engineering diagrams for Hostel Management System:
1. System Architecture Diagram
2. Relational Entity-Relationship (ER) Diagram
3. Data Flow Diagram Level 0 (Context Level)
4. Data Flow Diagram Level 1 (Operational Decomposition)
5. Data Flow Diagram Level 2 (Room Allocation & Fee Lifecycle)
6. Use Case Diagram
"""

import os
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

OUT_DIR = Path("assets/diagrams").resolve()
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Colors
C_BG = "#FFFFFF"
C_PRIMARY = "#1E3E62"
C_SECONDARY = "#0B192C"
C_ACCENT = "#008DDA"
C_LIGHT_BLUE = "#E0F2FE"
C_BORDER = "#64748B"
C_BOX_BG = "#F8FAFC"
C_TEXT = "#0F172A"
C_HIGHLIGHT = "#D97706"


def draw_system_architecture():
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=300)
    ax.set_facecolor(C_BG)
    fig.patch.set_facecolor(C_BG)
    ax.axis('off')

    plt.title("Hostel Management System - 3-Tier Desktop ERP Architecture", fontsize=15, fontweight='bold', color=C_SECONDARY, pad=15)

    # 1. Presentation Tier (Flet Desktop Client)
    p_box = patches.FancyBboxPatch((0.5, 5.2), 11, 1.8, boxstyle="round,pad=0.2", facecolor="#EFF6FF", edgecolor="#3B82F6", linewidth=2)
    ax.add_patch(p_box)
    ax.text(0.7, 6.7, "1. PRESENTATION TIER (Flet Desktop UI - Flutter Canvas Engine)", fontsize=11, fontweight='bold', color="#1D4ED8")
    
    views = [
        "Admin / Warden Desk", "Owner Executive Oversight", "Student Resident Portal", "Parent Transparency Hub",
        "Accounts & Fee Ledger", "Gate Security & Visitors", "Dining & Mess Operations", "Front Desk Receptionist",
        "Maintenance & Work Orders", "Housekeeping & Linen", "HR Staff & Payroll", "Inventory & Procurement"
    ]
    for i, v in enumerate(views):
        x = 0.7 + (i % 4) * 2.7
        y = 5.9 - (i // 4) * 0.5
        box = patches.FancyBboxPatch((x, y), 2.5, 0.4, boxstyle="round,pad=0.08", facecolor="#DBEAFE", edgecolor="#93C5FD")
        ax.add_patch(box)
        ax.text(x + 1.25, y + 0.2, v, fontsize=8, ha='center', va='center', fontweight='bold', color="#1E3A8A")

    # Arrow Down
    ax.annotate('', xy=(6.0, 4.8), xytext=(6.0, 5.2), arrowprops=dict(arrowstyle="<->", color="#2563EB", lw=2.5))

    # 2. Application Logic Tier
    b_box = patches.FancyBboxPatch((0.5, 2.7), 11, 2.0, boxstyle="round,pad=0.2", facecolor="#F0FDF4", edgecolor="#10B981", linewidth=2)
    ax.add_patch(b_box)
    ax.text(0.7, 4.4, "2. BUSINESS LOGIC & SERVICE LAYER (Python 3.13 Runtime)", fontsize=11, fontweight='bold', color="#047857")

    modules = [
        ("Auth & Session Engine", "bcrypt hashing · token issue · expiry"),
        ("RBAC & Security Guard", "require_role() · policy enforcement"),
        ("Resident & Room Service", "admissions · auto room state sync"),
        ("Finance & Receipt Service", "dues tracking · continuous receipts"),
        ("Gate & Movement Service", "student movement · courier logging"),
        ("Maintenance & Work Orders", "technicians · task assignments"),
        ("Inventory & Procurement", "SKU tracking · minimum threshold alerts"),
        ("HR, Leaves & Attendance", "biometric sync · approval workflows")
    ]
    for i, (m_title, m_desc) in enumerate(modules):
        x = 0.7 + (i % 4) * 2.7
        y = 3.6 - (i // 4) * 0.75
        box = patches.FancyBboxPatch((x, y), 2.5, 0.65, boxstyle="round,pad=0.08", facecolor="#DCFCE7", edgecolor="#86EFAC")
        ax.add_patch(box)
        ax.text(x + 1.25, y + 0.45, m_title, fontsize=8.5, ha='center', va='center', fontweight='bold', color="#065F46")
        ax.text(x + 1.25, y + 0.2, m_desc, fontsize=7, ha='center', va='center', color="#047857")

    # Arrow Down
    ax.annotate('', xy=(6.0, 2.3), xytext=(6.0, 2.7), arrowprops=dict(arrowstyle="<->", color="#059669", lw=2.5))

    # 3. Data Tier
    d_box = patches.FancyBboxPatch((0.5, 0.4), 11, 1.8, boxstyle="round,pad=0.2", facecolor="#FAF5FF", edgecolor="#8B5CF6", linewidth=2)
    ax.add_patch(d_box)
    ax.text(0.7, 1.9, "3. PERSISTENT STORAGE TIER (Embedded SQLite Relational Database Engine)", fontsize=11, fontweight='bold', color="#6D28D9")

    db_items = [
        "47 Relational Tables (ACID Compliant)", "Write-Ahead Logging (WAL Engine)",
        "Strict Foreign Key Constraints", "Automated Database Backup Engine",
        "Sequential Receipt Registry", "Audit Trails & Change Logs"
    ]
    for i, it in enumerate(db_items):
        x = 0.7 + (i % 3) * 3.6
        y = 1.25 - (i // 3) * 0.55
        box = patches.FancyBboxPatch((x, y), 3.4, 0.45, boxstyle="round,pad=0.08", facecolor="#F3E8FF", edgecolor="#D8B4FE")
        ax.add_patch(box)
        ax.text(x + 1.7, y + 0.22, it, fontsize=8.5, ha='center', va='center', fontweight='bold', color="#5B21B6")

    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.3)
    plt.tight_layout()
    out_file = OUT_DIR / "system_architecture.png"
    plt.savefig(out_file, dpi=300)
    plt.close()
    print(f"[OK] Generated {out_file}")


def draw_er_diagram():
    fig, ax = plt.subplots(figsize=(13, 8.5), dpi=300)
    ax.set_facecolor(C_BG)
    fig.patch.set_facecolor(C_BG)
    ax.axis('off')

    plt.title("Hostel Management System - Relational Entity-Relationship (ER) Diagram", fontsize=15, fontweight='bold', color=C_SECONDARY, pad=15)

    entities = {
        "USERS": (0.6, 6.0, ["id (PK)", "username (UQ)", "password_hash", "role", "email", "phone", "duty_shift", "is_active"]),
        "STUDENTS": (4.0, 6.0, ["id (PK)", "student_id (UQ)", "name", "email (UQ)", "phone", "room_number", "bed_number", "status"]),
        "ROOMS": (7.4, 6.0, ["id (PK)", "room_number (UQ)", "floor", "capacity", "occupied_beds", "room_type", "status", "block"]),
        "ROOM_ALLOCATIONS": (10.4, 6.0, ["id (PK)", "student_id (FK)", "room_id (FK)", "bed_number", "allocated_at", "vacated_at"]),
        
        "FEES": (4.0, 3.2, ["id (PK)", "student_id (FK)", "amount", "due_date", "status", "created_at"]),
        "PAYMENTS": (0.6, 3.2, ["id (PK)", "fee_id (FK)", "amount", "payment_mode", "receipt_number (UQ)", "payment_date"]),
        "COMPLAINTS": (7.4, 3.2, ["id (PK)", "student_id (FK)", "category", "description", "priority", "status", "assigned_staff"]),
        "VISITOR_LOGS": (10.4, 3.2, ["id (PK)", "visitor_name", "visitor_phone", "student_id (FK)", "entry_time", "exit_time"]),
        
        "INVENTORY_ITEMS": (0.6, 0.4, ["id (PK)", "item_code (UQ)", "item_name", "category_id (FK)", "quantity_on_hand", "min_threshold"]),
        "TECHNICIANS": (4.0, 0.4, ["id (PK)", "name", "trade", "phone", "availability_status", "is_active"]),
        "FACILITY_MAINTENANCE": (7.4, 0.4, ["id (PK)", "facility_type", "issue_description", "technician_id (FK)", "status", "cost"]),
        "STUDENT_LEAVES": (10.4, 0.4, ["id (PK)", "student_id (FK)", "leave_type", "start_date", "end_date", "status", "reason"]),
    }

    for name, (x, y, attrs) in entities.items():
        w = 2.4
        h = 0.35 + len(attrs) * 0.22
        # Title box
        t_box = patches.Rectangle((x, y + h - 0.35), w, 0.35, facecolor="#1E3E62", edgecolor="#0B192C")
        ax.add_patch(t_box)
        ax.text(x + w/2, y + h - 0.18, name, fontsize=8.5, ha='center', va='center', fontweight='bold', color="#FFFFFF")
        # Body box
        b_box = patches.Rectangle((x, y), w, h - 0.35, facecolor="#F8FAFC", edgecolor="#64748B", lw=1.2)
        ax.add_patch(b_box)
        for i, a in enumerate(attrs):
            color = "#0284C7" if "(PK)" in a else ("#D97706" if "(FK)" in a or "(UQ)" in a else "#1E293B")
            weight = "bold" if "(PK)" in a or "(FK)" in a else "normal"
            ax.text(x + 0.1, y + h - 0.55 - i * 0.22, a, fontsize=7, color=color, fontweight=weight)

    # Relationship connectors
    lines = [
        ((5.2, 6.0), (5.2, 5.3), "1:N"), # Students -> Fees
        ((4.0, 4.0), (3.0, 4.0), "1:N"), # Fees -> Payments
        ((6.4, 7.0), (7.4, 7.0), "1:N"), # Students -> Allocations
        ((9.8, 7.0), (10.4, 7.0), "1:N"), # Rooms -> Allocations
        ((5.5, 6.0), (7.4, 4.5), "1:N"), # Students -> Complaints
        ((5.8, 6.0), (10.4, 4.5), "1:N"), # Students -> Visitors
        ((5.5, 6.0), (11.0, 2.5), "1:N"), # Students -> Leaves
        ((6.4, 1.2), (7.4, 1.2), "1:N"), # Technicians -> Maintenance
    ]
    for p1, p2, label in lines:
        ax.annotate('', xy=p2, xytext=p1, arrowprops=dict(arrowstyle="->", color="#0284C7", lw=1.5, ls="--"))

    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 8.8)
    plt.tight_layout()
    out_file = OUT_DIR / "er_diagram.png"
    plt.savefig(out_file, dpi=300)
    plt.close()
    print(f"[OK] Generated {out_file}")


def draw_dfd_level_0():
    fig, ax = plt.subplots(figsize=(10, 6.5), dpi=300)
    ax.set_facecolor(C_BG)
    fig.patch.set_facecolor(C_BG)
    ax.axis('off')

    plt.title("Data Flow Diagram (DFD) - Level 0: Context Level Diagram", fontsize=14, fontweight='bold', color=C_SECONDARY, pad=15)

    # Central System
    c_box = patches.Circle((5.0, 3.2), 1.4, facecolor="#DBEAFE", edgecolor="#1D4ED8", lw=2.5)
    ax.add_patch(c_box)
    ax.text(5.0, 3.4, "0.0", fontsize=13, ha='center', fontweight='bold', color="#1E40AF")
    ax.text(5.0, 3.0, "HOSTEL MANAGEMENT\nSYSTEM (ERP)", fontsize=9.5, ha='center', va='center', fontweight='bold', color="#1E3A8A")

    # Entities
    entities = [
        ("Student Resident", (1.0, 4.8), "Complaints, Leaves, Profile View", "Room Assignment, Receipts, Status"),
        ("Warden / Admin", (1.0, 1.6), "Room Allocation, Approvals, Notices", "Attendance Reports, Grievance Metrics"),
        ("Owner / Director", (5.0, 5.6), "Policy, Operational Budget", "Institutional KPIs, Audit Summary"),
        ("Finance / Accountant", (9.0, 4.8), "Invoices, Payments, Due Reminders", "Fee Ledger, Bank Reconciliations"),
        ("Security Gate Guard", (9.0, 1.6), "Gate Movement, Visitors, Courier", "Student Gate Passes, Flagged Alerts"),
        ("Facility Staff (Mess/Maint)", (5.0, 0.6), "Job Orders, Inventory Reorders", "Work Schedules, Material Requests"),
    ]

    for name, (x, y), sends, receives in entities:
        box = patches.FancyBboxPatch((x - 0.9, y - 0.4), 1.8, 0.8, boxstyle="square,pad=0.1", facecolor="#F1F5F9", edgecolor="#334155", lw=1.5)
        ax.add_patch(box)
        ax.text(x, y, name, fontsize=8.5, ha='center', va='center', fontweight='bold', color="#0F172A")
        # Line to center
        ax.annotate('', xy=(5.0, 3.2), xytext=(x, y), arrowprops=dict(arrowstyle="<->", color="#64748B", lw=1.5))

    ax.set_xlim(-0.5, 10.5)
    ax.set_ylim(-0.2, 6.6)
    plt.tight_layout()
    out_file = OUT_DIR / "dfd_level_0.png"
    plt.savefig(out_file, dpi=300)
    plt.close()
    print(f"[OK] Generated {out_file}")


def draw_dfd_level_1():
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
    ax.set_facecolor(C_BG)
    fig.patch.set_facecolor(C_BG)
    ax.axis('off')

    plt.title("Data Flow Diagram (DFD) - Level 1: Subsystem Process Decomposition", fontsize=14, fontweight='bold', color=C_SECONDARY, pad=15)

    processes = [
        ("1.0\nUser Auth & RBAC", (2.0, 5.5)),
        ("2.0\nAdmissions & Rooms", (5.5, 5.5)),
        ("3.0\nFees & Invoicing", (9.0, 5.5)),
        ("4.0\nGate & Visitor Control", (2.0, 2.2)),
        ("5.0\nMaintenance & Work Orders", (5.5, 2.2)),
        ("6.0\nStore & Mess Inventory", (9.0, 2.2)),
    ]

    for name, (x, y) in processes:
        circle = patches.Circle((x, y), 0.95, facecolor="#E0E7FF", edgecolor="#4338CA", lw=2)
        ax.add_patch(circle)
        ax.text(x, y, name, fontsize=8, ha='center', va='center', fontweight='bold', color="#312E81")

    # Data Stores
    stores = [
        ("D1: Users Store", (2.0, 3.85)),
        ("D2: Students & Rooms", (5.5, 3.85)),
        ("D3: Financial Ledger", (9.0, 3.85)),
        ("D4: Gate Logs", (2.0, 0.7)),
        ("D5: Maintenance DB", (5.5, 0.7)),
        ("D6: Inventory Stock", (9.0, 0.7)),
    ]
    for name, (x, y) in stores:
        box = patches.Rectangle((x - 1.1, y - 0.22), 2.2, 0.44, facecolor="#FEF3C7", edgecolor="#B45309", lw=1.2)
        ax.add_patch(box)
        ax.text(x, y, name, fontsize=7.5, ha='center', va='center', fontweight='bold', color="#78350F")

    # Connectors
    arrows = [
        ((2.0, 4.5), (2.0, 4.1)),
        ((5.5, 4.5), (5.5, 4.1)),
        ((9.0, 4.5), (9.0, 4.1)),
        ((2.0, 1.25), (2.0, 0.95)),
        ((5.5, 1.25), (5.5, 0.95)),
        ((9.0, 1.25), (9.0, 0.95)),
        ((2.95, 5.5), (4.55, 5.5)),
        ((6.45, 5.5), (8.05, 5.5)),
    ]
    for p1, p2 in arrows:
        ax.annotate('', xy=p2, xytext=p1, arrowprops=dict(arrowstyle="->", color="#4F46E5", lw=1.5))

    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7)
    plt.tight_layout()
    out_file = OUT_DIR / "dfd_level_1.png"
    plt.savefig(out_file, dpi=300)
    plt.close()
    print(f"[OK] Generated {out_file}")


def draw_dfd_level_2():
    fig, ax = plt.subplots(figsize=(10, 6.5), dpi=300)
    ax.set_facecolor(C_BG)
    fig.patch.set_facecolor(C_BG)
    ax.axis('off')

    plt.title("Data Flow Diagram (DFD) - Level 2: Room Allocation & Student Admission", fontsize=14, fontweight='bold', color=C_SECONDARY, pad=15)

    steps = [
        ("2.1 Intake\nStudent Form", (1.5, 3.2)),
        ("2.2 Verify\nRoom Vacancy", (4.0, 4.8)),
        ("2.3 Assign\nBed Number", (6.5, 4.8)),
        ("2.4 Generate\nFee Invoice", (6.5, 1.6)),
        ("2.5 Issue Access\nCredentials", (9.0, 3.2)),
    ]
    for name, (x, y) in steps:
        circle = patches.Circle((x, y), 0.85, facecolor="#DCFCE7", edgecolor="#15803D", lw=2)
        ax.add_patch(circle)
        ax.text(x, y, name, fontsize=8, ha='center', va='center', fontweight='bold', color="#14532D")

    # Connectors
    arrows = [
        ((2.35, 3.5), (3.3, 4.4)),
        ((4.85, 4.8), (5.65, 4.8)),
        ((6.5, 3.95), (6.5, 2.45)),
        ((7.2, 4.4), (8.3, 3.6)),
        ((7.2, 2.0), (8.3, 2.8)),
    ]
    for p1, p2 in arrows:
        ax.annotate('', xy=p2, xytext=p1, arrowprops=dict(arrowstyle="->", color="#16A34A", lw=1.8))

    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 6.2)
    plt.tight_layout()
    out_file = OUT_DIR / "dfd_level_2.png"
    plt.savefig(out_file, dpi=300)
    plt.close()
    print(f"[OK] Generated {out_file}")


def draw_use_case_diagram():
    fig, ax = plt.subplots(figsize=(11, 8), dpi=300)
    ax.set_facecolor(C_BG)
    fig.patch.set_facecolor(C_BG)
    ax.axis('off')

    plt.title("Hostel Management System - UML Use Case Diagram", fontsize=15, fontweight='bold', color=C_SECONDARY, pad=15)

    # Boundary Box
    b_box = patches.Rectangle((3.0, 0.4), 5.0, 7.0, facecolor="#F8FAFC", edgecolor="#475569", lw=2, ls="--")
    ax.add_patch(b_box)
    ax.text(5.5, 7.15, "Hostel Management System ERP Boundary", fontsize=10, ha='center', fontweight='bold', color="#334155")

    # Use Cases (Ovals)
    use_cases = [
        ("Authenticate & Switch Roles", (5.5, 6.6)),
        ("Admit Student & Allocate Room", (5.5, 5.8)),
        ("Record Fee & Print Continuous Receipt", (5.5, 5.0)),
        ("Log Gate In/Out & Issue Visitor Pass", (5.5, 4.2)),
        ("Submit & Resolve Grievance Ticket", (5.5, 3.4)),
        ("Manage Mess Menu & Track Special Diets", (5.5, 2.6)),
        ("Approve Outstation Leave Passes", (5.5, 1.8)),
        ("Dispatch Work Order & Manage Stock", (5.5, 1.0)),
    ]
    for uc, (x, y) in use_cases:
        oval = patches.Ellipse((x, y), 3.8, 0.55, facecolor="#EFF6FF", edgecolor="#2563EB", lw=1.5)
        ax.add_patch(oval)
        ax.text(x, y, uc, fontsize=7.5, ha='center', va='center', fontweight='bold', color="#1E3A8A")

    # Left Actors
    left_actors = [
        ("Warden / Admin", (1.2, 5.8)),
        ("Student Resident", (1.2, 3.8)),
        ("Parent / Guardian", (1.2, 1.8)),
    ]
    for act, (x, y) in left_actors:
        head = patches.Circle((x, y + 0.3), 0.18, facecolor="#DBEAFE", edgecolor="#1E40AF")
        ax.add_patch(head)
        ax.plot([x, x], [y + 0.12, y - 0.2], color="#1E40AF", lw=2)
        ax.plot([x - 0.2, x + 0.2], [y + 0.05, y + 0.05], color="#1E40AF", lw=2)
        ax.plot([x, x - 0.15], [y - 0.2, y - 0.45], color="#1E40AF", lw=2)
        ax.plot([x, x + 0.15], [y - 0.2, y - 0.45], color="#1E40AF", lw=2)
        ax.text(x, y - 0.65, act, fontsize=8, ha='center', fontweight='bold', color="#0F172A")

    # Right Actors
    right_actors = [
        ("Finance Accountant", (9.8, 5.8)),
        ("Security Gate Guard", (9.8, 3.8)),
        ("Facility Staff (Mess/Maint)", (9.8, 1.8)),
    ]
    for act, (x, y) in right_actors:
        head = patches.Circle((x, y + 0.3), 0.18, facecolor="#DCFCE7", edgecolor="#15803D")
        ax.add_patch(head)
        ax.plot([x, x], [y + 0.12, y - 0.2], color="#15803D", lw=2)
        ax.plot([x - 0.2, x + 0.2], [y + 0.05, y + 0.05], color="#15803D", lw=2)
        ax.plot([x, x - 0.15], [y - 0.2, y - 0.45], color="#15803D", lw=2)
        ax.plot([x, x + 0.15], [y - 0.2, y - 0.45], color="#15803D", lw=2)
        ax.text(x, y - 0.65, act, fontsize=8, ha='center', fontweight='bold', color="#0F172A")

    # Connectors
    lines = [
        ((1.5, 6.0), (3.6, 6.6)),
        ((1.5, 5.8), (3.6, 5.8)),
        ((1.5, 5.6), (3.6, 3.4)),
        ((1.5, 4.0), (3.6, 3.4)),
        ((1.5, 3.8), (3.6, 1.8)),
        ((1.5, 1.8), (3.6, 1.8)),
        ((9.5, 5.8), (7.4, 5.0)),
        ((9.5, 3.8), (7.4, 4.2)),
        ((9.5, 1.8), (7.4, 2.6)),
        ((9.5, 1.6), (7.4, 1.0)),
    ]
    for p1, p2 in lines:
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#94A3B8", lw=1.2)

    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7.8)
    plt.tight_layout()
    out_file = OUT_DIR / "use_case_diagram.png"
    plt.savefig(out_file, dpi=300)
    plt.close()
    print(f"[OK] Generated {out_file}")


def main():
    print("=" * 70)
    print("GENERATING ACADEMIC PROJECT DIAGRAMS")
    print("=" * 70)
    draw_system_architecture()
    draw_er_diagram()
    draw_dfd_level_0()
    draw_dfd_level_1()
    draw_dfd_level_2()
    draw_use_case_diagram()
    print("=" * 70)
    print("ALL 6 DIAGRAMS GENERATED SUCCESSFULLY IN assets/diagrams/")
    print("=" * 70)


if __name__ == "__main__":
    main()
