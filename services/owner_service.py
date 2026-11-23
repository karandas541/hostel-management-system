"""
Domain Service for Hostel Owner / Main Admin Operations.
Provides financial profit/loss analytics, operational expense management,
warden staff administration, property valuation, and system-wide audit telemetry.
"""

import sqlite3
from datetime import datetime
from database import get_connection
from utils.authorization import require_role
from utils.security import hash_password
from utils.validators import validate_email, validate_username, validate_password, validate_phone


def get_owner_financial_metrics(actor=None):
    """Calculate executive financial health, revenues, expenses, and net profit margins."""
    verified = require_role(actor, "owner", "admin")
    conn = get_connection()
    try:
        cur = conn.cursor()

        # 1. Total Fee Invoiced
        cur.execute("SELECT COALESCE(SUM(amount), 0) FROM fees")
        total_invoiced = float(cur.fetchone()[0])

        # 2. Total Fee Collected (Payments)
        cur.execute("SELECT COALESCE(SUM(amount), 0) FROM payments")
        total_revenue = float(cur.fetchone()[0])

        # 3. Pending Fee Dues
        pending_dues = max(0.0, total_invoiced - total_revenue)

        # 4. Total Operational Expenses
        cur.execute("SELECT COALESCE(SUM(amount), 0) FROM hostel_expenses")
        total_expenses = float(cur.fetchone()[0])

        # 5. Net Operating Profit & Margin
        net_profit = total_revenue - total_expenses
        profit_margin_pct = round((net_profit / total_revenue * 100), 1) if total_revenue > 0 else 0.0

        # 6. Expenses Breakdown by Category
        cur.execute("""
            SELECT category, COALESCE(SUM(amount), 0), COUNT(*)
            FROM hostel_expenses
            GROUP BY category
            ORDER BY SUM(amount) DESC
        """)
        cat_rows = cur.fetchall()
        category_breakdown = []
        for cat, amt, cnt in cat_rows:
            pct = round((amt / total_expenses * 100), 1) if total_expenses > 0 else 0.0
            category_breakdown.append({
                "category": cat,
                "amount": float(amt),
                "count": int(cnt),
                "percent": pct
            })

        # 6b. Payment Inflow Modes Breakdown
        cur.execute("""
            SELECT COALESCE(payment_mode, 'Cash'), COALESCE(SUM(amount), 0), COUNT(*)
            FROM payments
            GROUP BY payment_mode
            ORDER BY SUM(amount) DESC
        """)
        pm_rows = cur.fetchall()
        payment_modes = []
        for pmode, amt, cnt in pm_rows:
            pct = round((amt / total_revenue * 100), 1) if total_revenue > 0 else 0.0
            payment_modes.append({
                "mode": pmode,
                "amount": float(amt),
                "count": int(cnt),
                "percent": pct
            })

        # 7. Bed Occupancy & Room Valuation
        cur.execute("SELECT COUNT(*) FROM rooms")
        total_rooms = int(cur.fetchone()[0])

        cur.execute("SELECT COALESCE(SUM(capacity), 0) FROM rooms")
        total_beds = int(cur.fetchone()[0])

        cur.execute("SELECT COUNT(*) FROM room_allocations WHERE vacated_at IS NULL")
        occupied_beds = int(cur.fetchone()[0])

        available_beds = max(0, total_beds - occupied_beds)
        occupancy_rate = round((occupied_beds / total_beds * 100), 1) if total_beds > 0 else 0.0

        # Estimated Gross Potential Monthly Revenue at Full Occupancy (avg ₹8,000/bed)
        potential_monthly_revenue = total_beds * 8000.0
        current_monthly_run_rate = occupied_beds * 8000.0

        # 8. Student and Staff headcount
        cur.execute("SELECT COUNT(*) FROM students WHERE status = 'Active'")
        active_students = int(cur.fetchone()[0])

        cur.execute("SELECT COUNT(*) FROM users WHERE role = 'admin' AND is_active = 1")
        active_wardens = int(cur.fetchone()[0])

        # 9. Quality rating
        cur.execute("SELECT COALESCE(AVG(overall_experience), 4.5) FROM feedback")
        satisfaction_score = round(float(cur.fetchone()[0] or 4.5), 1)

        # 10. Grievance resolution rate
        cur.execute("SELECT COUNT(*) FROM complaints")
        total_complaints = int(cur.fetchone()[0])

        cur.execute("SELECT COUNT(*) FROM complaints WHERE status IN ('Resolved', 'Closed')")
        resolved_complaints = int(cur.fetchone()[0])
        complaint_res_rate = round((resolved_complaints / total_complaints * 100), 1) if total_complaints > 0 else 100.0

        rev_per_bed = round(total_revenue / occupied_beds, 0) if occupied_beds > 0 else 0.0
        cost_per_bed = round(total_expenses / total_beds, 0) if total_beds > 0 else 0.0
        profit_per_bed = round(net_profit / occupied_beds, 0) if occupied_beds > 0 else 0.0

        return {
            "total_invoiced": total_invoiced,
            "total_revenue": total_revenue,
            "pending_dues": pending_dues,
            "total_expenses": total_expenses,
            "net_profit": net_profit,
            "profit_margin_pct": profit_margin_pct,
            "category_breakdown": category_breakdown,
            "payment_modes": payment_modes,
            "rev_per_bed": rev_per_bed,
            "cost_per_bed": cost_per_bed,
            "profit_per_bed": profit_per_bed,
            "total_rooms": total_rooms,
            "total_beds": total_beds,
            "occupied_beds": occupied_beds,
            "available_beds": available_beds,
            "occupancy_rate": occupancy_rate,
            "potential_monthly_revenue": potential_monthly_revenue,
            "current_monthly_run_rate": current_monthly_run_rate,
            "active_students": active_students,
            "active_wardens": active_wardens,
            "satisfaction_score": satisfaction_score,
            "complaint_res_rate": complaint_res_rate,
        }
    finally:
        conn.close()


