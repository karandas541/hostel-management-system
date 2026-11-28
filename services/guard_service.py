"""Security Guard & Gatepost Operations Service.
Powers the Main Gate Security Desk, biometric & manual gatepass tracking,
real-time campus perimeter telemetry, visitor logging, and curfew alerts.
"""

from datetime import datetime
import sqlite3
import re
from database import get_connection
from utils.authorization import require_role
from services.attendance_service import mark_entry, mark_exit


def get_guard_dashboard_stats(actor=None) -> dict:
    """Retrieve live security metrics for the main gate checkpost."""
    require_role(actor, "admin", "owner", "guard")
    conn = get_connection()
    try:
        # Total active students
        total_students = conn.execute(
            "SELECT COUNT(*) FROM students WHERE status = 'Active'"
        ).fetchone()[0]

        # Students on home leave
        on_leave = conn.execute(
            "SELECT COUNT(*) FROM student_leaves WHERE status = 'On Leave'"
        ).fetchone()[0]

        # Students currently outside on daily outpass (latest record today has exit > entry or entry is null)
        # We query today's attendance table:
        outside_students = conn.execute(
            """
            SELECT COUNT(DISTINCT a.student_id)
            FROM attendance a
            INNER JOIN (
                SELECT student_id, MAX(id) as max_id
                FROM attendance
                WHERE attendance_date = DATE('now')
                GROUP BY student_id
            ) latest ON a.id = latest.max_id
            WHERE a.exit_time IS NOT NULL 
              AND (a.entry_time IS NULL OR strftime('%s', a.exit_time) > strftime('%s', a.entry_time))
            """
        ).fetchone()[0]

        # Inside campus = total students - on_leave - outside_students
        inside_students = max(0, total_students - on_leave - outside_students)

        # Today's total gate movement logs
        gate_movements = conn.execute(
            "SELECT COUNT(*) FROM attendance WHERE attendance_date = DATE('now')"
        ).fetchone()[0]

        # Active visitors currently inside campus
        active_visitors = conn.execute(
            "SELECT COUNT(*) FROM visitor_logs WHERE status = 'Inside Campus'"
        ).fetchone()[0]

        # Check Night Curfew status (Curfew: 9:00 PM to 6:00 AM)
        now_hour = datetime.now().hour
        is_curfew = (now_hour >= 21 or now_hour < 6)

        return {
            "total_students": total_students,
            "inside_students": inside_students,
            "outside_students": outside_students,
            "on_leave": on_leave,
            "gate_movements": gate_movements,
            "active_visitors": active_visitors,
            "is_curfew": is_curfew,
            "curfew_alert_count": outside_students if is_curfew else 0,
            "curfew_time_str": "9:00 PM - 6:00 AM",
        }
    finally:
        conn.close()


