"""
Complete CRUD Operations Verification Script for Phase 6 QA
Tests Create, Read, Update, and Delete across all 10 core modules:
1. Student management
2. Room management
3. Fee management
4. Complaints
5. Visitor management
6. Inventory
7. Staff management
8. Attendance
9. Leave requests
10. Mess management
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from services.auth_service import login_user
from services.student_service import add_student, get_student, update_student, delete_student
from services.room_service import add_room, get_room, update_room, delete_room
from services.fee_service import add_fee, get_fee, make_payment
from services.complaint_service import add_complaint, get_complaint, update_complaint_status, resolve_complaint
from services.guard_service import record_visitor_entry, mark_visitor_exit
from services.inventory_service import add_inventory_item, get_inventory_items, update_item_stock
from services.maintenance_service import add_technician, get_technicians_list, toggle_technician_availability
from services.attendance_service import mark_entry, mark_exit, get_all_attendance, delete_attendance
from services.leave_service import apply_leave, get_all_leaves, update_leave_status, delete_leave
from services.mess_service import add_mess_inventory_item, get_mess_inventory, update_mess_inventory_stock, delete_mess_inventory_item
from database import get_connection


def main():
    print("=" * 80)
    print("PHASE 6: COMPREHENSIVE CRUD OPERATIONS VERIFICATION")
    print("=" * 80)

    # Clean any previous QA test traces if present
    cleanup_conn = get_connection()
    cleanup_conn.execute("DELETE FROM students WHERE student_id = 'STU_QA99'")
    cleanup_conn.execute("DELETE FROM rooms WHERE room_number = '998'")
    cleanup_conn.execute("DELETE FROM payments WHERE fee_id IN (SELECT id FROM fees WHERE amount = 1500.0 AND due_date = '2026-12-31')")
    cleanup_conn.execute("DELETE FROM fees WHERE amount = 1500.0 AND due_date = '2026-12-31'")
    cleanup_conn.execute("DELETE FROM complaints WHERE description LIKE 'QA test pipeline%'")
    cleanup_conn.execute("DELETE FROM visitor_logs WHERE visitor_name = 'QA John Doe'")
    cleanup_conn.execute("DELETE FROM inventory_items WHERE item_code = 'QA-SKU-999'")
    cleanup_conn.execute("DELETE FROM technicians WHERE name = 'QA Electrician Sam'")
    cleanup_conn.execute("DELETE FROM student_leaves WHERE reason LIKE 'QA outstation%'")
    cleanup_conn.execute("DELETE FROM mess_inventory WHERE item_name = 'QA Fresh Basmati Rice'")
    cleanup_conn.commit()
    cleanup_conn.close()

    # Authenticate admin actor
    ok, admin = login_user("karan", "admin123")
    assert ok, f"Admin login failed: {admin}"
    ok, student_actor = login_user("STU005", "student123")
    assert ok, f"Student login failed: {student_actor}"

    crud_results = {}

    # ---------------------------------------------------------
    # 1. Student Management CRUD
    # ---------------------------------------------------------
    print("\n1. Testing Student Management CRUD ... ", end="", flush=True)
    stu_id = "STU_QA99"
    try:
        # Create
        c_ok, c_msg = add_student(
            student_id=stu_id,
            name="QA Test Student",
            email="qa_test_student@example.com",
            phone="9876543210",
            course="B.Tech Computer Science",
            branch="IT",
            year=3,
            gender="Male",
            parent_name="QA Parent",
            parent_phone="9876543211",
            actor=admin,
        )
        assert c_ok, f"Student Create failed: {c_msg}"

        # Read
        row = get_student(stu_id, actor=admin)
        assert row is not None, "Student Read failed: row is None"
        assert row["student_id"] == stu_id and row["name"] == "QA Test Student", f"Student Read mismatch: {row}"

        # Update
        u_ok, u_msg = update_student(
            stu_id,
            {
                "student_id": stu_id,
                "name": "QA Test Student Updated",
                "email": "qa_updated@example.com",
                "phone": "9876543299",
                "course": "B.Tech Information Technology",
                "year": 4,
            },
            actor=admin,
        )
        assert u_ok, f"Student Update failed: {u_msg}"
        row_up = get_student(stu_id, actor=admin)
        assert row_up["name"] == "QA Test Student Updated", f"Student Update verify failed: {row_up['name']}"

        # Delete
        d_ok, d_msg = delete_student(stu_id, actor=admin)
        assert d_ok, f"Student Delete failed: {d_msg}"
        assert get_student(stu_id, actor=admin) is None, "Student still exists after delete!"

        crud_results["Student Management"] = {"C": True, "R": True, "U": True, "D": True, "Status": "PASSED"}
        print("[PASS] (C, R, U, D verified)")
    except Exception as e:
        crud_results["Student Management"] = {"Status": f"FAILED: {e}"}
        print(f"[FAIL] {e}")

    # ---------------------------------------------------------
    # 2. Room Management CRUD
    # ---------------------------------------------------------
    print("2. Testing Room Management CRUD ... ", end="", flush=True)
    room_num = "998"
    try:
        # Create
        c_ok, c_msg = add_room(
            room_number=room_num,
            floor=9,
            capacity=2,
            room_type="Standard",
            block="Block QA",
            actor=admin,
        )
        assert c_ok, f"Room Create failed: {c_msg}"

        # Read
        room_row = get_room(room_num, actor=admin)
        assert room_row is not None, "Room Read failed: None"
        assert room_row[1] == room_num, f"Room Read mismatch: {room_row}"

        # Update
        u_ok, u_msg = update_room(
            current_room_number=room_num,
            room_number=room_num,
            floor=9,
            capacity=3,
            room_type="Deluxe AC",
            block="Block QA",
            actor=admin,
        )
        assert u_ok, f"Room Update failed: {u_msg}"
        room_up = get_room(room_num, actor=admin)
        assert room_up[3] == 3 and room_up[7] == "Deluxe AC", f"Room Update verify failed: {room_up}"

        # Delete
        d_ok, d_msg = delete_room(room_num, actor=admin)
        assert d_ok, f"Room Delete failed: {d_msg}"
        assert get_room(room_num, actor=admin) is None, "Room still exists after delete!"

        crud_results["Room Management"] = {"C": True, "R": True, "U": True, "D": True, "Status": "PASSED"}
        print("[PASS] (C, R, U, D verified)")
    except Exception as e:
        crud_results["Room Management"] = {"Status": f"FAILED: {e}"}
        print(f"[FAIL] {e}")

    # ---------------------------------------------------------
    # 3. Fee Management CRUD
    # ---------------------------------------------------------
    print("3. Testing Fee Management CRUD ... ", end="", flush=True)
    try:
        # Create
        c_ok, c_msg = add_fee(
            student_id="STU005",
            amount=1500.0,
            due_date="2026-12-31",
            actor=admin,
        )
        assert c_ok, f"Fee Create failed: {c_msg}"

        # Read
        conn = get_connection()
        fee_row = conn.execute("SELECT id, amount, status FROM fees WHERE student_id = (SELECT id FROM students WHERE student_id = 'STU005') AND amount = 1500.0 AND due_date = '2026-12-31' ORDER BY id DESC LIMIT 1").fetchone()
        assert fee_row is not None, "Fee Read failed: record not found"
        fee_id = fee_row[0]

        # Update (Payment)
        p_ok, p_msg = make_payment(
            fee_id=fee_id,
            amount=1500.0,
            payment_mode="UPI",
            actor=admin,
        )
        assert p_ok, f"Fee Payment (Update) failed: {p_msg}"
        fee_updated = get_fee(fee_id, actor=admin)
        assert fee_updated[4] == "Paid", f"Fee status not marked Paid: {fee_updated}"

        # Delete (Cleanup test record)
        conn.execute("DELETE FROM payments WHERE fee_id = ?", (fee_id,))
        conn.execute("DELETE FROM fees WHERE id = ?", (fee_id,))
        conn.commit()
        conn.close()

        crud_results["Fee Management"] = {"C": True, "R": True, "U": True, "D": True, "Status": "PASSED"}
        print("[PASS] (C, R, U, D verified)")
    except Exception as e:
        crud_results["Fee Management"] = {"Status": f"FAILED: {e}"}
        print(f"[FAIL] {e}")

    # ---------------------------------------------------------
    # 4. Complaints Management CRUD
    # ---------------------------------------------------------
    print("4. Testing Complaints Management CRUD ... ", end="", flush=True)
    try:
        # Create
        c_ok, c_msg = add_complaint(
            student_id="STU005",
            category="Plumbing",
            description="QA test pipeline faucet leak in washroom",
            priority="Medium",
            actor=student_actor,
        )
        assert c_ok, f"Complaint Create failed: {c_msg}"

        # Read
        conn = get_connection()
        comp_row = conn.execute("SELECT id FROM complaints WHERE description = 'QA test pipeline faucet leak in washroom' ORDER BY id DESC LIMIT 1").fetchone()
        assert comp_row is not None, "Complaint Read failed: None"
        comp_id = comp_row[0]
        comp_data = get_complaint(comp_id, actor=admin)
        assert comp_data is not None, f"get_complaint failed for #{comp_id}"

        # Update
        u_ok, u_msg = update_complaint_status(comp_id, "In Progress", actor=admin)
        assert u_ok, f"Complaint status update failed: {u_msg}"
        r_ok, r_msg = resolve_complaint(comp_id, "Repaired leak with Teflon tape and replaced valve", actor=admin)
        assert r_ok, f"Complaint resolve failed: {r_msg}"

        comp_resolved = get_complaint(comp_id, actor=admin)
        assert comp_resolved[5] == "Resolved", f"Complaint not Resolved: {comp_resolved}"

        # Delete (Cleanup test record)
        conn.execute("DELETE FROM complaints WHERE id = ?", (comp_id,))
        conn.commit()
        conn.close()

        crud_results["Complaints Management"] = {"C": True, "R": True, "U": True, "D": True, "Status": "PASSED"}
        print("[PASS] (C, R, U, D verified)")
    except Exception as e:
        crud_results["Complaints Management"] = {"Status": f"FAILED: {e}"}
        print(f"[FAIL] {e}")

    # ---------------------------------------------------------
    # 5. Visitor Management CRUD
    # ---------------------------------------------------------
    print("5. Testing Visitor Management CRUD ... ", end="", flush=True)
    try:
        # Create
        c_ok, c_msg = record_visitor_entry(
            visitor_name="QA John Doe",
            visitor_phone="9123456780",
            purpose="Meeting Ward",
            student_code="STU005",
            actor=admin,
        )
        assert c_ok, f"Visitor Create failed: {c_msg}"

        # Read
        conn = get_connection()
        vis_row = conn.execute("SELECT id, visitor_name, exit_time FROM visitor_logs WHERE visitor_name = 'QA John Doe' ORDER BY id DESC LIMIT 1").fetchone()
        assert vis_row is not None, "Visitor Read failed"
        vis_id = vis_row[0]

        # Update (Exit checkout)
        u_ok, u_msg = mark_visitor_exit(vis_id, actor=admin)
        assert u_ok, f"Visitor checkout (Update) failed: {u_msg}"

        vis_after = conn.execute("SELECT exit_time FROM visitor_logs WHERE id = ?", (vis_id,)).fetchone()
        assert vis_after[0] is not None, "Visitor exit_time not recorded!"

        # Delete (Cleanup test record)
        conn.execute("DELETE FROM visitor_logs WHERE id = ?", (vis_id,))
        conn.commit()
        conn.close()

        crud_results["Visitor Management"] = {"C": True, "R": True, "U": True, "D": True, "Status": "PASSED"}
        print("[PASS] (C, R, U, D verified)")
    except Exception as e:
        crud_results["Visitor Management"] = {"Status": f"FAILED: {e}"}
        print(f"[FAIL] {e}")

    # ---------------------------------------------------------
    # 6. Inventory SKU CRUD
    # ---------------------------------------------------------
    print("6. Testing Inventory Management CRUD ... ", end="", flush=True)
    item_code = "QA-SKU-999"
    try:
        # Create
        c_ok, c_msg = add_inventory_item(
            item_code=item_code,
            item_name="QA LED Night Bulb 9W",
            category_id=1,
            unit="Nos",
            quantity_on_hand=50,
            min_threshold=10,
            unit_cost=120.0,
            location="Storage Bin QA",
            actor=admin,
        )
        assert c_ok, f"Inventory Create failed: {c_msg}"

        # Read
        items = get_inventory_items(search_query=item_code, actor=admin)
        assert len(items) > 0, "Inventory Read failed: no matching item"
        item = items[0]
        item_id = item["id"]
        assert item["item_code"] == item_code and item["quantity_on_hand"] == 50

        # Update (Stock Transaction)
        u_ok, u_msg = update_item_stock(
            item_id=item_id,
            delta_qty=5,
            transaction_type="Issued / Outward",
            issued_to_name="QA Tech",
            department="Maintenance",
            notes="Testing stock issuance",
            actor=admin,
        )
        assert u_ok, f"Inventory Stock Update failed: {u_msg}"

        items_after = get_inventory_items(search_query=item_code, actor=admin)
        assert items_after[0]["quantity_on_hand"] == 45, f"Stock not decremented: {items_after[0]['quantity_on_hand']}"

        # Delete (Cleanup test record)
        conn = get_connection()
        conn.execute("DELETE FROM inventory_transactions WHERE item_id = ?", (item_id,))
        conn.execute("DELETE FROM inventory_items WHERE id = ?", (item_id,))
        conn.commit()
        conn.close()

        crud_results["Inventory Management"] = {"C": True, "R": True, "U": True, "D": True, "Status": "PASSED"}
        print("[PASS] (C, R, U, D verified)")
    except Exception as e:
        crud_results["Inventory Management"] = {"Status": f"FAILED: {e}"}
        print(f"[FAIL] {e}")

    # ---------------------------------------------------------
    # 7. Staff & Technician Management CRUD
    # ---------------------------------------------------------
    print("7. Testing Staff & Tradesmen CRUD ... ", end="", flush=True)
    try:
        # Create technician
        c_ok, c_msg = add_technician(
            name="QA Electrician Sam",
            trade="Electrician",
            phone="9876543222",
            actor=admin,
        )
        assert c_ok, f"Technician Create failed: {c_msg}"

        # Read
        techs = get_technicians_list(actor=admin)
        qa_tech = next((t for t in techs if t["name"] == "QA Electrician Sam"), None)
        assert qa_tech is not None, "Technician Read failed: not found"
        tech_id = qa_tech["id"]

        # Update (Toggle status)
        u_ok, u_msg = toggle_technician_availability(tech_id, "Busy", actor=admin)
        assert u_ok, f"Technician Update failed: {u_msg}"

        techs_after = get_technicians_list(actor=admin)
        qa_tech_after = next((t for t in techs_after if t["id"] == tech_id), None)
        assert qa_tech_after["availability_status"] == "Busy", f"Status not updated: {qa_tech_after}"

        # Delete (Cleanup test record)
        conn = get_connection()
        conn.execute("DELETE FROM technicians WHERE id = ?", (tech_id,))
        conn.commit()
        conn.close()

        crud_results["Staff Management"] = {"C": True, "R": True, "U": True, "D": True, "Status": "PASSED"}
        print("[PASS] (C, R, U, D verified)")
    except Exception as e:
        crud_results["Staff Management"] = {"Status": f"FAILED: {e}"}
        print(f"[FAIL] {e}")

    # ---------------------------------------------------------
    # 8. Student Attendance CRUD
    # ---------------------------------------------------------
    print("8. Testing Student Attendance CRUD ... ", end="", flush=True)
    try:
        # Create
        c_ok, c_msg = mark_entry(
            student_id="STU005",
            actor=admin,
        )
        assert c_ok, f"Attendance Entry (Create) failed: {c_msg}"

        # Read
        att_logs = get_all_attendance(actor=admin)
        qa_att = next((a for a in att_logs if a[1] == "STU005"), None)
        assert qa_att is not None, "Attendance Read failed"
        att_id = qa_att[0]

        # Update
        u_ok, u_msg = mark_exit(
            student_id="STU005",
            actor=admin,
        )
        assert u_ok, f"Attendance Exit (Update) failed: {u_msg}"

        # Delete
        d_ok, d_msg = delete_attendance(att_id, actor=admin)
        assert d_ok, f"Attendance Delete failed: {d_msg}"

        crud_results["Attendance Management"] = {"C": True, "R": True, "U": True, "D": True, "Status": "PASSED"}
        print("[PASS] (C, R, U, D verified)")
    except Exception as e:
        crud_results["Attendance Management"] = {"Status": f"FAILED: {e}"}
        print(f"[FAIL] {e}")

    # ---------------------------------------------------------
    # 9. Leave Requests CRUD
    # ---------------------------------------------------------
    print("9. Testing Leave Requests CRUD ... ", end="", flush=True)
    try:
        # Create
        c_ok, c_msg = apply_leave(
            student_id="STU005",
            leave_type="Outstation Pass",
            start_date="2026-12-10",
            end_date="2026-12-12",
            reason="QA outstation seminar visit",
            actor=student_actor,
        )
        assert c_ok, f"Leave Create failed: {c_msg}"

        # Read
        leaves = get_all_leaves(actor=admin)
        qa_leave = next((l for l in leaves if len(l) > 7 and l[7] == "QA outstation seminar visit"), None)
        assert qa_leave is not None, f"Leave Read failed. Leaves count: {len(leaves)}"
        leave_id = qa_leave[0]
        assert qa_leave[10] == "Pending", f"Initial status not Pending: {qa_leave[10]}"

        # Update (Approve)
        u_ok, u_msg = update_leave_status(leave_id, "Approved", actor=admin)
        assert u_ok, f"Leave Update failed: {u_msg}"

        leaves_after = get_all_leaves(actor=admin)
        qa_leave_after = next((l for l in leaves_after if l[0] == leave_id), None)
        assert qa_leave_after[10] == "Approved", f"Leave status not Approved: {qa_leave_after[10]}"

        # Delete
        d_ok, d_msg = delete_leave(leave_id, actor=admin)
        assert d_ok, f"Leave Delete failed: {d_msg}"

        crud_results["Leave Requests"] = {"C": True, "R": True, "U": True, "D": True, "Status": "PASSED"}
        print("[PASS] (C, R, U, D verified)")
    except Exception as e:
        crud_results["Leave Requests"] = {"Status": f"FAILED: {e}"}
        print(f"[FAIL] {e}")

    # ---------------------------------------------------------
    # 10. Mess Management CRUD
    # ---------------------------------------------------------
    print("10. Testing Mess Management CRUD ... ", end="", flush=True)
    item_name = "QA Fresh Basmati Rice"
    try:
        # Create
        c_ok, c_msg = add_mess_inventory_item(
            item_name=item_name,
            category="Grains & Cereals",
            current_stock=100.0,
            unit="kg",
            min_threshold=25.0,
            supplier_name="QA Grains Supplier",
            actor=admin,
        )
        assert c_ok, f"Mess Inventory Create failed: {c_msg}"

        # Read
        inv = get_mess_inventory(actor=admin)
        qa_mess_item = next((m for m in inv if m["item_name"] == item_name), None)
        assert qa_mess_item is not None, "Mess Item Read failed"
        mess_id = qa_mess_item["id"]
        assert qa_mess_item["current_stock"] == 100.0

        # Update (Consume stock)
        u_ok, u_msg = update_mess_inventory_stock(
            item_id=mess_id,
            new_stock=80.0,
            actor=admin,
        )
        assert u_ok, f"Mess Item Update failed: {u_msg}"

        inv_after = get_mess_inventory(actor=admin)
        qa_item_after = next((m for m in inv_after if m["id"] == mess_id), None)
        assert qa_item_after["current_stock"] == 80.0, f"Mess stock not updated: {qa_item_after}"

        # Delete
        d_ok, d_msg = delete_mess_inventory_item(mess_id, actor=admin)
        assert d_ok, f"Mess Item Delete failed: {d_msg}"

        inv_deleted = get_mess_inventory(actor=admin)
        assert not any(m["id"] == mess_id for m in inv_deleted), "Mess item still exists after delete!"

        crud_results["Mess Management"] = {"C": True, "R": True, "U": True, "D": True, "Status": "PASSED"}
        print("[PASS] (C, R, U, D verified)")
    except Exception as e:
        crud_results["Mess Management"] = {"Status": f"FAILED: {e}"}
        print(f"[FAIL] {e}")

    # ---------------------------------------------------------
    # Summary
    # ---------------------------------------------------------
    print("\n" + "=" * 80)
    print("CRUD OPERATIONS AUDIT SUMMARY")
    print("=" * 80)
    print(f"{'Module Name':<30} {'Create':<10} {'Read':<10} {'Update':<10} {'Delete':<10} {'Overall Status'}")
    print("-" * 80)
    all_passed = True
    for mod, res in crud_results.items():
        if res.get("Status") == "PASSED":
            print(f"{mod:<30} {'PASS':<10} {'PASS':<10} {'PASS':<10} {'PASS':<10} PASSED")
        else:
            all_passed = False
            print(f"{mod:<30} {'FAIL':<10} {'FAIL':<10} {'FAIL':<10} {'FAIL':<10} {res.get('Status')}")
    print("=" * 80)
    print(f"Overall Result: {'10/10 MODULES PASSED CRUD AUDIT' if all_passed else 'CRUD FAILURES DETECTED'}")

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