def get_recent_executive_transactions(limit=5):
    """Retrieve the most recent fee payments and operational expenses for dashboard telemetry."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT p.id, p.amount, p.payment_mode, p.payment_date, p.receipt_number,
                   s.name, s.student_id, f.id
            FROM payments p
            JOIN fees f ON f.id = p.fee_id
            JOIN students s ON s.id = f.student_id
            ORDER BY p.id DESC LIMIT ?
        """, (limit,))
        p_rows = cur.fetchall()

        cur.execute("""
            SELECT id, amount, payment_mode, expense_date, category, paid_to, title
            FROM hostel_expenses
            ORDER BY id DESC LIMIT ?
        """, (limit,))
        e_rows = cur.fetchall()
        return p_rows, e_rows
    finally:
        conn.close()


def get_hostel_expenses(actor=None, category=None, search=None):
    """Retrieve expense records with optional category and keyword filters."""
    require_role(actor, "owner", "admin")
    conn = get_connection()
    try:
        cur = conn.cursor()
        query = """
            SELECT id, category, title, amount, expense_date, paid_to, payment_mode, notes, created_at
            FROM hostel_expenses
            WHERE 1=1
        """
        params = []
        if category and category != "All":
            query += " AND category = ?"
            params.append(category)
        if search:
            query += " AND (title LIKE ? OR paid_to LIKE ? OR notes LIKE ?)"
            s_param = f"%{search}%"
            params.extend([s_param, s_param, s_param])

        query += " ORDER BY expense_date DESC, id DESC"
        cur.execute(query, params)
        rows = cur.fetchall()

        expenses = []
        for r in rows:
            expenses.append({
                "id": r[0],
                "category": r[1],
                "title": r[2],
                "amount": float(r[3]),
                "expense_date": r[4],
                "paid_to": r[5] or "—",
                "payment_mode": r[6] or "Bank Transfer",
                "notes": r[7] or "—",
                "created_at": r[8]
            })
        return expenses
    finally:
        conn.close()


