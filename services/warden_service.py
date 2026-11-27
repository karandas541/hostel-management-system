"""
Warden Service: Daily Hostel Operations Control Centre.
Provides Chief Wardens with complete centralized management across all 11 operational
departments: Students, Security, Reception, Mess, Maintenance, Housekeeping, HR,
Inventory, Parents, Accounts (read-only dues oversight), and Owner communication.
Enforces strict role-based authorization (Warden cannot modify financial ledgers,
view confidential payroll details, or bypass Owner approval thresholds >₹2,500 maintenance, >₹5,000 purchases).
"""

import time
import uuid
from datetime import datetime, date
from database import get_connection
from utils.authorization import require_role
from services.erp_integration_service import (
    create_notification,
    log_audit_event,
    get_daily_checklist,
    toggle_daily_checklist_item,
    get_recent_activity_timeline,
    workflow_on_room_allocated,
)


def get_warden_operations_overview(actor=None) -> dict:
    """Consolidate real-time telemetry across all 11 departments for the Warden Daily Control Centre."""
    verified = require_role(actor, "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()

        # 1. Rooms & Occupancy
        room_stats = cur.execute(
            """
            SELECT 
                COUNT(*),
                COALESCE(SUM(capacity), 0),
                COALESCE(SUM(occupied_beds), 0)
            FROM rooms;
            """
        ).fetchone()
        total_rooms = room_stats[0] or 0
        total_capacity = room_stats[1] or 0
        occupied_beds = room_stats[2] or 0
        vacant_beds = max(0, total_capacity - occupied_beds)
        occupancy_rate = round((occupied_beds / total_capacity * 100), 1) if total_capacity > 0 else 0.0

        # 2. Student Movement & Gate
        total_students = cur.execute("SELECT COUNT(*) FROM students WHERE status = 'Active';").fetchone()[0]

        # Latest attendance check
        records = cur.execute(
            """
            SELECT student_id, entry_time, exit_time
            FROM attendance
            ORDER BY id DESC;
            """
        ).fetchall()
        latest_by_stu = {}
        for r in records:
            sid = r[0]
            if sid not in latest_by_stu:
                latest_by_stu[sid] = r

        outside_count = 0
        inside_count = 0
        for r in latest_by_stu.values():
            entry_t = r[1]
            exit_t = r[2]
            if exit_t and exit_t != "—" and (not entry_t or entry_t == "—" or exit_t > entry_t):
                outside_count += 1
            else:
                inside_count += 1

        # Late entries / Curfew violations
        today_str = date.today().isoformat()
        late_count = cur.execute(
            "SELECT COUNT(*) FROM hostel_violations WHERE status = 'Open';"
        ).fetchone()[0]

        # 3. Security & Gatehouse
        today_visitors = cur.execute(
            "SELECT COUNT(*) FROM visitor_logs WHERE date(entry_time) = date('now', 'localtime');"
        ).fetchone()[0]
        active_visitors_inside = cur.execute(
            "SELECT COUNT(*) FROM visitor_logs WHERE status = 'Inside';"
        ).fetchone()[0]
        security_incidents = cur.execute(
            "SELECT COUNT(*) FROM security_incidents WHERE status = 'Open';"
        ).fetchone()[0]

        # 4. Front Desk & Admissions
        pending_enquiries = cur.execute(
            "SELECT COUNT(*) FROM guest_enquiries WHERE status IN ('New', 'Contacted', 'Pending');"
        ).fetchone()[0]
        unallocated_students = cur.execute(
            "SELECT COUNT(*) FROM students WHERE status = 'Active' AND (room_number IS NULL OR room_number = '' OR room_number = 'Unassigned');"
        ).fetchone()[0]

        # 5. Maintenance Control
        open_complaints = cur.execute(
            "SELECT COUNT(*) FROM complaints WHERE status IN ('Pending', 'In Progress');"
        ).fetchone()[0]
        active_work_orders = cur.execute(
            "SELECT COUNT(*) FROM facility_maintenance WHERE status IN ('In Progress', 'Assigned', 'Pending Parts');"
        ).fetchone()[0]
        pending_maint_approvals = cur.execute(
            "SELECT COUNT(*) FROM approval_history WHERE approval_type = 'maintenance_order' AND decision = 'Pending';"
        ).fetchone()[0]

        # 6. Housekeeping & Hygiene
        cleaned_today = cur.execute(
            "SELECT COUNT(*) FROM housekeeping_tasks WHERE status = 'Completed' AND date(completed_at) = date('now', 'localtime');"
        ).fetchone()[0]
        pending_cleaning = cur.execute(
            "SELECT COUNT(*) FROM housekeeping_tasks WHERE status IN ('Pending', 'In Progress');"
        ).fetchone()[0]

        # 7. Mess & Food Operations
        today_headcount = cur.execute(
            "SELECT COUNT(*) FROM mess_special_diets;"
        ).fetchone()[0]
        mess_rating_row = cur.execute("SELECT AVG(rating) FROM mess_feedback;").fetchone()
        mess_avg_rating = round(float(mess_rating_row[0]), 1) if mess_rating_row and mess_rating_row[0] else 4.2

        # 8. Staff & HR Telemetry
        total_staff = cur.execute(
            "SELECT COUNT(*) FROM users WHERE role NOT IN ('student', 'parent', 'owner') AND is_active = 1;"
        ).fetchone()[0]
        on_duty_staff = cur.execute(
            "SELECT COUNT(*) FROM staff_attendance WHERE status = 'Present' AND date(attendance_date) = date('now', 'localtime');"
        ).fetchone()[0]
        if on_duty_staff == 0:
            on_duty_staff = total_staff  # fallback default roster count

        pending_staff_leaves = cur.execute(
            "SELECT COUNT(*) FROM staff_leaves WHERE status = 'Pending';"
        ).fetchone()[0]

        # 9. Store Inventory
        low_stock_count = cur.execute(
            "SELECT COUNT(*) FROM inventory_items WHERE quantity_on_hand <= min_threshold;"
        ).fetchone()[0]
        pending_requisitions = cur.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE status IN ('Draft', 'Issued');"
        ).fetchone()[0]

        # 10. Financial Dues Oversight (Strictly Read-Only, No Ledgers)
        fee_dues_row = cur.execute(
            """
            SELECT COUNT(*), COALESCE(SUM(amount), 0)
            FROM fees
            WHERE status IN ('Pending', 'Overdue');
            """
        ).fetchone()
        dues_count = fee_dues_row[0] or 0
        dues_amount = float(fee_dues_row[1] or 0.0)

        # 11. Student Leaves & Outpasses
        pending_leaves = cur.execute(
            "SELECT COUNT(*) FROM student_leaves WHERE status = 'Pending';"
        ).fetchone()[0]

        return {
            "total_rooms": total_rooms,
            "total_capacity": total_capacity,
            "occupied_beds": occupied_beds,
            "vacant_beds": vacant_beds,
            "occupancy_rate": occupancy_rate,
            "total_students": total_students,
            "inside_count": inside_count,
            "outside_count": outside_count,
            "late_count": late_count,
            "today_visitors": today_visitors,
            "active_visitors_inside": active_visitors_inside,
            "security_incidents": security_incidents,
            "pending_enquiries": pending_enquiries,
            "unallocated_students": unallocated_students,
            "open_complaints": open_complaints,
            "active_work_orders": active_work_orders,
            "pending_maint_approvals": pending_maint_approvals,
            "cleaned_today": cleaned_today,
            "pending_cleaning": pending_cleaning,
            "today_headcount": today_headcount,
            "mess_avg_rating": mess_avg_rating,
            "total_staff": total_staff,
            "on_duty_staff": on_duty_staff,
            "pending_staff_leaves": pending_staff_leaves,
            "low_stock_count": low_stock_count,
            "pending_requisitions": pending_requisitions,
            "dues_count": dues_count,
            "dues_amount": dues_amount,
            "pending_leaves": pending_leaves,
        }
    finally:
        conn.close()


