import pytest
import sqlite3
from database import get_connection
from services.auth_service import login_user
import services.warden_service as ws


@pytest.fixture(scope="module")
def admin_actor():
    success, user = login_user("karan", "admin123")
    assert success is True, "Admin login failed"
    assert user["role"] == "admin"
    assert "session_token" in user
    return user


def test_warden_operations_overview(admin_actor):
    ov = ws.get_warden_operations_overview(actor=admin_actor)
    assert isinstance(ov, dict)
    assert "total_rooms" in ov
    assert "occupied_beds" in ov
    assert "total_capacity" in ov
    assert "inside_count" in ov
    assert "outside_count" in ov
    assert "late_count" in ov
    assert "open_complaints" in ov
    assert "active_work_orders" in ov
    assert "dues_amount" in ov
    assert "low_stock_count" in ov


def test_warden_department_hub_summary(admin_actor):
    hub = ws.get_warden_department_hub_summary(actor=admin_actor)
    assert isinstance(hub, list)
    assert len(hub) == 11, f"Expected 11 connected departments, got {len(hub)}"

    dept_ids = {d["id"] for d in hub}
    expected = {
        "students", "security", "reception", "accountant", "parent",
        "mess", "maintenance", "housekeeping", "hr", "inventory", "owner"
    }
    assert dept_ids == expected, f"Department hub IDs mismatch: {dept_ids.symmetric_difference(expected)}"


def test_workflow_leave_approval_and_gatepass(admin_actor):
    conn = get_connection()
    try:
        cur = conn.cursor()
        stu = cur.execute("SELECT id FROM students WHERE status = 'Active' LIMIT 1;").fetchone()
        assert stu, "No active students found"
        stu_id = stu[0]

        # Insert a sample pending leave
        cur.execute(
            """
            INSERT INTO student_leaves (student_id, leave_type, start_date, end_date, total_days, reason, status)
            VALUES (?, 'Outpass', '2026-12-01', '2026-12-03', 2, 'Medical checkup', 'Pending');
            """,
            (stu_id,)
        )
        leave_id = cur.lastrowid
        conn.commit()
    finally:
        conn.close()

    # Warden reviews and approves leave
    ok, msg = ws.warden_approve_student_leave(leave_id=leave_id, parent_consent_verified=True, actor=admin_actor)
    assert ok is True, f"Failed to approve leave: {msg}"

    # Verify Gatepass was generated for Security Guard
    conn = get_connection()
    try:
        cur = conn.cursor()
        gp = cur.execute("SELECT token, status FROM qr_gate_passes WHERE leave_id = ?;", (leave_id,)).fetchone()
        assert gp is not None, "Gatepass record not created for security guard"
        assert gp[1] == "Approved"

        # Verify leave status updated
        st = cur.execute("SELECT status FROM student_leaves WHERE id = ?;", (leave_id,)).fetchone()[0]
        assert st == "Approved"
    finally:
        conn.close()


