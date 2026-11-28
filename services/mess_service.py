"""
Mess & Dining Management Service.
Provides weekly meal schedules, day-by-day menu inspection, and updates
with Role-Based Access Control (Admin / Warden and Owner).
"""

from datetime import datetime
from database import get_connection
from utils.authorization import require_role

DAYS_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

DEFAULT_MENU = {
    "Monday": {
        "breakfast": "Aloo Paratha, Curd, Pickle, Tea / Coffee",
        "lunch": "Dal Makhani, Rice, Roti, Seasonal Veg, Salad",
        "snacks": "Samosa, Green Chutney, Masala Chai",
        "dinner": "Paneer Butter Masala, Roti, Jeera Rice, Gulab Jamun",
    },
    "Tuesday": {
        "breakfast": "Idli Sambhar, Coconut Chutney, Tea",
        "lunch": "Rajma Masala, Steamed Rice, Roti, Boondi Raita",
        "snacks": "Veg Sandwich, Tea",
        "dinner": "Mix Veg Curry, Dal Tadka, Roti, Rice, Kheer",
    },
    "Wednesday": {
        "breakfast": "Poha, Boiled Egg / Sprouts, Tea",
        "lunch": "Chole Bhature / Rice, Kadhi Pakora, Salad",
        "snacks": "Biscuits, Tea / Milk",
        "dinner": "Butter Chicken / Shahi Paneer, Naan, Rice",
    },
    "Thursday": {
        "breakfast": "Uttapam, Sambhar, Green Chutney",
        "lunch": "Dal Fry, Jeera Aloo, Roti, Rice, Curd",
        "snacks": "Patties, Hot Coffee",
        "dinner": "Egg Curry / Malai Kofta, Roti, Rice, Halwa",
    },
    "Friday": {
        "breakfast": "Puri Bhaji, Banana, Tea / Coffee",
        "lunch": "Veg Biryani, Mirchi Salan, Raita, Papad",
        "snacks": "Bread Pakora, Tea",
        "dinner": "Dal Tadka, Bhindi Masala, Roti, Pulao, Custard",
    },
    "Saturday": {
        "breakfast": "Methi Thepla, Pickle, Curd, Tea",
        "lunch": "Khichdi, Kadhi, Aloo Chokha, Papad",
        "snacks": "Maggi Noodles, Coffee",
        "dinner": "Palak Paneer, Phulka, Steamed Rice, Sweet",
    },
    "Sunday": {
        "breakfast": "Masala Dosa, Sambhar, Chutney",
        "lunch": "Special Veg Thali / Chicken Curry, Pulao, Roti",
        "snacks": "Cake, Masala Tea",
        "dinner": "Matar Paneer, Tandoori Roti, Veg Pulao, Ice Cream",
    },
}


def _ensure_mess_table():
    """Ensure mess_menu table exists and default data is seeded."""
    conn = get_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS mess_menu (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                day_of_week TEXT NOT NULL UNIQUE,
                breakfast TEXT NOT NULL,
                lunch TEXT NOT NULL,
                snacks TEXT NOT NULL,
                dinner TEXT NOT NULL,
                updated_by INTEGER,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(updated_by) REFERENCES users(id)
            )
        """)
        count = conn.execute("SELECT COUNT(*) FROM mess_menu").fetchone()[0]
        if count == 0:
            for day in DAYS_ORDER:
                d = DEFAULT_MENU[day]
                conn.execute("""
                    INSERT OR IGNORE INTO mess_menu (day_of_week, breakfast, lunch, snacks, dinner)
                    VALUES (?, ?, ?, ?, ?)
                """, (day, d["breakfast"], d["lunch"], d["snacks"], d["dinner"]))
            conn.commit()
    finally:
        conn.close()


def get_weekly_mess_menu(actor=None) -> list[dict]:
    """
    Retrieve the full 7-day weekly mess menu ordered Monday to Sunday.
    Accessible to all logged-in actors (Admin, Owner, Student).
    """
    _ensure_mess_table()
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT m.id, m.day_of_week, m.breakfast, m.lunch, m.snacks, m.dinner,
                   m.updated_at, u.full_name, u.username
            FROM mess_menu m
            LEFT JOIN users u ON m.updated_by = u.id
        """).fetchall()

        by_day = {}
        for r in rows:
            by_day[r[1].lower()] = {
                "id": r[0],
                "day_of_week": r[1],
                "breakfast": r[2],
                "lunch": r[3],
                "snacks": r[4],
                "dinner": r[5],
                "updated_at": r[6],
                "updated_by_name": r[7] or r[8] or "Hostel Mess Management",
            }

        # Build list ordered strictly by DAYS_ORDER
        result = []
        for d in DAYS_ORDER:
            item = by_day.get(d.lower())
            if not item:
                def_d = DEFAULT_MENU.get(d, {})
                item = {
                    "id": None,
                    "day_of_week": d,
                    "breakfast": def_d.get("breakfast", "—"),
                    "lunch": def_d.get("lunch", "—"),
                    "snacks": def_d.get("snacks", "—"),
                    "dinner": def_d.get("dinner", "—"),
                    "updated_at": None,
                    "updated_by_name": "Hostel Mess Management",
                }
            result.append(item)
        return result
    finally:
        conn.close()


