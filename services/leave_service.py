"""Service for managing student multi-day leaves and home outpasses."""

from datetime import datetime
from database import get_connection
from utils.authorization import require_role, resolve_student_target
from utils.validators import validate_student_id


def apply_leave(
    student_id: str,
    leave_type: str,
    start_date: str,
    end_date: str,
    reason: str,
    destination_address: str = None,
    parent_contact: str = None,
    actor: dict = None,
):
    """
    Apply for a multi-day home leave or outstation leave.
    Students can apply for themselves; Admins/Wardens can apply on behalf of any student.
    """
    student_id = validate_student_id(student_id)
    student_db_id, _ = resolve_student_target(actor, student_id)

    if not leave_type or not leave_type.strip():
        leave_type = "Home Visit"

    reason_clean = (reason or "").strip()
    if not reason_clean:
        return False, "Reason for leave is required."

    if not start_date or not end_date:
        return False, "Start date and end date are required."

    try:
        dt_start = datetime.strptime(start_date.strip()[:10], "%Y-%m-%d")
        dt_end = datetime.strptime(end_date.strip()[:10], "%Y-%m-%d")
        if dt_end < dt_start:
            return False, "Return date cannot be earlier than departure start date."
        total_days = max(1, (dt_end - dt_start).days + 1)
    except Exception:
        total_days = 1

    # Auto-approve if created by admin or warden, else Pending for warden review
    initial_status = "Approved" if actor and actor.get("role") in ("admin", "owner", "warden") else "Pending"
    approved_by = actor.get("id") if initial_status == "Approved" and actor else None

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO student_leaves (
                student_id, leave_type, start_date, end_date, total_days,
                reason, destination_address, parent_contact, status, approved_by
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                student_db_id,
                leave_type.strip(),
                start_date.strip()[:10],
                end_date.strip()[:10],
                total_days,
                reason_clean,
                (destination_address or "").strip() or None,
                (parent_contact or "").strip() or None,
                initial_status,
                approved_by,
            ),
        )
        conn.commit()
        try:
            from services.notification_service import notify_student_record
            notify_student_record(
                student_db_id,
                title="Home Leave Applied",
                message=f"Leave application ({start_date.strip()[:10]} to {end_date.strip()[:10]}, {total_days} days) submitted. Reason: {reason_clean}.",
                actor=actor,
                parent_title="Home Leave Request Submitted",
                parent_message=f"Your child applied for {total_days} days home leave ({start_date.strip()[:10]} to {end_date.strip()[:10]}). Reason: {reason_clean}. Destination: {destination_address or 'Home'}.",
            )
        except Exception:
            pass
        return True, "Leave request submitted successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to submit leave: {e}"
    finally:
        conn.close()


def get_all_leaves(actor: dict = None, status_filter: str = "All", student_code: str = None) -> list:
    """
    Retrieve leaves.
    Students and Parents see only their own linked student's leaves.
    Admins / Owners / Wardens / Guards / Receptionists see operational leaves.
    """
    verified = require_role(actor, "admin", "owner", "guard", "receptionist", "student", "parent")
    conn = get_connection()
    cursor = conn.cursor()
    try:
        query = """
            SELECT 
                l.id,
                s.student_id,
                s.name,
                l.leave_type,
                l.start_date,
                l.end_date,
                l.total_days,
                l.reason,
                l.destination_address,
                l.parent_contact,
                l.status,
                l.departure_time,
                l.return_time,
                l.created_at,
                s.room_number,
                s.phone
            FROM student_leaves l
            JOIN students s ON l.student_id = s.id
            WHERE 1=1
        """
        params = []

        if verified.get("role") in ("student", "parent"):
            query += " AND s.student_id = ?"
            params.append(verified.get("student_id") or verified.get("username"))
        elif student_code:
            query += " AND s.student_id = ?"
            params.append(student_code.strip())

        if status_filter and status_filter != "All":
            query += " AND l.status = ?"
            params.append(status_filter.strip())

        query += " ORDER BY l.id DESC"
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        return rows
    finally:
        conn.close()