def test_workflow_complaint_to_work_order(admin_actor):
    conn = get_connection()
    try:
        cur = conn.cursor()
        stu = cur.execute("SELECT id FROM students WHERE status = 'Active' LIMIT 1;").fetchone()
        stu_id = stu[0]

        cur.execute(
            """
            INSERT INTO complaints (student_id, category, description, priority, status)
            VALUES (?, 'Plumbing', 'Water tap leaking heavily in bathroom 2B', 'High', 'Pending');
            """,
            (stu_id,)
        )
        comp_id = cur.lastrowid
        conn.commit()
    finally:
        conn.close()

    # 1. Below threshold (<= 2500)
    ok, msg = ws.warden_convert_complaint_to_work_order(
        complaint_id=comp_id,
        priority="High",
        notes="Replace washer valve",
        technician_name="Ramesh Plumber",
        estimated_cost=500.0,
        actor=admin_actor,
    )
    assert ok is True, f"Failed to convert complaint: {msg}"
    assert "Owner authorization required" not in msg

    # 2. Above threshold (> 2500) -> flags for Owner
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO complaints (student_id, category, description, priority, status)
            VALUES (?, 'Electrical', 'Geyser heating element burnt out', 'High', 'Pending');
            """,
            (stu_id,)
        )
        comp_id2 = cur.lastrowid
        conn.commit()
    finally:
        conn.close()

    ok2, msg2 = ws.warden_convert_complaint_to_work_order(
        complaint_id=comp_id2,
        priority="Emergency",
        notes="Commercial geyser unit repair",
        technician_name="PowerTech Electric",
        estimated_cost=4500.0,
        actor=admin_actor,
    )
    assert ok2 is True
    assert "Owner authorization required as cost > ₹2,500" in msg2


def test_workflow_material_requisition_thresholds(admin_actor):
    # Case A: <= ₹5,000 -> Routes directly to Inventory Manager
    ok1, msg1 = ws.warden_create_material_requisition(
        item_name="Phenyl and Detergent Cans",
        quantity=5,
        estimated_unit_cost=300.0,
        justification="Washroom cleaning supplies",
        actor=admin_actor,
    )
    assert ok1 is True
    assert "Routed to Inventory Manager" in msg1

    # Case B: > ₹5,000 -> Flags for Owner approval
    ok2, msg2 = ws.warden_create_material_requisition(
        item_name="High-Capacity Inverter Batteries",
        quantity=2,
        estimated_unit_cost=7500.0,
        justification="Power backup replacement",
        actor=admin_actor,
    )
    assert ok2 is True
    assert "Forwarded to Owner for approval as cost > ₹5,000" in msg2


def test_workflow_room_allocation_and_onboarding(admin_actor):
    conn = get_connection()
    try:
        cur = conn.cursor()
        # Find or create a student needing allocation
        cur.execute(
            """
            INSERT INTO students (student_id, name, course, phone, email, status)
            VALUES ('STU_TEST_WARDEN', 'Test Admitted Resident', 'B.Tech', '9876543219', 'admit_test@hostel.local', 'Active');
            """
        )
        new_stu_id = cur.lastrowid

        # Find room with available capacity
        rm = cur.execute("SELECT room_number FROM rooms WHERE occupied_beds < capacity LIMIT 1;").fetchone()
        assert rm, "No room with available bed found"
        r_num = rm[0]
        conn.commit()
    finally:
        conn.close()

    ok, msg = ws.warden_onboard_admitted_student(
        student_id=new_stu_id,
        room_number=r_num,
        bed_number="Bed A",
        actor=admin_actor,
    )
    assert ok is True, f"Failed to onboard student: {msg}"
    assert "Housekeeping notified" in msg


def test_warden_directives_and_reporting(admin_actor):
    # Test Mess Directive
    ok1, msg1 = ws.warden_issue_department_directive(
        department="mess",
        title="Dinner Quality Check",
        description="Inspect oil quality used in fryers and ensure evening snacks are served warm.",
        priority="High",
        actor=admin_actor,
    )
    assert ok1 is True

    # Test Housekeeping Directive
    ok2, msg2 = ws.warden_issue_department_directive(
        department="housekeeping",
        title="Sanitize 3rd Floor Corridors",
        description="Dust and mop 3rd floor west wing before 5 PM.",
        priority="Medium",
        actor=admin_actor,
    )
    assert ok2 is True

    # Test Reporting to Owner
    ok3, msg3 = ws.submit_warden_report_to_owner(
        title="Daily Operational Briefing",
        summary="All departments active. Water pump serviced. Gate log audited.",
        actor=admin_actor,
    )
    assert ok3 is True


def test_warden_rbac_restrictions(admin_actor):
    from services.fee_service import reconcile_bank_and_cash
    from utils.authorization import AuthorizationError

    # Warden cannot execute accountant/owner bank reconciliation
    with pytest.raises(AuthorizationError):
        reconcile_bank_and_cash(actor=admin_actor, bank_balance=100000.0, cash_balance=5000.0)
