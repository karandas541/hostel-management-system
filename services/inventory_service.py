"""Inventory & Central Store Operations Service Layer.
Manages general hostel inventory (stationery, furniture, electrical, cleaning supplies),
purchase orders, vendor directory, and stock issuance.
"""

from datetime import datetime
from database import get_connection
from utils.authorization import require_role


def get_inventory_stats(actor=None) -> dict:
    conn = get_connection()
    try:
        cur = conn.cursor()
        total_items = cur.execute("SELECT count(*) FROM inventory_items").fetchone()[0]
        low_stock = cur.execute("SELECT count(*) FROM inventory_items WHERE quantity_on_hand <= min_threshold").fetchone()[0]

        val_row = cur.execute("SELECT sum(quantity_on_hand * unit_cost) FROM inventory_items").fetchone()
        total_valuation = float(val_row[0] or 0.0)

        pending_pos = cur.execute("SELECT count(*) FROM purchase_orders WHERE status IN ('Draft', 'Pending Approval', 'Issued')").fetchone()[0]
        active_vendors = cur.execute("SELECT count(*) FROM vendors WHERE is_active = 1").fetchone()[0]

        return {
            "total_items": total_items,
            "low_stock": low_stock,
            "total_valuation": total_valuation,
            "pending_pos": pending_pos,
            "active_vendors": active_vendors,
        }
    finally:
        conn.close()


def get_inventory_items(category_filter="All", search_query="", actor=None) -> list:
    conn = get_connection()
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    try:
        cur = conn.cursor()
        query = """
            SELECT ii.*, ic.category_name, v.vendor_name
            FROM inventory_items ii
            LEFT JOIN inventory_categories ic ON ii.category_id = ic.id
            LEFT JOIN vendors v ON ii.preferred_vendor_id = v.id
            WHERE 1=1
        """
        params = []
        if category_filter != "All":
            query += " AND ic.category_name = ?"
            params.append(category_filter)
        if search_query:
            query += " AND (ii.item_name LIKE ? OR ii.item_code LIKE ?)"
            params.extend([f"%{search_query}%", f"%{search_query}%"])

        query += " ORDER BY ii.id DESC"
        rows = cur.execute(query, params).fetchall()
        return rows
    finally:
        conn.close()


def add_inventory_item(
    item_code: str,
    item_name: str,
    category_id: int,
    unit: str,
    quantity_on_hand: int,
    min_threshold: int,
    unit_cost: float,
    location: str = "Store Room A",
    actor=None,
) -> tuple[bool, str]:
    if not item_code or not item_name:
        return False, "Item code and item name are required."
    conn = get_connection()
    try:
        cur = conn.cursor()
        today_str = datetime.now().strftime("%Y-%m-%d")
        cur.execute(
            """INSERT INTO inventory_items
               (item_code, item_name, category_id, unit, quantity_on_hand, min_threshold, unit_cost, location, last_restocked_date)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (item_code.strip(), item_name.strip(), category_id, unit.strip(), quantity_on_hand, min_threshold, unit_cost, location.strip(), today_str)
        )
        conn.commit()
        return True, f"Item {item_name} added to inventory."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def update_item_stock(
    item_id: int,
    delta_qty: int,
    transaction_type: str = "Issue",
    issued_to_name: str = "",
    department: str = "",
    notes: str = "",
    actor=None,
) -> tuple[bool, str]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        curr_row = cur.execute("SELECT quantity_on_hand, item_name FROM inventory_items WHERE id = ?", (item_id,)).fetchone()
        if not curr_row:
            return False, "Inventory item not found."
        curr_qty = curr_row[0]

        if "issued" in transaction_type.lower() or "outward" in transaction_type.lower() or "write-off" in transaction_type.lower() or transaction_type == "Issue":
            new_qty = curr_qty - abs(delta_qty)
            if new_qty < 0:
                return False, f"Insufficient stock. Available: {curr_qty}"
        else:
            new_qty = curr_qty + abs(delta_qty)

        cur.execute("UPDATE inventory_items SET quantity_on_hand = ? WHERE id = ?", (new_qty, item_id))

        today_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        user_id = actor.get("id") if actor else None
        cur.execute(
            """INSERT INTO inventory_transactions
               (item_id, transaction_type, quantity, issued_to_user_id, issued_to_name, department, notes, transaction_date)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (item_id, transaction_type, abs(delta_qty), user_id, issued_to_name.strip(), department.strip(), notes.strip(), today_str)
        )
        conn.commit()
        return True, f"Stock updated. New Quantity: {new_qty}"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_inventory_transactions(actor=None) -> list:
    conn = get_connection()
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    try:
        cur = conn.cursor()
        rows = cur.execute("""
            SELECT it.*, ii.item_name, ii.item_code, ii.unit
            FROM inventory_transactions it
            JOIN inventory_items ii ON it.item_id = ii.id
            ORDER BY it.id DESC
            LIMIT 50
        """).fetchall()
        return rows
    finally:
        conn.close()


