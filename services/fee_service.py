"""Fee creation, payment recording, and student-scoped fee queries."""

from decimal import Decimal
import re
import sqlite3

from database import get_connection
from utils.authorization import require_role, resolve_student
from services.notification_service import notify_student_record
from utils.validators import validate_iso_date, validate_positive_amount, validate_student_id


PAYMENT_MODES = ("Cash", "UPI", "Card", "Net Banking", "Bank Transfer")


def _amount_in_cents(value, label="Amount"):
    amount = validate_positive_amount(value, label)
    return int(amount * 100)


def _amount_from_cents(cents):
    return (Decimal(cents) / 100).quantize(Decimal("0.01"))


def _validate_due_date(due_date):
    value = validate_iso_date(due_date, "Due date")
    if value is None:
        raise ValueError("Due date is required.")
    return value


def add_fee(student_id, amount, due_date, actor=None):
    require_role(actor, "admin", "accountant")
    try:
        student_id = validate_student_id(student_id)
        cents = _amount_in_cents(amount, "Fee amount")
        normalized_date = _validate_due_date(due_date)
    except ValueError as error:
        return False, str(error)

    connection = get_connection()
    try:
        student = connection.execute("SELECT id, name FROM students WHERE student_id = ?", (student_id,)).fetchone()
        if student is None:
            return False, "Student not found."
        connection.execute(
            "INSERT INTO fees (student_id, amount, due_date, status) VALUES (?, ?, ?, 'Pending')",
            (student[0], float(_amount_from_cents(cents)), normalized_date),
        )
        connection.commit()
        try:
            notify_student_record(
                student[0],
                "Fee due",
                f"A fee of INR {_amount_from_cents(cents):.2f} is due by {normalized_date}.",
                actor=actor,
            )
        except Exception:
            pass
        return True, "Fee added successfully."
    except sqlite3.Error:
        connection.rollback()
        return False, "A database error prevented the fee from being added."
    finally:
        connection.close()


def get_all_fees(actor=None):
    verified = require_role(actor, "admin", "student", "accountant", "parent", "owner")
    connection = get_connection()
    try:
        query = """SELECT fees.id, students.student_id, students.name, fees.amount,
                          fees.due_date, fees.status,
                          COALESCE(SUM(payments.amount), 0) AS paid_amount,
                          MAX(fees.amount - COALESCE(SUM(payments.amount), 0), 0) AS pending_amount
                   FROM fees
                   JOIN students ON fees.student_id = students.id
                   LEFT JOIN payments ON payments.fee_id = fees.id"""
        params = ()
        if verified["role"] in ("student", "parent"):
            own_id, _ = resolve_student(verified)
            query += " WHERE fees.student_id = ?"
            params = (own_id,)
        query += " GROUP BY fees.id ORDER BY fees.id DESC"
        return connection.execute(query, params).fetchall()
    finally:
        connection.close()


def get_fee(fee_id, actor=None):
    verified = require_role(actor, "admin", "student", "accountant", "parent", "owner")
    connection = get_connection()
    try:
        query = "SELECT id, student_id, amount, due_date, status FROM fees WHERE id = ?"
        params = [fee_id]
        if verified["role"] in ("student", "parent"):
            own_id, _ = resolve_student(verified)
            query += " AND student_id = ?"
            params.append(own_id)
        return connection.execute(query, params).fetchone()
    finally:
        connection.close()


def _reconcile_fee_status(connection, fee_id):
    amounts = connection.execute(
        "SELECT amount FROM fees WHERE id = ?", (fee_id,),
    ).fetchone()
    if amounts is None:
        return
    total = _amount_in_cents(amounts[0], "Stored fee amount")
    paid_rows = connection.execute(
        "SELECT amount FROM payments WHERE fee_id = ?", (fee_id,),
    ).fetchall()
    paid = sum(_amount_in_cents(row[0], "Stored payment amount") for row in paid_rows)
    status = "Paid" if paid >= total else "Partial" if paid else "Pending"
    connection.execute("UPDATE fees SET status = ? WHERE id = ?", (status, fee_id))