def get_mess_menu_by_day(day_of_week: str, actor=None) -> dict:
    """Retrieve mess menu for a specific day of the week."""
    _ensure_mess_table()
    conn = get_connection()
    try:
        row = conn.execute("""
            SELECT m.id, m.day_of_week, m.breakfast, m.lunch, m.snacks, m.dinner,
                   m.updated_at, u.full_name, u.username
            FROM mess_menu m
            LEFT JOIN users u ON m.updated_by = u.id
            WHERE LOWER(m.day_of_week) = LOWER(?)
        """, (day_of_week.strip(),)).fetchone()

        if row:
            return {
                "id": row[0],
                "day_of_week": row[1],
                "breakfast": row[2],
                "lunch": row[3],
                "snacks": row[4],
                "dinner": row[5],
                "updated_at": row[6],
                "updated_by_name": row[7] or row[8] or "Hostel Mess Management",
            }
        
        # Fallback to default
        canonical_day = day_of_week.strip().capitalize()
        def_d = DEFAULT_MENU.get(canonical_day, {})
        return {
            "id": None,
            "day_of_week": canonical_day,
            "breakfast": def_d.get("breakfast", "—"),
            "lunch": def_d.get("lunch", "—"),
            "snacks": def_d.get("snacks", "—"),
            "dinner": def_d.get("dinner", "—"),
            "updated_at": None,
            "updated_by_name": "Hostel Mess Management",
        }
    finally:
        conn.close()