def update_leave_status(leave_id: int, new_status: str, actor: dict = None) -> tuple[bool, str]:
    """
    Update leave status: 'Approved', 'Rejected', 'On Leave', 'Returned'.
    Only Admins or Owners can approve/reject; Guard can mark On Leave/Returned.
    """
    if new_status in ("Approved", "Rejected"):
        require_role(actor, "admin", "owner")
    else:
        require_role(actor, "admin", "owner", "guard")

    valid_statuses = ("Pending", "Approved", "Rejected", "On Leave", "Returned")
    if new_status not in valid_statuses:
        return False, f"Invalid status '{new_status}'."

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT student_id, status, start_date, end_date FROM student_leaves WHERE id = ?", (leave_id,))
        record = cursor.fetchone()
        if not record:
            return False, "Leave record not found."

        stu_db_id = record[0]
        s_date = record[2]
        e_date = record[3]

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if new_status == "Approved":
            cursor.execute(
                "UPDATE student_leaves SET status = ?, approved_by = ? WHERE id = ?",
                (new_status, actor.get("id") if actor else None, leave_id),
            )
        elif new_status == "On Leave":
            cursor.execute(
                "UPDATE student_leaves SET status = ?, departure_time = COALESCE(departure_time, ?) WHERE id = ?",
                (new_status, now_str, leave_id),
            )
        elif new_status == "Returned":
            cursor.execute(
                "UPDATE student_leaves SET status = ?, return_time = ? WHERE id = ?",
                (new_status, now_str, leave_id),
            )
        else:
            cursor.execute("UPDATE student_leaves SET status = ? WHERE id = ?", (new_status, leave_id))

        conn.commit()
        try:
            from services.notification_service import notify_student_record
            notify_student_record(
                stu_db_id,
                title=f"Leave Status: {new_status}",
                message=f"Your leave request ({s_date} to {e_date}) has been updated to '{new_status}'.",
                actor=actor,
                parent_title=f"Child Home Leave: {new_status}",
                parent_message=f"Leave update for your child ({s_date} to {e_date}): Status is now '{new_status}'.",
            )
        except Exception:
            pass
        return True, f"Leave status updated to '{new_status}'."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update leave: {e}"
    finally:
        conn.close()


def delete_leave(leave_id: int, actor: dict = None) -> tuple[bool, str]:
    """Delete a leave record. Admin/Owner only."""
    require_role(actor, "admin", "owner")

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM student_leaves WHERE id = ?", (leave_id,))
        if cursor.rowcount == 0:
            return False, "Leave record not found."
        conn.commit()
        return True, "Leave record deleted successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to delete leave: {e}"
    finally:
        conn.close()


def get_leave_statistics(actor: dict = None) -> dict:
    """Return counts of total, active on-leave, pending approvals, and returned leaves."""
    verified = require_role(actor, "admin", "owner", "guard", "receptionist", "student", "parent")
    conn = get_connection()
    cursor = conn.cursor()
    try:
        stu_clause = ""
        params = []
        if verified.get("role") in ("student", "parent"):
            stu_clause = " WHERE student_id = (SELECT id FROM students WHERE student_id = ?)"
            params.append(verified.get("student_id") or verified.get("username"))

        cursor.execute(f"SELECT COUNT(*) FROM student_leaves{stu_clause}", tuple(params))
        total = cursor.fetchone()[0]

        cursor.execute(f"SELECT COUNT(*) FROM student_leaves{stu_clause}{' AND' if stu_clause else ' WHERE'} status = 'On Leave'", tuple(params))
        on_leave = cursor.fetchone()[0]

        cursor.execute(f"SELECT COUNT(*) FROM student_leaves{stu_clause}{' AND' if stu_clause else ' WHERE'} status = 'Pending'", tuple(params))
        pending = cursor.fetchone()[0]

        cursor.execute(f"SELECT COUNT(*) FROM student_leaves{stu_clause}{' AND' if stu_clause else ' WHERE'} status = 'Returned'", tuple(params))
        returned = cursor.fetchone()[0]

        return {
            "total_leaves": total,
            "on_leave": on_leave,
            "pending_approvals": pending,
            "returned": returned,
        }
    finally:
        conn.close()