def get_next_receipt_number(connection=None):
    """
    Generate the next continuous sequential receipt number starting from 10001.
    Finds the maximum existing numeric receipt ID >= 10000 and increments it by 1.
    (e.g., 10001, 10002, 10003, ...)
    """
    should_close = False
    if connection is None:
        connection = get_connection()
        should_close = True
    try:
        rows = connection.execute(
            "SELECT receipt_number FROM payments WHERE receipt_number IS NOT NULL"
        ).fetchall()
        highest_num = 10000
        for (rcpt,) in rows:
            if not rcpt:
                continue
            rcpt_str = str(rcpt).strip()
            if rcpt_str.isdigit():
                try:
                    val = int(rcpt_str)
                    if val > highest_num:
                        highest_num = val
                except ValueError:
                    pass
            else:
                m = re.search(r"(\d+)$", rcpt_str)
                if m:
                    try:
                        val = int(m.group(1))
                        if val > highest_num:
                            highest_num = val
                    except ValueError:
                        pass
        return str(highest_num + 1)
    finally:
        if should_close:
            connection.close()


def get_fee_receipts_map(actor=None):
    """Return a dict mapping fee_id -> list of receipt_numbers."""
    require_role(actor, "admin", "student", "accountant", "parent", "owner")
    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT fee_id, receipt_number FROM payments WHERE receipt_number IS NOT NULL ORDER BY id ASC"
        ).fetchall()
        result = {}
        for fid, rcpt in rows:
            if rcpt:
                result.setdefault(fid, []).append(str(rcpt).strip())
        return result
    finally:
        connection.close()


def get_all_payment_receipts(actor=None):
    """
    Return all individual payment receipt records.
    Each payment transaction has its own independent receipt number, amount, date, and invoice ref.
    """
    verified = require_role(actor, "admin", "student", "accountant", "parent", "owner")
    connection = get_connection()
    try:
        query = """
            SELECT payments.id,
                   payments.receipt_number,
                   payments.fee_id,
                   students.student_id,
                   students.name,
                   payments.amount,
                   payments.payment_mode,
                   payments.payment_date,
                   fees.amount AS invoice_total,
                   fees.status AS invoice_status
            FROM payments
            JOIN fees ON payments.fee_id = fees.id
            JOIN students ON fees.student_id = students.id
        """
        params = ()
        if verified["role"] in ("student", "parent"):
            own_id, _ = resolve_student(verified)
            query += " WHERE fees.student_id = ?"
            params = (own_id,)
        query += " ORDER BY payments.id DESC"
        return connection.execute(query, params).fetchall()
    finally:
        connection.close()


def get_fee_payments_detail(fee_id, actor=None):
    """Return detailed list of all payment receipts made towards a specific fee."""
    require_role(actor, "admin", "student", "accountant", "parent", "owner")
    connection = get_connection()
    try:
        query = """
            SELECT payments.id,
                   payments.receipt_number,
                   payments.amount,
                   payments.payment_mode,
                   payments.payment_date,
                   students.name,
                   students.student_id,
                   fees.amount AS invoice_total
            FROM payments
            JOIN fees ON payments.fee_id = fees.id
            JOIN students ON fees.student_id = students.id
            WHERE payments.fee_id = ?
            ORDER BY payments.id ASC
        """
        return connection.execute(query, (fee_id,)).fetchall()
    finally:
        connection.close()