def update_mess_menu_day(
    day_of_week: str,
    breakfast: str,
    lunch: str,
    snacks: str,
    dinner: str,
    actor=None,
) -> tuple[bool, str]:
    """
    Update the meal schedule for a specific day of the week.
    Requires role in ('admin', 'owner', 'mess').
    """
    authorized_actor = require_role(actor, "admin", "owner", "mess")
    _ensure_mess_table()

    canonical_day = None
    for d in DAYS_ORDER:
        if d.lower() == day_of_week.strip().lower():
            canonical_day = d
            break

    if not canonical_day:
        return False, f"Invalid day '{day_of_week}'. Must be one of {', '.join(DAYS_ORDER)}."

    breakfast = (breakfast or "").strip()
    lunch = (lunch or "").strip()
    snacks = (snacks or "").strip()
    dinner = (dinner or "").strip()

    if not breakfast or not lunch or not snacks or not dinner:
        return False, "Breakfast, Lunch, Evening Snacks, and Dinner are all required."

    conn = get_connection()
    try:
        # Check if record exists
        existing = conn.execute(
            "SELECT id FROM mess_menu WHERE LOWER(day_of_week) = LOWER(?)",
            (canonical_day,),
        ).fetchone()

        actor_id = authorized_actor["id"]
        if existing:
            conn.execute("""
                UPDATE mess_menu
                SET breakfast = ?, lunch = ?, snacks = ?, dinner = ?,
                    updated_by = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (breakfast, lunch, snacks, dinner, actor_id, existing[0]))
        else:
            conn.execute("""
                INSERT INTO mess_menu (day_of_week, breakfast, lunch, snacks, dinner, updated_by, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (canonical_day, breakfast, lunch, snacks, dinner, actor_id))

        # Record in audit log
        conn.execute("""
            INSERT INTO audit_log (user_id, action, module)
            VALUES (?, ?, ?)
        """, (actor_id, f"Updated Mess Menu for {canonical_day}", "Mess Management"))

        conn.commit()
        return True, f"Mess menu for {canonical_day} updated successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update mess menu: {str(e)}"
    finally:
        conn.close()


def reset_mess_menu_to_default(actor=None) -> tuple[bool, str]:
    """
    Reset all 7 days of the mess menu back to default hostel dishes.
    Requires role in ('admin', 'owner', 'mess').
    """
    authorized_actor = require_role(actor, "admin", "owner", "mess")
    _ensure_mess_table()

    conn = get_connection()
    try:
        actor_id = authorized_actor["id"]
        for day in DAYS_ORDER:
            d = DEFAULT_MENU[day]
            conn.execute("""
                INSERT INTO mess_menu (day_of_week, breakfast, lunch, snacks, dinner, updated_by, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(day_of_week) DO UPDATE SET
                    breakfast = excluded.breakfast,
                    lunch = excluded.lunch,
                    snacks = excluded.snacks,
                    dinner = excluded.dinner,
                    updated_by = excluded.updated_by,
                    updated_at = CURRENT_TIMESTAMP
            """, (day, d["breakfast"], d["lunch"], d["snacks"], d["dinner"], actor_id))

        conn.execute("""
            INSERT INTO audit_log (user_id, action, module)
            VALUES (?, 'Reset Mess Menu to System Defaults', 'Mess Management')
        """, (actor_id,))

        conn.commit()
        return True, "Weekly mess menu reset to system defaults."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to reset mess menu: {str(e)}"
    finally:
        conn.close()


def broadcast_mess_menu_notice(day_of_week: str, actor=None) -> tuple[bool, str]:
    """
    Broadcast a public announcement and in-app notifications to all students
    regarding the updated meal schedule for a particular day.
    """
    authorized_actor = require_role(actor, "admin", "owner", "mess")
    menu = get_mess_menu_by_day(day_of_week, actor=authorized_actor)

    conn = get_connection()
    try:
        actor_id = authorized_actor["id"]
        title = f"🍽️ Updated Mess Menu for {menu['day_of_week']}"
        body = (
            f"Breakfast: {menu['breakfast']}\n"
            f"Lunch: {menu['lunch']}\n"
            f"Evening Snacks: {menu['snacks']}\n"
            f"Dinner: {menu['dinner']}"
        )

        # Insert announcement
        conn.execute("""
            INSERT INTO announcements (title, message, created_by)
            VALUES (?, ?, ?)
        """, (title, body, actor_id))

        # Notify all active students
        student_users = conn.execute(
            "SELECT id FROM users WHERE role = 'student' AND is_active = 1"
        ).fetchall()

        for s_row in student_users:
            conn.execute("""
                INSERT INTO notifications (user_id, title, message)
                VALUES (?, ?, ?)
            """, (s_row[0], title, f"Mess meal schedule for {menu['day_of_week']} has been updated."))

        conn.commit()
        return True, f"Broadcast notice sent to all students for {menu['day_of_week']}'s menu."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to broadcast notice: {str(e)}"
    finally:
        conn.close()


# =====================================================================
# MESS DASHBOARD & OPERATIONS SERVICE METHODS
# =====================================================================

def get_mess_dashboard_stats(actor=None) -> dict:
    """
    Return comprehensive operational statistics for the hostel mess.
    Authorized for Admin, Owner, and Mess Incharge.
    """
    require_role(actor, "admin", "owner", "mess")
    conn = get_connection()
    try:
        # 1. Total Enrolled Students
        total_students = conn.execute("SELECT COUNT(*) FROM students WHERE status = 'Active'").fetchone()[0]

        # 2. Students Currently on Approved Leave / Outstation
        on_leave_count = conn.execute("""
            SELECT COUNT(*) FROM student_leaves
            WHERE status = 'On Leave'
        """).fetchone()[0]

        # 3. Expected Diners Today
        expected_diners = max(total_students - on_leave_count, 0)

        # 4. Special Diet Requests Active Today
        special_diets_count = conn.execute("""
            SELECT COUNT(*) FROM mess_special_diets
            WHERE status = 'Active' AND date('now') BETWEEN start_date AND end_date
        """).fetchone()[0]

        # 5. Inventory Low Stock Alerts
        low_stock_count = conn.execute("""
            SELECT COUNT(*) FROM mess_inventory
            WHERE current_stock <= min_threshold
        """).fetchone()[0]

        total_items_count = conn.execute("SELECT COUNT(*) FROM mess_inventory").fetchone()[0]

        # 6. Average Dining Satisfaction Rating
        rating_row = conn.execute("SELECT AVG(rating), COUNT(*) FROM mess_feedback").fetchone()
        avg_rating = round(float(rating_row[0]), 1) if rating_row and rating_row[0] is not None else 4.5
        total_reviews = int(rating_row[1]) if rating_row else 0

        # 7. Today's Day Name and Active Meal
        from datetime import datetime
        now = datetime.now()
        day_name = now.strftime("%A")
        hour = now.hour

        if 6 <= hour < 10:
            active_meal = "Breakfast (07:30 - 09:30 AM)"
            meal_key = "breakfast"
        elif 10 <= hour < 15:
            active_meal = "Lunch (12:30 - 02:30 PM)"
            meal_key = "lunch"
        elif 15 <= hour < 19:
            active_meal = "Evening Snacks (05:00 - 06:30 PM)"
            meal_key = "snacks"
        else:
            active_meal = "Dinner (08:00 - 09:45 PM)"
            meal_key = "dinner"

        menu_today = get_mess_menu_by_day(day_name)
        active_dishes = menu_today.get(meal_key, "Standard nutritious meal")

        return {
            "total_students": total_students,
            "on_leave_count": on_leave_count,
            "expected_diners": expected_diners,
            "special_diets_count": special_diets_count,
            "low_stock_count": low_stock_count,
            "total_items_count": total_items_count,
            "avg_rating": avg_rating,
            "total_reviews": total_reviews,
            "today_day": day_name,
            "active_meal": active_meal,
            "active_dishes": active_dishes,
            "menu_today": menu_today,
        }
    finally:
        conn.close()


def get_mess_inventory(actor=None) -> list[dict]:
    """Retrieve all pantry and kitchen grocery inventory items."""
    require_role(actor, "admin", "owner", "mess")
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT id, item_name, category, current_stock, unit, min_threshold,
                   cost_per_unit, supplier_name, last_restocked, status, remarks
            FROM mess_inventory
            ORDER BY CASE WHEN current_stock <= min_threshold THEN 0 ELSE 1 END, item_name ASC
        """).fetchall()

        result = []
        for r in rows:
            is_low = float(r[3]) <= float(r[5])
            stock_status = "Critical Low" if float(r[3]) <= (float(r[5]) * 0.5) else ("Low Stock" if is_low else "Adequate")
            result.append({
                "id": r[0],
                "item_name": r[1],
                "category": r[2] or "Groceries",
                "current_stock": float(r[3]),
                "unit": r[4],
                "min_threshold": float(r[5]),
                "cost_per_unit": float(r[6] or 0.0),
                "supplier_name": r[7] or "Kisan Mandi Traders",
                "last_restocked": r[8],
                "status": stock_status,
                "remarks": r[10] or "",
            })
        return result
    finally:
        conn.close()


def add_mess_inventory_item(
    item_name: str,
    category: str,
    current_stock: float,
    unit: str,
    min_threshold: float,
    cost_per_unit: float = 0.0,
    supplier_name: str = "Local Mandi",
    remarks: str = "",
    actor=None,
) -> tuple[bool, str]:
    """Add a new item to the mess pantry inventory."""
    authorized_actor = require_role(actor, "admin", "owner", "mess")
    item_name = (item_name or "").strip()
    if not item_name:
        return False, "Item name cannot be empty."

    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO mess_inventory (item_name, category, current_stock, unit, min_threshold, cost_per_unit, supplier_name, remarks)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (item_name, category or "Groceries", float(current_stock), unit or "kg", float(min_threshold), float(cost_per_unit), supplier_name, remarks))
        conn.commit()
        return True, f"Inventory item '{item_name}' added successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to add inventory item: {e}"
    finally:
        conn.close()


def update_mess_inventory_stock(item_id: int, new_stock: float, actor=None) -> tuple[bool, str]:
    """Update stock count for an inventory item."""
    require_role(actor, "admin", "owner", "mess")
    conn = get_connection()
    try:
        conn.execute("""
            UPDATE mess_inventory
            SET current_stock = ?, last_restocked = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (float(new_stock), int(item_id)))
        conn.commit()
        return True, "Stock count updated successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update stock: {e}"
    finally:
        conn.close()


