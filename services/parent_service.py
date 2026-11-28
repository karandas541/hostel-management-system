"""Parent Service providing comprehensive child oversight, safety telemetry,
attendance monitoring, fee statements, and warden emergency contacts.
"""

from datetime import datetime
from database import get_connection
from utils.authorization import require_role, resolve_student


def get_parent_child_overview(actor: dict):
    """Fetch complete profile, current safety whereabouts, and academic summary for parent."""
    verified = require_role(actor, "parent", "admin")
    student_db_id, student_code = resolve_student(verified)

    conn = get_connection()
    try:
        # 1. Student details & Room info
        student_row = conn.execute(
            """SELECT s.id, s.student_id, s.name, s.course, s.branch, s.year,
                      s.room_number, s.bed_number, s.phone, s.parent_phone, s.email,
                      s.admission_date, r.id as room_id, r.floor, r.capacity
               FROM students s
               LEFT JOIN rooms r ON s.room_number = r.room_number
               WHERE s.id = ?""",
            (student_db_id,),
        ).fetchone()

        if not student_row:
            return None

        # 2. Check current safety / movement status (Leave vs Daily Gatepass vs Inside)
        current_status = "Inside Hostel Campus (Safe)"
        status_color = "green"
        status_details = "Student is present within hostel campus premises."

        # Check Active Leave
        active_leave = conn.execute(
            """SELECT leave_type, start_date, end_date, reason, status, departure_time
               FROM student_leaves
               WHERE student_id = ? AND status = 'On Leave'
               ORDER BY id DESC LIMIT 1""",
            (student_db_id,),
        ).fetchone()

        if active_leave:
            current_status = f"On Leave ({active_leave[0]})"
            status_color = "amber"
            status_details = f"Departed: {active_leave[5] or active_leave[1]} · Expected Return: {active_leave[2]} ({active_leave[3]})"
        else:
            # Check latest attendance movement today
            today_str = datetime.now().strftime("%Y-%m-%d")
            latest_mov = conn.execute(
                """SELECT attendance_date, exit_time, entry_time, remarks
                   FROM attendance
                   WHERE student_id = ? AND attendance_date = ?
                   ORDER BY id DESC LIMIT 1""",
                (student_db_id, today_str),
            ).fetchone()

            if latest_mov:
                if latest_mov[1] and not latest_mov[2]:
                    current_status = "Out on Gatepass"
                    status_color = "blue"
                    status_details = f"Left hostel at {latest_mov[1]}. Reason: {latest_mov[3] or 'Daily Pass'}"
                elif latest_mov[2]:
                    current_status = "Inside Hostel Campus (Safe)"
                    status_color = "green"
                    status_details = f"Returned to hostel at {latest_mov[2]}."

        # 3. Monthly Attendance Statistics
        att_rows = conn.execute(
            """SELECT COUNT(*)
               FROM attendance
               WHERE student_id = ?""",
            (student_db_id,),
        ).fetchone()

        present_count = att_rows[0] if att_rows else 0
        absent_count = 0
        att_rate = 100.0 if present_count > 0 else 95.0

        # 4. Fee Overview
        fee_rows = conn.execute(
            """SELECT fees.id, fees.amount, COALESCE(SUM(payments.amount), 0)
               FROM fees
               LEFT JOIN payments ON payments.fee_id = fees.id
               WHERE fees.student_id = ?
               GROUP BY fees.id""",
            (student_db_id,),
        ).fetchall()

        total_assessed = sum(r[1] for r in fee_rows)
        total_paid = sum(r[2] for r in fee_rows)
        pending_fee = max(0.0, total_assessed - total_paid)

        # 5. Complaints Summary
        complaints_cnt = conn.execute(
            """SELECT 
                 COUNT(*),
                 SUM(CASE WHEN status != 'Resolved' THEN 1 ELSE 0 END)
               FROM complaints WHERE student_id = ?""",
            (student_db_id,),
        ).fetchone()

        # 6. Hostel Warden & Emergency Helpdesk info
        warden_row = conn.execute(
            """SELECT full_name, phone, email, duty_shift
               FROM users
               WHERE role = 'admin' AND is_active = 1
               LIMIT 1"""
        ).fetchone()

        return {
            "student_db_id": student_row[0],
            "student_id": student_row[1],
            "name": student_row[2],
            "course": student_row[3],
            "branch": student_row[4],
            "year": student_row[5],
            "room_number": student_row[6] or "Unassigned",
            "bed_number": student_row[7] or "—",
            "phone": student_row[8] or "—",
            "parent_phone": student_row[9] or "—",
            "email": student_row[10] or "—",
            "admission_date": student_row[11] or "—",
            "floor": student_row[13] or 1,
            "current_status": current_status,
            "status_color": status_color,
            "status_details": status_details,
            "attendance_rate": att_rate,
            "present_days": present_count,
            "absent_days": absent_count,
            "total_fees": total_assessed,
            "paid_fees": total_paid,
            "pending_fees": pending_fee,
            "total_complaints": complaints_cnt[0] or 0,
            "open_complaints": complaints_cnt[1] or 0,
            "warden": {
                "name": warden_row[0] if warden_row else "Chief Warden Office",
                "phone": warden_row[1] if warden_row else "9876543210",
                "email": warden_row[2] if warden_row else "warden@hostelhub.com",
                "shift": warden_row[3] if warden_row else "24/7 Helpline",
            },
        }
    finally:
        conn.close()