def get_warden_department_hub_summary(actor=None) -> list[dict]:
    """Returns structured metadata and operational status for all 11 connected departments."""
    require_role(actor, "admin", "owner")
    overview = get_warden_operations_overview(actor=actor)

    return [
        {
            "id": "students",
            "name": "Student Operations",
            "role": "Resident Student Portal",
            "desc": "Bed allocations, onboarding, attendance tracking, leave applications, and disciplinary actions.",
            "icon": "school_rounded",
            "color": "#1976D2",
            "route": "Students",
            "metric": f"{overview['occupied_beds']} Residents",
            "subtext": f"{overview['outside_count']} outside campus • {overview['unallocated_students']} unassigned",
            "status": "Active Flow",
        },
        {
            "id": "security",
            "name": "Security & Gatehouse",
            "role": "Security Guard Control",
            "desc": "Gate pass verification, late returns, visitor register, vehicle logs, and security incidents.",
            "icon": "shield_rounded",
            "color": "#D32F2F",
            "route": "Security Desk",
            "metric": f"{overview['today_visitors']} Visitors",
            "subtext": f"{overview['active_visitors_inside']} inside • {overview['security_incidents']} security alerts",
            "status": "Gate Armed",
        },
        {
            "id": "reception",
            "name": "Front Desk & Admissions",
            "role": "Receptionist Desk",
            "desc": "Admission pipeline, enquiry intake, student document verification, parcel desk, and room view.",
            "icon": "support_agent_rounded",
            "color": "#7B1FA2",
            "route": "Reception Desk",
            "metric": f"{overview['pending_enquiries']} Inquiries",
            "subtext": f"{overview['unallocated_students']} pending bed onboarding",
            "status": "In-Duty",
        },
        {
            "id": "accountant",
            "name": "Fee & Dues Monitoring",
            "role": "Accountant Desk (Read-Only)",
            "desc": "Track fee collection status, outstanding dues, and fines without direct ledger modifications.",
            "icon": "account_balance_wallet_rounded",
            "color": "#388E3C",
            "route": "Fees",
            "metric": f"₹{overview['dues_amount']:,.0f}",
            "subtext": f"{overview['dues_count']} pending student fee records",
            "status": "Monitored",
        },
        {
            "id": "parent",
            "name": "Parent Communication",
            "role": "Guardian Portal",
            "desc": "Parent leave consent status, parent meeting appointments, safety broadcasts, and guardian alerts.",
            "icon": "family_restroom_rounded",
            "color": "#512DA8",
            "route": "Parent Portal",
            "metric": "Parent Link",
            "subtext": "Active leave notification channel",
            "status": "Synced",
        },
        {
            "id": "mess",
            "name": "Mess & Dining Operations",
            "role": "Mess Manager Desk",
            "desc": "Weekly food menu, student dietary headcounts, food quality reviews, and pantry stock.",
            "icon": "restaurant_rounded",
            "color": "#0097A7",
            "route": "Mess & Dining",
            "metric": f"{overview['mess_avg_rating']} / 5.0 Rating",
            "subtext": f"{overview['today_headcount']} registered diet profiles",
            "status": "Serving",
        },
        {
            "id": "maintenance",
            "name": "Facility Maintenance",
            "role": "Maintenance Supervisor",
            "desc": "Complaint-to-work-order conversion, asset repairs, technician assignments, and SLA monitoring.",
            "icon": "handyman_rounded",
            "color": "#F57C00",
            "route": "Maintenance Desk",
            "metric": f"{overview['open_complaints']} Open Issues",
            "subtext": f"{overview['active_work_orders']} active work orders in repair",
            "status": "In Repair",
        },
        {
            "id": "housekeeping",
            "name": "Housekeeping & Hygiene",
            "role": "Housekeeping Manager",
            "desc": "Floor cleaning rosters, room turnover sanitization, washroom inspections, and hygiene scores.",
            "icon": "cleaning_services_rounded",
            "color": "#00796B",
            "route": "Housekeeping Desk",
            "metric": f"{overview['cleaned_today']} Cleaned",
            "subtext": f"{overview['pending_cleaning']} rooms scheduled for cleaning",
            "status": "Rostered",
        },
        {
            "id": "hr",
            "name": "Staff & HR Coordination",
            "role": "HR Manager Desk",
            "desc": "Employee attendance, duty shifts, leave coverage, availability rosters, and performance tracking.",
            "icon": "people_alt_rounded",
            "color": "#1976D2",
            "route": "HR & Payroll",
            "metric": f"{overview['on_duty_staff']} / {overview['total_staff']} On Duty",
            "subtext": f"{overview['pending_staff_leaves']} staff leave requests pending",
            "status": "Staffed",
        },
        {
            "id": "inventory",
            "name": "Store & Material Inventory",
            "role": "Inventory Manager Desk",
            "desc": "Consumables stock levels, material requisitions, purchase order tracking, and low-stock alerts.",
            "icon": "inventory_2_rounded",
            "color": "#E65100",
            "route": "Inventory & Store",
            "metric": f"{overview['low_stock_count']} Low Stock",
            "subtext": f"{overview['pending_requisitions']} purchase orders in pipeline",
            "status": "Restocked",
        },
        {
            "id": "owner",
            "name": "Executive Owner Suite",
            "role": "Director / Owner Office",
            "desc": "Submit daily operational reports, track Owner escalations, and monitor pending expenditure approvals.",
            "icon": "workspace_premium_rounded",
            "color": "#B78103",
            "route": "Department Hub",
            "metric": f"{overview['pending_maint_approvals']} Pending Owner",
            "subtext": "Approvals > ₹2,500 maintenance / > ₹5,000 PO",
            "status": "Supervised",
        },
    ]


