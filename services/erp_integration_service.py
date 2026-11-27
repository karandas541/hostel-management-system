"""
ERP Integration Service: Central orchestration engine for cross-departmental workflows,
executive approvals, department performance scorecards, critical alerts, and daily operations.
"""

import sqlite3
from datetime import datetime, date, timedelta
from database import get_connection
from utils.authorization import require_role, load_actor
from services.audit_service import log_audit_event
from services.notification_service import create_notification


def _ensure_erp_tables():
    """Ensure supporting tables for approvals and checklists exist."""
    conn = get_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS daily_operations_checklist (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                checklist_date TEXT NOT NULL,
                item_key TEXT NOT NULL,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                is_completed INTEGER DEFAULT 0,
                completed_by_user_id INTEGER,
                completed_at TEXT,
                notes TEXT,
                UNIQUE(checklist_date, item_key),
                FOREIGN KEY (completed_by_user_id) REFERENCES users(id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS approval_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                approval_type TEXT NOT NULL,
                item_id INTEGER NOT NULL,
                requested_by_user_id INTEGER,
                reviewed_by_user_id INTEGER,
                decision TEXT NOT NULL,
                remarks TEXT,
                created_at TEXT NOT NULL,
                reviewed_at TEXT,
                FOREIGN KEY (requested_by_user_id) REFERENCES users(id),
                FOREIGN KEY (reviewed_by_user_id) REFERENCES users(id)
            )
        """)
        conn.commit()
    finally:
        conn.close()


# Ensure tables are ready on module import
_ensure_erp_tables()


# ==============================================================================
# 1. EXECUTIVE OVERVIEW & P&L METRICS (FOR OWNER & ADMIN)
# ==============================================================================

def get_executive_overview(actor=None):
    """
    Compute unified executive overview combining students, rooms, fees,
    expenses, inventory, maintenance, and staff metrics.
    """
    require_role(actor, "owner", "admin", "accountant")
    _ensure_erp_tables()
    conn = get_connection()
    try:
        cur = conn.cursor()

        # 1. Students & Occupancy
        cur.execute("SELECT count(*) FROM students")
        total_students = cur.fetchone()[0] or 0

        cur.execute("SELECT count(*), coalesce(sum(capacity), 0) FROM rooms")
        r_row = cur.fetchone()
        total_rooms = r_row[0] or 0
        total_capacity = r_row[1] or 0

        cur.execute("SELECT count(*) FROM room_allocations WHERE vacated_at IS NULL")
        active_allocations = cur.fetchone()[0] or 0
        occupancy_rate = round((active_allocations / total_capacity * 100), 1) if total_capacity > 0 else 0.0

        # 2. Financial Metrics
        cur.execute("SELECT coalesce(sum(amount), 0) FROM payments")
        total_collected = cur.fetchone()[0] or 0.0

        # Current month collections
        current_month_str = datetime.now().strftime("%Y-%m")
        cur.execute("SELECT coalesce(sum(amount), 0) FROM payments WHERE payment_date LIKE ?", (f"{current_month_str}%",))
        month_collected = cur.fetchone()[0] or 0.0

        # Total Pending Fees (fees where status != 'Paid')
        cur.execute("SELECT coalesce(sum(amount), 0) FROM fees WHERE status != 'Paid'")
        pending_fees = cur.fetchone()[0] or 0.0

        # Total Expenses (Current month & all time)
        cur.execute("SELECT coalesce(sum(amount), 0) FROM hostel_expenses")
        total_expenses = cur.fetchone()[0] or 0.0

        cur.execute("SELECT coalesce(sum(amount), 0) FROM hostel_expenses WHERE expense_date LIKE ?", (f"{current_month_str}%",))
        month_expenses = cur.fetchone()[0] or 0.0

        # Maintenance Specific Expenses
        cur.execute("SELECT coalesce(sum(actual_cost), 0) FROM facility_maintenance WHERE status = 'Completed'")
        maint_expenses = cur.fetchone()[0] or 0.0

        # Net Operating Profit / Cash
        net_profit_all_time = round(total_collected - total_expenses, 2)
        net_profit_month = round(month_collected - month_expenses, 2)

        # 3. Operational Counts
        cur.execute("SELECT count(*) FROM complaints WHERE status IN ('Open', 'In Progress')")
        active_complaints = cur.fetchone()[0] or 0

        cur.execute("SELECT count(*) FROM facility_maintenance WHERE status IN ('Pending', 'In Progress')")
        active_maintenance = cur.fetchone()[0] or 0

        cur.execute("SELECT count(*) FROM student_leaves WHERE status = 'Pending'")
        pending_leaves = cur.fetchone()[0] or 0

        cur.execute("SELECT count(*) FROM staff_leaves WHERE status = 'Pending'")
        pending_staff_leaves = cur.fetchone()[0] or 0

        cur.execute("SELECT count(*) FROM inventory_items WHERE quantity_on_hand <= min_threshold")
        low_stock_count = cur.fetchone()[0] or 0

        cur.execute("SELECT count(*) FROM visitor_logs WHERE exit_time IS NULL")
        visitors_inside = cur.fetchone()[0] or 0

        return {
            "total_students": total_students,
            "total_rooms": total_rooms,
            "total_capacity": total_capacity,
            "occupied_beds": active_allocations,
            "vacant_beds": max(0, total_capacity - active_allocations),
            "occupancy_rate": occupancy_rate,
            "total_collected": total_collected,
            "month_collected": month_collected,
            "pending_fees": pending_fees,
            "total_expenses": total_expenses,
            "month_expenses": month_expenses,
            "maint_expenses": maint_expenses,
            "net_profit_all_time": net_profit_all_time,
            "net_profit_month": net_profit_month,
            "active_complaints": active_complaints,
            "active_maintenance": active_maintenance,
            "pending_student_leaves": pending_leaves,
            "pending_staff_leaves": pending_staff_leaves,
            "low_stock_count": low_stock_count,
            "visitors_inside": visitors_inside,
        }
    finally:
        conn.close()


# ==============================================================================
# 2. DEPARTMENT PERFORMANCE SCORECARDS
# ==============================================================================

def get_department_scorecards(actor=None):
    """
    Calculate real-time operational scorecard indicators for all departments.
    """
    require_role(actor, "owner", "admin")
    _ensure_erp_tables()
    conn = get_connection()
    try:
        cur = conn.cursor()

        # 1. Maintenance Scorecard
        cur.execute("SELECT count(*) FROM complaints")
        total_comp = cur.fetchone()[0] or 0
        cur.execute("SELECT count(*) FROM complaints WHERE status = 'Resolved'")
        resolved_comp = cur.fetchone()[0] or 0
        maint_resolution_rate = round((resolved_comp / total_comp * 100), 1) if total_comp > 0 else 100.0

        # 2. Housekeeping Scorecard
        cur.execute("SELECT count(*) FROM housekeeping_tasks")
        total_hk = cur.fetchone()[0] or 0
        cur.execute("SELECT count(*) FROM housekeeping_tasks WHERE status = 'Completed'")
        completed_hk = cur.fetchone()[0] or 0
        hk_completion_rate = round((completed_hk / total_hk * 100), 1) if total_hk > 0 else 100.0

        # 3. Mess & Dining Scorecard
        cur.execute("SELECT coalesce(avg(rating), 4.2) FROM mess_feedback")
        mess_avg_rating = round(cur.fetchone()[0] or 4.2, 1)

        cur.execute("SELECT count(*) FROM mess_special_diets WHERE status = 'Active'")
        active_diets = cur.fetchone()[0] or 0

        # 4. Accounts & Billing Scorecard
        cur.execute("SELECT coalesce(sum(amount), 0) FROM fees")
        total_billed = cur.fetchone()[0] or 1.0
        cur.execute("SELECT coalesce(sum(amount), 0) FROM payments")
        total_paid = cur.fetchone()[0] or 0.0
        collection_rate = round(min(100.0, (total_paid / total_billed * 100)), 1) if total_billed > 0 else 0.0

        # 5. Security & Gatehouse Scorecard
        today_str = datetime.now().strftime("%Y-%m-%d")
        cur.execute("SELECT count(*) FROM visitor_logs WHERE entry_time LIKE ?", (f"{today_str}%",))
        today_visitors = cur.fetchone()[0] or 0

        cur.execute("SELECT count(*) FROM visitor_logs WHERE exit_time IS NULL")
        active_visitors = cur.fetchone()[0] or 0

        cur.execute("SELECT count(*) FROM security_incidents WHERE created_at >= date('now', '-7 days')")
        weekly_incidents = cur.fetchone()[0] or 0

        # 6. HR & Staffing Scorecard
        cur.execute("SELECT count(*) FROM users WHERE role NOT IN ('student', 'parent') AND is_active = 1")
        active_staff = cur.fetchone()[0] or 0

        cur.execute("SELECT count(DISTINCT staff_id) FROM staff_attendance WHERE attendance_date = ?", (today_str,))
        today_staff_punched = cur.fetchone()[0] or 0

        # 7. Front Desk / Receptionist Scorecard
        cur.execute("SELECT count(*) FROM guest_enquiries WHERE status = 'New'")
        pending_enquiries = cur.fetchone()[0] or 0

        cur.execute("SELECT count(*) FROM courier_parcels WHERE status IN ('Received', 'Awaiting Pickup')")
        undelivered_parcels = cur.fetchone()[0] or 0

        # 8. Inventory & Store Scorecard
        cur.execute("SELECT count(*) FROM inventory_items WHERE quantity_on_hand <= min_threshold")
        low_stock_items = cur.fetchone()[0] or 0

        cur.execute("SELECT count(*) FROM purchase_orders WHERE status = 'Pending'")
        pending_pos = cur.fetchone()[0] or 0

        return {
            "maintenance": {
                "name": "Facility Maintenance",
                "total_tickets": total_comp,
                "resolved_tickets": resolved_comp,
                "resolution_rate": maint_resolution_rate,
                "health_status": "Excellent" if maint_resolution_rate >= 80 else ("Fair" if maint_resolution_rate >= 60 else "Attention"),
            },
            "housekeeping": {
                "name": "Housekeeping & Hygiene",
                "total_tasks": total_hk,
                "completed_tasks": completed_hk,
                "completion_rate": hk_completion_rate,
                "health_status": "Optimal" if hk_completion_rate >= 80 else "Pending Inspection",
            },
            "mess": {
                "name": "Mess & Dining Operations",
                "average_rating": mess_avg_rating,
                "active_special_diets": active_diets,
                "health_status": "High Quality" if mess_avg_rating >= 4.0 else "Needs Review",
            },
            "accounts": {
                "name": "Accounts & Financials",
                "collection_efficiency": collection_rate,
                "health_status": "Strong Liquidity" if collection_rate >= 75 else "Follow Up Required",
            },
            "security": {
                "name": "Security & Gatehouse",
                "today_visitors": today_visitors,
                "active_visitors_inside": active_visitors,
                "recent_incidents": weekly_incidents,
                "health_status": "Secure" if weekly_incidents == 0 else "Incident Watch",
            },
            "hr": {
                "name": "Human Resources",
                "active_staff_strength": active_staff,
                "on_duty_today": today_staff_punched,
                "health_status": "Well Staffed",
            },
            "reception": {
                "name": "Front Desk & Admissions",
                "pending_enquiries": pending_enquiries,
                "undelivered_parcels": undelivered_parcels,
                "health_status": "Active Flow",
            },
            "inventory": {
                "name": "Store & Asset Inventory",
                "low_stock_warnings": low_stock_items,
                "pending_purchase_orders": pending_pos,
                "health_status": "Well Stocked" if low_stock_items == 0 else "Restock Urgent",
            }
        }
    finally:
        conn.close()


# ==============================================================================
# 3. CENTRAL APPROVALS ENGINE
# ==============================================================================

def get_pending_approvals(actor=None):
    """
    Retrieve all pending approval requests across the organization for Owner/Admin.
    """
    require_role(actor, "owner", "admin")
    _ensure_erp_tables()
    conn = get_connection()
    try:
        cur = conn.cursor()
        approvals = []

        # 1. Purchase Orders requiring approval
        cur.execute("""
            SELECT po.id, po.po_number, po.total_amount, po.order_date, po.status,
                   coalesce(v.vendor_name, 'Direct Supplier') as vendor_name,
                   coalesce(u.full_name, 'Inventory Manager') as requester
            FROM purchase_orders po
            LEFT JOIN vendors v ON po.vendor_id = v.id
            LEFT JOIN users u ON po.created_by_user_id = u.id
            WHERE po.status = 'Draft' AND po.total_amount >= 5000
            ORDER BY po.order_date DESC
        """)
        for r in cur.fetchall():
            approvals.append({
                "type": "purchase_order",
                "id": r[0],
                "title": f"Purchase Order: {r[1]}",
                "subtitle": f"Vendor: {r[5]} | Total Amount: ₹{float(r[2]):,.2f}",
                "requested_by": r[6],
                "date": r[3],
                "amount": float(r[2]),
                "status": r[4],
                "priority": "High" if float(r[2]) >= 10000 else "Medium",
            })

        # 2. Staff Leave Requests
        cur.execute("""
            SELECT sl.id, u.full_name, sl.leave_type, sl.start_date, sl.end_date, sl.reason, sl.status
            FROM staff_leaves sl
            JOIN users u ON sl.staff_id = u.id
            WHERE sl.status = 'Pending'
            ORDER BY sl.start_date ASC
        """)
        for r in cur.fetchall():
            approvals.append({
                "type": "staff_leave",
                "id": r[0],
                "title": f"Staff Leave: {r[1]} ({r[2]})",
                "subtitle": f"Period: {r[3]} to {r[4]} | Reason: {r[5]}",
                "requested_by": r[1],
                "date": r[3],
                "amount": 0.0,
                "status": r[6],
                "priority": "Medium",
            })

        # 3. High-Value Maintenance Work Orders
        cur.execute("""
            SELECT fm.id, fm.facility_name, fm.issue_description, fm.priority, 
                   COALESCE(NULLIF(fm.actual_cost, 0), fm.estimated_cost, 0.0) as cost, fm.status
            FROM facility_maintenance fm
            WHERE fm.status IN ('Pending', 'Pending Approval') OR (fm.status NOT IN ('Approved', 'Completed') AND (fm.estimated_cost > 2500 OR fm.actual_cost > 2500))
            ORDER BY fm.id DESC
        """)
        for r in cur.fetchall():
            approvals.append({
                "type": "facility_maintenance",
                "id": r[0],
                "title": f"Facility Repair: {r[1]}",
                "subtitle": f"Issue: {r[2]} | Cost: ₹{float(r[4] or 0):,.2f}",
                "requested_by": "Maintenance Supervisor",
                "date": datetime.now().strftime("%Y-%m-%d"),
                "amount": float(r[4] or 0),
                "status": r[5],
                "priority": r[3] if r[3] else "Medium",
            })

        # 4. Student Outing & Leave Requests
        cur.execute("""
            SELECT sl.id, s.name, sl.leave_type, sl.start_date, sl.end_date, sl.reason, sl.status
            FROM student_leaves sl
            JOIN students s ON sl.student_id = s.id
            WHERE sl.status = 'Pending'
            ORDER BY sl.start_date ASC
        """)
        for r in cur.fetchall():
            approvals.append({
                "type": "student_leave",
                "id": r[0],
                "title": f"Student Leave: {r[1]}",
                "subtitle": f"Type: {r[2]} | Travel: {r[3]} to {r[4]} | Reason: {r[5]}",
                "requested_by": r[1],
                "date": r[3],
                "amount": 0.0,
                "status": r[6],
                "priority": "Low",
            })

        # 5. Fee Refund Requests (Owner approval required)
        try:
            cur.execute("""
                SELECT fr.id, s.name, s.student_id, fr.amount, fr.reason, fr.status, fr.created_at
                FROM fee_refunds fr
                JOIN students s ON fr.student_id = s.id
                WHERE fr.status IN ('Pending', 'Pending Approval')
                ORDER BY fr.id DESC
            """)
            for r in cur.fetchall():
                approvals.append({
                    "type": "fee_refund",
                    "id": r[0],
                    "title": f"Fee Refund: {r[1]} ({r[2]})",
                    "subtitle": f"Amount: ₹{float(r[3] or 0):,.2f} | Reason: {r[4]}",
                    "requested_by": "Accountant / Student",
                    "date": str(r[6])[:10] if r[6] else "",
                    "amount": float(r[3] or 0.0),
                    "status": r[5],
                    "priority": "High" if float(r[3] or 0) >= 5000 else "Medium",
                })
        except Exception:
            pass

        # 6. Room Change / Transfer Requests
        try:
            cur.execute("""
                SELECT rcr.id, s.name, s.student_id, rcr.requested_room_type, rcr.reason, rcr.status, rcr.created_at
                FROM room_change_requests rcr
                JOIN students s ON rcr.student_id = s.id
                WHERE rcr.status = 'Pending'
                ORDER BY rcr.id DESC
            """)
            for r in cur.fetchall():
                approvals.append({
                    "type": "room_change",
                    "id": r[0],
                    "title": f"Room Transfer: {r[1]} ({r[2]})",
                    "subtitle": f"Requested Type: {r[3]} | Reason: {r[4]}",
                    "requested_by": r[1],
                    "date": str(r[6])[:10] if r[6] else "",
                    "amount": 0.0,
                    "status": r[5],
                    "priority": "Medium",
                })
        except Exception:
            pass

        return approvals
    finally:
        conn.close()


def process_approval(approval_type: str, item_id: int, decision: str, remarks: str = "", actor=None):
    """
    Process an approval decision (Approved / Rejected) with transactional audit trail
    and role-based notifications. Financial / threshold approvals are restricted strictly to Owner.
    """
    owner_only_types = ("purchase_order", "facility_maintenance", "fee_refund", "salary_adjustment")
    if approval_type in owner_only_types:
        user = require_role(actor, "owner")
    else:
        user = require_role(actor, "owner", "admin")
    _ensure_erp_tables()
    user_id = user["id"]
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    normalized_decision = "Approved" if decision.lower() in ("approve", "approved") else "Rejected"

    notifications_to_send = []
    record_found = False

    conn = get_connection()
    try:
        cur = conn.cursor()

        if approval_type == "purchase_order":
            po_status = "Issued" if normalized_decision == "Approved" else "Cancelled"
            cur.execute("UPDATE purchase_orders SET status = ? WHERE id = ?", (po_status, item_id))
            if cur.rowcount > 0:
                record_found = True
                cur.execute("SELECT po_number, created_by_user_id, total_amount FROM purchase_orders WHERE id = ?", (item_id,))
                row = cur.fetchone()
                if row:
                    po_num, creator_id, amount = row[0], row[1], row[2]
                    if creator_id:
                        notifications_to_send.append((
                            creator_id,
                            f"Purchase Order {po_num} {normalized_decision}",
                            f"Your Purchase Order {po_num} for ₹{float(amount):,.2f} has been {normalized_decision} (Status: {po_status}). Remarks: {remarks}",
                            "Inventory",
                            "High"
                        ))

        elif approval_type == "staff_leave":
            cur.execute("UPDATE staff_leaves SET status = ?, approved_by_id = ? WHERE id = ?", (normalized_decision, user_id, item_id))
            if cur.rowcount > 0:
                record_found = True
                cur.execute("SELECT staff_id, leave_type FROM staff_leaves WHERE id = ?", (item_id,))
                row = cur.fetchone()
                if row:
                    staff_uid, ltype = row[0], row[1]
                    notifications_to_send.append((
                        staff_uid,
                        f"Staff Leave Request {normalized_decision}",
                        f"Your {ltype} leave application has been {normalized_decision}. Remarks: {remarks}",
                        "HR",
                        "Normal"
                    ))

        elif approval_type == "facility_maintenance":
            new_status = "Approved" if normalized_decision == "Approved" else "Rejected"
            cur.execute("UPDATE facility_maintenance SET status = ? WHERE id = ?", (new_status, item_id))
            if cur.rowcount > 0:
                record_found = True
                if normalized_decision == "Approved":
                    # Post to hostel_expenses now that Owner approved it
                    cur.execute("SELECT ticket_id, COALESCE(NULLIF(actual_cost, 0), estimated_cost, 0), resolution_notes FROM facility_maintenance WHERE id = ?", (item_id,))
                    fm_r = cur.fetchone()
                    if fm_r and fm_r[1] and float(fm_r[1]) > 0:
                        cur.execute("""
                            INSERT INTO hostel_expenses (category, title, amount, expense_date, paid_to, payment_mode, notes, created_by)
                            VALUES ('Facility Maintenance', ?, ?, date('now'), 'Maintenance Contractor / Spares', 'Direct Payment', ?, ?)
                        """, (f"Work Order {fm_r[0]} Repair", float(fm_r[1]), fm_r[2] or "Maintenance resolution cost (Owner Approved)", user_id))

        elif approval_type == "student_leave":
            cur.execute("UPDATE student_leaves SET status = ?, approved_by = ? WHERE id = ?", (normalized_decision, user_id, item_id))
            if cur.rowcount > 0:
                record_found = True
                cur.execute("""
                    SELECT s.student_id, sl.leave_type
                    FROM student_leaves sl
                    JOIN students s ON s.id = sl.student_id
                    WHERE sl.id = ?
                """, (item_id,))
                row = cur.fetchone()
                if row:
                    stu_code, ltype = row[0], row[1]
                    cur.execute("SELECT id FROM users WHERE student_id = ?", (stu_code,))
                    u_row = cur.fetchone()
                    if u_row:
                        notifications_to_send.append((
                            u_row[0],
                            f"Leave Application {normalized_decision}",
                            f"Your {ltype} gate leave request has been {normalized_decision}. Pass can now be scanned at the security gate.",
                            "Leave",
                            "High"
                        ))

        elif approval_type == "fee_refund":
            ref_status = "Approved" if normalized_decision == "Approved" else "Rejected"
            cur.execute(
                "UPDATE fee_refunds SET status = ?, approved_by = ?, refund_date = CASE WHEN ? = 'Approved' THEN date('now') ELSE refund_date END WHERE id = ?",
                (ref_status, user_id, ref_status, item_id),
            )
            if cur.rowcount > 0:
                record_found = True
                cur.execute("""
                    SELECT fr.amount, fr.reason, s.student_id, s.name
                    FROM fee_refunds fr
                    JOIN students s ON s.id = fr.student_id
                    WHERE fr.id = ?
                """, (item_id,))
                r = cur.fetchone()
                if r:
                    amt, reason, stu_code, s_name = float(r[0] or 0), r[1], r[2], r[3]
                    if normalized_decision == "Approved" and amt > 0:
                        cur.execute("""
                            INSERT INTO hostel_expenses (category, title, amount, expense_date, paid_to, payment_mode, notes, created_by)
                            VALUES ('Fee Refund', ?, ?, date('now'), ?, 'Bank Transfer', ?, ?)
                        """, (f"Fee Refund - {s_name} ({stu_code})", amt, s_name, reason or remarks, user_id))
                    u_row = cur.execute("SELECT id FROM users WHERE student_id = ?", (stu_code,)).fetchone()
                    if u_row:
                        notifications_to_send.append((
                            u_row[0],
                            f"Fee Refund {normalized_decision}",
                            f"Your fee refund request of ₹{amt:,.0f} has been {normalized_decision}. Remarks: {remarks}",
                            "Fees",
                            "High",
                        ))

        elif approval_type == "room_change":
            rc_status = "Approved" if normalized_decision == "Approved" else "Rejected"
            cur.execute(
                "UPDATE room_change_requests SET status = ?, reviewed_by = ?, reviewed_at = ?, resolution_notes = ? WHERE id = ?",
                (rc_status, user_id, now_str, remarks, item_id),
            )
            if cur.rowcount > 0:
                record_found = True
                cur.execute("""
                    SELECT s.student_id, rcr.requested_room_type
                    FROM room_change_requests rcr
                    JOIN students s ON s.id = rcr.student_id
                    WHERE rcr.id = ?
                """, (item_id,))
                r = cur.fetchone()
                if r:
                    u_row = cur.execute("SELECT id FROM users WHERE student_id = ?", (r[0],)).fetchone()
                    if u_row:
                        notifications_to_send.append((
                            u_row[0],
                            f"Room Transfer Request {normalized_decision}",
                            f"Your request for {r[1]} room transfer has been {normalized_decision}. {remarks}".strip(),
                            "Rooms",
                            "Normal",
                        ))

        if not record_found:
            return False, f"Approval target record #{item_id} not found."

        # Log into approval history
        cur.execute("""
            INSERT INTO approval_history (approval_type, item_id, requested_by_user_id, reviewed_by_user_id, decision, remarks, created_at, reviewed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (approval_type, item_id, None, user_id, normalized_decision, remarks, now_str, now_str))

        conn.commit()
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

    # Dispatch audit and notifications AFTER committing & closing DB connection
    try:
        log_audit_event(
            actor=actor,
            action=f"APPROVAL_{normalized_decision.upper()}",
            module="Approvals",
            record_id=item_id,
            details=f"Type: {approval_type} | Decision: {normalized_decision} | Remarks: {remarks}"
        )
    except Exception:
        pass

    for notif in notifications_to_send:
        try:
            create_notification(
                user_id=notif[0],
                title=notif[1],
                message=notif[2],
                category=notif[3],
                priority=notif[4],
                actor=actor
            )
        except Exception:
            pass

    return True, f"Successfully {normalized_decision.lower()} {approval_type.replace('_', ' ')}."


# ==============================================================================
# 4. CRITICAL ALERTS & ESCALATION HUB
# ==============================================================================

def get_critical_alerts(actor=None):
    """
    Compile live urgent warnings and threshold breaches across the hostel.
    """
    require_role(actor, "owner", "admin")
    _ensure_erp_tables()
    conn = get_connection()
    try:
        cur = conn.cursor()
        alerts = []

        # 1. Overdue Complaints (> 48 hours in Open state)
        cur.execute("""
            SELECT id, category, description, created_at
            FROM complaints
            WHERE status = 'Open' AND created_at <= datetime('now', '-2 days')
            ORDER BY created_at ASC
        """)
        for r in cur.fetchall():
            alerts.append({
                "category": "Complaints",
                "severity": "High",
                "title": f"Overdue Complaint #{r[0]}: {r[1]}",
                "description": f"Details: {r[2][:60]}... | Unresolved for >48 hours since {r[3]}.",
                "action_target": "Complaints"
            })

        # 2. Critical Low Stock Alerts
        cur.execute("""
            SELECT item_name, quantity_on_hand, min_threshold, unit
            FROM inventory_items
            WHERE quantity_on_hand <= min_threshold
            ORDER BY quantity_on_hand ASC
        """)
        for r in cur.fetchall():
            alerts.append({
                "category": "Inventory",
                "severity": "High",
                "title": f"Low Stock: {r[0]} ({r[1]} {r[3]} remaining)",
                "description": f"Buffer threshold is {r[2]} {r[3]}. Reorder immediately to avoid stockout.",
                "action_target": "Store Inventory"
            })

        # 3. High Fee Dues (> ₹10,000 balance overdue)
        cur.execute("""
            SELECT s.name, s.student_id, f.amount, f.due_date
            FROM fees f
            JOIN students s ON f.student_id = s.id
            WHERE f.status != 'Paid' AND f.amount >= 10000 AND f.due_date <= date('now')
            LIMIT 5
        """)
        for r in cur.fetchall():
            alerts.append({
                "category": "Fees",
                "severity": "Medium",
                "title": f"Overdue Fee: {r[0]} ({r[1]})",
                "description": f"Outstanding amount: ₹{float(r[2]):,.2f} | Due Date passed on {r[3]}.",
                "action_target": "Fees"
            })

        # 4. Long Stay Visitors Still Inside (without exit_time)
        cur.execute("""
            SELECT id, visitor_name, student_code, entry_time
            FROM visitor_logs
            WHERE exit_time IS NULL
            LIMIT 5
        """)
        for r in cur.fetchall():
            alerts.append({
                "category": "Security",
                "severity": "Medium",
                "title": f"Active Visitor: {r[1]}",
                "description": f"Checked in at {r[3]} to visit {r[2]}. Has not logged check-out.",
                "action_target": "Visitor Log"
            })

        return alerts
    finally:
        conn.close()


# ==============================================================================
# 5. DAILY OPERATIONS CHECKLIST (FOR ADMIN / WARDEN)
# ==============================================================================

DEFAULT_CHECKLIST_ITEMS = [
    ("chk_mess_morning", "Morning Kitchen & Breakfast Hygiene Inspection", "Mess & Dining"),
    ("chk_gate_shift", "Main Gate Shift Handover & Security Roster Verification", "Security"),
    ("chk_hk_corridors", "Hostel Corridors & Washroom Cleaning Inspection", "Housekeeping"),
    ("chk_attendance_audit", "Morning Student Attendance & Absentee Roster Audit", "Attendance"),
    ("chk_facility_pumps", "Water Purifiers, DG Set & Overhead Pumps Inspection", "Maintenance"),
    ("chk_dining_dinner", "Evening Dining Quality & Meal Headcount Verification", "Mess & Dining"),
    ("chk_curfew_rollcall", "Night Curfew Gate Closure & Hostel Bed Roll-Call", "Security"),
    ("chk_cash_handover", "Daily Fee Receipts & Counter Cash Register Reconciliation", "Finance")
]


def get_daily_checklist(date_str: str = None, actor=None):
    """
    Get or initialize the daily operations checklist for the given date.
    """
    require_role(actor, "admin", "owner")
    _ensure_erp_tables()
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")

    conn = get_connection()
    try:
        cur = conn.cursor()

        # Seed items for the day if not yet seeded
        for item_key, title, category in DEFAULT_CHECKLIST_ITEMS:
            cur.execute("""
                INSERT OR IGNORE INTO daily_operations_checklist
                (checklist_date, item_key, title, category, is_completed, notes)
                VALUES (?, ?, ?, ?, 0, '')
            """, (date_str, item_key, title, category))
        conn.commit()

        # Query all items for the date
        cur.execute("""
            SELECT doc.id, doc.item_key, doc.title, doc.category, doc.is_completed,
                   doc.completed_at, coalesce(u.full_name, 'Warden') as verifier, doc.notes
            FROM daily_operations_checklist doc
            LEFT JOIN users u ON doc.completed_by_user_id = u.id
            WHERE doc.checklist_date = ?
            ORDER BY doc.id ASC
        """, (date_str,))

        items = []
        for r in cur.fetchall():
            items.append({
                "id": r[0],
                "item_key": r[1],
                "title": r[2],
                "category": r[3],
                "is_completed": bool(r[4]),
                "completed_at": r[5] or "",
                "verifier": r[6] if r[4] else "",
                "notes": r[7] or ""
            })
        return items
    finally:
        conn.close()


def toggle_daily_checklist_item(item_key: str, is_completed: bool, date_str: str = None, notes: str = "", actor=None):
    """
    Mark a checklist item as completed or pending.
    """
    require_role(actor, "admin", "owner")
    _ensure_erp_tables()
    user = load_actor(actor)
    user_id = user["id"]
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            UPDATE daily_operations_checklist
            SET is_completed = ?, completed_by_user_id = ?, completed_at = ?, notes = ?
            WHERE checklist_date = ? AND item_key = ?
        """, (1 if is_completed else 0, user_id if is_completed else None, now_str if is_completed else None, notes, date_str, item_key))
        conn.commit()

        log_audit_event(
            actor=actor,
            action="CHECKLIST_TOGGLE",
            module="Checklist",
            record_id=None,
            details=f"Item: {item_key} | Date: {date_str} | Completed: {is_completed} | Notes: {notes}"
        )
        return True, "Checklist updated successfully."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()


# ==============================================================================
# 6. UNIFIED RECENT ACTIVITY TIMELINE
# ==============================================================================

def get_recent_activity_timeline(limit: int = 15, actor=None):
    """
    Fetch an aggregated real-time activity stream from audit logs,
    payments, maintenance, and visitor desks.
    """
    _ensure_erp_tables()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT al.id, al.action, al.details, al.timestamp, coalesce(u.full_name, 'System User') as actor_name,
                   coalesce(u.role, 'system') as role
            FROM audit_log al
            LEFT JOIN users u ON al.user_id = u.id
            ORDER BY al.id DESC
            LIMIT ?
        """, (limit,))

        timeline = []
        for r in cur.fetchall():
            timeline.append({
                "id": r[0],
                "action": r[1],
                "details": r[2] or "Operational record processed.",
                "timestamp": r[3] or "",
                "actor": r[4],
                "role": r[5].replace('_', ' ').capitalize()
            })
        return timeline
    finally:
        conn.close()


