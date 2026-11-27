"""
Domain Service for Hostel Owner / Main Admin Operations.
Provides financial profit/loss analytics, operational expense management,
warden staff administration, property valuation, and system-wide audit telemetry.
"""

import sqlite3
from datetime import datetime, timedelta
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


def get_recent_executive_transactions(limit=5, actor=None):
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


# ==============================================================================
# Phase 9: Central ERP Integration Extensions for Owner Control Centre
# ==============================================================================

def get_owner_pending_approvals(actor=None):
    """Retrieve all pending approvals (POs, Staff Leaves, Repairs, Student Leaves)."""
    require_role(actor, "owner", "admin")
    from services.erp_integration_service import get_pending_approvals
    return get_pending_approvals(actor=actor)


def process_owner_approval(approval_type: str, item_id: int, decision: str, remarks: str = "", actor=None):
    """Approve or reject a pending request on behalf of the Owner."""
    require_role(actor, "owner", "admin")
    from services.erp_integration_service import process_approval
    return process_approval(approval_type, item_id, decision, remarks, actor=actor)


def get_owner_department_scorecards(actor=None):
    """Fetch live operational performance scorecards across all departments."""
    require_role(actor, "owner", "admin")
    from services.erp_integration_service import get_department_scorecards
    return get_department_scorecards(actor=actor)


def get_owner_critical_alerts(actor=None):
    """Fetch urgent bottlenecks and compliance warnings across the hostel."""
    require_role(actor, "owner", "admin")
    from services.erp_integration_service import get_critical_alerts
    return get_critical_alerts(actor=actor)


def get_owner_recent_activity(limit: int = 15, actor=None):
    """Fetch unified real-time audit activity feed."""
    require_role(actor, "owner", "admin")
    from services.erp_integration_service import get_recent_activity_timeline
    return get_recent_activity_timeline(limit=limit, actor=actor)


# ── Owner Feature Expansion: Forecasting, P&L, Unusual Expense Alerts, Rankings ──