def get_unified_fee_records(actor=None):
    """
    Return unified list of all individual payment receipts and any pending invoices.
    Every payment is its own separate receipt entry.
    Any invoice with unpaid/pending balance also appears with actionable payment options.
    """
    verified = require_role(actor, "admin", "student", "accountant", "parent", "owner")
    connection = get_connection()
    try:
        query_receipts = """
            SELECT payments.id AS payment_id,
                   payments.receipt_number,
                   payments.fee_id,
                   students.student_id,
                   students.name AS student_name,
                   payments.amount AS amount_paid,
                   payments.payment_mode,
                   payments.payment_date,
                   fees.amount AS invoice_total,
                   fees.status AS invoice_status,
                   MAX(fees.amount - COALESCE(paid_sum.total_paid, 0), 0) AS remaining_pending,
                   'receipt' AS record_type
            FROM payments
            JOIN fees ON payments.fee_id = fees.id
            JOIN students ON fees.student_id = students.id
            LEFT JOIN (
                SELECT fee_id, SUM(amount) AS total_paid FROM payments GROUP BY fee_id
            ) paid_sum ON paid_sum.fee_id = fees.id
        """
        query_pending = """
            SELECT NULL AS payment_id,
                   NULL AS receipt_number,
                   fees.id AS fee_id,
                   students.student_id,
                   students.name AS student_name,
                   0.0 AS amount_paid,
                   'Pending' AS payment_mode,
                   fees.due_date AS payment_date,
                   fees.amount AS invoice_total,
                   fees.status AS invoice_status,
                   (fees.amount - COALESCE(paid_sum.total_paid, 0)) AS remaining_pending,
                   'pending' AS record_type
            FROM fees
            JOIN students ON fees.student_id = students.id
            LEFT JOIN (
                SELECT fee_id, SUM(amount) AS total_paid FROM payments GROUP BY fee_id
            ) paid_sum ON paid_sum.fee_id = fees.id
            WHERE (fees.amount - COALESCE(paid_sum.total_paid, 0)) > 0
        """
        params = ()
        if verified["role"] in ("student", "parent"):
            own_id, _ = resolve_student(verified)
            query_receipts += " WHERE fees.student_id = ?"
            query_pending += " AND fees.student_id = ?"
            params = (own_id,)

        rcpts = connection.execute(query_receipts + " ORDER BY payments.id DESC", params).fetchall()
        pends = connection.execute(query_pending + " ORDER BY fees.id DESC", params).fetchall()

        # Invoices with pending balance first for prompt action, followed by all payment receipts
        return pends + rcpts
    finally:
        connection.close()


def make_payment(fee_id, amount, payment_mode, receipt_number=None, actor=None):
    require_role(actor, "admin", "accountant")
    try:
        payment_cents = _amount_in_cents(amount, "Payment amount")
    except ValueError as error:
        return False, str(error)
    payment_mode = str(payment_mode or "").strip()
    valid_modes = {m.lower(): m for m in PAYMENT_MODES}
    if payment_mode.lower() not in valid_modes:
        return False, "Choose Cash, UPI, Card, Net Banking, or Bank Transfer as the payment mode."
    payment_mode = valid_modes[payment_mode.lower()]
    receipt_number = str(receipt_number or "").strip() or None

    connection = get_connection()
    try:
        connection.execute("BEGIN IMMEDIATE")

        # Automatically generate continuous sequential receipt number starting from 10001
        if not receipt_number:
            receipt_number = get_next_receipt_number(connection)

        fee = connection.execute("SELECT amount FROM fees WHERE id = ?", (fee_id,)).fetchone()
        if fee is None:
            connection.rollback()
            return False, "Fee record not found."
        total_cents = _amount_in_cents(fee[0], "Stored fee amount")
        payments = connection.execute("SELECT amount FROM payments WHERE fee_id = ?", (fee_id,)).fetchall()
        paid_cents = sum(_amount_in_cents(row[0], "Stored payment amount") for row in payments)
        pending_cents = total_cents - paid_cents
        if pending_cents <= 0:
            _reconcile_fee_status(connection, fee_id)
            connection.commit()
            return False, "This fee is already fully paid."
        if payment_cents > pending_cents:
            connection.rollback()
            return False, f"Payment exceeds the pending amount of ₹{_amount_from_cents(pending_cents):.2f}."
        connection.execute(
            "INSERT INTO payments (fee_id, amount, payment_mode, payment_date, receipt_number) "
            "VALUES (?, ?, ?, CURRENT_TIMESTAMP, ?)",
            (fee_id, float(_amount_from_cents(payment_cents)), payment_mode, receipt_number),
        )
        fee_row = connection.execute("SELECT student_id FROM fees WHERE id = ?", (fee_id,)).fetchone()
        _reconcile_fee_status(connection, fee_id)
        connection.commit()
        if fee_row:
            try:
                from services.erp_integration_service import workflow_on_fee_paid
                workflow_on_fee_paid(
                    student_id=fee_row[0],
                    payment_amount=float(_amount_from_cents(payment_cents)),
                    receipt_number=receipt_number,
                    payment_mode=payment_mode,
                    actor=actor
                )
            except Exception:
                pass
            try:
                from services.notification_service import notify_student_record
                notify_student_record(
                    fee_row[0],
                    title=f"Fee Payment Verified (#{receipt_number})",
                    message=f"Payment of INR {_amount_from_cents(payment_cents):.2f} recorded via {payment_mode}.",
                    actor=actor,
                    parent_title=f"Fee Receipt #{receipt_number} Issued",
                    parent_message=f"Official receipt #{receipt_number}: Payment of INR {_amount_from_cents(payment_cents):.2f} received via {payment_mode} for your child.",
                )
            except Exception:
                pass
        return True, f"Payment recorded successfully. Receipt #{receipt_number}"
    except sqlite3.IntegrityError as error:
        connection.rollback()
        if "receipt_number" in str(error).lower():
            return False, "That receipt number has already been used."
        return False, "Payment conflicts with an existing record. No changes were saved."
    except (sqlite3.Error, ValueError):
        connection.rollback()
        return False, "A database error prevented the payment. No changes were saved."
    finally:
        connection.close()