# ==============================================================================
# 7. CROSS-DASHBOARD AUTOMATED WORKFLOWS (10 CORE WORKFLOW HANDLERS)
# ==============================================================================

def workflow_on_student_admitted(student_id: int, student_name: str, room_number: str = None, actor=None):
    """
    Workflow 1: New Admission -> Receptionist -> Admin -> Owner.
    Notifies Admin for room allocation/verification, alerts Owner of new enrollment,
    and initializes resident notification channel.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        # Find Owner and Admin user IDs
        cur.execute("SELECT id FROM users WHERE role IN ('admin', 'owner') AND is_active = 1")
        admin_owners = [r[0] for r in cur.fetchall()]
        
        for uid in admin_owners:
            create_notification(
                user_id=uid,
                title=f"New Student Admission: {student_name}",
                message=f"Student {student_name} has been enrolled. Assigned Room: {room_number or 'Pending Room Assignment'}.",
                category="Admissions",
                priority="Normal",
                actor=actor
            )
        
        # If room allocated, alert Housekeeping to inspect and prepare room
        if room_number:
            workflow_on_room_allocated(student_id=student_id, room_number=room_number, actor=actor)
            
        return True, "Admission workflow completed."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def workflow_on_fee_paid(student_id: int, payment_amount: float, receipt_number: str, payment_mode: str, actor=None):
    """
    Workflow 2: Fee Payment -> Accountant -> Owner Financial Analytics -> Student/Parent.
    Updates cash inflow, alerts student, parent, and Owner in real time.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT name, parent_phone, student_id FROM students WHERE id = ?", (student_id,))
        row = cur.fetchone()
        if row:
            s_name, p_phone, roll_no = row[0], row[1], row[2]
            # Find student's user account
            cur.execute("SELECT id FROM users WHERE student_id = ? OR username = ?", (roll_no, roll_no))
            u_row = cur.fetchone()
            if u_row:
                create_notification(
                    user_id=u_row[0],
                    title="Fee Payment Confirmation",
                    message=f"Receipt #{receipt_number}: ₹{payment_amount:,.2f} received via {payment_mode}. Balance updated.",
                    category="Fees",
                    priority="Normal",
                    actor=actor
                )
            # Find parent user account
            cur.execute("SELECT id FROM users WHERE role = 'parent' AND is_active = 1")
            for p_uid in [r[0] for r in cur.fetchall()]:
                create_notification(
                    user_id=p_uid,
                    title=f"Fee Receipt: {s_name}",
                    message=f"Payment of ₹{payment_amount:,.2f} recorded for {s_name} (Receipt: {receipt_number}).",
                    category="Fees",
                    priority="Normal",
                    actor=actor
                )
        return True, "Payment notifications dispatched."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def workflow_on_room_allocated(student_id: int, room_number: str, actor=None):
    """
    Workflow 3: Room Allocation -> Admin -> Receptionist -> Housekeeping Preparation.
    Schedules room cleaning and readiness inspection task in housekeeping_tasks.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        today_str = datetime.now().strftime("%Y-%m-%d")
        # Schedule inspection task for Housekeeping
        cur.execute("""
            INSERT INTO housekeeping_tasks (area_name, task_type, assigned_staff_name, scheduled_date, scheduled_time, status, inspector_notes)
            VALUES (?, 'Room Readiness Inspection', 'Housekeeping Custodian', ?, '10:00 AM', 'Scheduled', 'Verify bed setup, linen, and fixtures for new resident.')
        """, (f"Room {room_number}", today_str))
        conn.commit()
        return True, f"Housekeeping room readiness task scheduled for Room {room_number}."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def workflow_on_complaint_created(complaint_id: int, student_id: int, category: str, description: str, priority: str = "Medium", actor=None):
    """
    Workflow 4: Student Complaint -> Auto-Routing to Maintenance or Housekeeping -> Admin SLA Monitoring.
    If plumbing/electrical -> creates work order in facility_maintenance.
    If cleanliness/hygiene -> creates task in housekeeping_tasks.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT name, room_number FROM students WHERE id = ?", (student_id,))
        s_row = cur.fetchone()
        s_name = s_row[0] if s_row else "Resident"
        r_num = s_row[1] if s_row else "Room"

        # Route to Maintenance if infrastructure/repairs
        if category in ("Plumbing", "Electrical", "Carpentry", "AC / Appliance", "Infrastructure", "General Maintenance"):
            ticket_code = f"TKT-CMP-{complaint_id}"
            cur.execute("""
                INSERT INTO facility_maintenance (ticket_id, facility_name, issue_description, category, priority, status, created_at)
                VALUES (?, ?, ?, ?, ?, 'Pending', datetime('now'))
            """, (ticket_code, f"Room {r_num} ({s_name})", description, category, priority))

        # Route to Housekeeping if sanitation/cleaning
        elif category in ("Cleanliness", "Hygiene", "Housekeeping", "Washroom", "Corridor"):
            cur.execute("""
                INSERT INTO housekeeping_tasks (area_name, task_type, scheduled_date, scheduled_time, status, inspector_notes)
                VALUES (?, 'Student Grievance Sanitization', date('now'), 'Immediate', 'Scheduled', ?)
            """, (f"Room {r_num}", f"Resident complaint: {description}"))

        conn.commit()
        return True, "Complaint auto-routed to operational desk."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def workflow_on_maintenance_resolved(ticket_id: str, actual_cost: float, resolution_notes: str, actor=None):
    """
    Workflow 6: Maintenance Expense -> Accountant -> Owner Financial Ledger.
    When a maintenance work order is completed with an expense:
    - High-value repair (> ₹2,500) routes to Owner Approvals Centre before expense posting.
    - Standard/pre-approved work orders (<= ₹2,500) record directly into hostel_expenses.
    """
    if actual_cost <= 0:
        return True, "No financial expense to record."
    conn = get_connection()
    try:
        cur = conn.cursor()
        u_id = actor.get("id") if actor else None
        role = actor.get("role") if actor else ""

        # Enforce Phase 10 rule: Maintenance work orders exceeding ₹2,500 require Owner approval
        if actual_cost > 2500.0 and role != "owner":
            cur.execute(
                "UPDATE facility_maintenance SET status = 'Pending Approval', actual_cost = ?, resolution_notes = ? WHERE ticket_id = ? OR id = ?",
                (actual_cost, resolution_notes, ticket_id, ticket_id)
            )
            conn.commit()

            # Alert Owner for authorization in Approvals Centre
            cur.execute("SELECT id FROM users WHERE role = 'owner' AND is_active = 1")
            for (o_uid,) in cur.fetchall():
                create_notification(
                    user_id=o_uid,
                    title=f"High-Cost Repair Approval: {ticket_id}",
                    message=f"Work order {ticket_id} (₹{actual_cost:,.2f}) exceeds ₹2,500 threshold. Owner approval required before posting expense.",
                    category="Maintenance",
                    priority="High",
                    actor=actor
                )
            return True, f"Work order {ticket_id} (₹{actual_cost:,.2f}) routed to Owner Approvals Centre."

        cur.execute("""
            INSERT INTO hostel_expenses (category, title, amount, expense_date, paid_to, payment_mode, notes, created_by)
            VALUES ('Facility Maintenance', ?, ?, date('now'), 'Maintenance Contractor / Spares', 'Direct Payment', ?, ?)
        """, (f"Work Order {ticket_id} Repair", actual_cost, resolution_notes or "Maintenance resolution cost", u_id))
        conn.commit()
        return True, "Expense recorded in financial accounts."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def workflow_on_visitor_checked_in(visitor_name: str, student_code: str, purpose: str, actor=None):
    """
    Workflow 8: Visitor Entry -> Guard -> Admin -> Student/Parent Alert.
    Dispatches instant notification to resident and guardians.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, name FROM students WHERE student_id = ?", (student_code,))
        row = cur.fetchone()
        if row:
            stu_id, stu_name = row[0], row[1]
            cur.execute("SELECT id FROM users WHERE student_id = ?", (student_code,))
            u_row = cur.fetchone()
            if u_row:
                create_notification(
                    user_id=u_row[0],
                    title=f"Visitor at Main Gate: {visitor_name}",
                    message=f"{visitor_name} has arrived at the Main Gate Checkpost to visit you. Purpose: {purpose}.",
                    category="Security",
                    priority="High",
                    actor=actor
                )
        return True, "Visitor entry alerts sent."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def workflow_on_room_cleaning_completed(area_name: str, inspection_rating: int, actor=None):
    """
    Workflow 9: Room Cleaning Completed -> Housekeeping -> Receptionist/Admin.
    When a room cleaning task is completed, marks room status as 'Ready' for new allocations.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        # Extract room number if area_name has format "Room 101" or "101"
        cleaned_area = area_name.replace("Room", "").strip()
        cur.execute("UPDATE rooms SET status = 'Ready' WHERE room_number = ?", (cleaned_area,))
        conn.commit()
        return True, f"Room {cleaned_area} readiness status updated."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def workflow_on_purchase_order_created(po_number: str, total_amount: float, actor=None):
    """
    Workflow 10 & 5: Purchase Order Created -> If > ₹5,000, alerts Owner for approval.
    """
    if total_amount >= 5000:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT id FROM users WHERE role = 'owner' AND is_active = 1")
            for o_uid in [r[0] for r in cur.fetchall()]:
                create_notification(
                    user_id=o_uid,
                    title=f"High-Value PO Approval Required: {po_number}",
                    message=f"Purchase order {po_number} for ₹{total_amount:,.2f} requires your authorization in the Approvals Centre.",
                    category="Inventory",
                    priority="High",
                    actor=actor
                )
            return True, "Owner approval notification dispatched."
        except Exception as e:
            return False, str(e)
        finally:
            conn.close()
    return True, "Standard purchase order created."