def get_students_currently_outside(actor=None) -> list[dict]:
    """Retrieve all students currently outside the campus on gatepass."""
    require_role(actor, "admin", "owner", "guard")
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT 
                s.id,
                s.student_id,
                s.name,
                s.room_number,
                s.phone,
                a.exit_time,
                a.remarks,
                s.parent_phone
            FROM attendance a
            INNER JOIN (
                SELECT student_id, MAX(id) as max_id
                FROM attendance
                WHERE attendance_date = DATE('now')
                GROUP BY student_id
            ) latest ON a.id = latest.max_id
            JOIN students s ON a.student_id = s.id
            WHERE a.exit_time IS NOT NULL 
              AND (a.entry_time IS NULL OR strftime('%s', a.exit_time) > strftime('%s', a.entry_time))
            ORDER BY a.exit_time DESC
            """
        ).fetchall()

        now = datetime.now()
        result = []
        for r in rows:
            sid_db, stu_code, stu_name, room_no, phone, exit_ts, remarks, p_phone = r
            duration_str = "—"
            if exit_ts:
                try:
                    dt_exit = datetime.strptime(str(exit_ts)[:19], "%Y-%m-%d %H:%M:%S")
                    diff_mins = max(0, int((now - dt_exit).total_seconds() / 60))
                    if diff_mins < 60:
                        duration_str = f"{diff_mins}m ago"
                    else:
                        duration_str = f"{diff_mins // 60}h {diff_mins % 60}m ago"
                except Exception:
                    duration_str = str(exit_ts)[11:16]

            result.append({
                "db_id": sid_db,
                "student_id": stu_code,
                "name": stu_name,
                "room_number": room_no or "—",
                "phone": phone or "—",
                "parent_phone": p_phone or "—",
                "exit_time": str(exit_ts)[11:16] if exit_ts else "—",
                "duration": duration_str,
                "remarks": remarks or "General Outpass",
            })
        return result
    finally:
        conn.close()


def get_all_students_for_gate_lookup(actor=None) -> list[dict]:
    """Return all active students with current whereabouts status for quick scanning."""
    require_role(actor, "admin", "owner", "guard")
    conn = get_connection()
    try:
        # Get active on-leave students
        leave_rows = conn.execute(
            "SELECT student_id FROM student_leaves WHERE status = 'On Leave'"
        ).fetchall()
        on_leave_ids = {r[0] for r in leave_rows}

        # Get outside attendance students
        outside_rows = conn.execute(
            """
            SELECT a.student_id
            FROM attendance a
            INNER JOIN (
                SELECT student_id, MAX(id) as max_id
                FROM attendance
                WHERE attendance_date = DATE('now')
                GROUP BY student_id
            ) latest ON a.id = latest.max_id
            WHERE a.exit_time IS NOT NULL 
              AND (a.entry_time IS NULL OR strftime('%s', a.exit_time) > strftime('%s', a.entry_time))
            """
        ).fetchall()
        outside_ids = {r[0] for r in outside_rows}

        students = conn.execute(
            "SELECT id, student_id, name, room_number, bed_number, phone FROM students WHERE status = 'Active' ORDER BY name ASC"
        ).fetchall()

        result = []
        for s in students:
            db_id, code, name, room, bed, phone = s
            if db_id in on_leave_ids:
                status = "On Leave"
                status_color = "blue"
            elif db_id in outside_ids:
                status = "Outside"
                status_color = "amber"
            else:
                status = "In Campus"
                status_color = "green"

            result.append({
                "db_id": db_id,
                "student_id": code,
                "name": name,
                "room": room or "—",
                "bed": bed or "—",
                "phone": phone or "—",
                "status": status,
                "status_color": status_color,
            })
        return result
    finally:
        conn.close()


def record_student_gate_movement(student_code: str, action: str, remarks: str = None, actor: dict = None) -> tuple[bool, str]:
    """Execute Entry or Exit for student at the security gatepost."""
    action_lower = (action or "").strip().lower()
    if "entry" in action_lower or "in" in action_lower:
        return mark_entry(student_code, actor=actor, remarks=remarks or "Gate 1 Entry")
    elif "exit" in action_lower or "out" in action_lower:
        return mark_exit(student_code, actor=actor, remarks=remarks or "Gate 1 Outpass")
    return False, f"Unknown action '{action}'"


def get_visitor_logs(actor=None, status_filter: str = "All") -> list[dict]:
    """Retrieve visitor logs from the security checkpost."""
    require_role(actor, "admin", "owner", "guard")
    conn = get_connection()
    try:
        query = """
            SELECT id, visitor_name, visitor_phone, purpose, student_code,
                   vehicle_number, entry_time, exit_time, id_proof_type,
                   gate_number, status, remarks
            FROM visitor_logs
        """
        params = []
        if status_filter and status_filter != "All":
            query += " WHERE status = ?"
            params.append(status_filter.strip())
        query += " ORDER BY id DESC"

        rows = conn.execute(query, tuple(params)).fetchall()
        result = []
        for r in rows:
            entry_ts = str(r[6])[:16] if r[6] else "—"
            exit_ts = str(r[7])[:16] if r[7] else "—"
            result.append({
                "id": r[0],
                "visitor_name": r[1],
                "visitor_phone": r[2] or "—",
                "purpose": r[3],
                "student_code": r[4] or "General",
                "vehicle_number": r[5] or "None",
                "entry_time": entry_ts,
                "exit_time": exit_ts,
                "id_proof": r[8] or "ID",
                "gate_number": r[9] or "Main Gate",
                "status": r[10] or "Inside Campus",
                "remarks": r[11] or "—",
            })
        return result
    finally:
        conn.close()


def record_visitor_entry(
    visitor_name: str,
    visitor_phone: str,
    purpose: str,
    student_code: str = None,
    vehicle_number: str = None,
    id_proof_type: str = "Aadhaar / ID",
    remarks: str = None,
    actor: dict = None,
) -> tuple[bool, str]:
    """Log a new visitor entering the hostel campus."""
    require_role(actor, "admin", "owner", "guard")
    v_name = (visitor_name or "").strip()
    if not v_name:
        return False, "Visitor name is required."
    v_purpose = (purpose or "").strip()
    if not v_purpose:
        return False, "Visiting purpose is required."

    conn = get_connection()
    try:
        stu_id = None
        s_code = (student_code or "").strip().upper() or None
        if s_code:
            row = conn.execute("SELECT id FROM students WHERE student_id = ?", (s_code,)).fetchone()
            if row:
                stu_id = row[0]

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        guard_id = actor.get("id") if actor else None

        conn.execute(
            """
            INSERT INTO visitor_logs (
                visitor_name, visitor_phone, purpose, student_id, student_code,
                vehicle_number, entry_time, id_proof_type, guard_id, status, remarks
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Inside Campus', ?)
            """,
            (
                v_name,
                (visitor_phone or "").strip() or None,
                v_purpose,
                stu_id,
                s_code,
                (vehicle_number or "").strip().upper() or None,
                now_str,
                id_proof_type or "Aadhaar / ID",
                guard_id,
                (remarks or "").strip() or None,
            )
        )
        conn.commit()
        # Phase 9 ERP Workflow: Visitor Arrival Alert to Student & Parent
        try:
            if s_code:
                from services.erp_integration_service import workflow_on_visitor_checked_in
                workflow_on_visitor_checked_in(
                    visitor_name=v_name,
                    student_code=s_code,
                    purpose=v_purpose,
                    actor=actor
                )
        except Exception:
            pass
        return True, f"Visitor pass issued for {v_name}."
    except sqlite3.Error as e:
        conn.rollback()
        return False, f"Failed to record visitor: {e}"
    finally:
        conn.close()


def mark_visitor_exit(visitor_id: int, actor=None) -> tuple[bool, str]:
    """Mark visitor exit from the campus checkpost."""
    require_role(actor, "admin", "owner", "guard")
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    try:
        cursor = conn.execute(
            "UPDATE visitor_logs SET exit_time = ?, status = 'Exited' WHERE id = ? AND status = 'Inside Campus'",
            (now_str, visitor_id)
        )
        if cursor.rowcount == 0:
            return False, "Visitor is already marked exited or not found."
        conn.commit()
        return True, "Visitor exit recorded successfully."
    except sqlite3.Error as e:
        conn.rollback()
        return False, f"Failed to record exit: {e}"
    finally:
        conn.close()


def get_security_incidents(actor=None) -> list[dict]:
    """Fetch security incidents and late curfew telemetry."""
    require_role(actor, "admin", "owner", "guard")
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT id, incident_type, description, student_code, severity, guard_name, created_at, status, resolution_notes
            FROM security_incidents
            ORDER BY id DESC
        """).fetchall()
        result = []
        for r in rows:
            result.append({
                "id": r[0],
                "incident_type": r[1],
                "description": r[2],
                "student_code": r[3] or "Perimeter",
                "severity": r[4] or "Medium",
                "guard_name": r[5] or "Security Officer",
                "created_at": str(r[6])[:16] if r[6] else "—",
                "status": r[7] or "Open",
                "resolution": r[8] or "Pending Review",
            })
        return result
    finally:
        conn.close()