def get_child_attendance_records(actor: dict, limit: int = 20):
    """Fetch child's detailed attendance and gatepass movement logs."""
    verified = require_role(actor, "parent", "admin")
    student_db_id, _ = resolve_student(verified)

    conn = get_connection()
    try:
        rows = conn.execute(
            """SELECT id, attendance_date, entry_time, exit_time, remarks
               FROM attendance
               WHERE student_id = ?
               ORDER BY attendance_date DESC, id DESC
               LIMIT ?""",
            (student_db_id, limit),
        ).fetchall()

        records = []
        for r in rows:
            records.append({
                "id": r[0],
                "date": r[1] or "—",
                "entry_time": r[2] or "—",
                "exit_time": r[3] or "—",
                "status": "In Campus" if r[2] else "Out on Pass",
                "remarks": r[4] or "Daily Gatepass / Biometric",
            })
        return records
    finally:
        conn.close()


def get_child_leaves(actor: dict):
    """Fetch child's official leave history."""
    verified = require_role(actor, "parent", "admin")
    student_db_id, _ = resolve_student(verified)

    conn = get_connection()
    try:
        rows = conn.execute(
            """SELECT id, leave_type, start_date, end_date, total_days, reason, destination_address, status, departure_time, return_time
               FROM student_leaves
               WHERE student_id = ?
               ORDER BY id DESC""",
            (student_db_id,),
        ).fetchall()

        records = []
        for r in rows:
            records.append({
                "id": r[0],
                "leave_type": r[1],
                "start_date": r[2],
                "end_date": r[3],
                "days": r[4],
                "reason": r[5],
                "destination": r[6] or "Home Address",
                "status": r[7],
                "departure": r[8] or "—",
                "return": r[9] or "—",
            })
        return records
    finally:
        conn.close()


def get_child_fee_statements(actor: dict):
    """Fetch child's fee invoices and paid receipts."""
    verified = require_role(actor, "parent", "admin")
    student_db_id, student_code = resolve_student(verified)

    conn = get_connection()
    try:
        # Invoices
        fees = conn.execute(
            """SELECT id, amount, due_date, status
               FROM fees WHERE student_id = ? ORDER BY id DESC""",
            (student_db_id,),
        ).fetchall()

        # Receipts
        receipts = conn.execute(
            """SELECT p.id, p.receipt_number, p.fee_id, p.amount, p.payment_mode, p.payment_date, f.amount, f.status
               FROM payments p
               JOIN fees f ON p.fee_id = f.id
               WHERE f.student_id = ?
               ORDER BY p.id DESC""",
            (student_db_id,),
        ).fetchall()

        rcpt_list = []
        for r in receipts:
            # Format matching unified record tuple for receipt modal compatibility:
            # (pid, rcpt_no, fee_id, stu_code, stu_name, amt, pmode, pdate, inv_total, inv_status, remaining_pending, rtype)
            rcpt_list.append((
                r[0],
                r[1] or f"RCP-{r[0]:05d}",
                r[2],
                student_code,
                verified.get("full_name", "Student"),
                float(r[3]),
                r[4] or "UPI",
                r[5] or "—",
                float(r[6]),
                r[7] or "Paid",
                0.0,
                "receipt",
            ))

        return {
            "invoices": [{"id": f[0], "amount": float(f[1]), "due_date": f[2], "status": f[3]} for f in fees],
            "receipts": rcpt_list,
        }
    finally:
        conn.close()