# ── Admin & Warden Feature Expansion: Rule Violations, Fines, Emergency Incidents ──

def get_hostel_violations(status_filter: str = None, actor=None) -> list[dict]:
    """Retrieve student hostel rule violation log with fine payment status."""
    require_role(actor, "admin", "owner", "guard")
    conn = get_connection()
    try:
        cur = conn.cursor()
        if status_filter:
            rows = cur.execute(
                """
                SELECT hv.id, hv.student_id, hv.violation_type, hv.description, hv.fine_amount, hv.paid_status, hv.issued_at, hv.status,
                       s.name, s.student_id, s.room_number
                FROM hostel_violations hv
                JOIN students s ON s.id = hv.student_id
                WHERE hv.status = ?
                ORDER BY hv.id DESC;
                """,
                (status_filter,)
            ).fetchall()
        else:
            rows = cur.execute(
                """
                SELECT hv.id, hv.student_id, hv.violation_type, hv.description, hv.fine_amount, hv.paid_status, hv.issued_at, hv.status,
                       s.name, s.student_id, s.room_number
                FROM hostel_violations hv
                JOIN students s ON s.id = hv.student_id
                ORDER BY hv.id DESC;
                """
            ).fetchall()
        return [
            {
                "id": r[0],
                "student_db_id": r[1],
                "violation_type": r[2],
                "description": r[3],
                "fine_amount": float(r[4]),
                "paid_status": r[5],
                "issued_at": str(r[6])[:16] if r[6] else "—",
                "status": r[7],
                "student_name": r[8],
                "student_code": r[9],
                "room_number": r[10] or "—",
            }
            for r in rows
        ]
    finally:
        conn.close()

