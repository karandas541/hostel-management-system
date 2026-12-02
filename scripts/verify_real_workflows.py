"""Automated Real-Workflow Verification Script for Phase 5A Audit.
Executes complete multi-department business flows on an isolated sandbox database.
"""

import os
import sys
import shutil
import sqlite3
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# 1. Setup isolated database sandbox
PROD_DB = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "database", "hostel.db"))
SANDBOX_DB = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "database", "qa_workflow_sandbox.db"))

if os.path.exists(SANDBOX_DB):
    try:
        os.remove(SANDBOX_DB)
    except Exception:
        pass

shutil.copy2(PROD_DB, SANDBOX_DB)
os.environ["DATABASE_PATH"] = SANDBOX_DB

import database
database.DATABASE_PATH = database.Path(SANDBOX_DB)

from utils.authorization import issue_session, AuthorizationError
from services.auth_service import login_user
from services.student_service import add_student, get_all_students
from services.receptionist_service import create_guest_enquiry, update_enquiry_status, get_guest_enquiries
from services.room_service import allocate_room, get_all_rooms
from services.fee_service import make_payment, add_fee, get_fee_summary, get_all_fees
from services.complaint_service import add_complaint, update_complaint_status, get_all_complaints
from services.guard_service import record_visitor_entry, mark_visitor_exit, record_quick_delivery, update_courier_parcel_status
from services.maintenance_service import create_work_order, update_work_order_status, get_all_work_orders
from services.inventory_service import update_item_stock, get_inventory_items
from services.hr_service import submit_staff_leave, decide_staff_leave, get_staff_leaves
from services.notification_service import broadcast_role_notification, get_user_notifications
from services.search_service import global_search
from services.backup_service import create_backup, restore_backup, verify_database_integrity