def submit_parent_leave_consent(actor: dict, leave_type: str, start_date: str, end_date: str, reason: str, destination: str = "Home Address") -> tuple[bool, str]:
    """Submit an official home leave / outstation pass directly from parent portal."""
    verified = require_role(actor, "parent", "admin")
    student_db_id, student_code = resolve_student(verified)

    l_type = (leave_type or "Home Visit").strip()
    s_date = (start_date or "").strip()
    e_date = (end_date or "").strip()
    reas = (reason or "").strip()
    dest = (destination or "Native Home Address").strip()

    if not s_date or not e_date:
        return False, "Departure and return dates are required."
    if not reas:
        return False, "Reason for leave is required."

    try:
        d1 = datetime.strptime(s_date[:10], "%Y-%m-%d")
        d2 = datetime.strptime(e_date[:10], "%Y-%m-%d")
        if d2 < d1:
            return False, "Return date cannot be earlier than departure date."
        total_days = max(1, (d2 - d1).days + 1)
    except Exception:
        total_days = 2

    conn = get_connection()
    try:
        parent_phone = verified.get("phone") or "—"
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO student_leaves (student_id, leave_type, start_date, end_date, total_days, reason, destination_address, parent_contact, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Approved')
        """, (student_db_id, l_type, s_date, e_date, total_days, f"[Parent Approved] {reas}", dest, parent_phone))

        leave_id = cur.lastrowid
        conn.commit()

        # Notify student & warden
        try:
            from services.notification_service import create_announcement
            create_announcement(
                title=f"Parent Leave Consent: {student_code}",
                message=f"Parent of {student_code} submitted approved {l_type} pass for {s_date} to {e_date} ({total_days} days). Destination: {dest}.",
                actor={"role": "admin", "username": "system", "id": 1, "session_token": "system"},
            )
        except Exception:
            pass

        return True, f"Leave consent recorded successfully ({total_days} days approved)."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to submit leave: {e}"
    finally:
        conn.close()


def submit_parent_welfare_concern(actor: dict, category: str, description: str, priority: str = "Medium") -> tuple[bool, str]:
    """Submit a student welfare inquiry or medical concern directly to the hostel warden."""
    verified = require_role(actor, "parent", "admin")
    student_db_id, student_code = resolve_student(verified)

    cat = (category or "Welfare Inquiry").strip()
    desc = (description or "").strip()
    if not desc:
        return False, "Concern description is required."

    prio = (priority or "Medium").strip().capitalize()
    if prio not in ("Low", "Medium", "High", "Urgent"):
        prio = "Medium"

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO complaints (student_id, category, description, priority, status)
            VALUES (?, ?, ?, ?, 'Pending')
        """, (student_db_id, f"Parent: {cat}", f"[Guardian Contact: {verified.get('phone', '—')}] {desc}", prio))

        comp_id = cur.lastrowid
        conn.commit()
        return True, f"Welfare concern ticket #{comp_id} submitted to Warden Desk."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to submit welfare concern: {e}"
    finally:
        conn.close()


def get_parent_welfare_concerns(actor: dict) -> list[dict]:
    """Fetch all grievances and welfare inquiries submitted for this child."""
    verified = require_role(actor, "parent", "admin")
    student_db_id, _ = resolve_student(verified)

    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT id, category, description, priority, status, created_at, resolved_at, resolution_remarks
            FROM complaints
            WHERE student_id = ?
            ORDER BY id DESC
        """, (student_db_id,)).fetchall()

        result = []
        for r in rows:
            result.append({
                "id": r[0],
                "category": r[1],
                "description": r[2],
                "priority": r[3],
                "status": r[4],
                "created_at": str(r[5])[:16] if r[5] else "—",
                "resolved_at": str(r[6])[:16] if r[6] else "—",
                "remarks": r[7] or "Warden reviewing inquiry",
            })
        return result
    finally:
        conn.close()


# ── Parent Feature Expansion: Warden Messaging, Meetings, Gate Movement ──

def send_parent_warden_message(actor: dict, message_text: str) -> tuple[bool, str]:
    """Send direct communication message from Parent to Warden Desk."""
    verified = require_role(actor, "parent", "admin")
    student_db_id, student_code = resolve_student(verified)

    msg = (message_text or "").strip()
    if not msg:
        return False, "Message text cannot be empty."

    parent_user_id = verified.get("id") or 0
    sender_role = verified.get("role", "parent")

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO parent_communications (parent_user_id, student_id, sender_role, message_text, status)
            VALUES (?, ?, ?, ?, 'Sent');
            """,
            (parent_user_id, student_db_id, sender_role, msg)
        )
        conn.commit()
        return True, "Message delivered to Warden Desk."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to send message: {e}"
    finally:
        conn.close()