def get_purchase_orders(status_filter="All", actor=None) -> list:
    conn = get_connection()
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    try:
        cur = conn.cursor()
        query = """
            SELECT po.*, v.vendor_name, v.phone as vendor_phone
            FROM purchase_orders po
            LEFT JOIN vendors v ON po.vendor_id = v.id
        """
        if status_filter != "All":
            query += " WHERE po.status = ?"
            query += " ORDER BY po.id DESC"
            rows = cur.execute(query, (status_filter,)).fetchall()
        else:
            query += " ORDER BY po.id DESC"
            rows = cur.execute(query).fetchall()
        return rows
    finally:
        conn.close()


def create_purchase_order(po_number: str, vendor_id: int, expected_date: str, total_amount: float, notes: str = "", actor=None) -> tuple[bool, str]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        user_id = actor.get("id") if actor else None
        today_str = datetime.now().strftime("%Y-%m-%d")
        init_status = 'Draft'
        cur.execute(
            """INSERT INTO purchase_orders (po_number, vendor_id, order_date, delivery_expected_date, total_amount, status, created_by_user_id, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (po_number.strip(), vendor_id, today_str, expected_date, total_amount, init_status, user_id, notes.strip())
        )
        conn.commit()

        # Phase 9 ERP Workflow: Major Purchase Order Notification to Owner
        try:
            from services.erp_integration_service import workflow_on_purchase_order_created
            workflow_on_purchase_order_created(po_number=po_number, total_amount=float(total_amount), actor=actor)
        except Exception:
            pass
        return True, f"Purchase order {po_number} submitted for approval."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def update_po_status(po_id: int, new_status: str, actor=None) -> tuple[bool, str]:
    if actor is not None:
        verified = require_role(actor, "inventory_manager", "admin", "owner")
        role = verified.get("role", "")
    else:
        role = ""
    conn = get_connection()
    try:
        cur = conn.cursor()
        po_row = cur.execute("SELECT total_amount, status, po_number FROM purchase_orders WHERE id = ?", (po_id,)).fetchone()
        if not po_row:
            return False, f"Purchase order #{po_id} not found."
        total_amt, cur_status, po_num = float(po_row[0] or 0.0), po_row[1], po_row[2]
        if total_amt >= 5000.0 and new_status in ("Approved", "Issued", "Ordered", "Completed") and cur_status in ("Draft", "Pending Approval") and role != "owner":
            return False, f"Purchase Order {po_num} (₹{total_amt:,.2f} >= ₹5,000) requires Executive Owner approval before issuance."
        cur.execute("UPDATE purchase_orders SET status = ? WHERE id = ?", (new_status, po_id))
        conn.commit()
        return True, f"Purchase order marked as {new_status}."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_vendors_list(actor=None) -> list:
    conn = get_connection()
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    try:
        cur = conn.cursor()
        rows = cur.execute("SELECT * FROM vendors ORDER BY vendor_name ASC").fetchall()
        return rows
    finally:
        conn.close()


def get_inventory_categories(actor=None) -> list:
    conn = get_connection()
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    try:
        cur = conn.cursor()
        rows = cur.execute("SELECT id, category_name, category_name AS name FROM inventory_categories ORDER BY category_name ASC").fetchall()
        return rows
    finally:
        conn.close()


# ── Inventory Feature Expansion: GRN, Damaged Register, Stock Issue, Valuation ──

from datetime import datetime

def record_goods_received_note(po_id: int, vendor_name: str, total_items: int = 1, remarks: str = "", actor=None) -> tuple[bool, str]:
    """Generate and verify Goods Received Note (GRN) upon vendor delivery."""
    require_role(actor, "inventory_manager", "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        grn_number = f"GRN-{datetime.now().strftime('%Y%m')}-{po_id:04d}"
        rec_date = datetime.now().strftime("%Y-%m-%d")
        staff_id = actor.get("id") if actor else None

        cur.execute(
            """
            INSERT INTO goods_received_notes (grn_number, po_id, vendor_name, received_date, total_items, status, received_by, remarks)
            VALUES (?, ?, ?, ?, ?, 'Verified', ?, ?);
            """,
            (grn_number, po_id, vendor_name.strip(), rec_date, int(total_items), staff_id, remarks.strip())
        )

        # Update PO status to Completed
        cur.execute("UPDATE purchase_orders SET status = 'Completed' WHERE id = ?;", (po_id,))
        conn.commit()
        return True, f"GRN {grn_number} created and verified for PO #{po_id}."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to record GRN: {e}"
    finally:
        conn.close()

def get_goods_received_notes(actor=None) -> list[dict]:
    """Retrieve GRN registry."""
    require_role(actor, "inventory_manager", "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT id, grn_number, po_id, vendor_name, received_date, total_items, status, remarks
            FROM goods_received_notes
            ORDER BY id DESC;
            """
        ).fetchall()
        return [
            {
                "id": r[0],
                "grn_number": r[1],
                "po_id": r[2],
                "vendor_name": r[3],
                "received_date": r[4],
                "total_items": r[5],
                "status": r[6],
                "remarks": r[7] or "All items intact and matched with purchase specification",
            }
            for r in rows
        ]
    finally:
        conn.close()