def record_security_incident(incident_type: str, description: str, student_code: str = None, severity: str = "Medium", actor=None) -> tuple[bool, str]:
    """Record an official security incident or late curfew violation."""
    require_role(actor, "admin", "owner", "guard")
    itype = (incident_type or "").strip()
    if not itype:
        return False, "Incident type is required."
    desc = (description or "").strip()
    if not desc:
        return False, "Incident description is required."

    s_code = (student_code or "").strip().upper() or None
    sev = (severity or "Medium").strip().capitalize()
    g_id = actor.get("id") if actor else None
    g_name = actor.get("full_name") or actor.get("username") or "Security Post"

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO security_incidents (incident_type, description, student_code, severity, guard_id, guard_name, status, resolution_notes)
            VALUES (?, ?, ?, ?, ?, ?, 'Open', 'Recorded at Main Gate Checkpost')
        """, (itype, desc, s_code, sev, g_id, g_name))

        inc_id = cur.lastrowid
        conn.commit()

        # If high/urgent severity, notify warden
        if sev in ("High", "Urgent"):
            try:
                from services.notification_service import create_announcement
                create_announcement(
                    title=f"🚨 SECURITY INCIDENT #{inc_id} ({sev})",
                    message=f"Guard {g_name} logged incident: {itype}. {desc}. Student Involved: {s_code or 'N/A'}.",
                    actor={"role": "admin", "username": "system", "id": 1, "session_token": "system"},
                )
            except Exception:
                pass

        return True, f"Security incident #{inc_id} logged and reported to Warden."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to log incident: {e}"
    finally:
        conn.close()


def get_guard_shift_notes(actor=None) -> list[dict]:
    """Retrieve checkpost shift handover log notes."""
    require_role(actor, "admin", "owner", "guard")
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT id, guard_name, shift_name, note_text, created_at
            FROM shift_handover_notes
            ORDER BY id DESC
            LIMIT 15
        """).fetchall()
        result = []
        for r in rows:
            result.append({
                "id": r[0],
                "guard_name": r[1] or "Duty Officer",
                "shift": r[2] or "General Shift",
                "note": r[3],
                "created_at": str(r[4])[:16] if r[4] else "—",
            })
        return result
    finally:
        conn.close()