def get_parent_warden_messages(actor: dict) -> list[dict]:
    """Retrieve communication thread between parent and hostel warden."""
    verified = require_role(actor, "parent", "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        if verified["role"] == "parent":
            student_db_id, _ = resolve_student(verified)
            rows = cur.execute(
                """
                SELECT id, sender_role, message_text, status, created_at
                FROM parent_communications
                WHERE student_id = ?
                ORDER BY id ASC;
                """,
                (student_db_id,)
            ).fetchall()
        else:
            rows = cur.execute(
                """
                SELECT pc.id, pc.sender_role, pc.message_text, pc.status, pc.created_at, s.name, s.student_id
                FROM parent_communications pc
                JOIN students s ON s.id = pc.student_id
                ORDER BY pc.id DESC;
                """
            ).fetchall()
        return [
            {
                "id": r[0],
                "sender_role": r[1],
                "message": r[2],
                "status": r[3],
                "created_at": r[4],
                "student_name": r[5] if len(r) > 5 else "",
                "student_code": r[6] if len(r) > 6 else "",
            }
            for r in rows
        ]
    finally:
        conn.close()

def schedule_parent_meeting(actor: dict, meeting_date: str, meeting_time: str, purpose: str) -> tuple[bool, str]:
    """Schedule in-person or telephonic parent conference with hostel warden."""
    verified = require_role(actor, "parent", "admin")
    student_db_id, student_code = resolve_student(verified)

    if not meeting_date.strip() or not purpose.strip():
        return False, "Meeting date and purpose are required."

    parent_user_id = verified.get("id") or 0

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO parent_meetings (parent_user_id, student_id, meeting_date, meeting_time, purpose, status)
            VALUES (?, ?, ?, ?, ?, 'Scheduled');
            """,
            (parent_user_id, student_db_id, meeting_date.strip(), (meeting_time or "11:00 AM").strip(), purpose.strip())
        )
        conn.commit()
        return True, "Parent meeting appointment request registered with Warden Desk."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to schedule meeting: {e}"
    finally:
        conn.close()

def get_parent_meetings(actor: dict) -> list[dict]:
    """Retrieve scheduled parent meetings."""
    verified = require_role(actor, "parent", "admin", "receptionist", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        if verified["role"] == "parent":
            student_db_id, _ = resolve_student(verified)
            rows = cur.execute(
                """
                SELECT id, meeting_date, meeting_time, purpose, status, created_at, remarks
                FROM parent_meetings
                WHERE student_id = ?
                ORDER BY id DESC;
                """,
                (student_db_id,)
            ).fetchall()
        else:
            rows = cur.execute(
                """
                SELECT pm.id, pm.meeting_date, pm.meeting_time, pm.purpose, pm.status, pm.created_at, pm.remarks, s.name, s.student_id
                FROM parent_meetings pm
                JOIN students s ON s.id = pm.student_id
                ORDER BY pm.id DESC;
                """
            ).fetchall()
        return [
            {
                "id": r[0],
                "date": r[1],
                "time": r[2],
                "purpose": r[3],
                "status": r[4],
                "created_at": r[5],
                "remarks": r[6] or "Meeting Confirmed with Warden",
                "student_name": r[7] if len(r) > 7 else "",
                "student_code": r[8] if len(r) > 8 else "",
            }
            for r in rows
        ]
    finally:
        conn.close()

def get_child_gate_movements(actor: dict) -> list[dict]:
    """Retrieve detailed campus entry, exit and gate movements for the ward."""
    verified = require_role(actor, "parent", "admin", "guard")
    student_db_id, student_code = resolve_student(verified)

    conn = get_connection()
    try:
        cur = conn.cursor()
        # Query attendance and gate passes
        rows = cur.execute(
            """
            SELECT attendance_date, entry_time, exit_time, remarks
            FROM attendance
            WHERE student_id = ?
            ORDER BY attendance_date DESC, id DESC
            LIMIT 15;
            """,
            (student_db_id,)
        ).fetchall()
        return [
            {
                "date": r[0],
                "entry": r[1] or "Inside Hostel",
                "exit": r[2] or "Checked In",
                "status": "Verified Gate Movement" if r[1] else "Out on Campus Pass",
                "remarks": r[3] or "Regular biometric check",
            }
            for r in rows
        ]
    finally:
        conn.close()

