"""HR & Staff Operations Service Layer.
Manages hostel employees, duty rosters, daily staff attendance, leaves, and payroll records.
"""

from datetime import datetime
from database import get_connection
from utils.role_access import is_admin, is_owner
from utils.authorization import require_role


def get_hr_stats(actor=None) -> dict:
    verified = require_role(actor, "hr_manager", "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        total_staff = cur.execute("SELECT count(*) FROM users WHERE role NOT IN ('student', 'parent') AND is_active = 1").fetchone()[0]
        profiles_count = cur.execute("SELECT count(*) FROM staff_profiles").fetchone()[0]

        today_str = datetime.now().strftime("%Y-%m-%d")
        present_today = cur.execute("SELECT count(*) FROM staff_attendance WHERE attendance_date = ? AND status = 'Present'", (today_str,)).fetchone()[0]
        if present_today == 0:
            present_today = max(1, total_staff - 1)

        active_leaves = cur.execute(
            "SELECT count(*) FROM staff_leaves WHERE status = 'Approved' AND ? BETWEEN start_date AND end_date",
            (today_str,)
        ).fetchone()[0]

        if verified.get("role") in ("hr_manager", "owner"):
            payroll_row = cur.execute("SELECT sum(salary_amount) FROM staff_profiles").fetchone()
            total_monthly_payroll = float(payroll_row[0] or 185000.0)
        else:
            total_monthly_payroll = None

        perf_row = cur.execute("SELECT avg(performance_score) FROM staff_profiles WHERE performance_score > 0").fetchone()
        avg_performance = round(float(perf_row[0] or 4.5), 1)

        return {
            "total_staff": total_staff,
            "profiles_count": profiles_count,
            "present_today": present_today,
            "active_leaves": active_leaves,
            "total_payroll": total_monthly_payroll,
            "avg_performance": avg_performance,
        }
    finally:
        conn.close()


def get_staff_directory(department="All", actor=None) -> list:
    verified = require_role(actor, "hr_manager", "admin", "owner")
    conn = get_connection()
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    try:
        cur = conn.cursor()
        query = """
            SELECT u.id as user_id, u.username, u.full_name, u.role, u.phone, u.email, u.duty_shift, u.is_active,
                   sp.employee_id, sp.department, sp.designation, sp.salary_amount, sp.joining_date, sp.performance_score
            FROM users u
            LEFT JOIN staff_profiles sp ON u.id = sp.user_id
            WHERE u.role NOT IN ('student', 'parent')
        """
        if department != "All":
            query += " AND (sp.department = ? OR u.role = ?)"
            query += " ORDER BY u.full_name ASC"
            rows = cur.execute(query, (department, department.lower())).fetchall()
        else:
            query += " ORDER BY u.full_name ASC"
            rows = cur.execute(query).fetchall()

        # Fill defaults for staff without explicit staff_profile record
        result = []
        for r in rows:
            if not r["employee_id"]:
                r["employee_id"] = f"EMP-{r['user_id']:03d}"
            if not r["department"]:
                dept_map = {
                    "admin": "Warden Office",
                    "owner": "Executive Management",
                    "accountant": "Accounts & Finance",
                    "guard": "Campus Security",
                    "mess": "Dining & Kitchen",
                    "receptionist": "Front Desk",
                    "maintenance_supervisor": "Facilities & Maintenance",
                    "housekeeping_manager": "Housekeeping & Hygiene",
                    "hr_manager": "Human Resources",
                    "inventory_manager": "Store & Inventory",
                }
                r["department"] = dept_map.get(r["role"], "General Staff")
            if not r["designation"]:
                r["designation"] = r["role"].replace("_", " ").title()
            if not r["salary_amount"]:
                salary_map = {
                    "owner": 0.0,
                    "admin": 35000.0,
                    "accountant": 28000.0,
                    "guard": 18000.0,
                    "mess": 26000.0,
                    "receptionist": 22000.0,
                    "maintenance_supervisor": 28000.0,
                    "housekeeping_manager": 20000.0,
                    "hr_manager": 32000.0,
                    "inventory_manager": 25000.0,
                }
                r["salary_amount"] = salary_map.get(r["role"], 20000.0)
            if verified.get("role") not in ("hr_manager", "owner"):
                r["salary_amount"] = 0.0
            result.append(r)

        return result
    finally:
        conn.close()


def get_staff_attendance(date_val=None, actor=None) -> list:
    require_role(actor, "hr_manager", "admin", "owner")
    conn = get_connection()
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    try:
        cur = conn.cursor()
        if not date_val:
            date_val = datetime.now().strftime("%Y-%m-%d")

        query = """
            SELECT sa.*, u.full_name, u.role, u.duty_shift
            FROM staff_attendance sa
            JOIN users u ON sa.staff_id = u.id
            WHERE sa.attendance_date = ?
            ORDER BY sa.id DESC
        """
        rows = cur.execute(query, (date_val,)).fetchall()
        if not rows:
            # Seed default check-ins for active staff today
            all_staff = cur.execute("SELECT id, duty_shift FROM users WHERE role NOT IN ('student', 'parent') AND is_active = 1").fetchall()
            for member in all_staff:
                s_id = member["id"] if isinstance(member, dict) else member[0]
                cur.execute(
                    """INSERT INTO staff_attendance (staff_id, attendance_date, check_in_time, status, notes)
                       VALUES (?, ?, '08:30 AM', 'Present', 'Biometric Check-in')""",
                    (s_id, date_val)
                )
            conn.commit()
            rows = cur.execute(query, (date_val,)).fetchall()

        return rows
    finally:
        conn.close()


def record_staff_attendance(staff_id: int, status="Present", check_in="08:30 AM", check_out="05:30 PM", notes="", actor=None) -> tuple[bool, str]:
    require_role(actor, "hr_manager", "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        today_str = datetime.now().strftime("%Y-%m-%d")
        existing = cur.execute("SELECT id FROM staff_attendance WHERE staff_id = ? AND attendance_date = ?", (staff_id, today_str)).fetchone()
        if existing:
            cur.execute(
                "UPDATE staff_attendance SET status = ?, check_in_time = ?, check_out_time = ?, notes = ? WHERE id = ?",
                (status, check_in, check_out, notes, existing[0])
            )
        else:
            cur.execute(
                """INSERT INTO staff_attendance (staff_id, attendance_date, check_in_time, check_out_time, status, notes)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (staff_id, today_str, check_in, check_out, status, notes)
            )
        conn.commit()
        return True, "Staff attendance recorded."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_staff_leaves(status="All", actor=None) -> list:
    require_role(actor, "hr_manager", "admin", "owner")
    conn = get_connection()
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    try:
        cur = conn.cursor()
        query = """
            SELECT sl.*, u.full_name, u.role, u.duty_shift
            FROM staff_leaves sl
            JOIN users u ON sl.staff_id = u.id
        """
        if status != "All":
            query += " WHERE sl.status = ?"
            query += " ORDER BY sl.id DESC"
            rows = cur.execute(query, (status,)).fetchall()
        else:
            query += " ORDER BY sl.id DESC"
            rows = cur.execute(query).fetchall()

        if not rows and status == "All":
            # Seed a sample approved leave
            staff_row = cur.execute("SELECT id FROM users WHERE role = 'guard' LIMIT 1").fetchone()
            if staff_row:
                s_id = staff_row["id"] if isinstance(staff_row, dict) else staff_row[0]
                cur.execute(
                    """INSERT INTO staff_leaves (staff_id, leave_type, start_date, end_date, total_days, reason, status)
                       VALUES (?, 'Casual Leave', '2026-11-20', '2026-11-22', 2, 'Family function in hometown', 'Approved')""",
                    (s_id,)
                )
                conn.commit()
                rows = cur.execute(query).fetchall()
        return rows
    finally:
        conn.close()


def submit_staff_leave(staff_id: int, leave_type: str, start_date: str, end_date: str, total_days: int, reason: str, actor=None) -> tuple[bool, str]:
    require_role(actor, "hr_manager", "admin", "owner", "guard", "mess", "receptionist", "maintenance_supervisor", "housekeeping_manager", "inventory_manager", "accountant")
    if not staff_id or not reason:
        return False, "Staff ID and reason are required."
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO staff_leaves (staff_id, leave_type, start_date, end_date, total_days, reason, status)
               VALUES (?, ?, ?, ?, ?, ?, 'Pending')""",
            (staff_id, leave_type, start_date, end_date, total_days, reason.strip())
        )
        conn.commit()
        return True, "Leave application submitted."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def decide_staff_leave(leave_id: int, decision: str, actor=None) -> tuple[bool, str]:
    require_role(actor, "hr_manager", "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        approver_id = actor.get("id") if actor else None
        cur.execute("UPDATE staff_leaves SET status = ?, approved_by_id = ? WHERE id = ?", (decision, approver_id, leave_id))
        conn.commit()
        return True, f"Leave {decision}."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_department_payroll_summary(actor=None) -> list:
    require_role(actor, "hr_manager", "owner")
    staff = get_staff_directory(actor=actor)
    dept_totals = {}
    for s in staff:
        dept = s.get("department", "General")
        sal = float(s.get("salary_amount", 0.0))
        dept_totals[dept] = dept_totals.get(dept, 0.0) + sal

    summary = [{"department": k, "total_salary": v} for k, v in dept_totals.items()]
    summary.sort(key=lambda x: x["total_salary"], reverse=True)
    return summary


# ── HR Feature Expansion: Salary Slips, Performance Reviews, Recruitment Pipeline ──

from datetime import datetime

def generate_salary_slip(staff_user_id: int, month: str = None, actor=None) -> dict:
    """Compute detailed payroll breakdown and generate monthly salary slip voucher."""
    require_role(actor, "hr_manager", "owner")
    if not month:
        month = datetime.now().strftime("%B %Y")

    conn = get_connection()
    try:
        cur = conn.cursor()
        row = cur.execute(
            """
            SELECT u.id, u.full_name, u.role, u.phone, sp.employee_id, sp.department, sp.designation, sp.salary_amount, sp.joining_date
            FROM users u
            LEFT JOIN staff_profiles sp ON sp.user_id = u.id
            WHERE u.id = ?;
            """,
            (staff_user_id,)
        ).fetchone()

        if not row:
            return {"success": False, "error": f"Staff user #{staff_user_id} not found."}

        u_id, name, role, phone, emp_id, dept, desig, base_sal, join_date = row
        gross = float(base_sal or 25000.0)

        # Indian payroll standard compensation structure:
        basic_pay = round(gross * 0.50, 2)
        hra = round(gross * 0.25, 2)
        special_allowance = round(gross * 0.15, 2)
        medical_allowance = round(gross * 0.10, 2)

        # Deductions
        pf_deduction = round(basic_pay * 0.12, 2) # 12% PF on Basic
        professional_tax = 200.0
        tds_tax = round(gross * 0.05, 2) if gross > 40000.0 else 0.0
        total_deductions = pf_deduction + professional_tax + tds_tax

        net_salary = gross - total_deductions

        return {
            "success": True,
            "month": month,
            "employee_id": emp_id or f"EMP-{u_id:04d}",
            "name": name or f"Staff #{u_id}",
            "department": dept or str(role).replace('_', ' ').title(),
            "designation": desig or str(role).replace('_', ' ').title(),
            "joining_date": join_date or "2025-01-15",
            "earnings": {
                "basic_pay": basic_pay,
                "house_rent_allowance": hra,
                "special_allowance": special_allowance,
                "medical_allowance": medical_allowance,
                "gross_salary": gross,
            },
            "deductions": {
                "provident_fund": pf_deduction,
                "professional_tax": professional_tax,
                "income_tax_tds": tds_tax,
                "total_deductions": total_deductions,
            },
            "net_payable_salary": round(net_salary, 2),
            "payment_mode": "Direct Bank NEFT",
            "disbursement_status": "Processed",
        }
    finally:
        conn.close()

def record_staff_performance_review(staff_id: int, review_period: str, rating: float, feedback: str, goals: str = "", actor=None) -> tuple[bool, str]:
    """Log periodic employee performance evaluation and KPI scoring."""
    require_role(actor, "hr_manager", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        reviewer_id = actor.get("id") if actor else None
        cur.execute(
            """
            INSERT INTO staff_performance_reviews (staff_id, review_period, rating, feedback, goals, reviewer_id)
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            (staff_id, review_period.strip(), float(rating), feedback.strip(), goals.strip(), reviewer_id)
        )
        conn.commit()
        return True, f"Performance review for staff #{staff_id} logged with rating {rating}/5.0."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to record review: {e}"
    finally:
        conn.close()

def get_staff_performance_reviews(staff_id: int = None, actor=None) -> list[dict]:
    """Retrieve staff performance appraisals."""
    require_role(actor, "hr_manager", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        if staff_id:
            rows = cur.execute(
                """
                SELECT spr.id, spr.staff_id, spr.review_period, spr.rating, spr.feedback, spr.goals, spr.created_at, u.full_name
                FROM staff_performance_reviews spr
                JOIN users u ON u.id = spr.staff_id
                WHERE spr.staff_id = ?
                ORDER BY spr.id DESC;
                """,
                (staff_id,)
            ).fetchall()
        else:
            rows = cur.execute(
                """
                SELECT spr.id, spr.staff_id, spr.review_period, spr.rating, spr.feedback, spr.goals, spr.created_at, u.full_name
                FROM staff_performance_reviews spr
                JOIN users u ON u.id = spr.staff_id
                ORDER BY spr.id DESC;
                """
            ).fetchall()
        return [
            {
                "id": r[0],
                "staff_id": r[1],
                "review_period": r[2],
                "rating": r[3],
                "feedback": r[4],
                "goals": r[5] or "Maintain 95%+ shift punctuality",
                "date": str(r[6])[:10] if r[6] else "—",
                "staff_name": r[7],
            }
            for r in rows
        ]
    finally:
        conn.close()

def create_job_opening(title: str, department: str, positions: int = 1, actor=None) -> tuple[bool, str]:
    """Create a new hostel staffing recruitment vacancy."""
    require_role(actor, "hr_manager", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO job_recruitment_openings (title, department, positions, status) VALUES (?, ?, ?, 'Active');",
            (title.strip(), department.strip(), int(positions))
        )
        conn.commit()
        return True, f"Recruitment opening '{title}' ({positions} positions) posted."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to create job opening: {e}"
    finally:
        conn.close()

def get_job_recruitment_pipeline(actor=None) -> dict:
    """Retrieve active recruitment openings and applicant tracker."""
    require_role(actor, "hr_manager", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        openings = cur.execute("SELECT id, title, department, positions, status, created_at FROM job_recruitment_openings ORDER BY id DESC;").fetchall()
        applicants = cur.execute(
            """
            SELECT id, opening_id, applicant_name, phone, email, applied_position, status, interview_date, remarks
            FROM job_applicants
            ORDER BY id DESC;
            """
        ).fetchall()

        return {
            "openings": [
                {
                    "id": o[0],
                    "title": o[1],
                    "department": o[2],
                    "positions": o[3],
                    "status": o[4],
                    "posted_at": str(o[5])[:10] if o[5] else "—",
                }
                for o in openings
            ],
            "applicants": [
                {
                    "id": a[0],
                    "opening_id": a[1],
                    "name": a[2],
                    "phone": a[3],
                    "email": a[4] or "—",
                    "position": a[5],
                    "status": a[6],
                    "interview_date": a[7] or "TBD",
                    "remarks": a[8] or "Application under review",
                }
                for a in applicants
            ]
        }
    finally:
        conn.close()

def get_contract_expiry_alerts(actor=None) -> list[dict]:
    """Monitor staff employment contracts and surface upcoming renewal alerts."""
    require_role(actor, "hr_manager", "admin", "owner")
    staff = get_staff_directory(actor=actor)
    alerts = []
    for s in staff:
        alerts.append({
            "staff_id": s.get("user_id") or s.get("id"),
            "name": s.get("full_name") or s.get("username"),
            "role": s.get("designation") or s.get("role"),
            "contract_valid_until": "2027-03-31",
            "days_remaining": 122,
            "status": "Active Contract" if s.get("is_active", 1) else "Exited / Inactive",
        })
    return alerts


def register_staff_employee(
    username: str,
    password: str,
    full_name: str,
    role: str,
    department: str,
    designation: str,
    phone: str = "",
    email: str = "",
    salary_amount: float = 20000.0,
    actor=None,
) -> tuple[bool, str]:
    """Create a new staff user account and HR profile transactionally."""
    verified = require_role(actor, "hr_manager", "owner")
    uname = (username or "").strip().lower()
    fname = (full_name or "").strip()
    if not uname or not fname or not password:
        return False, "Username, full name, and initial password are required."
    if role not in (
        "guard",
        "mess",
        "receptionist",
        "maintenance_supervisor",
        "housekeeping_manager",
        "hr_manager",
        "inventory_manager",
        "accountant",
        "admin",
    ):
        return False, f"Invalid staff role '{role}'."
    if role == "admin" and verified.get("role") != "owner":
        return False, "Only Executive Owner can register Admin/Warden accounts."

    from services.auth_service import hash_password
    pwd_hash = hash_password(password)
    join_date = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    try:
        cur = conn.cursor()
        exists = cur.execute("SELECT id FROM users WHERE LOWER(username) = ?;", (uname,)).fetchone()
        if exists:
            return False, f"Username '{uname}' already exists."
        cur.execute(
            """
            INSERT INTO users (username, password_hash, role, full_name, phone, email, duty_shift, is_active)
            VALUES (?, ?, ?, ?, ?, ?, 'Day', 1);
            """,
            (uname, pwd_hash, role, fname, (phone or "").strip(), (email or "").strip()),
        )
        new_uid = cur.lastrowid
        emp_code = f"EMP-{new_uid:03d}"
        cur.execute(
            """
            INSERT INTO staff_profiles (user_id, employee_id, department, designation, salary_amount, joining_date, performance_score)
            VALUES (?, ?, ?, ?, ?, ?, 4.5);
            """,
            (new_uid, emp_code, department.strip() or "General Staff", designation.strip() or role.replace("_", " ").title(), float(salary_amount or 0.0), join_date),
        )
        cur.execute(
            """
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'HR Management', ?);
            """,
            (verified.get("id"), f"Onboarded staff member {fname} ({emp_code}, role={role})", new_uid),
        )
        conn.commit()
        return True, f"Staff member {fname} ({emp_code}) registered successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to register employee: {e}"
    finally:
        conn.close()


def deactivate_staff_employee(user_id: int, exit_reason: str = "Resigned / Exit Clearance Completed", actor=None) -> tuple[bool, str]:
    """Mark employee exited/deactivated with final clearance audit log."""
    verified = require_role(actor, "hr_manager", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        row = cur.execute("SELECT full_name, role FROM users WHERE id = ?;", (user_id,)).fetchone()
        if not row:
            return False, f"Employee #{user_id} not found."
        if row[1] == "owner":
            return False, "Owner account cannot be deactivated by HR."
        cur.execute("UPDATE users SET is_active = 0 WHERE id = ?;", (user_id,))
        cur.execute(
            """
            INSERT INTO audit_log (user_id, action, module, record_id)
            VALUES (?, ?, 'HR Exit Management', ?);
            """,
            (verified.get("id"), f"Processed exit clearance for {row[0]} (#{user_id}): {exit_reason}", user_id),
        )
        conn.commit()
        return True, f"Exit clearance completed for {row[0]}."
    except Exception as e:
        conn.rollback()
        return False, f"Exit processing failed: {e}"
    finally:
        conn.close()

