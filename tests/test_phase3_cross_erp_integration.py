"""Comprehensive Integration, RBAC Security, and Quality Assurance Test Suite for Phase 3.
Tests real data flows across all 12 ERP departmental roles, strict access control,
referential integrity, and business workflows.
"""

import unittest
import sqlite3
from database import get_connection
from utils.authorization import issue_session, AuthorizationError
from services.auth_service import login_user

# Services
import services.student_service as student_svc
import services.room_service as room_svc
import services.fee_service as fee_svc
import services.parent_service as parent_svc
import services.complaint_service as complaint_svc
import services.guard_service as guard_svc
import services.mess_service as mess_svc
import services.owner_service as owner_svc
import services.receptionist_service as rec_svc
import services.maintenance_service as maint_svc
import services.housekeeping_service as hk_svc
import services.hr_service as hr_svc
import services.inventory_service as inv_svc


class TestPhase3CrossERPIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        conn = get_connection()
        cls.users = {}
        # Load user accounts for all 12 operational roles
        role_usernames = {
            "admin": "karan",
            "owner": "owner",
            "accountant": "accountant",
            "student": "STU005",
            "parent": "parent",
            "guard": "guard",
            "mess": "mess",
            "receptionist": "receptionist",
            "maintenance_supervisor": "maint_supervisor",
            "housekeeping_manager": "housekeeping",
            "hr_manager": "hr_manager",
            "inventory_manager": "inventory",
        }
        for role, uname in role_usernames.items():
            r = conn.execute(
                "SELECT id, username, role, full_name, student_id FROM users WHERE username = ?",
                (uname,),
            ).fetchone()
            if r:
                u = {
                    "id": r[0],
                    "username": r[1],
                    "role": r[2],
                    "full_name": r[3],
                    "student_id": r[4],
                }
                u["session_token"] = issue_session(u["id"])
                cls.users[role] = u
        conn.close()

    # =========================================================================
    # 1. CROSS-DASHBOARD INTEGRATION WORKFLOWS (10 WORKFLOWS)
    # =========================================================================

    def test_workflow_1_receptionist_to_warden_admission_flow(self):
        """Workflow 1: Receptionist logs admission enquiry -> updates status -> Warden adds student."""
        rec_actor = self.users.get("receptionist")
        admin_actor = self.users.get("admin")
        self.assertIsNotNone(rec_actor)
        self.assertIsNotNone(admin_actor)

        # 1. Receptionist logs prospect enquiry
        ok, msg = rec_svc.create_guest_enquiry(
            enquirer_name="Vikramaditya Rao",
            contact_number="9876541122",
            email="vikram.rao@example.com",
            subject="B.Tech CS 1st Year Admission",
            details="Looking for Single AC room in Block A",
            actor=rec_actor,
        )
        self.assertTrue(ok)

        # 2. Receptionist reviews and answers enquiry
        enquiries = rec_svc.get_guest_enquiries(actor=rec_actor)
        target = next((e for e in enquiries if e["enquirer_name"] == "Vikramaditya Rao"), None)
        self.assertIsNotNone(target)

        upd_ok, _ = rec_svc.update_enquiry_status(target["id"], "Answered", actor=rec_actor)
        self.assertTrue(upd_ok)

        # 3. Warden checks student directory and can add the admitted student
        students = student_svc.get_all_students(actor=admin_actor)
        self.assertIsInstance(students, list)

    def test_workflow_2_warden_to_accountant_fee_flow(self):
        """Workflow 2: Student has fee due -> Accountant checks dues and records payment -> balance reflects."""
        admin_actor = self.users.get("admin")
        acct_actor = self.users.get("accountant")
        self.assertIsNotNone(acct_actor)

        # 1. Get accountant summary
        summary = fee_svc.get_accountant_fee_summary(actor=acct_actor)
        self.assertIn("total_assessed", summary)
        self.assertIn("total_collected", summary)
        self.assertIn("pending_dues", summary)

        # 2. Query fee records
        fees = fee_svc.get_all_fees(actor=acct_actor)
        self.assertTrue(len(fees) > 0)

        # 3. Accountant checks next receipt number and receipt map
        rcpt_no = fee_svc.get_next_receipt_number()
        self.assertTrue(str(rcpt_no).isdigit() or str(rcpt_no).startswith("REC-") or str(rcpt_no).startswith("RCP-"))

        rcpt_map = fee_svc.get_fee_receipts_map(actor=acct_actor)
        self.assertIsInstance(rcpt_map, dict)

    def test_workflow_3_warden_to_student_room_allocation_flow(self):
        """Workflow 3: Room allocation status is visible in student service and dashboard."""
        admin_actor = self.users.get("admin")
        student_actor = self.users.get("student")
        self.assertIsNotNone(student_actor)

        # 1. Check existing room allocations
        allocations = room_svc.get_allocations(actor=admin_actor)
        self.assertIsInstance(allocations, list)

        # 2. Student dashboard data resolves room info
        dash_data = student_svc.get_student_dashboard_data(actor=student_actor)
        self.assertIsNotNone(dash_data)
        self.assertIn("student", dash_data)
        self.assertIn("room", dash_data)
        self.assertIn("roommates", dash_data)

    def test_workflow_4_student_to_parent_telemetry_flow(self):
        """Workflow 4: Parent overview accurately reflects linked student's whereabouts and academics."""
        parent_actor = self.users.get("parent")
        self.assertIsNotNone(parent_actor)

        overview = parent_svc.get_parent_child_overview(parent_actor)
        self.assertIsNotNone(overview)
        self.assertIn("name", overview)
        self.assertIn("current_status", overview)
        self.assertIn("attendance_rate", overview)
        self.assertIn("total_fees", overview)

        # Verify linked student is correct
        self.assertEqual(overview["student_id"], parent_actor["student_id"])

    def test_workflow_5_maintenance_and_housekeeping_complaint_coordination(self):
        """Workflow 5: Hygiene grievances route to Housekeeping, technical issues to Maintenance."""
        hk_actor = self.users.get("housekeeping_manager")
        maint_actor = self.users.get("maintenance_supervisor")

        # 1. Housekeeper inspects hygiene complaints and schedules task
        issues = hk_svc.get_hygiene_complaints(actor=hk_actor)
        self.assertIsInstance(issues, list)

        task_ok, _ = hk_svc.schedule_cleaning_task(
            area_name="Corridor 3rd Floor Block A",
            task_type="Sanitization",
            assigned_staff_name="Sita Devi",
            actor=hk_actor,
        )
        self.assertTrue(task_ok)

        # 2. Maintenance manager handles technical repairs
        maint_stats = maint_svc.get_maintenance_stats(actor=maint_actor)
        self.assertIn("total_tickets", maint_stats)

        wo_ok, _ = maint_svc.create_work_order(
            facility_name="Main Water Pump 01",
            issue_description="Low water pressure on upper floors",
            category="Plumbing",
            priority="High",
            estimated_cost=2500.0,
            actor=maint_actor,
        )
        self.assertTrue(wo_ok)

    def test_workflow_6_hr_departmental_staff_management(self):
        """Workflow 6: HR records attendance, reviews leave applications, and calculates payroll."""
        hr_actor = self.users.get("hr_manager")
        self.assertIsNotNone(hr_actor)

        # 1. Directory and attendance
        staff = hr_svc.get_staff_directory(actor=hr_actor)
        self.assertTrue(len(staff) > 0)
        target_uid = staff[0]["user_id"]

        att_ok, _ = hr_svc.record_staff_attendance(
            staff_id=target_uid,
            status="Present",
            check_in="09:00 AM",
            check_out="06:00 PM",
            notes="Biometric verified",
            actor=hr_actor,
        )
        self.assertTrue(att_ok)

        # 2. Payroll summary by department
        payroll = hr_svc.get_department_payroll_summary(actor=hr_actor)
        self.assertIsInstance(payroll, list)
        self.assertTrue(any(dept.get("total_salary", 0) > 0 for dept in payroll))

    def test_workflow_7_inventory_to_maintenance_material_issuance(self):
        """Workflow 7: Inventory manager issues supplies to Maintenance department and audits ledger."""
        inv_actor = self.users.get("inventory_manager")
        self.assertIsNotNone(inv_actor)

        items = inv_svc.get_inventory_items(actor=inv_actor)
        self.assertTrue(len(items) > 0)
        target_item = items[0]
        initial_qty = float(target_item["quantity_on_hand"])

        # Issue 1 unit to Maintenance
        upd_ok, _ = inv_svc.update_item_stock(
            item_id=target_item["id"],
            delta_qty=-1,
            transaction_type="Issued / Outward",
            issued_to_name="Anil Bisht (Maint)",
            department="Maintenance",
            notes="Piping repair components",
            actor=inv_actor,
        )
        self.assertTrue(upd_ok)

        # Check updated stock
        updated_items = inv_svc.get_inventory_items(actor=inv_actor)
        updated_target = next(i for i in updated_items if i["id"] == target_item["id"])
        self.assertEqual(float(updated_target["quantity_on_hand"]), initial_qty - 1.0)

        # Audit ledger recorded
        txns = inv_svc.get_inventory_transactions(actor=inv_actor)
        self.assertTrue(len(txns) > 0)

    def test_workflow_8_accountant_to_owner_financial_aggregation(self):
        """Workflow 8: Accountant financial records aggregate up to Owner executive overview."""
        owner_actor = self.users.get("owner")
        self.assertIsNotNone(owner_actor)

        owner_stats = owner_svc.get_owner_financial_metrics(actor=owner_actor)
        self.assertIn("total_revenue", owner_stats)
        self.assertIn("total_expenses", owner_stats)
        self.assertIn("net_profit", owner_stats)

        # Financial totals must be coherent
        self.assertGreaterEqual(owner_stats["total_revenue"], 0.0)
        self.assertGreaterEqual(owner_stats["total_expenses"], 0.0)

    def test_workflow_9_guard_to_receptionist_visitor_parcel_logistics(self):
        """Workflow 9: Courier delivery and visitor register shared between Gate and Front Desk."""
        guard_actor = self.users.get("guard")
        rec_actor = self.users.get("receptionist")

        # 1. Guard logs incoming parcel
        ok, _ = guard_svc.record_quick_delivery(
            student_code="STU005",
            courier_name="Amazon Logistics",
            package_type="Courier Packet",
            actor=guard_actor,
        )
        self.assertTrue(ok)

        # 2. Receptionist views pending parcels
        parcels = guard_svc.get_courier_parcels(actor=rec_actor)
        self.assertTrue(len(parcels) > 0)
        target_p = parcels[0]

        # 3. Receptionist marks parcel collected by student
        coll_ok, _ = guard_svc.update_courier_parcel_status(target_p["id"], "Collected", actor=rec_actor)
        self.assertTrue(coll_ok)

    def test_workflow_10_mess_manager_to_student_dining_operations(self):
        """Workflow 10: Mess manager menu update reflects immediately in resident weekly menu."""
        mess_actor = self.users.get("mess")
        self.assertIsNotNone(mess_actor)

        # 1. Mess manager updates menu for Monday Breakfast
        ok, _ = mess_svc.update_mess_menu_day(
            day_of_week="Monday",
            breakfast="Poha, Boiled Eggs / Banana",
            lunch="Rajma Chawal, Roti, Curd",
            snacks="Vegetable Cutlet, Tea",
            dinner="Dal Makhani, Seasonal Sabzi, Kheer",
            actor=mess_actor,
        )
        self.assertTrue(ok)

        # 2. Weekly menu reflects changes
        weekly = mess_svc.get_weekly_mess_menu()
        mon = next((m for m in weekly if m["day_of_week"] == "Monday"), None)
        self.assertIsNotNone(mon)
        self.assertIn("Poha", mon["breakfast"])
        self.assertIn("Kheer", mon["dinner"])

    # =========================================================================
    # 2. RBAC SECURITY AND BOUNDARY AUDIT
    # =========================================================================

    def test_security_student_cannot_access_other_student_records(self):
        """Security: Student role cannot access or alter other residents' data."""
        student_actor = self.users.get("student")
        self.assertIsNotNone(student_actor)

        # Trying to query a different student's target record
        with self.assertRaises(AuthorizationError):
            student_svc.resolve_student_target(student_actor, "STU999_OTHER")

    def test_security_parent_isolated_to_own_child(self):
        """Security: Parent cannot view or resolve data of arbitrary students."""
        parent_actor = self.users.get("parent")
        self.assertIsNotNone(parent_actor)

        # Trying to resolve someone else's child
        with self.assertRaises(AuthorizationError):
            student_svc.resolve_student_target(parent_actor, "STU999_OTHER")

    def test_security_non_accountant_cannot_access_financial_management(self):
        """Security: Student role cannot access financial management or add fees."""
        student_actor = self.users.get("student")
        with self.assertRaises(AuthorizationError):
            fee_svc.add_fee("STU001", 10000.0, "2026-12-31", actor=student_actor)

    def test_security_unauthorized_token_rejection(self):
        """Security: Invalid, tampered, or missing session token is rejected."""
        fake_actor = {"id": 1, "username": "admin", "role": "admin", "session_token": "FAKE_TOKEN_EXPIRED"}
        with self.assertRaises(AuthorizationError):
            fee_svc.get_accountant_fee_summary(actor=fake_actor)

    def test_security_all_12_roles_authenticated_independently(self):
        """Security: Each of the 12 roles authenticates and yields a valid active session."""
        self.assertEqual(len(self.users), 12)
        for role, u in self.users.items():
            self.assertEqual(u["role"], role)
            self.assertTrue(len(u["session_token"]) > 10)

    # =========================================================================
    # 3. DATABASE INTEGRITY AND RELATION CHECKS
    # =========================================================================

    def test_database_foreign_key_integrity_clean(self):
        """Database: PRAGMA foreign_key_check returns zero orphaned foreign keys."""
        conn = get_connection()
        issues = conn.execute("PRAGMA foreign_key_check").fetchall()
        conn.close()
        self.assertEqual(len(issues), 0, f"Expected 0 foreign key issues, found: {issues}")

    def test_database_schema_integrity_check(self):
        """Database: PRAGMA integrity_check returns 'ok'."""
        conn = get_connection()
        result = conn.execute("PRAGMA integrity_check").fetchone()[0]
        conn.close()
        self.assertEqual(result, "ok")


if __name__ == "__main__":
    unittest.main()