def add_hostel_expense(category, title, amount, expense_date, paid_to="", payment_mode="Bank Transfer", notes="", actor=None):
    """Record an operational expense (e.g. Mess, Utilities, Salaries, Maintenance)."""
    verified = require_role(actor, "owner", "admin")
    title = str(title or "").strip()
    category = str(category or "").strip()
    expense_date = str(expense_date or "").strip()

    if not title:
        return False, "Expense description / title is required."
    if not category:
        return False, "Please select an expense category."
    try:
        amount_val = float(amount)
        if amount_val <= 0:
            return False, "Amount must be a positive number."
    except (ValueError, TypeError):
        return False, "Please enter a valid numeric amount."

    if not expense_date:
        expense_date = datetime.now().strftime("%Y-%m-%d")

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO hostel_expenses (category, title, amount, expense_date, paid_to, payment_mode, notes, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (category, title, amount_val, expense_date, paid_to, payment_mode, notes, verified.get("id")))

        expense_id = cur.lastrowid
        # Audit log
        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Expenses', ?)
        """, (verified.get("id"), f"Added expense: {title} (₹{amount_val:,.2f})", expense_id))

        conn.commit()
        return True, "Expense recorded successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Database error: {str(e)}"
    finally:
        conn.close()


def delete_hostel_expense(expense_id, actor=None):
    """Delete an operational expense record."""
    verified = require_role(actor, "owner", "admin")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT title, amount FROM hostel_expenses WHERE id = ?", (expense_id,))
        row = cur.fetchone()
        if not row:
            return False, "Expense record not found."
        title, amt = row

        cur.execute("DELETE FROM hostel_expenses WHERE id = ?", (expense_id,))
        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Expenses', ?)
        """, (verified.get("id"), f"Deleted expense #{expense_id}: {title} (₹{amt:,.2f})", expense_id))

        conn.commit()
        return True, "Expense deleted successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to delete expense: {str(e)}"
    finally:
        conn.close()


def get_wardens_staff_list(actor=None):
    """List all Warden accounts and their operational performance statistics."""
    require_role(actor, "owner", "admin")
    conn = get_connection()
    try:
        cur = conn.cursor()
        user_cols = {col[1] for col in cur.execute("PRAGMA table_info(users)").fetchall()}
        has_shift = "duty_shift" in user_cols
        has_addr = "address" in user_cols

        shift_col = "duty_shift" if has_shift else "'General Shift' as duty_shift"
        addr_col = "COALESCE(address, '—')" if has_addr else "'—' as address"

        query = f"""
            SELECT id, username, full_name, email, phone, is_active, created_at,
                   {shift_col}, {addr_col}
            FROM users
            WHERE role = 'admin'
            ORDER BY is_active DESC, full_name ASC
        """
        cur.execute(query)
        wardens = []
        for r in cur.fetchall():
            warden_id, uname, name, email, phone, active, created_at, shift, addr = r
            # Count resolved complaints assigned/handled
            cur.execute("""
                SELECT COUNT(*) FROM complaints
                WHERE status IN ('Resolved', 'Closed')
            """)
            resolved_count = cur.fetchone()[0]

            # Count audit activities logged by this warden
            cur.execute("SELECT COUNT(*) FROM audit_log WHERE user_id = ?", (warden_id,))
            activity_count = cur.fetchone()[0]

            wardens.append({
                "id": warden_id,
                "username": uname,
                "full_name": name or uname,
                "email": email or "—",
                "phone": phone or "—",
                "address": addr or "—",
                "is_active": bool(active),
                "duty_shift": shift or "General Shift",
                "created_at": created_at,
                "resolved_complaints": resolved_count,
                "activity_count": activity_count,
            })
        return wardens
    finally:
        conn.close()