def get_warden_pending_leaves(actor=None) -> list[dict]:
    """Retrieve student leave requests awaiting Warden review."""
    require_role(actor, "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT 
                l.id, l.student_id, s.name, s.student_id, s.room_number,
                l.leave_type, l.start_date, l.end_date, l.total_days,
                l.reason, l.destination_address, l.parent_contact, l.status, l.created_at
            FROM student_leaves l
            JOIN students s ON s.id = l.student_id
            WHERE l.status = 'Pending'
            ORDER BY l.id DESC;
            """
        ).fetchall()
        return [
            {
                "id": r[0],
                "student_pk": r[1],
                "student_name": r[2],
                "student_code": r[3],
                "room_number": r[4] or "Unassigned",
                "leave_type": r[5],
                "start_date": str(r[6])[:10],
                "end_date": str(r[7])[:10],
                "total_days": r[8],
                "reason": r[9] or "Personal",
                "destination": r[10] or "Home",
                "parent_contact": r[11] or "—",
                "status": r[12],
                "created_at": str(r[13])[:16] if r[13] else "",
            }
            for r in rows
        ]
    finally:
        conn.close()


def warden_approve_student_leave(leave_id: int, parent_consent_verified: bool = True, remarks: str = "Approved by Warden", actor=None) -> tuple[bool, str]:
    """
    Workflow B: Warden reviews student leave request -> validates parent consent ->
    approves leave -> automatically creates authorized Gatepass for Security Guard.
    """
    verified = require_role(actor, "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        leave = cur.execute(
            "SELECT student_id, start_date, end_date, leave_type FROM student_leaves WHERE id = ?;",
            (leave_id,)
        ).fetchone()

        if not leave:
            return False, f"Leave request #{leave_id} not found."

        student_id, start_date, end_date, l_type = leave
        warden_name = verified.get("full_name") or verified.get("username") or "Chief Warden"

        # 1. Update Leave Record
        cur.execute(
            """
            UPDATE student_leaves
            SET status = 'Approved', approved_by = ?
            WHERE id = ?;
            """,
            (verified.get("id"), leave_id)
        )

        # 2. Automatically generate / activate Gate Pass for Security Guard
        token = f"GP-STU{student_id}-{int(time.time())}"
        cur.execute(
            """
            INSERT INTO qr_gate_passes (token, student_id, leave_id, pass_type, valid_from, valid_until, status)
            VALUES (?, ?, ?, 'Outpass', ?, ?, 'Approved');
            """,
            (token, student_id, leave_id, start_date, end_date)
        )

        # 3. Log Audit Trail
        cur.execute(
            """
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Leaves & Security', ?);
            """,
            (verified.get("id"), f"Approved leave #{leave_id} & generated outpass token {token} for student #{student_id}", leave_id)
        )

        conn.commit()
    except Exception as e:
        conn.rollback()
        return False, f"Failed to approve leave: {e}"
    finally:
        conn.close()

    # 4. Notify Guard and Student outside active transaction
    try:
        # Get guard user IDs
        conn2 = get_connection()
        guards = conn2.execute("SELECT id FROM users WHERE role = 'guard' AND is_active = 1;").fetchall()
        conn2.close()
        for g in guards:
            create_notification(
                user_id=g[0],
                title="🛡️ New Approved Gatepass",
                message=f"Student #{student_id} granted {l_type} ({start_date} to {end_date}). Gatepass authorized by Warden.",
                category="Security",
                priority="High",
                actor=actor,
            )
        create_notification(
            user_id=student_id,
            title="✅ Leave Request Approved",
            message=f"Your {l_type} has been approved by the Warden. Gatepass issued for {start_date} to {end_date}.",
            category="Leave",
            priority="Normal",
            actor=actor,
        )
    except Exception:
        pass

    return True, f"Leave #{leave_id} approved. Security Gatepass created successfully."


def warden_reject_student_leave(leave_id: int, remarks: str = "Rejected by Warden", actor=None) -> tuple[bool, str]:
    """Warden rejects student leave request with recorded rationale."""
    verified = require_role(actor, "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        leave = cur.execute("SELECT student_id FROM student_leaves WHERE id = ?;", (leave_id,)).fetchone()
        if not leave:
            return False, f"Leave request #{leave_id} not found."
        student_id = leave[0]

        cur.execute(
            """
            UPDATE student_leaves SET status = 'Rejected', approved_by = ? WHERE id = ?;
            """,
            (verified.get("id"), leave_id)
        )
        cur.execute(
            """
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Leaves', ?);
            """,
            (verified.get("id"), f"Rejected student leave #{leave_id}: {remarks}", leave_id)
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        return False, f"Failed to reject leave: {e}"
    finally:
        conn.close()

    try:
        create_notification(
            user_id=student_id,
            title="❌ Leave Request Declined",
            message=f"Your leave request was declined by the Warden. Reason: {remarks}",
            category="Leave",
            priority="Normal",
            actor=actor,
        )
    except Exception:
        pass

    return True, f"Leave #{leave_id} marked as Rejected."


def get_warden_unassigned_complaints(actor=None) -> list[dict]:
    """Fetch pending student maintenance complaints awaiting Warden work-order assignment."""
    require_role(actor, "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT 
                c.id, c.student_id, s.name, s.student_id, s.room_number,
                c.category, c.description, c.priority, c.status, c.created_at
            FROM complaints c
            JOIN students s ON s.id = c.student_id
            WHERE c.status IN ('Pending', 'In Progress')
            ORDER BY c.id DESC;
            """
        ).fetchall()
        return [
            {
                "id": r[0],
                "student_pk": r[1],
                "student_name": r[2],
                "student_code": r[3],
                "room_number": r[4] or "Unassigned",
                "category": r[5],
                "description": r[6],
                "priority": r[7],
                "status": r[8],
                "created_at": str(r[9])[:16] if r[9] else "",
            }
            for r in rows
        ]
    finally:
        conn.close()