def save_guard_shift_note(note_text: str, actor=None) -> tuple[bool, str]:
    """Save a checkpost shift handover briefing note for the incoming guard."""
    require_role(actor, "admin", "owner", "guard")
    note = (note_text or "").strip()
    if not note:
        return False, "Note content cannot be empty."

    g_id = actor.get("id") if actor else None
    g_name = actor.get("full_name") or actor.get("username") or "Duty Guard"
    shift = actor.get("duty_shift") or "Main Gate Shift"

    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO shift_handover_notes (guard_id, guard_name, shift_name, note_text)
            VALUES (?, ?, ?, ?)
        """, (g_id, g_name, shift, note))
        conn.commit()
        return True, "Shift handover briefing note posted successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to save shift note: {e}"
    finally:
        conn.close()


def get_courier_parcels(actor=None) -> list[dict]:
    """Retrieve all courier parcels deposited at the security gate."""
    require_role(actor, "admin", "owner", "guard", "receptionist")
    conn = get_connection()
    try:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("""
            SELECT id, tracking_number, recipient_student_id, recipient_name,
                   recipient_room, courier_company, arrival_date, collected_at,
                   status, received_by_staff_id, notes
            FROM courier_parcels
            ORDER BY id DESC
        """)
        rows = cur.fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def update_courier_parcel_status(parcel_id: int, status: str, actor=None) -> tuple[bool, str]:
    """Update courier parcel status (e.g. Collected)."""
    require_role(actor, "admin", "owner", "guard", "receptionist")
    conn = get_connection()
    try:
        cur = conn.cursor()
        collected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S") if status.lower() == "collected" else None
        cur.execute("""
            UPDATE courier_parcels
            SET status = ?, collected_at = COALESCE(?, collected_at)
            WHERE id = ?
        """, (status, collected_at, parcel_id))
        conn.commit()
        if cur.rowcount == 0:
            return False, f"Parcel #{parcel_id} not found."
        return True, f"Parcel #{parcel_id} status updated to {status}."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update parcel status: {e}"
    finally:
        conn.close()


def record_quick_delivery(student_code: str, courier_name: str, package_type: str, actor=None) -> tuple[bool, str]:
    """Quick 1-click delivery parcel registration at the security gate."""
    require_role(actor, "admin", "owner", "guard", "receptionist")
    s_code = (student_code or "").strip().upper()
    c_name = (courier_name or "Courier Service").strip()
    p_type = (package_type or "Parcel / Box").strip()

    # Also persist into courier_parcels table for full tracking
    conn = get_connection()
    try:
        stu_row = conn.execute(
            "SELECT id, name, room_number FROM students WHERE UPPER(student_id) = ? OR UPPER(name) LIKE ?",
            (s_code, f"%{s_code}%")
        ).fetchone()
        stu_id = stu_row[0] if stu_row else None
        stu_name = stu_row[1] if stu_row else s_code
        stu_room = str(stu_row[2]) if (stu_row and stu_row[2]) else "Reception"
        import random
        clean_prefix = re.sub(r'[^A-Z]', '', c_name[:4].upper()) or "COURIER"
        trk = f"TRK-{clean_prefix}-{random.randint(1000, 9999)}"
        g_id = actor.get("id") if actor else None
        conn.execute("""
            INSERT INTO courier_parcels (tracking_number, recipient_student_id, recipient_name, recipient_room, courier_company, status, received_by_staff_id, notes)
            VALUES (?, ?, ?, ?, ?, 'Pending', ?, ?)
        """, (trk, stu_id, stu_name, stu_room, c_name, g_id, f"Package Type: {p_type}"))
        conn.commit()
    except Exception as e:
        # Graceful fallback: do not fail visitor entry if courier_parcels insert fails
        pass
    finally:
        conn.close()

    v_phone = "—"
    purpose = f"Delivery Handover ({c_name}: {p_type})"
    remarks = f"Package deposited at Gate Desk. Resident SMS notification sent."

    return record_visitor_entry(
        visitor_name=f"{c_name} Delivery Agent",
        visitor_phone=v_phone,
        purpose=purpose,
        student_code=s_code,
        vehicle_number="Delivery Vehicle",
        id_proof_type="Courier Company ID",
        remarks=remarks,
        actor=actor,
    )


# ── Guard Feature Expansion: QR Verification, Vehicle Management, Late Entry ──

from datetime import datetime

def verify_qr_gate_pass(actor: dict, token: str) -> dict:
    """Verify student QR Gate Pass at security checkpoint."""
    require_role(actor, "guard", "admin", "owner")
    tok = (token or "").strip().upper()
    if not tok:
        return {"valid": False, "message": "Gate pass QR token cannot be empty."}

    conn = get_connection()
    try:
        cur = conn.cursor()
        row = cur.execute(
            """
            SELECT qp.id, qp.token, qp.student_id, qp.pass_type, qp.valid_from, qp.valid_until, qp.status,
                   s.name, s.student_id, s.room_number, s.phone, s.course
            FROM qr_gate_passes qp
            JOIN students s ON s.id = qp.student_id
            WHERE UPPER(qp.token) = ?;
            """,
            (tok,)
        ).fetchone()

        if not row:
            return {"valid": False, "message": f"Token '{tok}' not found in authorization registry."}

        qp_id, tok_val, s_db_id, p_type, v_from, v_until, status, s_name, s_code, r_num, phone, course = row

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if v_until and now_str > v_until:
            cur.execute("UPDATE qr_gate_passes SET status = 'Expired' WHERE id = ?;", (qp_id,))
            conn.commit()
            return {"valid": False, "message": f"Gate pass expired at {v_until}."}

        if status != "Active":
            return {"valid": False, "message": f"Pass is already {status}."}

        guard_id = actor.get("id") if actor else None
        cur.execute(
            "UPDATE qr_gate_passes SET status = 'Used', verified_by_guard = ?, verified_at = CURRENT_TIMESTAMP WHERE id = ?;",
            (guard_id, qp_id)
        )

        # Record movement in attendance
        cur.execute(
            """
            INSERT INTO attendance (student_id, entry_time, exit_time, attendance_date, remarks)
            VALUES (?, NULL, CURRENT_TIMESTAMP, DATE('now', 'localtime'), ?);
            """,
            (s_db_id, f"Verified QR Pass: {tok_val}")
        )
        conn.commit()

        return {
            "valid": True,
            "message": f"Pass Verified! Movement authorized for {s_name} ({s_code}).",
            "student_name": s_name,
            "student_code": s_code,
            "room_number": r_num or "—",
            "course": course or "—",
            "pass_type": p_type,
            "verified_at": now_str,
        }
    except Exception as e:
        conn.rollback()
        return {"valid": False, "message": f"Verification error: {e}"}
    finally:
        conn.close()

def record_vehicle_entry(actor: dict, vehicle_number: str, vehicle_type: str, driver_name: str, driver_phone: str, purpose: str, student_or_visitor: str = "Visitor", gate_number: str = "Gate 1", remarks: str = "") -> tuple[bool, str]:
    """Register incoming motor vehicle at campus security gate."""
    require_role(actor, "guard", "admin", "owner")
    v_num = (vehicle_number or "").strip().upper()
    d_name = (driver_name or "").strip()
    if not v_num or not d_name:
        return False, "Vehicle number and driver name are required."

    guard_id = actor.get("id") if actor else None
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO vehicle_entries (vehicle_number, vehicle_type, driver_name, driver_phone, purpose, student_or_visitor, gate_number, guard_id, remarks)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (v_num, (vehicle_type or "Car").strip(), d_name, (driver_phone or "—").strip(), (purpose or "Campus Transit").strip(), student_or_visitor, gate_number, guard_id, remarks)
        )
        v_id = cur.lastrowid
        conn.commit()
        return True, f"Vehicle entry #{v_id} ({v_num}) recorded at {gate_number}."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to record vehicle entry: {e}"
    finally:
        conn.close()

def record_vehicle_exit(actor: dict, entry_id: int, remarks: str = "") -> tuple[bool, str]:
    """Mark vehicle exit and departure time."""
    require_role(actor, "guard", "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE vehicle_entries
            SET exit_time = CURRENT_TIMESTAMP, remarks = COALESCE(remarks || ' | ', '') || ?
            WHERE id = ? AND exit_time IS NULL;
            """,
            (remarks or "Vehicle exited campus", entry_id)
        )
        conn.commit()
        if cur.rowcount == 0:
            return False, f"Active vehicle entry #{entry_id} not found."
        return True, f"Vehicle #{entry_id} exit timestamp recorded."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to record vehicle exit: {e}"
    finally:
        conn.close()