def create_warden_account(username, password, full_name, email, phone, duty_shift="General Shift", address="—", actor=None):
    """Create a new Warden (Admin) account with verified credentials."""
    verified = require_role(actor, "owner", "admin")
    try:
        username = validate_username(username)
        password = validate_password(password)
        email = validate_email(email) if email else None
    except ValueError as err:
        return False, str(err)

    full_name = str(full_name or "").strip()
    if not full_name:
        return False, "Warden full name is required."

    phone = str(phone or "").strip()
    if phone and (len(phone) != 10 or not phone.isdigit() or phone[0] not in "6789"):
        return False, "Phone number must be a valid 10-digit mobile number."

    address = str(address or "—").strip() or "—"

    conn = get_connection()
    try:
        cur = conn.cursor()
        user_cols = {col[1] for col in cur.execute("PRAGMA table_info(users)").fetchall()}
        has_shift = "duty_shift" in user_cols
        has_addr = "address" in user_cols

        if has_shift and has_addr:
            cur.execute("""
                INSERT INTO users (username, email, password_hash, role, full_name, phone, is_active, duty_shift, address)
                VALUES (?, ?, ?, 'admin', ?, ?, 1, ?, ?)
            """, (username, email, hash_password(password), full_name, phone, duty_shift or "General Shift", address))
        elif has_shift:
            cur.execute("""
                INSERT INTO users (username, email, password_hash, role, full_name, phone, is_active, duty_shift)
                VALUES (?, ?, ?, 'admin', ?, ?, 1, ?)
            """, (username, email, hash_password(password), full_name, phone, duty_shift or "General Shift"))
        else:
            cur.execute("""
                INSERT INTO users (username, email, password_hash, role, full_name, phone, is_active)
                VALUES (?, ?, ?, 'admin', ?, ?, 1)
            """, (username, email, hash_password(password), full_name, phone))

        new_user_id = cur.lastrowid
        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Staff', ?)
        """, (verified.get("id"), f"Created new warden: {full_name} ({username})", new_user_id))

        conn.commit()
        return True, f"Warden account '{username}' created successfully."
    except sqlite3.IntegrityError as e:
        conn.rollback()
        if "username" in str(e).lower():
            return False, "Username already exists. Please choose a different username."
        return False, "An account with these details already exists."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to create warden: {str(e)}"
    finally:
        conn.close()


def update_warden_account(user_id, full_name, email, phone, duty_shift="General Shift", address="—", actor=None):
    """Update profile, address, and shift assignment for a Warden."""
    verified = require_role(actor, "owner")
    full_name = str(full_name or "").strip()
    if not full_name:
        return False, "Warden full name is required."

    phone = str(phone or "").strip()
    if phone and (len(phone) != 10 or not phone.isdigit() or phone[0] not in "6789"):
        return False, "Phone number must be a valid 10-digit mobile number."

    if email:
        try:
            email = validate_email(email)
        except ValueError as err:
            return False, str(err)

    address = str(address or "—").strip() or "—"

    conn = get_connection()
    try:
        cur = conn.cursor()
        user_cols = {col[1] for col in cur.execute("PRAGMA table_info(users)").fetchall()}
        has_shift = "duty_shift" in user_cols
        has_addr = "address" in user_cols

        if has_shift and has_addr:
            cur.execute("""
                UPDATE users
                SET full_name = ?, email = ?, phone = ?, duty_shift = ?, address = ?
                WHERE id = ? AND role = 'admin'
            """, (full_name, email, phone, duty_shift, address, user_id))
        elif has_shift:
            cur.execute("""
                UPDATE users
                SET full_name = ?, email = ?, phone = ?, duty_shift = ?
                WHERE id = ? AND role = 'admin'
            """, (full_name, email, phone, duty_shift, user_id))
        else:
            cur.execute("""
                UPDATE users
                SET full_name = ?, email = ?, phone = ?
                WHERE id = ? AND role = 'admin'
            """, (full_name, email, phone, user_id))

        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Staff', ?)
        """, (verified.get("id"), f"Updated warden details: {full_name} (#{user_id})", user_id))

        conn.commit()
        return True, f"Warden '{full_name}' updated successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update warden: {str(e)}"
    finally:
        conn.close()