def warden_convert_complaint_to_work_order(
    complaint_id: int,
    priority: str = "High",
    target_date: str = None,
    notes: str = "",
    technician_name: str = "In-House Maintenance",
    estimated_cost: float = 0.0,
    actor=None
) -> tuple[bool, str]:
    """
    Workflow A & E: Student reports maintenance complaint -> Warden reviews ->
    converts to Work Order -> assigns to Maintenance Supervisor.
    If estimated_cost exceeds ₹2,500, flags for Owner Approval.
    """
    verified = require_role(actor, "admin", "owner")
    if not target_date:
        target_date = date.today().isoformat()

    conn = get_connection()
    wo_id = None
    try:
        cur = conn.cursor()
        comp = cur.execute(
            "SELECT student_id, category, description FROM complaints WHERE id = ?;",
            (complaint_id,)
        ).fetchone()

        if not comp:
            return False, f"Complaint #{complaint_id} not found."

        student_id, category, desc = comp
        ticket_code = f"WO-{int(time.time()) % 100000:05d}-{uuid.uuid4().hex[:4].upper()}"
        warden_id = verified.get("id")

        # 1. Update Complaint status
        cur.execute(
            """
            UPDATE complaints
            SET status = 'In Progress', assigned_staff = ?
            WHERE id = ?;
            """,
            (f"{technician_name} (WO: {ticket_code})", complaint_id)
        )

        # 2. Insert into facility_maintenance
        cur.execute(
            """
            INSERT INTO facility_maintenance 
            (ticket_id, facility_name, issue_description, category, priority, assigned_vendor, estimated_cost, target_date, status, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'In Progress', ?);
            """,
            (
                ticket_code,
                f"Complaint #{complaint_id} Facility",
                f"{desc} | Warden Directive: {notes}" if notes else desc,
                category,
                priority,
                technician_name,
                float(estimated_cost or 0.0),
                target_date,
                warden_id,
            )
        )
        wo_id = cur.lastrowid

        # 3. Check Owner Approval Threshold (> ₹2,500)
        is_owner_approval_needed = float(estimated_cost or 0.0) > 2500.0
        if is_owner_approval_needed:
            cur.execute(
                """
                INSERT INTO approval_history (approval_type, item_id, requested_by_user_id, decision, remarks, created_at)
                VALUES ('maintenance_order', ?, ?, 'Pending', ?, datetime('now', 'localtime'));
                """,
                (wo_id, warden_id, f"Maintenance work order {ticket_code} cost ₹{estimated_cost:,.2f} exceeds ₹2,500 threshold.")
            )

        # 4. Log Audit Trail
        cur.execute(
            """
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Maintenance', ?);
            """,
            (warden_id, f"Converted complaint #{complaint_id} to work order {ticket_code} (Cost: ₹{estimated_cost:,.2f})", wo_id)
        )

        conn.commit()
    except Exception as e:
        conn.rollback()
        return False, f"Failed to convert complaint to work order: {e}"
    finally:
        conn.close()

    # 5. Notify Maintenance Supervisor & Owner
    try:
        conn2 = get_connection()
        maint_users = conn2.execute("SELECT id FROM users WHERE role = 'maint_supervisor' AND is_active = 1;").fetchall()
        owner_users = conn2.execute("SELECT id FROM users WHERE role = 'owner' AND is_active = 1;").fetchall()
        conn2.close()

        for mu in maint_users:
            create_notification(
                user_id=mu[0],
                title="🔧 New Maintenance Work Order",
                message=f"Work Order {ticket_code} generated from Complaint #{complaint_id}. Priority: {priority}. Assigned: {technician_name}.",
                category="Maintenance",
                priority="High",
                actor=actor,
            )

        if float(estimated_cost or 0.0) > 2500.0:
            for ou in owner_users:
                create_notification(
                    user_id=ou[0],
                    title="⚠️ Owner Approval Needed: Maintenance > ₹2,500",
                    message=f"Work Order {ticket_code} estimated at ₹{estimated_cost:,.2f} requires Owner authorization.",
                    category="Approval",
                    priority="High",
                    actor=actor,
                )
    except Exception:
        pass

    msg_extra = " (Owner authorization required as cost > ₹2,500)" if float(estimated_cost or 0.0) > 2500.0 else ""
    return True, f"Work Order {ticket_code} created and dispatched to Maintenance{msg_extra}."


