"""
Refactor erp_integration_service.py to commit and close DB connections
BEFORE calling secondary services like create_notification or log_audit_event,
preventing SQLite lock contention and deadlocks.
"""

import os

filepath = os.path.join("services", "erp_integration_service.py")
with open(filepath, "r", encoding="utf-8") as f:
    code = f.read()

# Let's inspect process_approval replacement
old_process_approval = '''def process_approval(approval_type: str, item_id: int, decision: str, remarks: str = "", actor=None):
    """
    Process an approval decision (Approved / Rejected) with transactional audit trail
    and role-based notifications.
    """
    _ensure_erp_tables()
    user = load_actor(actor)
    user_id = user["id"]
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    normalized_decision = "Approved" if decision.lower() in ("approve", "approved") else "Rejected"

    conn = get_connection()
    try:
        cur = conn.cursor()

        if approval_type == "purchase_order":
            po_status = "Issued" if normalized_decision == "Approved" else "Cancelled"
            cur.execute("UPDATE purchase_orders SET status = ? WHERE id = ?", (po_status, item_id))
            cur.execute("SELECT po_number, created_by_user_id, total_amount FROM purchase_orders WHERE id = ?", (item_id,))
            row = cur.fetchone()
            if row:
                po_num, creator_id, amount = row[0], row[1], row[2]
                if creator_id:
                    create_notification(
                        user_id=creator_id,
                        title=f"Purchase Order {po_num} {normalized_decision}",
                        message=f"Your Purchase Order {po_num} for ₹{float(amount):,.2f} has been {normalized_decision} (Status: {po_status}). Remarks: {remarks}",
                        category="Inventory",
                        priority="High",
                        actor=actor
                    )

        elif approval_type == "staff_leave":
            cur.execute("UPDATE staff_leaves SET status = ?, approved_by_id = ? WHERE id = ?", (normalized_decision, user_id, item_id))
            cur.execute("SELECT staff_id, leave_type FROM staff_leaves WHERE id = ?", (item_id,))
            row = cur.fetchone()
            if row:
                staff_uid, ltype = row[0], row[1]
                create_notification(
                    user_id=staff_uid,
                    title=f"Staff Leave Request {normalized_decision}",
                    message=f"Your {ltype} leave application has been {normalized_decision}. Remarks: {remarks}",
                    category="HR",
                    priority="Normal",
                    actor=actor
                )

        elif approval_type == "facility_maintenance":
            new_status = "In Progress" if normalized_decision == "Approved" else "Rejected"
            cur.execute("UPDATE facility_maintenance SET status = ? WHERE id = ?", (new_status, item_id))

        elif approval_type == "student_leave":
            cur.execute("UPDATE student_leaves SET status = ?, approved_by = ? WHERE id = ?", (normalized_decision, user_id, item_id))
            cur.execute("SELECT student_id, leave_type FROM student_leaves WHERE id = ?", (item_id,))
            row = cur.fetchone()
            if row:
                stu_id, ltype = row[0], row[1]
                cur.execute("SELECT id FROM users WHERE student_id = ?", (stu_id,))
                u_row = cur.fetchone()
                if u_row:
                    create_notification(
                        user_id=u_row[0],
                        title=f"Leave Application {normalized_decision}",
                        message=f"Your {ltype} gate leave request has been {normalized_decision}. Pass can now be scanned at the security gate.",
                        category="Leave",
                        priority="High",
                        actor=actor
                    )

        # Log into approval history
        cur.execute("""
            INSERT INTO approval_history (approval_type, item_id, requested_by_user_id, reviewed_by_user_id, decision, remarks, created_at, reviewed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (approval_type, item_id, None, user_id, normalized_decision, remarks, now_str, now_str))

        # Log audit trail
        log_audit_event(
            actor=actor,
            action=f"APPROVAL_{normalized_decision.upper()}",
            module="Approvals",
            record_id=item_id,
            details=f"Type: {approval_type} | Decision: {normalized_decision} | Remarks: {remarks}"
        )

        conn.commit()
        return True, f"Successfully {normalized_decision.lower()} {approval_type.replace('_', ' ')}."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()'''

new_process_approval = '''def process_approval(approval_type: str, item_id: int, decision: str, remarks: str = "", actor=None):
    """
    Process an approval decision (Approved / Rejected) with transactional audit trail
    and role-based notifications. Commits DB transaction before dispatching notifications.
    """
    _ensure_erp_tables()
    user = load_actor(actor)
    user_id = user["id"]
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    normalized_decision = "Approved" if decision.lower() in ("approve", "approved") else "Rejected"

    notifications_to_send = []

    conn = get_connection()
    try:
        cur = conn.cursor()

        if approval_type == "purchase_order":
            po_status = "Issued" if normalized_decision == "Approved" else "Cancelled"
            cur.execute("UPDATE purchase_orders SET status = ? WHERE id = ?", (po_status, item_id))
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
            new_status = "In Progress" if normalized_decision == "Approved" else "Rejected"
            cur.execute("UPDATE facility_maintenance SET status = ? WHERE id = ?", (new_status, item_id))

        elif approval_type == "student_leave":
            cur.execute("UPDATE student_leaves SET status = ?, approved_by = ? WHERE id = ?", (normalized_decision, user_id, item_id))
            cur.execute("SELECT student_id, leave_type FROM student_leaves WHERE id = ?", (item_id,))
            row = cur.fetchone()
            if row:
                stu_id, ltype = row[0], row[1]
                cur.execute("SELECT id FROM users WHERE student_id = ?", (stu_id,))
                u_row = cur.fetchone()
                if u_row:
                    notifications_to_send.append((
                        u_row[0],
                        f"Leave Application {normalized_decision}",
                        f"Your {ltype} gate leave request has been {normalized_decision}. Pass can now be scanned at the security gate.",
                        "Leave",
                        "High"
                    ))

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

    return True, f"Successfully {normalized_decision.lower()} {approval_type.replace('_', ' ')}."'''

code = code.replace("\r\n", "\n")
old_process_approval = old_process_approval.replace("\r\n", "\n")
new_process_approval = new_process_approval.replace("\r\n", "\n")

if old_process_approval in code:
    code = code.replace(old_process_approval, new_process_approval, 1)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(code)
    print("process_approval refactored successfully!")
else:
    print("old_process_approval not found!")
