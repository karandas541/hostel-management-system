"""Master ERP Completion Regression, Workflow, RBAC & Excel Export Verification Suite."""

from pathlib import Path
import tempfile
import unittest
import flet as ft

from database import get_connection
from utils.authorization import AuthorizationError, issue_session, revoke_session
from services import (
    erp_integration_service as erp_svc,
    owner_service,
    warden_service,
    fee_service,
    student_service,
    parent_service,
    guard_service,
    mess_service,
    receptionist_service,
    maintenance_service,
    housekeeping_service,
    hr_service,
    inventory_service,
    leave_service,
    search_service,
)
from analytics.excel_exporter import generate_erp_excel_workbook


class _MockPage:
    def __init__(self):
        self.theme_mode = ft.ThemeMode.LIGHT
        self.overlay = []
        self.snack_bar = None
        self.web = False
        self.controls = []

    def update(self):
        pass

    def show_dialog(self, dlg):
        self.overlay.append(dlg)

    def pop_dialog(self):
        if self.overlay:
            self.overlay.pop()

    def close_dialog(self):
        pass

    def launch_url(self, url):
        pass


class TestMasterERPCompletion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        conn = get_connection()
        cls.actors = {}
        try:
            role_users = [
                ("owner", "owner"),
                ("admin", "karan"),
                ("student", "STU005"),
                ("accountant", "accountant"),
                ("parent", "parent"),
                ("guard", "guard"),
                ("mess", "mess"),
                ("receptionist", "receptionist"),
                ("maintenance_supervisor", "maint_supervisor"),
                ("housekeeping_manager", "housekeeping"),
                ("hr_manager", "hr_manager"),
                ("inventory_manager", "inventory"),
            ]
            for role_key, uname in role_users:
                r = conn.execute(
                    "SELECT id, username, role, full_name, student_id FROM users WHERE username = ? LIMIT 1",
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
                    u["session_token"] = issue_session(r[0])
                    cls.actors[role_key] = u
        finally:
            conn.close()

    @classmethod
    def tearDownClass(cls):
        for u in cls.actors.values():
            revoke_session(u.get("session_token"))

    def setUp(self):
        self.page = _MockPage()

    def test_01_all_12_dashboards_and_new_tabs_render(self):
        """Instantiate all updated views and switch through all newly added tabs without error."""
        from flet_views.owner_dashboard_view import OwnerDashboardSubView
        from flet_views.warden_dashboard_view import WardenDashboardSubView
        from flet_views.student_dashboard_view import StudentDashboardSubView
        from flet_views.accountant_dashboard_view import AccountantDashboardSubView
        from flet_views.parent_dashboard_view import ParentDashboardSubView
        from flet_views.guard_dashboard_view import GuardDashboardSubView
        from flet_views.mess_dashboard_view import MessDashboardSubView
        from flet_views.receptionist_dashboard_view import ReceptionistDashboardSubView
        from flet_views.maintenance_dashboard_view import MaintenanceDashboardSubView
        from flet_views.housekeeping_dashboard_view import HousekeepingDashboardSubView
        from flet_views.hr_dashboard_view import HRDashboardSubView
        from flet_views.inventory_dashboard_view import InventoryDashboardSubView
        from flet_views.reports_view import ReportsSubView

        ov = OwnerDashboardSubView(self.page, self.actors["owner"])
        self.assertIsNotNone(ov)

        wv = WardenDashboardSubView(self.page, self.actors["admin"])
        wv._toggle_checklist("morning_attendance", True)

        sv = StudentDashboardSubView(self.page, self.actors["student"])
        sv.switch_to_tab(7)
        sv.switch_to_tab(8)

        av = AccountantDashboardSubView(self.page, self.actors["accountant"])
        av._on_switch_tab(3)

        pv = ParentDashboardSubView(self.page, self.actors["parent"])
        pv._on_switch_tab(4)

        gv = GuardDashboardSubView(self.page, self.actors["guard"])
        gv._on_switch_tab(5)

        mv = MessDashboardSubView(self.page, self.actors["mess"])
        mv._switch_tab(6)

        rv = ReceptionistDashboardSubView(self.page, self.actors["receptionist"])
        rv._switch_tab(5)

        maint_v = MaintenanceDashboardSubView(self.page, self.actors["maintenance_supervisor"])
        maint_v._switch_tab(2)

        hk_v = HousekeepingDashboardSubView(self.page, self.actors["housekeeping_manager"])
        hk_v._switch_tab(3)
        hk_v._switch_tab(4)

        hr_v = HRDashboardSubView(self.page, self.actors["hr_manager"])
        hr_v._switch_tab(4)
        hr_admin_v = HRDashboardSubView(self.page, self.actors["admin"])
        hr_admin_v._switch_tab(4)

        inv_v = InventoryDashboardSubView(self.page, self.actors["inventory_manager"])
        inv_v._switch_tab(5)

        rep_v = ReportsSubView(self.page, self.actors["owner"])
        self.assertIsNotNone(rep_v)

    def test_02_rbac_approval_and_salary_confidentiality(self):
        """Enforce >₹2500 repair gate, >=₹5000 PO gate, and HR salary masking from Warden/Admin."""
        owner = self.actors["owner"]
        admin = self.actors["admin"]
        maint = self.actors["maintenance_supervisor"]
        inv = self.actors["inventory_manager"]
        student = self.actors["student"]
        mess_u = self.actors["mess"]

        # 1. Admin cannot read confidential HR payroll summary, salary slips, performance reviews, or recruitment
        with self.assertRaises(AuthorizationError):
            hr_service.get_department_payroll_summary(actor=admin)
        with self.assertRaises(AuthorizationError):
            hr_service.generate_salary_slip(owner["id"], actor=admin)
        with self.assertRaises(AuthorizationError):
            hr_service.get_staff_performance_reviews(actor=admin)
        with self.assertRaises(AuthorizationError):
            hr_service.get_job_recruitment_pipeline(actor=admin)

        hr_stats_admin = hr_service.get_hr_stats(actor=admin)
        self.assertIsNone(hr_stats_admin["total_payroll"])
        staff_admin = hr_service.get_staff_directory(actor=admin)
        self.assertTrue(all(float(s.get("salary_amount") or 0.0) == 0.0 for s in staff_admin))

        # 2. Maintenance > ₹2,500 routes to Pending Approval even when attempted by Maint Supervisor or Admin
        ok, msg = maintenance_service.create_work_order(
            "Main Booster Pump", "Motor winding burnt", category="Maintenance", priority="High", estimated_cost=4800.0, actor=maint
        )
        self.assertTrue(ok)
        wo = maintenance_service.get_all_work_orders()[0]
        upd_ok, upd_msg = maintenance_service.update_work_order_status(
            wo["ticket_id"], "Completed", actual_cost=4800.0, resolution_notes="Rewound coil", actor=maint
        )
        self.assertTrue(upd_ok)
        self.assertIn("Owner Approvals Centre", upd_msg)
        wo_after = [w for w in maintenance_service.get_all_work_orders() if w["id"] == wo["id"]][0]
        self.assertEqual(wo_after["status"], "Pending Approval")

        # Admin cannot approve facility_maintenance >2500 or fee_refund or purchase_order via process_approval
        with self.assertRaises(AuthorizationError):
            erp_svc.process_approval("facility_maintenance", wo["id"], "Approve", actor=admin)
        with self.assertRaises(AuthorizationError):
            erp_svc.process_approval("fee_refund", 1, "Approve", actor=admin)

        # Owner approves high-cost maintenance cleanly
        app_ok, _ = erp_svc.process_approval("facility_maintenance", wo["id"], "Approve", actor=owner)
        self.assertTrue(app_ok)

        # 3. Purchase order >= ₹5,000 cannot be issued/approved by Inventory Manager or Admin
        po_ok, _ = inventory_service.create_purchase_order("PO-RBAC-5500", 1, "2026-12-20", 6500.0, "Bulk supplies", actor=inv)
        self.assertTrue(po_ok)
        pos = inventory_service.get_purchase_orders()
        po_id = pos[0]["id"]
        iss_ok, iss_msg = inventory_service.update_po_status(po_id, "Issued", actor=inv)
        self.assertFalse(iss_ok)
        self.assertIn("Executive Owner approval", iss_msg)
        with self.assertRaises(AuthorizationError):
            erp_svc.process_approval("purchase_order", po_id, "Approve", actor=admin)
        owner_po_ok, _ = erp_svc.process_approval("purchase_order", po_id, "Approve", actor=owner)
        self.assertTrue(owner_po_ok)

        # 4. Leave & Search RBAC
        with self.assertRaises(AuthorizationError):
            leave_service.get_all_leaves(actor=mess_u)
        with self.assertRaises(AuthorizationError):
            leave_service.delete_leave(1, actor=student)
        with self.assertRaises(AuthorizationError):
            search_service.global_search("test", actor={"id": 999999, "role": "owner", "session_token": "forged"})

    def test_03_cross_department_workflows_and_new_operations(self):
        """Verify QR Gatepass -> Guard verification, Reception Docs & ID, HR Onboarding/Exit, Refunds, Spare parts."""
        owner = self.actors["owner"]
        student = self.actors["student"]
        guard = self.actors["guard"]
        recp = self.actors["receptionist"]
        acct = self.actors["accountant"]
        hr_u = self.actors["hr_manager"]
        maint = self.actors["maintenance_supervisor"]
        hk = self.actors["housekeeping_manager"]
        inv = self.actors["inventory_manager"]

        # QR Gate Pass roundtrip (Student generates -> Guard verifies)
        gp = student_service.generate_student_qr_gate_pass(actor=student, pass_type="Local Outing")
        self.assertTrue(gp["token"].startswith("GP-"))
        ver = guard_service.verify_qr_gate_pass(guard, gp["token"])
        self.assertTrue(ver["valid"])
        self.assertEqual(ver["student_code"], "STU005")

        # Vehicle entry -> exit
        v_ok, _ = guard_service.record_vehicle_entry(guard, "MH12AB9999", "Car", "Raju", "9999888877", "Parent Visit")
        self.assertTrue(v_ok)
        ve_id = guard_service.get_vehicle_entries(guard)[0]["id"]
        vx_ok, _ = guard_service.record_vehicle_exit(guard, ve_id)
        self.assertTrue(vx_ok)

        # Receptionist upload student document & digital ID
        stu_row = receptionist_service.get_reception_students_lookup(actor=recp)[0]
        doc_ok, _ = receptionist_service.upload_student_document(stu_row["id"], "College ID", "id_card_test.pdf", actor=recp)
        self.assertTrue(doc_ok)
        docs = receptionist_service.get_student_documents(stu_row["id"])
        self.assertTrue(any(d["file_name"] == "id_card_test.pdf" for d in docs))
        id_card = receptionist_service.generate_digital_id_card(stu_row["student_id"])
        self.assertTrue(id_card["found"])

        # Maintenance supervisor requests spare parts -> Inventory transaction logged
        items = inventory_service.get_inventory_items()
        if items:
            sp_ok, _ = maintenance_service.request_spare_parts(1, items[0]["id"], 1.0, "Tap washer", actor=maint)
            self.assertTrue(sp_ok)

        # Accountant fee refund request -> Owner approval
        ref_ok, _ = fee_service.request_fee_refund(acct, "STU005", 500.0, "Security deposit adjustment")
        self.assertTrue(ref_ok)
        pending = erp_svc.get_pending_approvals(actor=owner)
        refund_items = [p for p in pending if p["type"] == "fee_refund"]
        self.assertTrue(len(refund_items) > 0)
        app_ref_ok, _ = erp_svc.process_approval("fee_refund", refund_items[0]["id"], "Approve", actor=owner)
        self.assertTrue(app_ref_ok)

        # HR onboarding -> payslip -> review -> exit clearance
        emp_ok, _ = hr_service.register_staff_employee(
            "temp_guard_99", "StrongPass!99", "Temp Guard", "guard", "Campus Security", "Night Guard", "9876500099", "", 19000.0, actor=hr_u
        )
        self.assertTrue(emp_ok)
        temp_staff = [s for s in hr_service.get_staff_directory(actor=hr_u) if s["username"] == "temp_guard_99"][0]
        slip = hr_service.generate_salary_slip(temp_staff["user_id"], actor=hr_u)
        self.assertTrue(slip["success"])
        rev_ok, _ = hr_service.record_staff_performance_review(temp_staff["user_id"], "Q4 2026", 4.6, "Punctual night patrol", actor=hr_u)
        self.assertTrue(rev_ok)
        ex_ok, _ = hr_service.deactivate_staff_employee(temp_staff["user_id"], actor=hr_u)
        self.assertTrue(ex_ok)

        # Housekeeping laundry dispatch & return
        l_ok, _ = housekeeping_service.record_laundry_batch("LND-TEST-01", "Blankets", 12, "Test batch", actor=hk)
        self.assertTrue(l_ok)

        # Inventory GRN & Valuation
        val = inventory_service.get_monthly_inventory_valuation(actor=inv)
        self.assertIn("total_valuation", val)

    def test_04_dynamic_owner_ranking_and_excel_export(self):
        """Verify Owner dynamic ranking & role-scoped multi-sheet Excel workbook."""
        owner = self.actors["owner"]
        admin = self.actors["admin"]

        ranking = owner_service.get_department_performance_ranking(actor=owner)
        self.assertTrue(len(ranking) > 0)

        with tempfile.TemporaryDirectory() as tmpdir:
            owner_xlsx = Path(tmpdir) / "owner_erp.xlsx"
            ok_o, sheets_o, _ = generate_erp_excel_workbook(str(owner_xlsx), actor=owner, start_date="2026-01-01", end_date="2026-12-31")
            self.assertTrue(ok_o)
            self.assertGreaterEqual(sheets_o, 8)
            self.assertTrue(owner_xlsx.exists() and owner_xlsx.stat().st_size > 4000)

            admin_xlsx = Path(tmpdir) / "admin_erp.xlsx"
            ok_a, sheets_a, _ = generate_erp_excel_workbook(str(admin_xlsx), actor=admin)
            self.assertTrue(ok_a)
            # Admin must get fewer sheets (Operating Expenses is excluded)
            self.assertLess(sheets_a, sheets_o)


if __name__ == "__main__":
    unittest.main()