def get_warden_activity_logs(warden_id, actor=None, limit=25):
    """Fetch recent actions logged by a specific warden."""
    require_role(actor, "owner", "admin")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT id, action, module, record_id, timestamp
            FROM audit_log
            WHERE user_id = ?
            ORDER BY timestamp DESC, id DESC
            LIMIT ?
        """, (warden_id, limit))
        return [
            {"id": r[0], "action": r[1], "module": r[2], "record_id": r[3], "timestamp": r[4]}
            for r in cur.fetchall()
        ]
    finally:
        conn.close()
    if not full_name:
        return False, "Warden full name is required."

    phone = str(phone or "").strip()
    if phone and (len(phone) != 10 or not phone.isdigit() or phone[0] not in "6789"):
        return False, "Phone number must be a valid 10-digit mobile number."

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO users (username, email, password_hash, role, full_name, phone, is_active)
            VALUES (?, ?, ?, 'admin', ?, ?, 1)
        """, (username, email, hash_password(password), full_name, phone))

        new_user_id = cur.lastrowid
        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Staff', ?)
        """, (verified.get("id"), f"Created new warden: {full_name} ({username})", new_user_id))

        conn.commit()
        return True, f"Warden account '{username}' created successfully."
    except sqlite3.IntegrityError as e:
        conn.rollback()
        if "username" in str(e).lower():
            return False, "Username already exists. Please choose a different username."
        return False, "An account with these details already exists."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to create warden: {str(e)}"
    finally:
        conn.close()


def toggle_warden_status(user_id, is_active, actor=None):
    """Activate or suspend a Warden account."""
    verified = require_role(actor, "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT username, full_name, role FROM users WHERE id = ?", (user_id,))
        row = cur.fetchone()
        if not row:
            return False, "Warden account not found."
        uname, name, role = row
        if role == "owner":
            return False, "The Primary Owner account cannot be deactivated."

        new_status = 1 if is_active else 0
        cur.execute("UPDATE users SET is_active = ? WHERE id = ?", (new_status, user_id))

        status_label = "Activated" if is_active else "Suspended"
        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Staff', ?)
        """, (verified.get("id"), f"{status_label} warden account: {name} ({uname})", user_id))

        conn.commit()
        return True, f"Warden account {status_label.lower()} successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Database error: {str(e)}"
    finally:
        conn.close()


def delete_warden_account(user_id, actor=None):
    """Permanently delete a Warden account."""
    verified = require_role(actor, "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT username, full_name, role FROM users WHERE id = ?", (user_id,))
        row = cur.fetchone()
        if not row:
            return False, "Warden account not found."
        uname, name, role = row
        if role == "owner":
            return False, "The Primary Owner account cannot be deleted."
        if role != "admin":
            return False, "Only warden accounts can be deleted from staff management."
        if user_id == verified.get("id"):
            return False, "You cannot delete your own account."

        # Delete any user-specific preferences/notifications
        cur.execute("DELETE FROM user_settings WHERE user_id = ?", (user_id,))
        cur.execute("DELETE FROM notifications WHERE user_id = ?", (user_id,))

        # Delete from users table
        cur.execute("DELETE FROM users WHERE id = ?", (user_id,))

        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Staff', ?)
        """, (verified.get("id"), f"Permanently deleted warden account: {name} ({uname})", user_id))

        conn.commit()
        return True, f"Warden '{name}' was permanently deleted."
    except Exception as e:
        conn.rollback()
        return False, f"Database error: {str(e)}"
    finally:
        conn.close()


def reset_warden_password(user_id, new_password, actor=None):
    """Reset a Warden's password."""
    verified = require_role(actor, "owner")
    try:
        new_password = validate_password(new_password)
    except ValueError as err:
        return False, str(err)

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT username, full_name FROM users WHERE id = ?", (user_id,))
        row = cur.fetchone()
        if not row:
            return False, "Account not found."
        uname, name = row

        cur.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(new_password), user_id))
        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Staff', ?)
        """, (verified.get("id"), f"Reset password for warden: {name} ({uname})", user_id))

        conn.commit()
        return True, f"Password for {name} ({uname}) reset successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to reset password: {str(e)}"
    finally:
        conn.close()


def get_guards_staff_list(actor=None):
    """Fetch all security guard personnel with active assignments and telemetry."""
    require_role(actor, "owner", "admin")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT id, username, full_name, email, phone, is_active, duty_shift, address, created_at
            FROM users
            WHERE role = 'guard'
            ORDER BY is_active DESC, full_name ASC
        """)
        guards = []
        for r in cur.fetchall():
            gid, uname, name, email, phone, active, shift, addr, created_at = r
            cur.execute("SELECT COUNT(*) FROM visitor_logs WHERE guard_id = ?", (gid,))
            passes_count = cur.fetchone()[0]

            guards.append({
                "id": gid,
                "username": uname,
                "full_name": name or uname,
                "email": email or "—",
                "phone": phone or "—",
                "address": addr or "Main Gate Checkpost",
                "is_active": bool(active),
                "duty_shift": shift or "Day Shift (Gate 1)",
                "created_at": created_at,
                "visitor_passes": passes_count,
            })
        return guards
    finally:
        conn.close()