def delete_mess_inventory_item(item_id: int, actor=None) -> tuple[bool, str]:
    """Delete an item from inventory."""
    require_role(actor, "admin", "owner", "mess")
    conn = get_connection()
    try:
        conn.execute("DELETE FROM mess_inventory WHERE id = ?", (int(item_id),))
        conn.commit()
        return True, "Item removed from inventory."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to delete item: {e}"
    finally:
        conn.close()


def get_mess_feedback_list(actor=None) -> list[dict]:
    """Retrieve student ratings and reviews for mess meals."""
    require_role(actor, "admin", "owner", "mess")
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT id, student_id, student_name, meal_type, rating, comment, meal_date, status, action_taken
            FROM mess_feedback
            ORDER BY id DESC LIMIT 50
        """).fetchall()

        return [
            {
                "id": r[0],
                "student_id": r[1],
                "student_name": r[2],
                "meal_type": r[3],
                "rating": float(r[4]),
                "comment": r[5] or "No written comment.",
                "meal_date": r[6],
                "status": r[7] or "Reviewed",
                "action_taken": r[8] or "Standard quality check verified",
            }
            for r in rows
        ]
    finally:
        conn.close()


def get_special_diets_list(actor=None) -> list[dict]:
    """Retrieve active student special diet and fasting meal requests."""
    require_role(actor, "admin", "owner", "mess")
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT id, student_id, student_name, room_number, diet_type, reason, start_date, end_date, status
            FROM mess_special_diets
            ORDER BY id DESC
        """).fetchall()

        return [
            {
                "id": r[0],
                "student_id": r[1],
                "student_name": r[2],
                "room_number": r[3] or "—",
                "diet_type": r[4],
                "reason": r[5] or "Personal dietary requirement",
                "start_date": r[6],
                "end_date": r[7],
                "status": r[8] or "Active",
            }
            for r in rows
        ]
    finally:
        conn.close()