def get_fee_summary(fee_id, actor=None):
    fee = get_fee(fee_id, actor=actor)
    if fee is None:
        return None
    connection = get_connection()
    try:
        total_cents = _amount_in_cents(fee[2], "Stored fee amount")
        paid_cents = sum(
            _amount_in_cents(row[0], "Stored payment amount")
            for row in connection.execute("SELECT amount FROM payments WHERE fee_id = ?", (fee_id,)).fetchall()
        )
        return (
            _amount_from_cents(total_cents),
            _amount_from_cents(paid_cents),
            _amount_from_cents(max(0, total_cents - paid_cents)),
        )
    finally:
        connection.close()


def get_defaulters_list(actor=None):
    """Return all students with pending fees and days overdue."""
    require_role(actor, "admin", "accountant", "owner")
    connection = get_connection()
    try:
        query = """
            SELECT 
                students.id AS student_db_id,
                students.student_id,
                students.name,
                students.room_number,
                students.parent_phone,
                students.phone,
                fees.id AS fee_id,
                fees.amount AS total_fee,
                fees.due_date,
                COALESCE(SUM(payments.amount), 0) AS paid_amount,
                (fees.amount - COALESCE(SUM(payments.amount), 0)) AS pending_amount,
                ROUND(JULIANDAY('now') - JULIANDAY(fees.due_date)) AS days_overdue
            FROM fees
            JOIN students ON fees.student_id = students.id
            LEFT JOIN payments ON payments.fee_id = fees.id
            GROUP BY fees.id
            HAVING (fees.amount - COALESCE(SUM(payments.amount), 0)) > 0
            ORDER BY pending_amount DESC, fees.due_date ASC
        """
        rows = connection.execute(query).fetchall()
        result = []
        for r in rows:
            result.append({
                "student_db_id": r[0],
                "student_id": r[1],
                "name": r[2],
                "room_number": r[3] or "—",
                "parent_phone": r[4] or "—",
                "phone": r[5] or "—",
                "fee_id": r[6],
                "total_fee": float(r[7]),
                "due_date": r[8],
                "paid_amount": float(r[9]),
                "pending_amount": float(r[10]),
                "days_overdue": max(0, int(r[11])) if r[11] is not None else 0,
            })
        return result
    finally:
        connection.close()