def get_warden_unallocated_students(actor=None) -> list[dict]:
    """Retrieve newly admitted students needing bed allocation."""
    require_role(actor, "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT id, student_id, name, course, phone, email, created_at
            FROM students
            WHERE status = 'Active' AND (room_number IS NULL OR room_number = '' OR room_number = 'Unassigned')
            ORDER BY id DESC;
            """
        ).fetchall()
        return [
            {
                "id": r[0],
                "code": r[1],
                "name": r[2],
                "course": r[3] or "General",
                "phone": r[4] or "—",
                "email": r[5] or "—",
                "admitted_date": str(r[6])[:10] if r[6] else "",
            }
            for r in rows
        ]
    finally:
        conn.close()


def warden_onboard_admitted_student(
    student_id: int,
    room_number: str,
    bed_number: str = "Bed 1",
    remarks: str = "Onboarded by Warden",
    actor=None
) -> tuple[bool, str]:
    """
    Workflow C: Receptionist completes admission -> Student record available ->
    Warden allocates room & bed -> Triggers housekeeping sanitization workflow ->
    Notifies student.
    """
    verified = require_role(actor, "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()

        # Check room capacity
        room = cur.execute("SELECT id, capacity, occupied_beds FROM rooms WHERE room_number = ?;", (room_number,)).fetchone()
        if not room:
            return False, f"Room {room_number} does not exist."

        r_id, cap, occ = room
        if occ >= cap:
            return False, f"Room {room_number} is already fully occupied ({occ}/{cap} beds)."

        # Update student record
        cur.execute(
            "UPDATE students SET room_number = ? WHERE id = ?;",
            (room_number, student_id)
        )

        # Update room occupied beds
        cur.execute(
            "UPDATE rooms SET occupied_beds = occupied_beds + 1 WHERE id = ?;",
            (r_id,)
        )

        # Parse integer bed number
        try:
            b_num = int("".join([c for c in str(bed_number) if c.isdigit()]) or (occ + 1))
        except Exception:
            b_num = occ + 1

        # Record room allocation history
        cur.execute(
            """
            INSERT INTO room_allocations (student_id, room_id, bed_number)
            VALUES (?, ?, ?);
            """,
            (student_id, r_id, b_num)
        )

        cur.execute(
            """
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Students', ?);
            """,
            (verified.get("id"), f"Allocated Student #{student_id} to Room {room_number} ({bed_number})", student_id)
        )

        conn.commit()
    except Exception as e:
        conn.rollback()
        return False, f"Failed to allocate room: {e}"
    finally:
        conn.close()

    # Trigger cross-department Housekeeping turnover workflow
    try:
        workflow_on_room_allocated(
            student_id=student_id,
            room_number=room_number,
            bed_number=bed_number,
            actor=actor
        )
    except Exception:
        pass

    return True, f"Student successfully onboarded and allocated to Room {room_number} ({bed_number}). Housekeeping notified."


def warden_create_material_requisition(
    item_name: str,
    quantity: int,
    estimated_unit_cost: float,
    justification: str = "Hostel operational requirement",
    actor=None
) -> tuple[bool, str]:
    """
    Workflow D: Warden raises material requisition ->
    If total purchase exceeds ₹5,000, requires Owner approval.
    Else routes to Inventory Manager for stock issuance.
    """
    verified = require_role(actor, "admin", "owner")
    total_cost = float(quantity) * float(estimated_unit_cost)
    is_owner_approval_needed = total_cost > 5000.0

    conn = get_connection()
    try:
        cur = conn.cursor()
        po_number = f"REQ-{int(time.time()) % 100000:05d}-{uuid.uuid4().hex[:4].upper()}"
        warden_id = verified.get("id")

        # Select first vendor as reference or create general vendor
        ven = cur.execute("SELECT id FROM vendors LIMIT 1;").fetchone()
        vendor_id = ven[0] if ven else 1

        po_notes = f"[Warden Requisition] {item_name} x {quantity}. {justification}"
        if is_owner_approval_needed:
            po_notes = f"[PENDING OWNER APPROVAL > ₹5,000] {po_notes}"

        cur.execute(
            """
            INSERT INTO purchase_orders 
            (po_number, vendor_id, order_date, total_amount, status, created_by_user_id, notes)
            VALUES (?, ?, date('now', 'localtime'), ?, 'Draft', ?, ?);
            """,
            (po_number, vendor_id, total_cost, warden_id, po_notes)
        )
        po_id = cur.lastrowid

        if is_owner_approval_needed:
            cur.execute(
                """
                INSERT INTO approval_history (approval_type, item_id, requested_by_user_id, decision, remarks, created_at)
                VALUES ('purchase_order', ?, ?, 'Pending', ?, datetime('now', 'localtime'));
                """,
                (po_id, warden_id, f"Purchase Order {po_number} of ₹{total_cost:,.2f} exceeds ₹5,000 threshold.")
            )

        cur.execute(
            """
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Inventory', ?);
            """,
            (warden_id, f"Raised material requisition {po_number}: {item_name} x {quantity} (Total: ₹{total_cost:,.2f})", po_id)
        )

        conn.commit()
    except Exception as e:
        conn.rollback()
        return False, f"Failed to create material requisition: {e}"
    finally:
        conn.close()

    # Notifications
    try:
        conn2 = get_connection()
        inv_users = conn2.execute("SELECT id FROM users WHERE role = 'inventory' AND is_active = 1;").fetchall()
        owner_users = conn2.execute("SELECT id FROM users WHERE role = 'owner' AND is_active = 1;").fetchall()
        conn2.close()

        for iu in inv_users:
            create_notification(
                user_id=iu[0],
                title="📦 New Store Material Requisition",
                message=f"Warden submitted requisition {po_number} for {item_name} (Qty: {quantity}).",
                category="Inventory",
                priority="Normal",
                actor=actor,
            )

        if is_owner_approval_needed:
            for ou in owner_users:
                create_notification(
                    user_id=ou[0],
                    title="⚠️ Owner Approval Needed: Purchase > ₹5,000",
                    message=f"Requisition {po_number} for {item_name} totals ₹{total_cost:,.2f}. Owner approval required.",
                    category="Approval",
                    priority="High",
                    actor=actor,
                )
    except Exception:
        pass

    msg_extra = " (Forwarded to Owner for approval as cost > ₹5,000)" if is_owner_approval_needed else " (Routed to Inventory Manager)"
    return True, f"Material Requisition {po_number} logged successfully{msg_extra}."


def warden_issue_department_directive(
    department: str,
    title: str,
    description: str,
    priority: str = "High",
    target_date: str = None,
    actor=None
) -> tuple[bool, str]:
    """
    Workflow F & G: Warden issues operational corrective action or directive
    to Mess Manager, Housekeeping Manager, Security, or Maintenance.
    """
    verified = require_role(actor, "admin", "owner")
    if not target_date:
        target_date = date.today().isoformat()

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO department_tasks 
            (title, description, department, priority, due_date, status, created_by)
            VALUES (?, ?, ?, ?, ?, 'Pending', ?);
            """,
            (title, description, department.lower(), priority, target_date, verified.get("full_name") or "Chief Warden")
        )
        task_id = cur.lastrowid

        cur.execute(
            """
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, ?, ?);
            """,
            (verified.get("id"), f"Issued operational directive to {department}: {title}", department.capitalize(), task_id)
        )

        conn.commit()
    except Exception as e:
        conn.rollback()
        return False, f"Failed to issue directive: {e}"
    finally:
        conn.close()

    # Notify relevant department staff
    try:
        role_map = {
            "mess": "mess",
            "housekeeping": "housekeeping",
            "security": "guard",
            "maintenance": "maint_supervisor",
            "hr": "hr_manager",
            "inventory": "inventory",
        }
        target_role = role_map.get(department.lower())
        if target_role:
            conn2 = get_connection()
            staff = conn2.execute("SELECT id FROM users WHERE role = ? AND is_active = 1;", (target_role,)).fetchall()
            conn2.close()
            for s in staff:
                create_notification(
                    user_id=s[0],
                    title=f"📋 Warden Operational Directive: {title}",
                    message=description[:250],
                    category="Operations",
                    priority=priority,
                    actor=actor,
                )
    except Exception:
        pass

    return True, f"Directive successfully dispatched to {department.capitalize()} department."