def add_special_diet(
    student_id: str,
    student_name: str,
    room_number: str,
    diet_type: str,
    reason: str,
    start_date: str,
    end_date: str,
    actor=None,
) -> tuple[bool, str]:
    """Add a new special meal or fasting diet request."""
    require_role(actor, "admin", "owner", "mess")
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO mess_special_diets (student_id, student_name, room_number, diet_type, reason, start_date, end_date, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'Active')
        """, (student_id.strip(), student_name.strip(), room_number or "—", diet_type.strip(), reason.strip(), start_date.strip(), end_date.strip()))
        conn.commit()
        return True, f"Special diet request recorded for {student_name}."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to record special diet: {e}"
    finally:
        conn.close()


def get_mess_staff_shifts(actor=None) -> list[dict]:
    """Retrieve kitchen and mess staff duty shifts."""
    require_role(actor, "admin", "owner", "mess")
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT id, staff_name, role_title, duty_shift, phone, status
            FROM mess_staff_shifts
            ORDER BY id ASC
        """).fetchall()

        return [
            {
                "id": r[0],
                "staff_name": r[1],
                "role_title": r[2],
                "duty_shift": r[3],
                "phone": r[4] or "—",
                "status": r[5] or "On Duty",
            }
            for r in rows
        ]
    finally:
        conn.close()


# ── Mess Feature Expansion: Food Wastage, Kitchen Consumption, Monthly Expense ──

def record_food_wastage(waste_date: str, meal_type: str, waste_quantity_kg: float, waste_cost: float, notes: str = "", actor=None) -> tuple[bool, str]:
    """Record daily post-meal food wastage for sustainability tracking and cost analysis."""
    require_role(actor, "admin", "owner", "mess")
    if float(waste_quantity_kg) < 0:
        return False, "Wastage quantity cannot be negative."

    staff_id = actor.get("id") if actor else None
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO mess_food_wastage (waste_date, meal_type, waste_quantity_kg, waste_cost, recorded_by, notes)
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            (waste_date.strip(), meal_type.strip(), float(waste_quantity_kg), float(waste_cost), staff_id, notes.strip())
        )
        conn.commit()
        return True, f"Recorded {waste_quantity_kg:.1f} kg food wastage for {meal_type} on {waste_date}."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to log food wastage: {e}"
    finally:
        conn.close()