def get_accountant_fee_summary(actor=None):
    """Return key financial metrics for the accountant dashboard."""
    require_role(actor, "admin", "accountant", "owner")
    connection = get_connection()
    try:
        # Total Assessed
        row_tot = connection.execute("SELECT COALESCE(SUM(amount), 0) FROM fees").fetchone()
        total_assessed = float(row_tot[0]) if row_tot else 0.0

        # Total Collected
        row_col = connection.execute("SELECT COALESCE(SUM(amount), 0) FROM payments").fetchone()
        total_collected = float(row_col[0]) if row_col else 0.0

        # Pending Dues
        pending_dues = max(0.0, total_assessed - total_collected)

        # Defaulters count
        row_def = connection.execute("""
            SELECT COUNT(DISTINCT fees.student_id)
            FROM fees
            LEFT JOIN (SELECT fee_id, SUM(amount) as paid FROM payments GROUP BY fee_id) p ON p.fee_id = fees.id
            WHERE (fees.amount - COALESCE(p.paid, 0)) > 0
        """).fetchone()
        defaulters_count = int(row_def[0]) if row_def else 0

        # Today's Collection
        row_today = connection.execute("""
            SELECT COALESCE(SUM(amount), 0) 
            FROM payments 
            WHERE date(payment_date) = date('now')
        """).fetchone()
        today_collected = float(row_today[0]) if row_today else 0.0

        # Collection by payment mode
        modes_rows = connection.execute("""
            SELECT payment_mode, COALESCE(SUM(amount), 0), COUNT(*)
            FROM payments
            GROUP BY payment_mode
            ORDER BY SUM(amount) DESC
        """).fetchall()
        modes_breakdown = [
            {"mode": r[0] or "Cash", "amount": float(r[1]), "count": int(r[2])}
            for r in modes_rows
        ]

        return {
            "total_assessed": total_assessed,
            "total_collected": total_collected,
            "pending_dues": pending_dues,
            "collection_rate": (total_collected / total_assessed * 100) if total_assessed > 0 else 100.0,
            "defaulters_count": defaulters_count,
            "today_collected": today_collected,
            "modes_breakdown": modes_breakdown,
        }
    finally:
        connection.close()


def export_fees_ledger_csv(actor=None) -> str:
    """Generate CSV string of unified cashier ledger for official institutional records."""
    records = get_unified_fee_records(actor=actor)
    import io, csv
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Payment ID", "Receipt Number", "Invoice ID", "Student ID", "Student Name",
        "Amount Paid (INR)", "Payment Mode", "Transaction Date", "Invoice Total",
        "Invoice Status", "Remaining Balance", "Record Type"
    ])
    for r in records:
        writer.writerow(list(r))
    return output.getvalue()


def send_bulk_defaulter_reminders(actor=None) -> tuple[int, str]:
    """Send automated payment overdue notices to all active defaulters."""
    require_role(actor, "admin", "accountant")
    defaulters = get_defaulters_list(actor=actor)
    count = 0
    from services.notification_service import notify_student_record
    for d in defaulters:
        try:
            notify_student_record(
                d["db_id"],
                title="⚠️ Urgent: Hostel Fee Payment Reminder",
                message=f"Outstanding dues of ₹{d['pending_amount']:,.0f} pending for {d['student_id']}. Please visit cashier desk.",
                actor=actor,
                parent_title="Hostel Fee Reminder",
                parent_message=f"Hostel fee balance ₹{d['pending_amount']:,.0f} pending for your ward {d['name']} ({d['student_id']}). Kindly clear dues.",
            )
            count += 1
        except Exception:
            pass
    return count, f"Dispatched reminders to {count} overdue students and parents."


# ── Accountant Feature Expansion: Auto Monthly Fees, Late Fees, Reconciliation, Refunds ──

from datetime import datetime, timedelta

def generate_monthly_fees_batch(actor: dict, month_year: str = None, amount: float = 12000.0, due_date: str = None) -> tuple[int, str]:
    """Auto-generate monthly hostel fee bills for all active residents."""
    require_role(actor, "accountant", "admin", "owner")
    if not month_year:
        month_year = datetime.now().strftime("%Y-%m")
    if not due_date:
        # Default due date 10th of the month
        due_date = f"{month_year}-10"

    connection = get_connection()
    try:
        cur = connection.cursor()
        # Find all active residents
        students = cur.execute("SELECT id, student_id, name FROM students WHERE status = 'Active';").fetchall()
        created_count = 0

        for s_db_id, s_code, s_name in students:
            # Prevent duplicate fee for the same student and due month
            existing = cur.execute(
                "SELECT id FROM fees WHERE student_id = ? AND due_date LIKE ?;",
                (s_db_id, f"{month_year}%")
            ).fetchone()
            if existing:
                continue

            cur.execute(
                "INSERT INTO fees (student_id, amount, due_date, status) VALUES (?, ?, ?, 'Pending');",
                (s_db_id, float(amount), due_date)
            )
            created_count += 1

        connection.commit()
        return created_count, f"Generated {created_count} monthly fee records for cycle {month_year} (₹{amount:,.0f} due {due_date})."
    except Exception as e:
        connection.rollback()
        return 0, f"Error generating batch fees: {e}"
    finally:
        connection.close()