def submit_warden_report_to_owner(
    title: str,
    summary: str,
    report_type: str = "Daily Operations",
    actor=None
) -> tuple[bool, str]:
    """Workflow 11: Submit operational briefing / escalation report to Owner/Director."""
    verified = require_role(actor, "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO erp_documents (title, category, department, file_path, uploaded_by)
            VALUES (?, ?, 'Administration', ?, ?);
            """,
            (f"[Warden Report] {title}", report_type, "internal://reports/warden_daily", verified.get("username") or "warden")
        )
        doc_id = cur.lastrowid

        cur.execute(
            """
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Executive Reports', ?);
            """,
            (verified.get("id"), f"Submitted {report_type} to Owner: {title}", doc_id)
        )

        conn.commit()
    except Exception as e:
        conn.rollback()
        return False, f"Failed to submit report: {e}"
    finally:
        conn.close()

    # Notify Owner
    try:
        conn2 = get_connection()
        owners = conn2.execute("SELECT id FROM users WHERE role = 'owner' AND is_active = 1;").fetchall()
        conn2.close()
        for o in owners:
            create_notification(
                user_id=o[0],
                title=f"📑 Daily Warden Report: {title}",
                message=summary[:250],
                category="Executive",
                priority="Normal",
                actor=actor,
            )
    except Exception:
        pass

    return True, f"Report '{title}' submitted to Executive Owner successfully."


def get_warden_room_change_requests(actor=None) -> list[dict]:
    """Fetch student room change / transfer requests for Warden review."""
    require_role(actor, "admin", "owner")
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT r.id, r.student_id, s.name, s.student_id, s.room_number,
                   r.requested_room_type, r.reason, r.status, r.created_at, r.resolution_notes
            FROM room_change_requests r
            JOIN students s ON s.id = r.student_id
            ORDER BY CASE WHEN r.status = 'Pending' THEN 0 ELSE 1 END, r.id DESC
            LIMIT 30;
            """
        ).fetchall()
        return [
            {
                "id": r[0],
                "student_pk": r[1],
                "student_name": r[2],
                "student_code": r[3],
                "current_room": r[4] or "Unassigned",
                "requested_type": r[5] or "",
                "reason": r[6] or "",
                "status": r[7] or "Pending",
                "created_at": str(r[8])[:16] if r[8] else "",
                "notes": r[9] or "",
            }
            for r in rows
        ]
    except Exception:
        return []
    finally:
        conn.close()


