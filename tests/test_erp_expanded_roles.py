"""Integration and Unit Tests for Phase 2 ERP Expansion:
5 New Departmental Roles, RBAC, Services, and UI Dashboards.
- Receptionist / Front Desk
- Maintenance Supervisor
- Housekeeping Manager
- HR / Staff Operations Manager
- Inventory & Store Manager
"""

import unittest
import flet as ft
from database import get_connection
from utils.authorization import issue_session
from utils.role_access import (
    get_menu_for_role,
    RECEPTIONIST_MENU,
    MAINTENANCE_MENU,
    HOUSEKEEPING_MENU,
    HR_MENU,
    INVENTORY_MENU,
)

# Services
import services.receptionist_service as rec_svc
import services.maintenance_service as maint_svc
import services.housekeeping_service as hk_svc
import services.hr_service as hr_svc
import services.inventory_service as inv_svc

# Flet Views
from flet_views.dashboard_view import DashboardView
from flet_views.receptionist_dashboard_view import ReceptionistDashboardSubView
from flet_views.maintenance_dashboard_view import MaintenanceDashboardSubView
from flet_views.housekeeping_dashboard_view import HousekeepingDashboardSubView
from flet_views.hr_dashboard_view import HRDashboardSubView
from flet_views.inventory_dashboard_view import InventoryDashboardSubView


class MockPage:
    def __init__(self):
        self.theme_mode = ft.ThemeMode.LIGHT
        self.overlay = []
        self.dialog = None
        self.snack_bar = None
        self.web = True

    def update(self):
        pass

    def show_dialog(self, dlg):
        self.dialog = dlg
        self.overlay.append(dlg)

    def close_dialog(self):
        self.dialog = None

    def launch_url(self, url):
        pass