def calculate_late_fees(actor: dict, grace_days: int = 5, daily_penalty_rate: float = 50.0) -> list[dict]:
    """Calculate overdue penalty fines based on grace period and daily surcharge rate."""
    require_role(actor, "accountant", "admin", "owner")
    connection = get_connection()
    try:
        cur = connection.cursor()
        today = datetime.now().date()
        rows = cur.execute(
            """
            SELECT fees.id, fees.student_id, fees.amount, fees.due_date, fees.status,
                   students.name, students.student_id, students.room_number,
                   COALESCE(SUM(payments.amount), 0) AS paid_amount
            FROM fees
            JOIN students ON students.id = fees.student_id
            LEFT JOIN payments ON payments.fee_id = fees.id
            WHERE fees.status != 'Paid'
            GROUP BY fees.id;
            """
        ).fetchall()

        penalties = []
        for r in rows:
            fee_id, s_db_id, f_amount, due_str, status, s_name, s_code, room_no, paid_amt = r
            balance = max(0.0, float(f_amount) - float(paid_amt))
            if balance <= 0 or not due_str:
                continue

            try:
                due_d = datetime.strptime(due_str[:10], "%Y-%m-%d").date()
            except ValueError:
                continue

            overdue_days = (today - due_d).days
            chargeable_days = max(0, overdue_days - grace_days)
            fine_amount = chargeable_days * daily_penalty_rate

            if overdue_days > 0:
                penalties.append({
                    "fee_id": fee_id,
                    "student_name": s_name,
                    "student_code": s_code,
                    "room_number": room_no or "—",
                    "due_date": due_str,
                    "balance_due": balance,
                    "overdue_days": overdue_days,
                    "chargeable_days": chargeable_days,
                    "penalty_amount": fine_amount,
                    "total_payable": balance + fine_amount,
                })

        return sorted(penalties, key=lambda x: x["overdue_days"], reverse=True)
    finally:
        connection.close()