def create_guard_account(username, password, full_name, phone, duty_shift="Day Shift (Gate 1)", address="Main Gate Checkpost", email=None, actor=None):
    """Create a new Security Guard login account."""
    verified = require_role(actor, "owner", "admin")
    try:
        username = validate_username(username)
        password = validate_password(password)
        email = validate_email(email) if email else None
    except ValueError as err:
        return False, str(err)

    full_name = str(full_name or "").strip()
    if not full_name:
        return False, "Security guard full name is required."

    phone = str(phone or "").strip()
    if phone and (len(phone) != 10 or not phone.isdigit() or phone[0] not in "6789"):
        return False, "Phone number must be a valid 10-digit mobile number."

    address = str(address or "Main Gate Checkpost").strip() or "Main Gate Checkpost"
    duty_shift = str(duty_shift or "Day Shift (Gate 1)").strip() or "Day Shift (Gate 1)"

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO users (username, email, password_hash, role, full_name, phone, is_active, duty_shift, address)
            VALUES (?, ?, ?, 'guard', ?, ?, 1, ?, ?)
        """, (username, email, hash_password(password), full_name, phone, duty_shift, address))

        new_user_id = cur.lastrowid
        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Security', ?)
        """, (verified.get("id"), f"Created security guard: {full_name} ({username})", new_user_id))

        conn.commit()
        return True, f"Security Guard account '{username}' created successfully."
    except sqlite3.IntegrityError as e:
        conn.rollback()
        if "username" in str(e).lower():
            return False, "Username already exists. Please choose a different username."
        return False, "An account with these details already exists."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to create guard: {str(e)}"
    finally:
        conn.close()


def update_guard_account(user_id, full_name, phone, duty_shift="Day Shift (Gate 1)", address="Main Gate Checkpost", email=None, actor=None):
    """Update profile and shift for a Security Guard."""
    verified = require_role(actor, "owner", "admin")
    full_name = str(full_name or "").strip()
    if not full_name:
        return False, "Security guard full name is required."

    phone = str(phone or "").strip()
    if phone and (len(phone) != 10 or not phone.isdigit() or phone[0] not in "6789"):
        return False, "Phone number must be a valid 10-digit mobile number."

    if email:
        try:
            email = validate_email(email)
        except ValueError as err:
            return False, str(err)

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            UPDATE users
            SET full_name = ?, email = ?, phone = ?, duty_shift = ?, address = ?
            WHERE id = ? AND role = 'guard'
        """, (full_name, email, phone, duty_shift, address, user_id))

        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Security', ?)
        """, (verified.get("id"), f"Updated guard details: {full_name} (#{user_id})", user_id))

        conn.commit()
        return True, f"Security Guard '{full_name}' updated successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update guard: {str(e)}"
    finally:
        conn.close()


