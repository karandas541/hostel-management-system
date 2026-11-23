"""Unit and integration tests for Security Guard Desk, Visitor Register & Gate Control."""

import unittest
import flet as ft
from database import initialize_database, get_connection
from services.auth_service import login_user
from services.guard_service import (
    get_guard_dashboard_stats,
    get_students_currently_outside,
    get_all_students_for_gate_lookup,
    record_student_gate_movement,
    get_visitor_logs,
    record_visitor_entry,
    mark_visitor_exit,
)
from services.owner_service import (
    get_guards_staff_list,
    create_guard_account,
    update_guard_account,
    toggle_guard_status,
    reset_guard_password,
    delete_guard_account,
)
from utils.role_access import get_menu_for_role, is_guard, GUARD_MENU
from flet_views.guard_dashboard_view import GuardDashboardSubView
from flet_views.owner_dashboard_view import OwnerDashboardSubView


class DummyPage:
    def __init__(self):
        self.theme_mode = ft.ThemeMode.LIGHT
        self.dialog = None
        self.overlay = []
        self.snack_bar = None

    def update(self):
        pass

    def show_dialog(self, dlg):
        self.dialog = dlg

    def close_dialog(self):
        self.dialog = None


class GuardDeskTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        initialize_database()

    def setUp(self):
        self.ok, self.guard_user = login_user("guard", "guard123")
        self.assertTrue(self.ok, "Guard user should authenticate successfully")

    def test_guard_authentication_and_menu(self):
        self.assertEqual(self.guard_user["role"], "guard")
        self.assertTrue(is_guard("guard"))
        self.assertFalse(is_guard("student"))
        self.assertFalse(is_guard("admin"))
        self.assertFalse(is_guard("parent"))

        menu = get_menu_for_role("guard")
        self.assertEqual(menu, GUARD_MENU)
        self.assertIn("Dashboard", menu)
        self.assertIn("Gatepass & Logs", menu)
        self.assertIn("Active Outpass", menu)
        self.assertIn("Visitor Log", menu)
        self.assertIn("Notifications", menu)
        self.assertIn("Settings", menu)

    def test_multiple_guard_accounts_login_and_shifts(self):
        """Verify multiple security guards can log into their distinct accounts with shift info."""
        # Test Guard 1 (Day Shift)
        ok1, u1 = login_user("guard", "guard123")
        self.assertTrue(ok1)
        self.assertEqual(u1["role"], "guard")
        self.assertIn("Ram Singh", u1["full_name"])

        # Test Guard 2 (Night Shift)
        ok2, u2 = login_user("guard2", "guard123")
        self.assertTrue(ok2)
        self.assertEqual(u2["role"], "guard")
        self.assertIn("Shyam Lal", u2["full_name"])

        # Test Guard 3 (Gate 2 Checkpost)
        ok3, u3 = login_user("guard3", "guard123")
        self.assertTrue(ok3)
        self.assertEqual(u3["role"], "guard")
        self.assertIn("Mahendra Pal", u3["full_name"])

        # Verify Guard 2 dashboard renders with their personalized officer badge
        page = DummyPage()
        v2 = GuardDashboardSubView(page, u2)
        self.assertIsNotNone(v2)
        self.assertEqual(v2.user["username"], "guard2")

    def test_owner_guard_management_crud(self):
        """Verify Hostel Owner has permissions to create, edit, toggle, and delete security guards."""
        ok_owner, owner_user = login_user("owner", "owner123")
        self.assertTrue(ok_owner)

        # 1. Fetch guards list
        guards = get_guards_staff_list(owner_user)
        self.assertGreaterEqual(len(guards), 3, "Should have seeded guards")

        # 2. Owner registers new guard
        ok_add, msg_add = create_guard_account(
            username="guard_relief1",
            password="password123",
            full_name="Kishore Kumar (Relief Officer)",
            phone="9876543211",
            duty_shift="Perimeter Patrol & Relief",
            address="Gate 1 Security Room",
            actor=owner_user,
        )
        self.assertTrue(ok_add, f"Owner should be able to create guard: {msg_add}")

        # 3. Verify guard can log in immediately
        ok_new_login, new_guard = login_user("guard_relief1", "password123")
        self.assertTrue(ok_new_login, "Newly registered guard should be able to authenticate")
        self.assertEqual(new_guard["role"], "guard")

        # 4. Owner updates guard details
        ok_up, msg_up = update_guard_account(
            user_id=new_guard["id"],
            full_name="Kishore Kumar Verma",
            phone="9876543211",
            duty_shift="Day Shift (Gate 1)",
            address="Gate 1 Main Barrier",
            actor=owner_user,
        )
        self.assertTrue(ok_up, f"Owner should be able to update guard: {msg_up}")

        # 5. Owner toggles status (suspends account)
        ok_tog, msg_tog = toggle_guard_status(new_guard["id"], False, actor=owner_user)
        self.assertTrue(ok_tog, f"Owner should be able to suspend guard: {msg_tog}")

        # 6. Verify suspended guard cannot log in
        ok_suspended, _ = login_user("guard_relief1", "password123")
        self.assertFalse(ok_suspended, "Suspended guard must not be able to log in")

        # 7. Owner resets password
        ok_rst, msg_rst = reset_guard_password(new_guard["id"], "newpass123", actor=owner_user)
        self.assertTrue(ok_rst, f"Owner should be able to reset guard password: {msg_rst}")

        # 8. Owner permanently deletes temporary guard
        ok_del, msg_del = delete_guard_account(new_guard["id"], actor=owner_user)
        self.assertTrue(ok_del, f"Owner should be able to delete guard: {msg_del}")

    def test_owner_dashboard_subview_guard_section(self):
        """Verify Owner Dashboard renders the Security Guards management sub-tab."""
        ok_owner, owner_user = login_user("owner", "owner123")
        self.assertTrue(ok_owner)
        page = DummyPage()

        # Render staff mode
        view = OwnerDashboardSubView(page, owner_user, mode="staff")
        self.assertIsNotNone(view)

        # Switch to guards subtab
        view.staff_subtab = 1
        view.load_data()
        self.assertEqual(view.staff_subtab, 1)

    def test_guard_dashboard_stats(self):
        stats = get_guard_dashboard_stats(self.guard_user)
        self.assertIn("total_students", stats)
        self.assertIn("inside_students", stats)
        self.assertIn("outside_students", stats)
        self.assertIn("on_leave", stats)
        self.assertIn("active_visitors", stats)
        self.assertIn("is_curfew", stats)
        self.assertIsInstance(stats["is_curfew"], bool)

    def test_guard_student_lookup_and_movement(self):
        students = get_all_students_for_gate_lookup(self.guard_user)
        self.assertGreater(len(students), 0, "Hostel should have students for gate scanning")
        test_student = students[0]
        student_id = test_student["student_id"]

        # Record outpass exit
        ok_exit, msg_exit = record_student_gate_movement(
            student_id,
            action="Outpass Exit",
            remarks="Unit Test Gate Departure",
            actor=self.guard_user,
        )
        self.assertTrue(ok_exit, f"Gate exit recording should succeed: {msg_exit}")

        # Check outside students list contains our student or student is marked outside
        outside_list = get_students_currently_outside(self.guard_user)
        outside_ids = [s["student_id"] for s in outside_list]
        self.assertIn(student_id, outside_ids)

        # Record entry back into hostel
        ok_entry, msg_entry = record_student_gate_movement(
            student_id,
            action="Hostel Entry",
            remarks="Unit Test Gate Return",
            actor=self.guard_user,
        )
        self.assertTrue(ok_entry, f"Gate entry recording should succeed: {msg_entry}")

    def test_visitor_pass_lifecycle(self):
        # 1. Register visitor entry
        ok, msg = record_visitor_entry(
            visitor_name="Vikram Mehta",
            visitor_phone="9823011223",
            purpose="Parents emergency document handover",
            student_code="STU005",
            vehicle_number="DL-03-AB-1234",
            id_proof_type="Aadhaar",
            remarks="Main gate entry pass",
            actor=self.guard_user,
        )
        self.assertTrue(ok, f"Visitor pass generation should succeed: {msg}")

        # 2. Verify visitor appears in active visitor list
        logs = get_visitor_logs(self.guard_user)
        matched = [v for v in logs if v["visitor_name"] == "Vikram Mehta" and v["status"] == "Inside Campus"]
        self.assertGreater(len(matched), 0)
        log_id = matched[0]["id"]

        # 3. Mark visitor exit
        ok_exit, msg_exit = mark_visitor_exit(log_id, actor=self.guard_user)
        self.assertTrue(ok_exit, f"Visitor exit should succeed: {msg_exit}")

        # 4. Verify status changed to Exited
        logs_after = get_visitor_logs(self.guard_user)
        matched_after = [v for v in logs_after if v["id"] == log_id]
        self.assertEqual(len(matched_after), 1)
        self.assertEqual(matched_after[0]["status"], "Exited")
        self.assertIsNotNone(matched_after[0]["exit_time"])

    def test_guard_dashboard_view_ui_rendering(self):
        page = DummyPage()
        view = GuardDashboardSubView(page, self.guard_user, initial_tab=0)
        self.assertIsNotNone(view)
        self.assertGreater(len(view.controls), 0)

        # Test tab switching across all 4 guard tabs
        for tab_idx in [0, 1, 2, 3]:
            view._on_switch_tab(tab_idx)
            self.assertEqual(view.selected_tab_idx, tab_idx)
            self.assertIsNotNone(view.tab_content_area.content)


if __name__ == "__main__":
    unittest.main()