def get_vehicle_entries(actor: dict, active_only: bool = False) -> list[dict]:
    """Retrieve campus vehicle entry and exit registry."""
    require_role(actor, "guard", "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        sql = "SELECT id, vehicle_number, vehicle_type, driver_name, driver_phone, purpose, student_or_visitor, entry_time, exit_time, gate_number, remarks FROM vehicle_entries"
        if active_only:
            sql += " WHERE exit_time IS NULL"
        sql += " ORDER BY id DESC LIMIT 50;"
        rows = cur.execute(sql).fetchall()
        return [
            {
                "id": r[0],
                "vehicle_number": r[1],
                "vehicle_type": r[2],
                "driver_name": r[3],
                "driver_phone": r[4],
                "purpose": r[5],
                "student_or_visitor": r[6],
                "entry_time": str(r[7])[:16] if r[7] else "—",
                "exit_time": str(r[8])[:16] if r[8] else "Inside Campus",
                "gate_number": r[9] or "Gate 1",
                "remarks": r[10] or "—",
            }
            for r in rows
        ]
    finally:
        conn.close()

def record_student_late_entry(actor: dict, student_code: str, reason: str = "Late Curfew Entry") -> tuple[bool, str]:
    """Flag and log student late entry after night curfew with rule violation tracking."""
    require_role(actor, "guard", "admin", "owner")
    s_code = (student_code or "").strip().upper()
    if not s_code:
        return False, "Student ID is required."

    conn = get_connection()
    try:
        cur = conn.cursor()
        row = cur.execute("SELECT id, name FROM students WHERE UPPER(student_id) = ?;", (s_code,)).fetchone()
        if not row:
            return False, f"Student '{s_code}' not found."

        s_db_id, s_name = row
        guard_id = actor.get("id") if actor else None

        # 1. Log attendance
        cur.execute(
            """
            INSERT INTO attendance (student_id, entry_time, exit_time, attendance_date, remarks)
            VALUES (?, CURRENT_TIMESTAMP, NULL, DATE('now', 'localtime'), ?);
            """,
            (s_db_id, f"Late Curfew Entry: {reason}")
        )

        # 2. Log hostel violation with standard late fine (₹100)
        cur.execute(
            """
            INSERT INTO hostel_violations (student_id, violation_type, description, fine_amount, paid_status, issued_by, status)
            VALUES (?, 'Late Curfew Entry', ?, 100.0, 'Unpaid', ?, 'Open');
            """,
            (s_db_id, f"{reason} recorded by Security Guard at gate desk.", guard_id)
        )
        conn.commit()
        return True, f"Late entry violation and ₹100 fine logged for {s_name} ({s_code})."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to record late entry: {e}"
    finally:
        conn.close()