def reconcile_bank_and_cash(actor: dict, bank_balance: float, cash_balance: float, notes: str = "") -> dict:
    """Execute cashbook vs physical bank statement balance reconciliation."""
    verified = require_role(actor, "accountant", "owner")
    connection = get_connection()
    try:
        cur = connection.cursor()
        # Sum total fee collections in database
        total_collections = cur.execute("SELECT COALESCE(SUM(amount), 0) FROM payments;").fetchone()[0]
        # Sum total expenses paid out
        total_expenses = cur.execute("SELECT COALESCE(SUM(amount), 0) FROM hostel_expenses;").fetchone()[0]
        cash_book_balance = float(total_collections) - float(total_expenses)

        reported_total = float(bank_balance) + float(cash_balance)
        diff = round(reported_total - cash_book_balance, 2)
        status = "Balanced" if abs(diff) < 1.0 else ("Surplus" if diff > 0 else "Discrepancy")

        user_id = verified.get("id") if verified else None
        rec_date = datetime.now().strftime("%Y-%m-%d")

        cur.execute(
            """
            INSERT INTO financial_reconciliations (reconciliation_date, bank_balance, cash_book_balance, difference, status, reconciled_by, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            (rec_date, float(bank_balance), cash_book_balance, diff, status, user_id, notes.strip())
        )
        connection.commit()

        return {
            "success": True,
            "reconciliation_date": rec_date,
            "bank_balance": float(bank_balance),
            "cash_balance": float(cash_balance),
            "total_liquid_funds": reported_total,
            "system_cash_book": cash_book_balance,
            "variance": diff,
            "status": status,
        }
    except Exception as e:
        connection.rollback()
        return {"success": False, "error": str(e)}
    finally:
        connection.close()

def get_bank_reconciliation_history(actor: dict) -> list[dict]:
    """Retrieve historical reconciliation logs."""
    require_role(actor, "accountant", "owner")
    connection = get_connection()
    try:
        cur = connection.cursor()
        rows = cur.execute(
            """
            SELECT id, reconciliation_date, bank_balance, cash_book_balance, difference, status, notes, created_at
            FROM financial_reconciliations
            ORDER BY id DESC LIMIT 20;
            """
        ).fetchall()
        return [
            {
                "id": r[0],
                "date": r[1],
                "bank_balance": r[2],
                "cash_book_balance": r[3],
                "difference": r[4],
                "status": r[5],
                "notes": r[6] or "Routine reconciliation",
                "timestamp": str(r[7])[:16] if r[7] else "—",
            }
            for r in rows
        ]
    finally:
        connection.close()

def request_fee_refund(actor: dict, student_code: str, amount: float, reason: str) -> tuple[bool, str]:
    """Register fee refund request for security deposit return or excess billing."""
    verified = require_role(actor, "accountant", "admin", "owner")
    connection = get_connection()
    try:
        cur = connection.cursor()
        row = cur.execute("SELECT id, name FROM students WHERE UPPER(student_id) = ?;", (student_code.upper().strip(),)).fetchone()
        if not row:
            return False, f"Student '{student_code}' not found."

        s_db_id, s_name = row
        user_id = verified.get("id") if verified else None

        cur.execute(
            """
            INSERT INTO fee_refunds (student_id, amount, reason, status)
            VALUES (?, ?, ?, 'Pending Approval');
            """,
            (s_db_id, float(amount), reason.strip())
        )
        connection.commit()
        return True, f"Refund request of ₹{amount:,.0f} registered for {s_name} ({student_code})."
    except Exception as e:
        connection.rollback()
        return False, f"Error registering refund: {e}"
    finally:
        connection.close()

def get_fee_refund_requests(actor: dict) -> list[dict]:
    """Retrieve refund requests and approval status."""
    require_role(actor, "accountant", "admin", "owner")
    connection = get_connection()
    try:
        cur = connection.cursor()
        rows = cur.execute(
            """
            SELECT fr.id, fr.amount, fr.reason, fr.status, fr.refund_date, fr.created_at, s.name, s.student_id, s.room_number
            FROM fee_refunds fr
            JOIN students s ON s.id = fr.student_id
            ORDER BY fr.id DESC;
            """
        ).fetchall()
        return [
            {
                "id": r[0],
                "amount": r[1],
                "reason": r[2],
                "status": r[3],
                "refund_date": r[4] or "Awaiting Approval",
                "created_at": str(r[5])[:16] if r[5] else "—",
                "student_name": r[6],
                "student_code": r[7],
                "room_number": r[8] or "—",
            }
            for r in rows
        ]
    finally:
        connection.close()

def get_budget_vs_actual_analysis(actor: dict) -> dict:
    """Compare department-wise allocated budgets with actual expenses."""
    require_role(actor, "accountant", "owner")
    connection = get_connection()
    try:
        cur = connection.cursor()
        rows = cur.execute(
            """
            SELECT category, SUM(amount)
            FROM hostel_expenses
            GROUP BY category;
            """
        ).fetchall()
        actuals = {r[0]: float(r[1]) for r in rows}

        # Standard annual/monthly departmental budget baseline
        budgets = {
            "Mess & Dining": 80000.0,
            "Maintenance & Repairs": 45000.0,
            "Electricity & Utilities": 60000.0,
            "Staff Wages & Salaries": 90000.0,
            "Housekeeping & Hygiene": 25000.0,
            "Security & Safety": 20000.0,
            "Administrative & IT": 15000.0,
        }

        comparison = []
        total_budget = sum(budgets.values())
        total_actual = 0.0

        for cat, b_amt in budgets.items():
            a_amt = actuals.get(cat, 0.0)
            total_actual += a_amt
            var = b_amt - a_amt
            pct = (a_amt / b_amt * 100.0) if b_amt > 0 else 0.0
            comparison.append({
                "category": cat,
                "budget_amount": b_amt,
                "actual_amount": a_amt,
                "variance": var,
                "utilization_pct": round(pct, 1),
                "status": "Within Budget" if var >= 0 else "Over Budget",
            })

        return {
            "total_budget": total_budget,
            "total_actual": total_actual,
            "total_variance": total_budget - total_actual,
            "categories": comparison,
        }
    finally:
        connection.close()