def get_food_wastage_report(actor=None) -> dict:
    """Retrieve food wastage analytics, total kilograms, and estimated monetary loss."""
    require_role(actor, "admin", "owner", "mess")
    conn = get_connection()
    try:
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT id, waste_date, meal_type, waste_quantity_kg, waste_cost, notes, created_at
            FROM mess_food_wastage
            ORDER BY waste_date DESC, id DESC LIMIT 30;
            """
        ).fetchall()

        total_kg = sum(float(r[3]) for r in rows)
        total_cost = sum(float(r[4]) for r in rows)
        avg_kg = (total_kg / len(rows)) if rows else 0.0

        return {
            "total_waste_kg": round(total_kg, 1),
            "total_waste_cost": round(total_cost, 2),
            "average_waste_per_meal_kg": round(avg_kg, 1),
            "records": [
                {
                    "id": r[0],
                    "date": r[1],
                    "meal": r[2],
                    "quantity_kg": r[3],
                    "cost": r[4],
                    "notes": r[5] or "Standard dining leftover",
                    "logged_at": str(r[6])[:16] if r[6] else "—",
                }
                for r in rows
            ]
        }
    finally:
        conn.close()

def record_kitchen_stock_consumption(item_id: int, quantity_used: float, notes: str = "", actor=None) -> tuple[bool, str]:
    """Deduct raw material consumption for daily kitchen food preparation."""
    require_role(actor, "admin", "owner", "mess")
    conn = get_connection()
    try:
        cur = conn.cursor()
        row = cur.execute("SELECT item_name, current_stock, unit FROM mess_inventory WHERE id = ?;", (item_id,)).fetchone()
        if not row:
            return False, f"Kitchen pantry item #{item_id} not found."

        name, curr_stock, unit = row
        if curr_stock < quantity_used:
            return False, f"Insufficient stock: {curr_stock} {unit} available, but {quantity_used} {unit} requested."

        new_stock = curr_stock - quantity_used
        status = "Low Stock" if new_stock <= 10.0 else "In Stock"

        cur.execute(
            "UPDATE mess_inventory SET current_stock = ?, status = ? WHERE id = ?;",
            (new_stock, status, item_id)
        )
        conn.commit()
        return True, f"Consumed {quantity_used} {unit} of {name}. Remaining: {new_stock} {unit} ({status})."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to record consumption: {e}"
    finally:
        conn.close()

def get_monthly_mess_expense_report(month: str = None, actor=None) -> dict:
    """Aggregate total kitchen operational expenses, grocery purchases, and food wastage."""
    require_role(actor, "admin", "owner", "mess", "accountant")
    if not month:
        month = datetime.now().strftime("%Y-%m")

    conn = get_connection()
    try:
        cur = conn.cursor()
        # Mess expenses from hostel_expenses
        exp_row = cur.execute(
            "SELECT COALESCE(SUM(amount), 0.0) FROM hostel_expenses WHERE category IN ('Mess & Groceries', 'Mess & Dining') AND expense_date LIKE ?;",
            (f"{month}%",)
        ).fetchone()
        grocery_expense = float(exp_row[0]) if exp_row else 0.0

        # Wastage cost in this month
        waste_row = cur.execute(
            "SELECT COALESCE(SUM(waste_cost), 0.0), COALESCE(SUM(waste_quantity_kg), 0.0) FROM mess_food_wastage WHERE waste_date LIKE ?;",
            (f"{month}%",)
        ).fetchone()
        waste_loss = float(waste_row[0]) if waste_row else 0.0
        waste_kg = float(waste_row[1]) if waste_row else 0.0

        # Active student meal consumers
        student_count = cur.execute("SELECT COUNT(*) FROM students WHERE status = 'Active';").fetchone()[0]
        cost_per_student = (grocery_expense / student_count) if student_count > 0 else 0.0

        return {
            "month": month,
            "grocery_purchases_cost": grocery_expense,
            "food_wastage_loss": waste_loss,
            "total_wastage_kg": waste_kg,
            "active_diners": student_count,
            "cost_per_student_monthly": round(cost_per_student, 2),
        }
    finally:
        conn.close()