def get_financial_forecasting(months_ahead: int = 3, actor=None) -> dict:
    """Project anticipated revenue, fixed operating costs, and net cash flow."""
    require_role(actor, "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        # Active students and recurring room charges
        active_count = cur.execute("SELECT COUNT(*) FROM students WHERE status = 'Active';").fetchone()[0]
        # Average fee per student
        avg_fee_row = cur.execute("SELECT COALESCE(AVG(amount), 12000.0) FROM fees;").fetchone()
        avg_monthly_fee = float(avg_fee_row[0]) if avg_fee_row and avg_fee_row[0] else 12000.0

        projected_monthly_revenue = active_count * avg_monthly_fee

        # Average monthly expenses across past 3 months
        total_exp_row = cur.execute("SELECT COALESCE(SUM(amount), 0.0) FROM hostel_expenses;").fetchone()
        total_exp = float(total_exp_row[0]) if total_exp_row else 0.0
        avg_monthly_exp = max(45000.0, total_exp / 3.0 if total_exp > 0 else 45000.0)

        forecasts = []
        now = datetime.now()
        for i in range(1, months_ahead + 1):
            target_date = now + timedelta(days=30 * i)
            m_label = target_date.strftime("%B %Y")
            # Account for 95% collection efficiency
            exp_revenue = projected_monthly_revenue * 0.95
            exp_cost = avg_monthly_exp * (1.0 + 0.02 * i) # 2% inflation buffer
            net_flow = exp_revenue - exp_cost
            forecasts.append({
                "month": m_label,
                "projected_revenue": round(exp_revenue, 2),
                "projected_expenses": round(exp_cost, 2),
                "projected_net_cashflow": round(net_flow, 2),
                "margin_pct": round((net_flow / exp_revenue * 100.0) if exp_revenue > 0 else 0.0, 1),
            })

        return {
            "active_residents": active_count,
            "base_monthly_revenue": projected_monthly_revenue,
            "base_monthly_expense": avg_monthly_exp,
            "forecast_months": forecasts,
        }
    finally:
        conn.close()

def get_monthly_profit_and_loss(year: int = 2026, actor=None) -> list[dict]:
    """Calculate monthly revenue, expenses, and net profit margins."""
    require_role(actor, "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        # Group payments by month
        pay_rows = cur.execute(
            """
            SELECT strftime('%Y-%m', payment_date) as m, SUM(amount)
            FROM payments
            GROUP BY m;
            """
        ).fetchall()
        revenue_by_month = {r[0]: float(r[1]) for r in pay_rows if r[0]}

        # Group expenses by month
        exp_rows = cur.execute(
            """
            SELECT strftime('%Y-%m', expense_date) as m, SUM(amount)
            FROM hostel_expenses
            GROUP BY m;
            """
        ).fetchall()
        expense_by_month = {r[0]: float(r[1]) for r in exp_rows if r[0]}

        months = sorted(list(set(list(revenue_by_month.keys()) + list(expense_by_month.keys()))))
        if not months:
            months = [datetime.now().strftime("%Y-%m")]

        pnl = []
        for m in months:
            rev = revenue_by_month.get(m, 0.0)
            exp = expense_by_month.get(m, 0.0)
            profit = rev - exp
            margin = (profit / rev * 100.0) if rev > 0 else 0.0
            pnl.append({
                "month": m,
                "revenue": rev,
                "expenses": exp,
                "net_profit": profit,
                "margin_pct": round(margin, 1),
                "status": "Profitable" if profit >= 0 else "Deficit",
            })
        return pnl
    finally:
        conn.close()

def get_smart_unusual_expense_alerts(actor=None) -> list[dict]:
    """Detect statistical anomalies, threshold breaches, and high-value single items."""
    require_role(actor, "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        avg_exp_row = cur.execute("SELECT AVG(amount) FROM hostel_expenses;").fetchone()
        avg_exp = float(avg_exp_row[0]) if avg_exp_row and avg_exp_row[0] else 2000.0
        threshold = max(5000.0, avg_exp * 2.0)

        anomalies = cur.execute(
            """
            SELECT id, title, category, amount, expense_date, paid_to
            FROM hostel_expenses
            WHERE amount > ?
            ORDER BY amount DESC LIMIT 10;
            """,
            (threshold,)
        ).fetchall()

        alerts = []
        for r in anomalies:
            alerts.append({
                "id": r[0],
                "title": r[1],
                "category": r[2],
                "amount": r[3],
                "expense_date": r[4],
                "paid_to": r[5] or "Vendor",
                "reason": f"Exceeds 2x baseline average (Threshold: ₹{threshold:,.0f})",
                "severity": "High" if r[3] > 10000 else "Medium",
            })
        return alerts
    finally:
        conn.close()

def get_department_performance_ranking(actor=None) -> list[dict]:
    """Rank all hostel departments based on live operational scorecards and SLA adherence."""
    require_role(actor, "owner", "admin")
    from services.erp_integration_service import get_department_scorecards
    sc = get_department_scorecards(actor=actor)

    maint = sc.get("maintenance", {})
    hk = sc.get("housekeeping", {})
    mess = sc.get("mess", {})
    acct = sc.get("accounts", {})
    sec = sc.get("security", {})
    hr = sc.get("hr", {})
    inv = sc.get("inventory", {})
    rec = sc.get("reception", {})

    maint_score = round(float(maint.get("resolution_rate", 0.0)), 1)
    hk_score = round(float(hk.get("completion_rate", 0.0)), 1)
    mess_rating = float(mess.get("average_rating", 0.0) or 0.0)
    mess_score = round(min(100.0, mess_rating * 20.0), 1)
    acct_score = round(float(acct.get("collection_efficiency", 0.0)), 1)

    sec_incidents = int(sec.get("recent_incidents", 0) or 0)
    sec_score = round(max(40.0, 100.0 - sec_incidents * 10.0), 1)

    total_staff = int(hr.get("active_staff_strength", 0) or 0)
    on_duty = int(hr.get("on_duty_today", 0) or 0)
    hr_score = round(min(100.0, (on_duty / total_staff * 100.0)) if total_staff > 0 else 100.0, 1)

    low_stock = int(inv.get("low_stock_warnings", 0) or 0)
    inv_score = round(max(40.0, 100.0 - low_stock * 12.0), 1)

    raw = [
        ("Maintenance & Facility", f"Resolution Rate: {maint_score:.1f}% ({maint.get('resolved_tickets', 0)}/{maint.get('total_tickets', 0)})", maint_score, maint.get("health_status", "Good")),
        ("Housekeeping & Hygiene", f"Completion: {hk_score:.1f}% ({hk.get('completed_tasks', 0)}/{hk.get('total_tasks', 0)} tasks)", hk_score, hk.get("health_status", "Optimal")),
        ("Mess & Dining Service", f"Avg Rating: {mess_rating:.1f} / 5.0", mess_score, mess.get("health_status", "Good")),
        ("Accounts & Fee Collections", f"Collection Efficiency: {acct_score:.1f}%", acct_score, acct.get("health_status", "Strong Liquidity")),
        ("Security & Gate Operations", f"Visitors Today: {sec.get('today_visitors', 0)} | Weekly Incidents: {sec_incidents}", sec_score, sec.get("health_status", "Secure")),
        ("Human Resources", f"On Duty Today: {on_duty}/{total_staff} active staff", hr_score, hr.get("health_status", "Well Staffed")),
        ("Store & Inventory Control", f"Low Stock Items: {low_stock} | Pending POs: {inv.get('pending_purchase_orders', 0)}", inv_score, inv.get("health_status", "Well Stocked")),
        ("Front Desk & Reception", f"Open Leads: {rec.get('pending_enquiries', 0)} | Parcels: {rec.get('undelivered_parcels', 0)}", 90.0 if int(rec.get("undelivered_parcels", 0) or 0) < 5 else 75.0, rec.get("health_status", "Active Flow")),
    ]
    sorted_list = sorted(raw, key=lambda x: x[2], reverse=True)
    return [
        {
            "department": dept,
            "kpi": kpi,
            "score": score,
            "status": f"Rank #{idx + 1} ({health})",
        }
        for idx, (dept, kpi, score, health) in enumerate(sorted_list)
    ]


# ── Centralized Owner Administration: Users, Passwords, Global Search ──

def get_all_system_users(role_filter: str = None, search_term: str = None, actor=None) -> list[dict]:
    """Retrieve all user accounts across all 12 roles with active status."""
    verified = require_role(actor, "owner", "admin")
    conn = get_connection()
    try:
        cur = conn.cursor()
        sql = "SELECT id, username, email, role, full_name, phone, student_id, is_active, duty_shift, created_at FROM users WHERE 1=1"
        params = []
        if role_filter and role_filter.lower() != "all":
            sql += " AND role = ?"
            params.append(role_filter.lower().strip())
        if search_term and search_term.strip():
            term = f"%{search_term.strip().lower()}%"
            sql += " AND (lower(username) LIKE ? OR lower(coalesce(full_name, '')) LIKE ? OR lower(coalesce(email, '')) LIKE ? OR coalesce(student_id, '') LIKE ?)"
            params.extend([term, term, term, term])
        sql += " ORDER BY role ASC, id ASC;"

        rows = cur.execute(sql, params).fetchall()
        return [
            {
                "id": r[0],
                "username": r[1],
                "email": r[2] or "—",
                "role": r[3],
                "full_name": r[4] or r[1],
                "phone": r[5] or "—",
                "student_id": r[6] or "—",
                "is_active": bool(r[7]),
                "duty_shift": r[8] or "General Shift",
                "created_at": str(r[9])[:16] if r[9] else "—",
            }
            for r in rows
        ]
    finally:
        conn.close()

def create_staff_account(username: str, password: str, role: str, full_name: str, email: str = None, phone: str = None, duty_shift: str = "General Shift", actor=None) -> tuple[bool, str]:
    """Register a new staff or stakeholder account with hashed password and audit trail."""
    verified = require_role(actor, "owner")
    u_name = (username or "").strip().lower()
    if not u_name or len(u_name) < 3:
        return False, "Username must be at least 3 characters."
    if not password or len(password) < 6:
        return False, "Password must be at least 6 characters."
    if not role or role.lower() == "owner":
        return False, "Cannot register duplicate Owner role account."

    conn = get_connection()
    try:
        cur = conn.cursor()
        existing = cur.execute("SELECT id FROM users WHERE lower(username) = ?;", (u_name,)).fetchone()
        if existing:
            return False, f"Username '{u_name}' is already registered."

        pw_hash = hash_password(password)
        cur.execute(
            """
            INSERT INTO users (username, password_hash, role, full_name, email, phone, is_active, duty_shift)
            VALUES (?, ?, ?, ?, ?, ?, 1, ?);
            """,
            (u_name, pw_hash, role.lower().strip(), (full_name or u_name).strip(), (email or "").strip(), (phone or "").strip(), duty_shift.strip())
        )
        new_uid = cur.lastrowid

        # Insert audit log without exposing password
        cur.execute(
            """
            INSERT INTO audit_log (user_id, action, module, record_id, details)
            VALUES (?, ?, 'User Administration', ?, ?);
            """,
            (verified.get("id"), f"Created staff account '{u_name}' with role '{role}'", new_uid, f"Assigned role: {role}, shift: {duty_shift}")
        )
        conn.commit()
        return True, f"Account '{u_name}' registered successfully with role '{role}'."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to register account: {e}"
    finally:
        conn.close()

def toggle_user_active_status(user_id: int, actor=None) -> tuple[bool, str]:
    """Toggle employee account activation/deactivation."""
    verified = require_role(actor, "owner")
    if int(user_id) == int(verified.get("id")):
        return False, "Owner cannot deactivate own primary administrator account."

    conn = get_connection()
    try:
        cur = conn.cursor()
        row = cur.execute("SELECT username, is_active, role FROM users WHERE id = ?;", (user_id,)).fetchone()
        if not row:
            return False, f"User #{user_id} not found."

        u_name, is_act, role = row
        new_status = 0 if is_act else 1
        status_word = "Activated" if new_status else "Deactivated"

        cur.execute("UPDATE users SET is_active = ? WHERE id = ?;", (new_status, user_id))
        cur.execute(
            """
            INSERT INTO audit_log (user_id, action, module, record_id, details)
            VALUES (?, ?, 'User Administration', ?, ?);
            """,
            (verified.get("id"), f"{status_word} account '{u_name}'", user_id, f"Role: {role}, New is_active: {new_status}")
        )
        conn.commit()
        return True, f"Account '{u_name}' {status_word.lower()} successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update status: {e}"
    finally:
        conn.close()

def admin_reset_user_password(user_id: int, new_password: str, actor=None) -> tuple[bool, str]:
    """Reset user password with bcrypt hashing and audit logging (passwords never logged)."""
    verified = require_role(actor, "owner")
    if not new_password or len(new_password) < 6:
        return False, "New password must be at least 6 characters."

    conn = get_connection()
    try:
        cur = conn.cursor()
        row = cur.execute("SELECT username, role FROM users WHERE id = ?;", (user_id,)).fetchone()
        if not row:
            return False, f"User #{user_id} not found."

        u_name, role = row
        pw_hash = hash_password(new_password)
        cur.execute("UPDATE users SET password_hash = ? WHERE id = ?;", (pw_hash, user_id))
        cur.execute(
            """
            INSERT INTO audit_log (user_id, action, module, record_id, details)
            VALUES (?, ?, 'User Administration', ?, ?);
            """,
            (verified.get("id"), f"Reset password for account '{u_name}'", user_id, f"Role: {role} (Password securely updated)")
        )
        conn.commit()
        return True, f"Password for '{u_name}' has been reset successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to reset password: {e}"
    finally:
        conn.close()

def execute_global_erp_search(search_query: str, actor=None) -> dict:
    """Universal lookup searching students, staff, rooms, complaints, inventory, and visitors."""
    require_role(actor, "owner", "admin")
    q = (search_query or "").strip().lower()
    if not q or len(q) < 2:
        return {"total_matches": 0, "students": [], "staff": [], "rooms": [], "complaints": [], "inventory": [], "visitors": []}

    term = f"%{q}%"
    conn = get_connection()
    try:
        cur = conn.cursor()

        # 1. Students
        stu_rows = cur.execute(
            """
            SELECT id, student_id, name, course, room_number, phone, status
            FROM students
            WHERE lower(student_id) LIKE ? OR lower(name) LIKE ? OR lower(coalesce(room_number, '')) LIKE ?
            LIMIT 10;
            """,
            (term, term, term)
        ).fetchall()

        # 2. Staff / Users
        staff_rows = cur.execute(
            """
            SELECT id, username, full_name, role, phone, is_active
            FROM users
            WHERE lower(username) LIKE ? OR lower(coalesce(full_name, '')) LIKE ? OR lower(role) LIKE ?
            LIMIT 10;
            """,
            (term, term, term)
        ).fetchall()

        # 3. Rooms
        room_rows = cur.execute(
            """
            SELECT id, room_number, room_type, capacity, occupied_beds, status
            FROM rooms
            WHERE lower(room_number) LIKE ? OR lower(coalesce(room_type, '')) LIKE ?
            LIMIT 10;
            """,
            (term, term)
        ).fetchall()

        # 4. Complaints
        comp_rows = cur.execute(
            """
            SELECT c.id, c.category, c.description, c.priority, c.status, s.name
            FROM complaints c
            JOIN students s ON s.id = c.student_id
            WHERE lower(c.category) LIKE ? OR lower(c.description) LIKE ? OR lower(s.name) LIKE ?
            LIMIT 10;
            """,
            (term, term, term)
        ).fetchall()

        # 5. Inventory
        inv_rows = cur.execute(
            """
            SELECT id, item_code, item_name, quantity_on_hand, unit, unit_cost
            FROM inventory_items
            WHERE lower(item_code) LIKE ? OR lower(item_name) LIKE ?
            LIMIT 10;
            """,
            (term, term)
        ).fetchall()

        # 6. Visitors
        vis_rows = cur.execute(
            """
            SELECT id, visitor_name, purpose, vehicle_number, entry_time, status
            FROM visitor_logs
            WHERE lower(visitor_name) LIKE ? OR lower(coalesce(vehicle_number, '')) LIKE ?
            LIMIT 10;
            """,
            (term, term)
        ).fetchall()

        total = len(stu_rows) + len(staff_rows) + len(room_rows) + len(comp_rows) + len(inv_rows) + len(vis_rows)

        return {
            "total_matches": total,
            "query": q,
            "students": [{"id": r[0], "code": r[1], "name": r[2], "course": r[3], "room": r[4] or "Unassigned", "phone": r[5], "status": r[6]} for r in stu_rows],
            "staff": [{"id": r[0], "username": r[1], "name": r[2] or r[1], "role": r[3], "phone": r[4] or "—", "active": bool(r[5])} for r in staff_rows],
            "rooms": [{"id": r[0], "room_number": r[1], "type": r[2] or "Standard", "capacity": r[3], "occupied": r[4], "status": r[5]} for r in room_rows],
            "complaints": [{"id": r[0], "category": r[1], "desc": r[2][:40] + ("..." if len(r[2]) > 40 else ""), "priority": r[3], "status": r[4], "student": r[5]} for r in comp_rows],
            "inventory": [{"id": r[0], "code": r[1], "name": r[2], "qty": f"{r[3]} {r[4]}", "cost": f"₹{r[5]:,.0f}" if r[5] else "—"} for r in inv_rows],
            "visitors": [{"id": r[0], "name": r[1], "purpose": r[2], "vehicle": r[3] or "—", "entry": str(r[4])[:16] if r[4] else "—", "status": r[5]} for r in vis_rows],
        }
    finally:
        conn.close()


def get_active_emergency_alerts(limit=10, actor=None):
    """Retrieve recent campus emergency broadcasts and security incident logs."""
    require_role(actor, "owner", "admin", "guard")
    conn = get_connection()
    try:
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT id, incident_type, description, severity, guard_name, created_at, status
            FROM security_incidents
            ORDER BY id DESC
            LIMIT ?;
            """,
            (limit,)
        ).fetchall()
        return [
            {
                "id": r[0],
                "incident_type": r[1],
                "message": r[2],
                "severity": r[3],
                "logged_by_name": r[4] or "Campus Security",
                "created_at": str(r[5])[:19] if r[5] else "",
                "status": r[6],
            }
            for r in rows
        ]
    finally:
        conn.close()