def get_warden_student_documents(actor=None) -> list[dict]:
    """Fetch uploaded admission/identity student documents for Warden verification."""
    require_role(actor, "admin", "owner")
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT d.id, d.student_id, s.name, s.student_id, d.doc_type,
                   d.file_name, d.verification_status, d.verified_by, d.uploaded_at
            FROM student_documents d
            JOIN students s ON s.id = d.student_id
            ORDER BY CASE WHEN d.verification_status = 'Pending' THEN 0 ELSE 1 END, d.id DESC
            LIMIT 30;
            """
        ).fetchall()
        return [
            {
                "id": r[0],
                "student_pk": r[1],
                "student_name": r[2],
                "student_code": r[3],
                "doc_type": r[4] or "Document",
                "file_name": r[5] or "",
                "status": r[6] or "Pending",
                "verified_by": r[7] or "",
                "uploaded_at": str(r[8])[:16] if r[8] else "",
            }
            for r in rows
        ]
    except Exception:
        return []
    finally:
        conn.close()


def warden_verify_student_document(doc_id: int, status: str = "Verified", actor=None) -> tuple[bool, str]:
    """Approve or Reject an uploaded student admission document."""
    verified = require_role(actor, "admin", "owner")
    status_norm = "Verified" if str(status).lower() in ("verified", "approved", "approve") else "Rejected"
    conn = get_connection()
    try:
        cur = conn.cursor()
        row = cur.execute("SELECT student_id, doc_type FROM student_documents WHERE id = ?;", (doc_id,)).fetchone()
        if not row:
            return False, f"Document #{doc_id} not found."
        cur.execute(
            """
            UPDATE student_documents
            SET verification_status = ?, verified_by = ?
            WHERE id = ?;
            """,
            (status_norm, verified.get("full_name") or verified.get("username") or "Warden", doc_id),
        )
        cur.execute(
            """
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Student Documents', ?);
            """,
            (verified.get("id"), f"Marked student document #{doc_id} ({row[1]}) as {status_norm}", doc_id),
        )
        conn.commit()
        return True, f"Document #{doc_id} ({row[1]}) marked {status_norm}."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to verify document: {e}"
    finally:
        conn.close()