def record_hostel_violation(student_code: str, violation_type: str, description: str, fine_amount: float = 0.0, actor=None) -> tuple[bool, str]:
    """Issue a rule violation notice and optional fine penalty to a resident."""
    require_role(actor, "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        row = cur.execute("SELECT id, name FROM students WHERE UPPER(student_id) = ?;", (student_code.upper().strip(),)).fetchone()
        if not row:
            return False, f"Student '{student_code}' not found."

        s_db_id, s_name = row
        staff_id = actor.get("id") if actor else None

        cur.execute(
            """
            INSERT INTO hostel_violations (student_id, violation_type, description, fine_amount, paid_status, issued_by, status)
            VALUES (?, ?, ?, ?, 'Unpaid', ?, 'Open');
            """,
            (s_db_id, violation_type.strip(), description.strip(), float(fine_amount), staff_id)
        )
        v_id = cur.lastrowid
        stu_user = cur.execute("SELECT id FROM users WHERE student_id = ?;", (student_code.upper().strip(),)).fetchone()
        target_uid = stu_user[0] if stu_user else None
        conn.commit()
    except Exception as e:
        conn.rollback()
        return False, f"Failed to record violation: {e}"
    finally:
        conn.close()

    # Notify student outside active transaction
    if target_uid:
        try:
            create_notification(
                user_id=target_uid,
                title=f"Hostel Rule Violation Notice (#{v_id})",
                message=f"A violation ({violation_type}) with fine ₹{fine_amount:,.0f} has been recorded by Warden: {description}",
                category="Discipline",
                priority="High",
                actor=actor
            )
        except Exception:
            pass

    return True, f"Violation #{v_id} logged for {s_name} ({student_code}) with fine ₹{fine_amount:,.0f}."

def resolve_hostel_violation(violation_id: int, paid_status: str = "Paid", actor=None) -> tuple[bool, str]:
    """Mark a violation fine as settled and closed."""
    require_role(actor, "admin", "owner", "accountant")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE hostel_violations SET paid_status = ?, status = 'Resolved' WHERE id = ?;",
            (paid_status, violation_id)
        )
        conn.commit()
        return True, f"Violation #{violation_id} marked as {paid_status} and Resolved."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to resolve violation: {e}"
    finally:
        conn.close()