def toggle_guard_status(user_id, is_active, actor=None):
    """Activate or suspend a Security Guard account."""
    verified = require_role(actor, "owner", "admin")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT username, full_name, role FROM users WHERE id = ?", (user_id,))
        row = cur.fetchone()
        if not row:
            return False, "Security guard account not found."
        uname, name, role = row
        if role != "guard":
            return False, "Selected account is not a security guard."

        new_status = 1 if is_active else 0
        cur.execute("UPDATE users SET is_active = ? WHERE id = ?", (new_status, user_id))

        status_label = "Activated" if is_active else "Suspended"
        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Security', ?)
        """, (verified.get("id"), f"{status_label} guard account: {name} ({uname})", user_id))

        conn.commit()
        return True, f"Guard account {status_label.lower()} successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Database error: {str(e)}"
    finally:
        conn.close()


def reset_guard_password(user_id, new_password, actor=None):
    """Reset a Security Guard's password."""
    verified = require_role(actor, "owner", "admin")
    try:
        new_password = validate_password(new_password)
    except ValueError as err:
        return False, str(err)

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT username, full_name, role FROM users WHERE id = ?", (user_id,))
        row = cur.fetchone()
        if not row:
            return False, "Account not found."
        uname, name, role = row
        if role != "guard":
            return False, "Target account is not a security guard."

        cur.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(new_password), user_id))
        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Security', ?)
        """, (verified.get("id"), f"Reset password for guard: {name} ({uname})", user_id))

        conn.commit()
        return True, f"Password for {name} ({uname}) reset successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to reset password: {str(e)}"
    finally:
        conn.close()


def delete_guard_account(user_id, actor=None):
    """Permanently delete or deactivate a Security Guard account."""
    verified = require_role(actor, "owner", "admin")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT username, full_name, role FROM users WHERE id = ?", (user_id,))
        row = cur.fetchone()
        if not row:
            return False, "Security guard account not found."
        uname, name, role = row
        if role != "guard":
            return False, "Selected account is not a security guard."

        cur.execute("SELECT COUNT(*) FROM visitor_logs WHERE guard_id = ?", (user_id,))
        if cur.fetchone()[0] > 0:
            cur.execute("UPDATE users SET is_active = 0 WHERE id = ?", (user_id,))
            cur.execute("""
                INSERT INTO audit_log (user_id, action, module, record_id)
                VALUES (?, ?, 'Security', ?)
            """, (verified.get("id"), f"Deactivated guard with existing records: {name} ({uname})", user_id))
            conn.commit()
            return True, f"Guard '{name}' has recorded visitor logs, so account was deactivated instead of deleted."

        cur.execute("DELETE FROM users WHERE id = ?", (user_id,))
        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Security', ?)
        """, (verified.get("id"), f"Permanently deleted guard: {name} ({uname})", user_id))

        conn.commit()
        return True, f"Guard '{name}' was permanently deleted."
    except Exception as e:
        conn.rollback()
        return False, f"Database error: {str(e)}"
    finally:
        conn.close()


def get_system_audit_logs(actor=None, limit=50):
    """Retrieve immutable system audit logs."""
    require_role(actor, "owner", "admin")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT a.id, a.user_id, COALESCE(u.username, 'System') as username,
                   COALESCE(u.role, 'system') as role, a.action, a.module, a.record_id, a.timestamp
            FROM audit_log a
            LEFT JOIN users u ON a.user_id = u.id
            ORDER BY a.timestamp DESC, a.id DESC
            LIMIT ?
        """, (limit,))
        logs = []
        for r in cur.fetchall():
            logs.append({
                "id": r[0],
                "user_id": r[1],
                "username": r[2],
                "role": r[3],
                "action": r[4],
                "module": r[5] or "General",
                "record_id": r[6],
                "timestamp": r[7]
            })
        return logs
    finally:
        conn.close()


def broadcast_owner_notice(title, message, actor=None):
    """Broadcast an official Owner executive notice to all students and wardens."""
    verified = require_role(actor, "owner")
    title = str(title or "").strip()
    message = str(message or "").strip()

    if not title:
        return False, "Announcement title is required."
    if not message:
        return False, "Announcement message is required."

    conn = get_connection()
    try:
        cur = conn.cursor()
        # Insert announcement
        cur.execute("""
            INSERT INTO announcements (title, message, created_by)
            VALUES (?, ?, ?)
        """, (f"[OWNER NOTICE] {title}", message, verified.get("id")))
        ann_id = cur.lastrowid

        # Send unread notification to all active users
        cur.execute("SELECT id FROM users WHERE is_active = 1")
        user_ids = [row[0] for row in cur.fetchall()]
        for uid in user_ids:
            cur.execute("""
                INSERT INTO notifications (user_id, title, message, is_read)
                VALUES (?, ?, ?, 0)
            """, (uid, f"📢 Owner Notice: {title}", message))

        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Announcements', ?)
        """, (verified.get("id"), f"Broadcasted Owner Notice: {title}", ann_id))

        conn.commit()
        return True, "Executive Notice broadcasted to all hostel residents and staff!"
    except Exception as e:
        conn.rollback()
        return False, f"Failed to broadcast notice: {str(e)}"
    finally:
        conn.close()