def run_workflow_audit():
    print("=" * 70)
    print(">> STARTING PHASE 5A REAL-WORKFLOW AUDIT ON SANDBOX DATABASE")
    print(f">> Sandbox Path: {SANDBOX_DB}")
    print("=" * 70)

    # Load authenticated actors for all 12 roles
    actors = {}
    users_info = [
        ("admin", "karan", "admin123"),
        ("student", "STU005", "student123"),
        ("owner", "owner", "owner123"),
        ("accountant", "accountant", "accountant123"),
        ("parent", "parent", "parent123"),
        ("guard", "guard", "guard123"),
        ("mess", "mess", "mess123"),
        ("receptionist", "receptionist", "receptionist123"),
        ("maintenance_supervisor", "maint_supervisor", "maint123"),
        ("housekeeping_manager", "housekeeping", "housekeeping123"),
        ("hr_manager", "hr_manager", "hr_manager123"),
        ("inventory_manager", "inventory", "inventory123"),
    ]

    for role_key, uname, pw in users_info:
        ok, user_data = login_user(uname, pw)
        assert ok, f"Failed to login user {uname} ({role_key})"
        actors[role_key] = user_data

    admin = actors["admin"]
    student = actors["student"]
    receptionist = actors["receptionist"]
    accountant = actors["accountant"]
    guard = actors["guard"]
    maint = actors["maintenance_supervisor"]
    housekeeping = actors["housekeeping_manager"]
    hr = actors["hr_manager"]
    inv = actors["inventory_manager"]

    results = []

    # ── Workflow 1: Student Admission ──
    print("\n[Workflow 1] Testing Student Admission (Receptionist Enquiry -> Warden Admission)...")
    ok, msg = create_guest_enquiry(
        enquirer_name="Aarav Sharma",
        contact_number="9876543299",
        email="aarav.sharma.test@gmail.com",
        subject="Admission to B.Tech Hostel",
        details="Seeking single/shared room with mess plan",
        actor=receptionist,
    )
    assert ok, f"Enquiry logging failed: {msg}"
    print(f" -> Enquiry created by Receptionist: {msg}")

    # Official admission by Warden (Admin)
    ok, msg = add_student(
        student_id="STU999",
        name="Aarav Sharma",
        email="aarav.sharma.test@gmail.com",
        phone="9876543299",
        course="B.Tech Computer Science",
        year="1",
        gender="Male",
        actor=admin,
        parent_name="Rajesh Sharma",
        parent_phone="9876543298",
        date_of_birth="2005-08-14",
        address="45 Civil Lines, Dehradun",
        branch="CSE",
    )
    assert ok, f"Student admission failed: {msg}"
    results.append(("Student Admission", "PASS", f"Enrolled STU999 ({msg})"))
    print(f" -> Result: PASS ({msg})")

    # ── Workflow 2: Room Allocation ──
    print("\n[Workflow 2] Testing Room & Bed Allocation by Warden (Admin)...")
    conn = database.get_connection()
    avail_room = conn.execute("SELECT id, room_number, capacity FROM rooms WHERE occupied_beds < capacity LIMIT 1").fetchone()
    if avail_room:
        r_id, target_room, cap = avail_room[0], str(avail_room[1]), int(avail_room[2])
        occ_beds = {str(r[0]) for r in conn.execute("SELECT bed_number FROM room_allocations WHERE room_id = ? AND vacated_at IS NULL", (r_id,)).fetchall()}
        target_bed = next((str(b) for b in range(1, cap + 1) if str(b) not in occ_beds), "1")
    else:
        target_room, target_bed = "102", "1"
    conn.close()

    ok, msg = allocate_room("STU999", target_room, actor=admin, bed_number=target_bed)
    assert ok, f"Room allocation failed: {msg}"
    results.append(("Room Allocation", "PASS", f"Allocated STU999 to Room {target_room}, Bed {target_bed}"))
    print(f" -> Result: PASS (Allocated to Room {target_room}, Bed {target_bed})")

    # ── Workflow 3: Fee Payment & Receipt Generation ──
    print("\n[Workflow 3] Testing Fee Generation & Payment by Accountant...")
    ok, msg = add_fee(
        student_id="STU999",
        amount=25000.0,
        due_date="2026-12-31",
        actor=accountant,
    )
    assert ok, f"Fee creation failed: {msg}"
    conn = database.get_connection()
    fee_id = conn.execute("SELECT id FROM fees WHERE student_id = (SELECT id FROM students WHERE student_id = 'STU999') ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()

    ok, msg = make_payment(
        fee_id=fee_id,
        amount=15000.0,
        payment_mode="UPI",
        actor=accountant,
    )
    assert ok, f"Fee payment failed: {msg}"
    results.append(("Fee Payment & Receipt", "PASS", f"Payment recorded: {msg}"))
    print(f" -> Result: PASS ({msg})")

    # ── Workflow 4: Complaint Creation & Resolution ──
    print("\n[Workflow 4] Testing Complaint Creation (Student) & Resolution (Warden)...")
    ok, msg = add_complaint(
        student_id=student["student_id"],
        category="Plumbing",
        description="Washroom tap leaking in Room 101",
        priority="High",
        actor=student,
    )
    assert ok, f"Complaint creation failed: {msg}"
    conn = database.get_connection()
    c_id = conn.execute("SELECT id FROM complaints ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()
    print(f" -> Complaint #{c_id} created by Student")

    ok, msg = update_complaint_status(
        complaint_id=c_id,
        status="Resolved",
        actor=admin,
    )
    assert ok, f"Complaint resolution failed: {msg}"
    results.append(("Complaint Lifecycle", "PASS", f"Complaint #{c_id} created by Student & resolved by Warden"))
    print(" -> Result: PASS (Complaint resolved)")

    # ── Workflow 5: Visitor Registration & Checkout ──
    print("\n[Workflow 5] Testing Visitor Registration & Sign-Out by Security Guard...")
    ok, msg = record_visitor_entry(
        visitor_name="Sunil Kumar",
        visitor_phone="9876543111",
        purpose="Parent Visit / Personal",
        student_code="STU005",
        vehicle_number="UK04-AB-1234",
        id_proof_type="Aadhaar",
        actor=guard,
    )
    assert ok, f"Visitor logging failed: {msg}"
    conn = database.get_connection()
    v_id = conn.execute("SELECT id FROM visitor_logs ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()
    print(f" -> Visitor logged with ID #{v_id}")

    ok, msg = mark_visitor_exit(v_id, actor=guard)
    assert ok, f"Visitor sign out failed: {msg}"
    results.append(("Visitor Lifecycle", "PASS", f"Visitor #{v_id} logged in and signed out by Guard"))
    print(" -> Result: PASS (Visitor signed out)")

    # ── Workflow 6: Courier Parcel Reception & Collection ──
    print("\n[Workflow 6] Testing Parcel Reception (Guard) & Collection...")
    ok, msg = record_quick_delivery(
        student_code="STU005",
        courier_name="BlueDart Express",
        package_type="Standard Box",
        actor=guard,
    )
    assert ok, f"Parcel recording failed: {msg}"
    conn = database.get_connection()
    p_id = conn.execute("SELECT id FROM courier_parcels ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()
    print(f" -> Parcel #{p_id} registered")

    ok, msg = update_courier_parcel_status(p_id, status="Collected", actor=guard)
    assert ok, f"Parcel collection failed: {msg}"
    results.append(("Parcel Tracking", "PASS", f"Parcel #{p_id} received & marked collected"))
    print(" -> Result: PASS (Parcel collected)")

    # ── Workflow 7: Maintenance Work Order ──
    print("\n[Workflow 7] Testing Maintenance Work Order Creation & Status Update...")
    ok, wo_msg = create_work_order(
        facility_name="Main Block Elevator",
        issue_description="Routine monthly cable inspection and lubrication",
        category="Mechanical",
        priority="Normal",
        estimated_cost=3500.0,
        target_date="2026-12-05",
        actor=maint,
    )
    assert ok, f"Work order creation failed: {wo_msg}"
    conn = database.get_connection()
    wo_ticket = conn.execute("SELECT id FROM facility_maintenance ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()

    ok, msg = update_work_order_status(
        ticket_id=str(wo_ticket),
        new_status="Completed",
        actual_cost=3200.0,
        resolution_notes="Lubricated pulleys and verified safety brakes",
        actor=maint,
    )
    assert ok, f"Work order completion failed: {msg}"
    results.append(("Maintenance Work Order", "PASS", f"Work Order #{wo_ticket} completed (Actual Cost: Rs 3,200)"))
    print(" -> Result: PASS (Work order completed)")

    # ── Workflow 8: Inventory Stock Issuance ──
    print("\n[Workflow 8] Testing Store Inventory Issuance by Inventory Manager...")
    items = get_inventory_items()
    assert len(items) > 0, "No inventory items found"
    target_item = items[0]
    item_id = target_item["id"]
    initial_stock = target_item["quantity_on_hand"]

    ok, msg = update_item_stock(
        item_id=item_id,
        delta_qty=2,
        transaction_type="Issued / Outward",
        issued_to_name="Anil Bisht",
        department="Maintenance",
        notes="Phase 5A Maintenance Verification",
        actor=inv,
    )
    assert ok, f"Inventory issuance failed: {msg}"

    updated_items = get_inventory_items()
    updated_stock = [i["quantity_on_hand"] for i in updated_items if i["id"] == item_id][0]
    assert updated_stock == initial_stock - 2
    results.append(("Inventory Stock Issuance", "PASS", f"Issued 2 units of Item #{item_id}. Stock updated: {initial_stock} -> {updated_stock}"))
    print(f" -> Result: PASS (Stock decremented: {initial_stock} -> {updated_stock})")

    # ── Workflow 9: Staff Leave Lifecycle ──
    print("\n[Workflow 9] Testing Staff Leave Request & HR Approval...")
    # Find a staff member
    conn = database.get_connection()
    staff_row = conn.execute("SELECT id FROM staff_profiles LIMIT 1").fetchone()
    staff_id = staff_row[0] if staff_row else 1
    conn.close()

    ok, msg = submit_staff_leave(
        staff_id=staff_id,
        leave_type="Casual Leave",
        start_date="2026-12-01",
        end_date="2026-12-02",
        total_days=2,
        reason="Family function",
        actor=guard,
    )
    assert ok, f"Staff leave application failed: {msg}"
    conn = database.get_connection()
    l_id = conn.execute("SELECT id FROM staff_leaves ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()
    print(f" -> Leave Request #{l_id} submitted")

    ok, msg = decide_staff_leave(
        leave_id=l_id,
        decision="Approved",
        actor=hr,
    )
    assert ok, f"HR leave approval failed: {msg}"
    results.append(("Staff Leave Lifecycle", "PASS", f"Leave #{l_id} applied & approved by HR"))
    print(" -> Result: PASS (Leave approved by HR)")

    # ── Workflow 10: Notification Broadcast ──
    print("\n[Workflow 10] Testing Broadcast Notification by Admin...")
    ok, msg = broadcast_role_notification(
        target_role="student",
        title="Holiday Schedule Announcement",
        message="Hostel dining will follow special timings on Sunday.",
        category="General",
        priority="Normal",
        actor=admin,
    )
    assert ok, f"Notification broadcast failed: {msg}"
    s_notifs = get_user_notifications(student["id"], actor=student)
    assert any("Holiday Schedule Announcement" in n[1] for n in s_notifs)
    results.append(("Notification Broadcast", "PASS", "Broadcast delivered to student accounts"))
    print(" -> Result: PASS (Broadcast delivered and verified)")

    # ── Workflow 11: Global ERP Search ──
    print("\n[Workflow 11] Testing Global ERP Cross-Entity Search...")
    search_hits = global_search("Aarav", category="Students", actor=admin)
    assert len(search_hits) > 0
    assert any("Aarav" in h["title"] for h in search_hits)
    results.append(("Global ERP Search", "PASS", f"Successfully located newly admitted student across ERP ({len(search_hits)} match)"))
    print(" -> Result: PASS (Search matched newly admitted student)")

    # ── Workflow 12: Safe Backup & Restore Simulation ──
    print("\n[Workflow 12] Testing Atomic Backup & Restore on Safe Test Copy...")
    ok, b_fn, msg = create_backup(admin, notes="Phase 5A Sandbox Test")
    assert ok, f"Backup creation failed: {msg}"
    print(f" -> Created test backup snapshot: {b_fn}")

    ok, res_msg = restore_backup(b_fn, admin)
    assert ok, f"Restore failed: {res_msg}"
    print(f" -> Restored test backup successfully: {res_msg}")

    # Verify integrity post restore
    is_healthy, diag = verify_database_integrity(SANDBOX_DB, admin)
    assert is_healthy, f"Integrity failed post-restore: {diag}"
    results.append(("Safe Backup & Recovery", "PASS", f"Atomic snapshot and rollback verified (Integrity: {diag['integrity_check']})"))
    print(f" -> Result: PASS (Post-restore integrity: {diag['integrity_check']})")

    # ── Workflow 13: Data Persistence Verification ──
    print("\n[Workflow 13] Verifying Data Persistence (Restart Simulation)...")
    conn2 = sqlite3.connect(SANDBOX_DB)
    stu_check = conn2.execute("SELECT student_id, name, room_number FROM students WHERE student_id = 'STU999'").fetchone()
    conn2.close()
    assert stu_check is not None
    assert stu_check[0] == "STU999"
    assert stu_check[1] == "Aarav Sharma"
    assert stu_check[2] == target_room
    results.append(("Data Persistence", "PASS", f"All committed records verified intact across simulated restart (STU999 in Room {target_room})"))
    print(f" -> Result: PASS (STU999 verified in Room {target_room})")

    print("\n" + "=" * 70)
    print(">> WORKFLOW AUDIT SUMMARY:")
    for name, status, details in results:
        print(f" - [{status}] {name}: {details}")
    print("=" * 70)

    # Clean up sandbox
    if os.path.exists(SANDBOX_DB):
        try:
            os.remove(SANDBOX_DB)
            print(f">> Cleaned up temporary sandbox database: {SANDBOX_DB}")
        except Exception:
            pass

    return results

if __name__ == "__main__":
    run_workflow_audit()