def trigger_emergency_broadcast(incident_type: str, location: str, description: str, severity: str = "High", actor=None) -> tuple[bool, str]:
    """Broadcast real-time emergency alert across campus security and administration."""
    require_role(actor, "admin", "owner", "guard")
    conn = get_connection()
    key_user_ids = []
    try:
        cur = conn.cursor()
        guard_id = actor.get("id") if actor else None
        guard_name = actor.get("full_name") or actor.get("username") or "Security / Admin"

        # 1. Log in security_incidents
        cur.execute(
            """
            INSERT INTO security_incidents (incident_type, description, severity, guard_id, guard_name, status)
            VALUES (?, ?, ?, ?, ?, 'Open');
            """,
            (f"EMERGENCY: {incident_type}", f"[{location}] {description}", severity, guard_id, guard_name)
        )

        key_users = cur.execute("SELECT id FROM users WHERE role IN ('admin', 'owner', 'guard') AND is_active = 1;").fetchall()
        key_user_ids = [u[0] for u in key_users]
        conn.commit()
    except Exception as e:
        conn.rollback()
        return False, f"Failed to broadcast emergency: {e}"
    finally:
        conn.close()

    # 2. Broadcast high-priority notifications outside active transaction
    for u_id in key_user_ids:
        try:
            create_notification(
                user_id=u_id,
                title=f"🚨 CAMPUS EMERGENCY: {incident_type}",
                message=f"Location: {location} | Severity: {severity}. {description}",
                category="Emergency",
                priority="High",
                actor=actor
            )
        except Exception:
            pass

    return True, f"Emergency incident registered and alert broadcasted to {len(key_user_ids)} emergency personnel."


