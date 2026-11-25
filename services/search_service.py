"""Global Search Service across Hostel ERP Entities with RBAC Enforcement."""

import sqlite3
from database import get_connection
from utils.authorization import load_actor, require_role, resolve_student


SEARCH_CATEGORIES = ("All", "Students", "Employees", "Rooms", "Fees", "Complaints", "Parcels", "Inventory")


def global_search(query: str, category: str = "All", actor: dict = None) -> list[dict]:
    """
    Search ERP records across Students, Employees, Rooms, Fees, Complaints, Parcels, and Inventory.
    Enforces strict role-based access control so sensitive records are only visible to authorized roles.
    """
    if not actor:
        return []
    actor = load_actor(actor)

    role = actor.get("role", "")
    query = (query or "").strip()
    if not query:
        return []

    like_pat = f"%{query}%"
    results = []
    category = category or "All"
    conn = get_connection()

    try:
        # 1. STUDENTS
        if category in ("All", "Students"):
            if role in ("admin", "owner", "accountant", "guard", "receptionist", "hr_manager", "maintenance_supervisor", "housekeeping_manager", "mess"):
                cur = conn.execute(
                    """SELECT id, student_id, name, room_number, bed_number, phone, status, course
                       FROM students
                       WHERE name LIKE ? OR student_id LIKE ? OR room_number LIKE ? OR phone LIKE ? OR email LIKE ?
                       ORDER BY name LIMIT 15""",
                    (like_pat, like_pat, like_pat, like_pat, like_pat),
                )
                for r in cur.fetchall():
                    results.append({
                        "category": "Student",
                        "id": r[0],
                        "title": f"{r[2]} ({r[1]})",
                        "subtitle": f"Room: {r[3] or 'Unallocated'} • Bed: {r[4] or '-'} • Phone: {r[5] or 'N/A'}",
                        "status": r[6] or "Active",
                        "details": f"Course: {r[7] or 'N/A'}",
                    })
            elif role == "student":
                own_sid, _ = resolve_student(actor)
                cur = conn.execute(
                    """SELECT id, student_id, name, room_number, bed_number, phone, status, course
                       FROM students
                       WHERE id = ? AND (name LIKE ? OR student_id LIKE ? OR room_number LIKE ?)""",
                    (own_sid, like_pat, like_pat, like_pat),
                )
                for r in cur.fetchall():
                    results.append({
                        "category": "Student",
                        "id": r[0],
                        "title": f"{r[2]} ({r[1]})",
                        "subtitle": f"Room: {r[3] or 'Unallocated'} • Bed: {r[4] or '-'} • Phone: {r[5] or 'N/A'}",
                        "status": r[6] or "Active",
                        "details": f"Course: {r[7] or 'N/A'}",
                    })
            elif role == "parent":
                cur = conn.execute(
                    """SELECT id, student_id, name, room_number, bed_number, phone, status, course
                       FROM students
                       WHERE (student_id = ? OR student_id = ?) AND (name LIKE ? OR student_id LIKE ? OR room_number LIKE ?)""",
                    (actor.get("student_id", ""), actor.get("username", ""), like_pat, like_pat, like_pat),
                )
                for r in cur.fetchall():
                    results.append({
                        "category": "Student",
                        "id": r[0],
                        "title": f"{r[2]} ({r[1]}) [Ward]",
                        "subtitle": f"Room: {r[3] or 'Unallocated'} • Bed: {r[4] or '-'} • Phone: {r[5] or 'N/A'}",
                        "status": r[6] or "Active",
                        "details": f"Course: {r[7] or 'N/A'}",
                    })

        # 2. EMPLOYEES / USERS
        if category in ("All", "Employees"):
            if role in ("admin", "owner", "hr_manager"):
                cur = conn.execute(
                    """SELECT id, username, full_name, role, email, phone, is_active
                       FROM users
                       WHERE full_name LIKE ? OR username LIKE ? OR role LIKE ? OR phone LIKE ? OR email LIKE ?
                       ORDER BY role, full_name LIMIT 15""",
                    (like_pat, like_pat, like_pat, like_pat, like_pat),
                )
                for r in cur.fetchall():
                    results.append({
                        "category": "Employee",
                        "id": r[0],
                        "title": f"{r[2] or r[1]} (@{r[1]})",
                        "subtitle": f"Role: {r[3].replace('_', ' ').title()} • Phone: {r[5] or 'N/A'} • Email: {r[4] or 'N/A'}",
                        "status": "Active" if r[6] else "Inactive",
                        "details": f"Staff ID: #{r[0]}",
                    })

        # 3. ROOMS
        if category in ("All", "Rooms"):
            cur = conn.execute(
                """SELECT id, room_number, floor, room_type, capacity, occupied_beds, status, block
                   FROM rooms
                   WHERE room_number LIKE ? OR room_type LIKE ? OR block LIKE ? OR status LIKE ?
                   ORDER BY room_number LIMIT 15""",
                (like_pat, like_pat, like_pat, like_pat),
            )
            for r in cur.fetchall():
                results.append({
                    "category": "Room",
                    "id": r[0],
                    "title": f"Room {r[1]} ({r[7] or 'Main Block'})",
                    "subtitle": f"Type: {r[3]} • Floor: {r[2]} • Occupancy: {r[5]}/{r[4]} Beds",
                    "status": r[6] or "Available",
                    "details": f"Capacity: {r[4]} beds",
                })

        # 4. FEES & RECEIPTS
        if category in ("All", "Fees"):
            if role in ("admin", "owner", "accountant"):
                # Search payments / receipts
                cur = conn.execute(
                    """SELECT p.id, p.receipt_number, p.amount, p.payment_mode, p.payment_date, s.name, s.student_id
                       FROM payments p
                       JOIN fees f ON p.fee_id = f.id
                       JOIN students s ON f.student_id = s.id
                       WHERE p.receipt_number LIKE ? OR s.name LIKE ? OR s.student_id LIKE ? OR p.payment_mode LIKE ?
                       ORDER BY p.payment_date DESC LIMIT 15""",
                    (like_pat, like_pat, like_pat, like_pat),
                )
                for r in cur.fetchall():
                    results.append({
                        "category": "Fee/Receipt",
                        "id": r[0],
                        "title": f"Receipt #{r[1]} - ₹{float(r[2]):,.2f}",
                        "subtitle": f"Student: {r[5]} ({r[6]}) • Mode: {r[3]}",
                        "status": "Paid",
                        "details": f"Date: {r[4]}",
                    })
            elif role == "student":
                own_sid, _ = resolve_student(actor)
                cur = conn.execute(
                    """SELECT p.id, p.receipt_number, p.amount, p.payment_mode, p.payment_date, s.name, s.student_id
                       FROM payments p
                       JOIN fees f ON p.fee_id = f.id
                       JOIN students s ON f.student_id = s.id
                       WHERE s.id = ? AND (p.receipt_number LIKE ? OR p.payment_mode LIKE ?)
                       ORDER BY p.payment_date DESC LIMIT 15""",
                    (own_sid, like_pat, like_pat),
                )
                for r in cur.fetchall():
                    results.append({
                        "category": "Fee/Receipt",
                        "id": r[0],
                        "title": f"Receipt #{r[1]} - ₹{float(r[2]):,.2f}",
                        "subtitle": f"Mode: {r[3]} • Date: {r[4]}",
                        "status": "Paid",
                        "details": f"My Receipt",
                    })

        # 5. COMPLAINTS
        if category in ("All", "Complaints"):
            if role in ("admin", "owner", "maintenance_supervisor", "housekeeping_manager"):
                cur = conn.execute(
                    """SELECT c.id, c.category, c.description, c.priority, c.status, s.name, s.room_number
                       FROM complaints c
                       LEFT JOIN students s ON c.student_id = s.id
                       WHERE c.category LIKE ? OR c.description LIKE ? OR c.status LIKE ? OR s.name LIKE ? OR s.room_number LIKE ?
                       ORDER BY c.created_at DESC LIMIT 15""",
                    (like_pat, like_pat, like_pat, like_pat, like_pat),
                )
                for r in cur.fetchall():
                    results.append({
                        "category": "Complaint",
                        "id": r[0],
                        "title": f"Complaint #{r[0]}: {r[1]}",
                        "subtitle": f"By: {r[5] or 'Resident'} (Room: {r[6] or '-'}) • Priority: {r[3]}",
                        "status": r[4],
                        "details": (r[2] or "")[:80] + ("..." if len(r[2] or "") > 80 else ""),
                    })
            elif role == "student":
                own_sid, _ = resolve_student(actor)
                cur = conn.execute(
                    """SELECT c.id, c.category, c.description, c.priority, c.status
                       FROM complaints c
                       WHERE c.student_id = ? AND (c.category LIKE ? OR c.description LIKE ? OR c.status LIKE ?)
                       ORDER BY c.created_at DESC LIMIT 15""",
                    (own_sid, like_pat, like_pat, like_pat),
                )
                for r in cur.fetchall():
                    results.append({
                        "category": "Complaint",
                        "id": r[0],
                        "title": f"Complaint #{r[0]}: {r[1]}",
                        "subtitle": f"Priority: {r[3]}",
                        "status": r[4],
                        "details": (r[2] or "")[:80] + ("..." if len(r[2] or "") > 80 else ""),
                    })

        # 6. PARCELS
        if category in ("All", "Parcels"):
            if role in ("admin", "owner", "guard", "receptionist"):
                cur = conn.execute(
                    """SELECT id, tracking_number, recipient_name, recipient_room, courier_company, status, arrival_date
                       FROM courier_parcels
                       WHERE tracking_number LIKE ? OR recipient_name LIKE ? OR courier_company LIKE ? OR recipient_room LIKE ?
                       ORDER BY arrival_date DESC LIMIT 15""",
                    (like_pat, like_pat, like_pat, like_pat),
                )
                for r in cur.fetchall():
                    results.append({
                        "category": "Parcel",
                        "id": r[0],
                        "title": f"Parcel #{r[1]} ({r[4] or 'Courier'})",
                        "subtitle": f"Recipient: {r[2]} • Room: {r[3] or '-'}",
                        "status": r[5] or "Pending",
                        "details": f"Arrived: {r[6]}",
                    })
            elif role == "student":
                own_sid, _ = resolve_student(actor)
                cur = conn.execute(
                    """SELECT id, tracking_number, recipient_name, recipient_room, courier_company, status, arrival_date
                       FROM courier_parcels
                       WHERE recipient_student_id = ? AND (tracking_number LIKE ? OR courier_company LIKE ?)
                       ORDER BY arrival_date DESC LIMIT 15""",
                    (own_sid, like_pat, like_pat),
                )
                for r in cur.fetchall():
                    results.append({
                        "category": "Parcel",
                        "id": r[0],
                        "title": f"Parcel #{r[1]} ({r[4] or 'Courier'})",
                        "subtitle": f"Room: {r[3] or '-'}",
                        "status": r[5] or "Pending",
                        "details": f"Arrived: {r[6]}",
                    })

        # 7. INVENTORY
        if category in ("All", "Inventory"):
            if role in ("admin", "owner", "inventory_manager", "maintenance_supervisor", "housekeeping_manager"):
                cur = conn.execute(
                    """SELECT id, item_code, item_name, quantity_on_hand, unit, min_threshold, location
                       FROM inventory_items
                       WHERE item_name LIKE ? OR item_code LIKE ? OR location LIKE ?
                       ORDER BY item_name LIMIT 15""",
                    (like_pat, like_pat, like_pat),
                )
                for r in cur.fetchall():
                    qty = r[3] or 0
                    thresh = r[5] or 0
                    status = "In Stock" if qty > thresh else ("Low Stock" if qty > 0 else "Out of Stock")
                    results.append({
                        "category": "Inventory",
                        "id": r[0],
                        "title": f"{r[2]} [{r[1]}]",
                        "subtitle": f"Stock: {qty} {r[4]} • Location: {r[6] or 'Main Store'}",
                        "status": status,
                        "details": f"Threshold: {thresh} {r[4]}",
                    })

        return results[:50]
    finally:
        conn.close()