def get_facility_maintenance_tasks(actor=None, status_filter="All"):
    """Retrieve all logged hostel maintenance work orders and task tickets."""
    require_role(actor, "owner", "admin")
    conn = get_connection()
    try:
        cur = conn.cursor()
        # Verify table exists
        cur.execute("CREATE TABLE IF NOT EXISTS facility_maintenance (id INTEGER PRIMARY KEY AUTOINCREMENT, ticket_id TEXT NOT NULL, facility_name TEXT NOT NULL, issue_description TEXT NOT NULL, category TEXT NOT NULL, priority TEXT NOT NULL DEFAULT 'Medium', assigned_vendor TEXT, estimated_cost REAL DEFAULT 0.0, target_date TEXT, status TEXT NOT NULL DEFAULT 'In Progress', created_by INTEGER, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, resolved_at TIMESTAMP)")
        
        query = "SELECT id, ticket_id, facility_name, issue_description, category, priority, assigned_vendor, estimated_cost, target_date, status, created_at FROM facility_maintenance"
        params = []
        if status_filter and status_filter != "All":
            query += " WHERE lower(status) = lower(?)"
            params.append(status_filter)
        query += " ORDER BY id DESC"
        
        cur.execute(query, params)
        tasks = []
        for r in cur.fetchall():
            tasks.append({
                "id": r[0],
                "ticket_id": r[1],
                "facility_name": r[2],
                "issue_description": r[3],
                "category": r[4],
                "priority": r[5],
                "assigned_vendor": r[6] or "Internal Caretaker",
                "estimated_cost": float(r[7] or 0.0),
                "target_date": r[8] or "—",
                "status": r[9],
                "created_at": r[10],
            })
        return tasks
    finally:
        conn.close()


def add_facility_maintenance_task(facility_name, issue_description, category, priority="Medium", assigned_vendor="", estimated_cost=0.0, target_date=None, actor=None):
    """Log a new physical infrastructure maintenance work order."""
    verified = require_role(actor, "owner", "admin")
    facility_name = str(facility_name or "").strip()
    issue_description = str(issue_description or "").strip()
    category = str(category or "General").strip()

    if not facility_name:
        return False, "Facility or Room location is required."
    if not issue_description:
        return False, "Issue description is required."

    try:
        cost = float(estimated_cost or 0.0)
    except (ValueError, TypeError):
        cost = 0.0

    conn = get_connection()
    try:
        cur = conn.cursor()
        # Generate ticket ID: MNT-<next_id>
        cur.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM facility_maintenance")
        next_id = cur.fetchone()[0]
        ticket_id = f"MNT-{100 + next_id}"

        cur.execute("""
            INSERT INTO facility_maintenance (
                ticket_id, facility_name, issue_description, category, priority,
                assigned_vendor, estimated_cost, target_date, status, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'In Progress', ?)
        """, (
            ticket_id, facility_name, issue_description, category, priority,
            assigned_vendor or "Internal Maintenance", cost, target_date, verified.get("id")
        ))
        row_id = cur.lastrowid

        # Record in audit log
        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Maintenance', ?)
        """, (verified.get("id"), f"Created Maintenance Work Order {ticket_id} for {facility_name}", row_id))

        conn.commit()
        return True, f"Work order {ticket_id} registered successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to register maintenance task: {str(e)}"
    finally:
        conn.close()


def update_facility_maintenance_status(task_id, new_status, actor=None):
    """Update status of a maintenance ticket (e.g. Scheduled, In Progress, Completed)."""
    verified = require_role(actor, "owner", "admin")
    conn = get_connection()
    try:
        cur = conn.cursor()
        resolved_clause = ", resolved_at = CURRENT_TIMESTAMP" if new_status == "Completed" else ", resolved_at = NULL"
        cur.execute(f"""
            UPDATE facility_maintenance
            SET status = ? {resolved_clause}
            WHERE id = ?
        """, (new_status, task_id))

        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Maintenance', ?)
        """, (verified.get("id"), f"Updated Maintenance Task #{task_id} status to '{new_status}'", task_id))

        conn.commit()
        return True, f"Maintenance status updated to '{new_status}'."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update maintenance task: {str(e)}"
    finally:
        conn.close()


def delete_facility_maintenance_task(task_id, actor=None):
    """Delete a maintenance work order ticket."""
    verified = require_role(actor, "owner", "admin")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM facility_maintenance WHERE id = ?", (task_id,))
        cur.execute("""
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'Maintenance', ?)
        """, (verified.get("id"), f"Deleted Maintenance Task #{task_id}", task_id))
        conn.commit()
        return True, "Maintenance task removed successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to delete maintenance task: {str(e)}"
    finally:
        conn.close()