# ── Common ERP Services: Department Task Management & Document Centre ──

def create_department_task(title: str, description: str, department: str, priority: str = "Medium", due_date: str = None, assigned_to: int = None, actor=None) -> tuple[bool, str]:
    """Create a trackable operational task for any department."""
    require_role(actor, "admin", "owner", "maintenance_supervisor", "housekeeping_manager", "hr_manager", "inventory_manager", "mess", "receptionist", "guard")
    conn = get_connection()
    try:
        cur = conn.cursor()
        creator_id = actor.get("id") if actor else None
        if not due_date:
            due_date = (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d")

        cur.execute(
            """
            INSERT INTO department_tasks (title, description, department, priority, due_date, status, assigned_to, created_by)
            VALUES (?, ?, ?, ?, ?, 'Pending', ?, ?);
            """,
            (title.strip(), description.strip(), department.strip(), priority.strip(), due_date, assigned_to, creator_id)
        )
        task_id = cur.lastrowid
        conn.commit()
        return True, f"Department task #{task_id} assigned to {department}."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to create task: {e}"
    finally:
        conn.close()

def get_department_tasks(department: str = None, status: str = None, actor=None) -> list[dict]:
    """Retrieve active and completed department tasks."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        sql = "SELECT id, title, description, department, priority, due_date, status, assigned_to, created_at FROM department_tasks WHERE 1=1"
        params = []
        if department:
            sql += " AND department = ?"
            params.append(department)
        if status:
            sql += " AND status = ?"
            params.append(status)
        sql += " ORDER BY id DESC LIMIT 50;"

        rows = cur.execute(sql, params).fetchall()
        return [
            {
                "id": r[0],
                "title": r[1],
                "description": r[2] or "—",
                "department": r[3],
                "priority": r[4],
                "due_date": r[5] or "Open",
                "status": r[6],
                "assigned_to": r[7],
                "created_at": str(r[8])[:16] if r[8] else "—",
            }
            for r in rows
        ]
    finally:
        conn.close()

def update_department_task_status(task_id: int, new_status: str, actor=None) -> tuple[bool, str]:
    """Update task completion status."""
    require_role(actor, "admin", "owner", "maintenance_supervisor", "housekeeping_manager", "hr_manager", "inventory_manager", "mess", "receptionist", "guard")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE department_tasks SET status = ? WHERE id = ?;", (new_status, task_id))
        conn.commit()
        return True, f"Task #{task_id} updated to '{new_status}'."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update task: {e}"
    finally:
        conn.close()

def upload_erp_document(title: str, category: str, department: str, file_path: str = "", actor=None) -> tuple[bool, str]:
    """Register and store institutional compliance document in Document Centre."""
    require_role(actor, "admin", "owner", "hr_manager", "accountant", "receptionist")
    conn = get_connection()
    try:
        cur = conn.cursor()
        user_id = actor.get("id") if actor else None
        cur.execute(
            """
            INSERT INTO erp_documents (title, category, department, file_path, uploaded_by)
            VALUES (?, ?, ?, ?, ?);
            """,
            (title.strip(), category.strip(), department.strip(), file_path.strip(), user_id)
        )
        doc_id = cur.lastrowid
        conn.commit()
        return True, f"Document #{doc_id} ('{title}') catalogued under {department}."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to upload document: {e}"
    finally:
        conn.close()

def get_erp_documents(department: str = None, category: str = None, actor=None) -> list[dict]:
    """Retrieve document catalogue from central repository."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        sql = "SELECT id, title, category, department, file_path, uploaded_by, created_at FROM erp_documents WHERE 1=1"
        params = []
        if department:
            sql += " AND department = ?"
            params.append(department)
        if category:
            sql += " AND category = ?"
            params.append(category)
        sql += " ORDER BY id DESC LIMIT 50;"

        rows = cur.execute(sql, params).fetchall()
        return [
            {
                "id": r[0],
                "title": r[1],
                "category": r[2],
                "department": r[3],
                "file_path": r[4] or "document_store/archive.pdf",
                "uploaded_at": str(r[6])[:16] if r[6] else "—",
            }
            for r in rows
        ]
    finally:
        conn.close()