def record_damaged_goods(item_id: int, quantity: float, reason: str, estimated_loss: float = 0.0, actor=None) -> tuple[bool, str]:
    """Log defective, damaged or expired stock for write-off and audit."""
    require_role(actor, "inventory_manager", "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        row = cur.execute("SELECT item_name, quantity_on_hand, unit_cost FROM inventory_items WHERE id = ?;", (item_id,)).fetchone()
        if not row:
            return False, f"Inventory item #{item_id} not found."

        name, qoh, cost = row
        if qoh < quantity:
            return False, f"Cannot write off {quantity} units. Only {qoh} units on hand."

        if estimated_loss <= 0.0:
            estimated_loss = float(quantity) * float(cost)

        staff_id = actor.get("id") if actor else None

        # 1. Deduct stock from inventory
        new_qoh = qoh - quantity
        cur.execute("UPDATE inventory_items SET quantity_on_hand = ? WHERE id = ?;", (new_qoh, item_id))

        # 2. Insert into damaged goods register
        cur.execute(
            """
            INSERT INTO inventory_damaged_goods (item_id, quantity, reason, estimated_loss, reported_by, action_taken)
            VALUES (?, ?, ?, ?, ?, 'Written Off');
            """,
            (item_id, float(quantity), reason.strip(), float(estimated_loss), staff_id)
        )
        conn.commit()
        return True, f"Logged write-off of {quantity} units for '{name}' (Loss: ₹{estimated_loss:,.2f})."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to record damaged goods: {e}"
    finally:
        conn.close()

def get_damaged_goods_register(actor=None) -> list[dict]:
    """Retrieve damaged and written-off stock log."""
    require_role(actor, "inventory_manager", "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT dg.id, dg.quantity, dg.reason, dg.estimated_loss, dg.action_taken, dg.created_at, it.item_name, it.item_code
            FROM inventory_damaged_goods dg
            JOIN inventory_items it ON it.id = dg.item_id
            ORDER BY dg.id DESC;
            """
        ).fetchall()
        return [
            {
                "id": r[0],
                "quantity": r[1],
                "reason": r[2],
                "estimated_loss": r[3],
                "action_taken": r[4],
                "timestamp": str(r[5])[:16] if r[5] else "—",
                "item_name": r[6],
                "item_code": r[7],
            }
            for r in rows
        ]
    finally:
        conn.close()

def issue_department_stock(item_id: int, quantity: float, department: str = "Maintenance", issued_to_name: str = "", actor=None) -> tuple[bool, str]:
    """Issue inventory items to a specific hostel department (Maintenance, Mess, Housekeeping)."""
    require_role(actor, "inventory_manager", "admin", "owner", "maintenance_supervisor", "mess", "housekeeping_manager")
    conn = get_connection()
    try:
        cur = conn.cursor()
        row = cur.execute("SELECT item_name, quantity_on_hand, unit FROM inventory_items WHERE id = ?;", (item_id,)).fetchone()
        if not row:
            return False, f"Item #{item_id} not found."

        name, qoh, unit = row
        if qoh < quantity:
            return False, f"Stock shortage: {qoh} {unit} available, {quantity} {unit} requested."

        new_qoh = qoh - quantity
        cur.execute("UPDATE inventory_items SET quantity_on_hand = ? WHERE id = ?;", (new_qoh, item_id))

        user_id = actor.get("id") if actor else None
        cur.execute(
            """
            INSERT INTO inventory_transactions (item_id, transaction_type, quantity, issued_to_user_id, issued_to_name, department, notes)
            VALUES (?, 'Issued / Outward', ?, ?, ?, ?, ?);
            """,
            (item_id, float(quantity), user_id, (issued_to_name or "Department Staff").strip(), department.strip(), f"Issued for {department} operations")
        )
        conn.commit()
        return True, f"Issued {quantity} {unit} of '{name}' to {department}."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to issue stock: {e}"
    finally:
        conn.close()

def get_automatic_reorder_suggestions(actor=None) -> list[dict]:
    """Identify low stock items breaching safety threshold and calculate reorder quantities."""
    require_role(actor, "inventory_manager", "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT it.id, it.item_code, it.item_name, it.quantity_on_hand, it.min_threshold, it.unit, it.unit_cost, v.vendor_name
            FROM inventory_items it
            LEFT JOIN vendors v ON v.id = it.preferred_vendor_id
            WHERE it.quantity_on_hand <= it.min_threshold
            ORDER BY (it.min_threshold - it.quantity_on_hand) DESC;
            """
        ).fetchall()

        suggestions = []
        for r in rows:
            qoh = float(r[3])
            min_th = float(r[4])
            rec_reorder = max(10.0, (min_th * 2.5) - qoh)
            cost_est = rec_reorder * float(r[6] or 0.0)
            suggestions.append({
                "item_id": r[0],
                "item_code": r[1],
                "item_name": r[2],
                "current_stock": qoh,
                "min_threshold": min_th,
                "unit": r[5],
                "unit_cost": r[6] or 0.0,
                "suggested_reorder_qty": round(rec_reorder, 0),
                "estimated_order_cost": round(cost_est, 2),
                "preferred_vendor": r[7] or "Agarwal Hardware & Electricals",
            })
        return suggestions
    finally:
        conn.close()

def get_monthly_inventory_valuation(actor=None) -> dict:
    """Calculate total capitalized inventory asset valuation grouped by category."""
    require_role(actor, "inventory_manager", "admin", "owner", "accountant")
    conn = get_connection()
    try:
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT c.category_name, SUM(it.quantity_on_hand * it.unit_cost) AS cat_val, COUNT(it.id) AS item_count
            FROM inventory_items it
            LEFT JOIN inventory_categories c ON c.id = it.category_id
            GROUP BY c.category_name;
            """
        ).fetchall()

        total_valuation = sum(float(r[1] or 0.0) for r in rows)
        return {
            "total_valuation": round(total_valuation, 2),
            "categories": [
                {
                    "category": r[0] or "General Store",
                    "value": round(float(r[1] or 0.0), 2),
                    "item_count": r[2],
                }
                for r in rows
            ]
        }
    finally:
        conn.close()