class TestERPExpandedRoles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        conn = get_connection()
        cls.users = {}
        cls.test_usernames = {
            "receptionist": "receptionist",
            "maintenance_supervisor": "maint_supervisor",
            "housekeeping_manager": "housekeeping",
            "hr_manager": "hr_manager",
            "inventory_manager": "inventory",
        }
        for role, uname in cls.test_usernames.items():
            r = conn.execute(
                "SELECT id, username, role, full_name FROM users WHERE username = ?",
                (uname,),
            ).fetchone()
            if r:
                u = {"id": r[0], "username": r[1], "role": r[2], "full_name": r[3]}
                u["session_token"] = issue_session(u["id"])
                cls.users[role] = u

    def setUp(self):
        self.page = MockPage()

    # -------------------------------------------------------------
    # 1. RBAC & Navigation Menu Tests
    # -------------------------------------------------------------
    def test_rbac_menu_resolution(self):
        self.assertEqual(get_menu_for_role("receptionist"), RECEPTIONIST_MENU)
        self.assertEqual(get_menu_for_role("maintenance_supervisor"), MAINTENANCE_MENU)
        self.assertEqual(get_menu_for_role("housekeeping_manager"), HOUSEKEEPING_MENU)
        self.assertEqual(get_menu_for_role("hr_manager"), HR_MENU)
        self.assertEqual(get_menu_for_role("inventory_manager"), INVENTORY_MENU)

        # Verify key items present in each menu
        self.assertIn("Enquiries", RECEPTIONIST_MENU)
        self.assertIn("Visitor Appointments", RECEPTIONIST_MENU)
        self.assertIn("Work Orders", MAINTENANCE_MENU)
        self.assertIn("Preventive Schedules", MAINTENANCE_MENU)
        self.assertIn("Cleaning Schedules", HOUSEKEEPING_MENU)
        self.assertIn("Cleanliness Complaints", HOUSEKEEPING_MENU)
        self.assertIn("Employee Directory", HR_MENU)
        self.assertIn("Staff Attendance", HR_MENU)
        self.assertIn("Store Inventory", INVENTORY_MENU)
        self.assertIn("Purchase Orders", INVENTORY_MENU)

    # -------------------------------------------------------------
    # 2. Authentication & User Loading
    # -------------------------------------------------------------
    def test_all_five_users_exist_and_authenticated(self):
        for role, uname in self.test_usernames.items():
            u = self.users.get(role)
            self.assertIsNotNone(u, f"User for role {role} ({uname}) should exist")
            self.assertEqual(u["role"], role)
            self.assertTrue(len(u["session_token"]) > 10)

    # -------------------------------------------------------------
    # 3. Dashboard and SubView UI Rendering
    # -------------------------------------------------------------
    def test_receptionist_dashboard_view_rendering(self):
        u = self.users.get("receptionist")
        dash = DashboardView(self.page, u, on_logout=lambda: None)
        self.assertIsNotNone(dash)
        rec_view = ReceptionistDashboardSubView(self.page, u)
        self.assertIsNotNone(rec_view)
        rec_view._switch_tab(1)
        rec_view._switch_tab(2)
        rec_view._switch_tab(0)

    def test_maintenance_dashboard_view_rendering(self):
        u = self.users.get("maintenance_supervisor")
        dash = DashboardView(self.page, u, on_logout=lambda: None)
        self.assertIsNotNone(dash)
        maint_view = MaintenanceDashboardSubView(self.page, u)
        self.assertIsNotNone(maint_view)
        maint_view._switch_tab(1)
        maint_view._switch_tab(2)
        maint_view._switch_tab(0)

    def test_housekeeping_dashboard_view_rendering(self):
        u = self.users.get("housekeeping_manager")
        dash = DashboardView(self.page, u, on_logout=lambda: None)
        self.assertIsNotNone(dash)
        hk_view = HousekeepingDashboardSubView(self.page, u)
        self.assertIsNotNone(hk_view)
        hk_view._switch_tab(1)
        hk_view._switch_tab(2)
        hk_view._switch_tab(0)

    def test_hr_dashboard_view_rendering(self):
        u = self.users.get("hr_manager")
        dash = DashboardView(self.page, u, on_logout=lambda: None)
        self.assertIsNotNone(dash)
        hr_view = HRDashboardSubView(self.page, u)
        self.assertIsNotNone(hr_view)
        hr_view._switch_tab(1)
        hr_view._switch_tab(2)
        hr_view._switch_tab(3)
        hr_view._switch_tab(0)

    def test_inventory_dashboard_view_rendering(self):
        u = self.users.get("inventory_manager")
        dash = DashboardView(self.page, u, on_logout=lambda: None)
        self.assertIsNotNone(dash)
        inv_view = InventoryDashboardSubView(self.page, u)
        self.assertIsNotNone(inv_view)
        inv_view._switch_tab(1)
        inv_view._switch_tab(2)
        inv_view._switch_tab(3)
        inv_view._switch_tab(0)

    # -------------------------------------------------------------
    # 4. Service Operations & Business Workflows
    # -------------------------------------------------------------
    def test_receptionist_service_operations(self):
        u = self.users.get("receptionist")
        stats = rec_svc.get_receptionist_stats()
        self.assertIn("total_enquiries", stats)
        self.assertIn("today_appointments", stats)

        # Enquiries CRUD
        success, msg = rec_svc.create_guest_enquiry(
            enquirer_name="Test Guest",
            contact_number="9876543210",
            email="testguest@example.com",
            subject="B.Tech Admission Inquiry",
            details="Wants single AC room in Block A",
            actor=u,
        )
        self.assertTrue(success)

        enquiries = rec_svc.get_guest_enquiries()
        self.assertTrue(len(enquiries) > 0)
        target_eid = enquiries[0]["id"]

        upd_ok, _ = rec_svc.update_enquiry_status(target_eid, "Answered", actor=u)
        self.assertTrue(upd_ok)

        # Appointments
        app_ok, _ = rec_svc.create_visitor_appointment(
            visitor_name="Dr. Sharma",
            visitor_phone="9811122233",
            host_name="Aarav Sharma",
            appointment_date="2026-11-28",
            appointment_time="11:00 AM",
            purpose="Parent Counseling",
            actor=u,
        )
        self.assertTrue(app_ok)

        apps = rec_svc.get_visitor_appointments()
        self.assertTrue(len(apps) > 0)
        target_aid = apps[0]["id"]

        app_upd_ok, _ = rec_svc.update_appointment_status(target_aid, "Completed", actor=u)
        self.assertTrue(app_upd_ok)

        # Emergency Directory
        contact_ok, _ = rec_svc.add_emergency_contact("City Ambulance", "Emergency Healthcare", "108", actor=u)
        self.assertTrue(contact_ok)
        directory = rec_svc.get_emergency_directory()
        self.assertTrue(len(directory) > 0)

    def test_maintenance_service_operations(self):
        u = self.users.get("maintenance_supervisor")
        stats = maint_svc.get_maintenance_stats()
        self.assertIn("total_tickets", stats)
        self.assertIn("tech_count", stats)

        # Add technician
        tech_ok, _ = maint_svc.add_technician("Mohan Lal", "Plumber", "9988776655", actor=u)
        self.assertTrue(tech_ok)

        techs = maint_svc.get_technicians_list()
        self.assertTrue(len(techs) > 0)

        # Work orders CRUD
        wo_ok, _ = maint_svc.create_work_order(
            facility_name="Block B Geyser 204",
            issue_description="Geyser heating element failure",
            category="Electrical",
            priority="High",
            estimated_cost=1500.0,
            actor=u,
        )
        self.assertTrue(wo_ok)

        orders = maint_svc.get_all_work_orders()
        self.assertTrue(len(orders) > 0)
        target_tid = orders[0]["ticket_id"]

        upd_ok, _ = maint_svc.update_work_order_status(target_tid, "Completed", actual_cost=1400.0, resolution_notes="Element replaced", actor=u)
        self.assertTrue(upd_ok)

        cat_costs = maint_svc.get_maintenance_category_costs()
        self.assertIsInstance(cat_costs, list)

    def test_housekeeping_service_operations(self):
        u = self.users.get("housekeeping_manager")
        stats = hk_svc.get_housekeeping_stats()
        self.assertIn("total_tasks", stats)
        self.assertIn("hygiene_complaints", stats)

        # Cleaning task
        task_ok, _ = hk_svc.schedule_cleaning_task(
            area_name="Dining Hall 1",
            task_type="Deep Cleaning",
            assigned_staff_name="Ramu",
            actor=u,
        )
        self.assertTrue(task_ok)

        tasks = hk_svc.get_housekeeping_tasks()
        self.assertTrue(len(tasks) > 0)
        target_tid = tasks[0]["id"]

        upd_ok, _ = hk_svc.update_task_status(target_tid, "Completed", inspection_rating=5, inspector_notes="Clean and sanitized", actor=u)
        self.assertTrue(upd_ok)

        # Hygiene complaints check
        issues = hk_svc.get_hygiene_complaints()
        self.assertIsInstance(issues, list)

    def test_hr_service_operations(self):
        u = self.users.get("hr_manager")
        stats = hr_svc.get_hr_stats(actor=u)
        self.assertIn("total_staff", stats)
        self.assertIn("present_today", stats)

        staff_list = hr_svc.get_staff_directory(actor=u)
        self.assertTrue(len(staff_list) > 0)
        target_staff_id = staff_list[0]["user_id"]

        # Attendance logging
        att_ok, _ = hr_svc.record_staff_attendance(
            staff_id=target_staff_id,
            status="Present",
            check_in="08:30 AM",
            check_out="05:30 PM",
            notes="On-time biometric check",
            actor=u,
        )
        self.assertTrue(att_ok)
        att_logs = hr_svc.get_staff_attendance(actor=u)
        self.assertIsInstance(att_logs, list)

        # Leave application and approval
        leave_ok, _ = hr_svc.submit_staff_leave(
            staff_id=target_staff_id,
            leave_type="Casual Leave",
            start_date="2026-12-01",
            end_date="2026-12-02",
            total_days=2,
            reason="Family Function",
            actor=u,
        )
        self.assertTrue(leave_ok)

        leaves = hr_svc.get_staff_leaves(actor=u)
        self.assertTrue(len(leaves) > 0)
        target_lid = leaves[0]["id"]

        dec_ok, _ = hr_svc.decide_staff_leave(
            leave_id=target_lid,
            decision="Approved",
            actor=u,
        )
        self.assertTrue(dec_ok)

        dept_payroll = hr_svc.get_department_payroll_summary(actor=u)
        self.assertIsInstance(dept_payroll, list)

    def test_inventory_service_operations(self):
        u = self.users.get("inventory_manager")
        stats = inv_svc.get_inventory_stats()
        self.assertIn("total_items", stats)
        self.assertIn("low_stock", stats)

        # Add Inventory Item
        item_ok, _ = inv_svc.add_inventory_item(
            item_code="TEST-DIS-01",
            item_name="Floor Disinfectant 5L",
            category_id=1,
            unit="Canister",
            quantity_on_hand=20,
            min_threshold=5,
            unit_cost=450.0,
            location="Store Room A-2",
            actor=u,
        )
        self.assertTrue(item_ok)

        items = inv_svc.get_inventory_items()
        self.assertTrue(len(items) > 0)
        target_item_id = items[0]["id"]

        # Update Stock (Issue/Consume 2 canisters)
        stock_ok, _ = inv_svc.update_item_stock(
            item_id=target_item_id,
            delta_qty=-2,
            transaction_type="Issued / Outward",
            issued_to_name="Mess Staff",
            department="Mess & Dining",
            notes="Weekly cleaning dispatch",
            actor=u,
        )
        self.assertTrue(stock_ok)

        # Purchase Orders
        po_ok, _ = inv_svc.create_purchase_order(
            po_number="PO-TEST-001",
            vendor_id=1,
            expected_date="2026-12-05",
            total_amount=4200.0,
            notes="Quarterly restock",
            actor=u,
        )
        self.assertTrue(po_ok)

        pos = inv_svc.get_purchase_orders()
        self.assertTrue(len(pos) > 0)
        target_poid = pos[0]["id"]

        po_upd_ok, _ = inv_svc.update_po_status(target_poid, "Issued", actor=u)
        self.assertTrue(po_upd_ok)

        txns = inv_svc.get_inventory_transactions()
        self.assertIsInstance(txns, list)
        self.assertTrue(len(txns) > 0)


if __name__ == "__main__":
    unittest.main()
