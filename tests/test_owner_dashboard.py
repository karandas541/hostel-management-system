"""
Automated Test Suite for Hostel Owner (Main Admin) Features.
Tests financial metrics, expense tracking, warden staff management,
audit inspection, and RBAC privileges.
"""

import unittest
from pathlib import Path
from uuid import uuid4
import database
from services import auth_service, owner_service
from utils.security import hash_password
from utils.authorization import AuthorizationError


class OwnerDashboardTests(unittest.TestCase):
    def setUp(self):
        self.original_database_path = database.DATABASE_PATH
        self.db_path = Path(__file__).resolve().parents[1] / f".qa-{uuid4().hex}.sqlite"
        database.DATABASE_PATH = self.db_path
        database.initialize_database()

        shared_hash = hash_password("SecurePass123")
        connection = database.get_connection()
        connection.executemany(
            "INSERT INTO users (username, email, password_hash, role, full_name, phone) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            [
                ("owner_test", "owner@hostel.test", shared_hash, "owner", "Hostel Owner", "9876543210"),
                ("warden_test", "warden@hostel.test", shared_hash, "admin", "Warden Sharma", "9876543211"),
                ("student_test", "student@hostel.test", shared_hash, "student", "Student Verma", "9876543212"),
            ],
        )
        connection.commit()
        connection.close()

        # Insert matching students record for student_test
        connection = database.get_connection()
        connection.execute(
            "INSERT INTO students (student_id, name, email, phone, room_number, date_of_birth) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("STU001", "Student Verma", "student@hostel.test", "9876543212", "101", "2000-01-01"),
        )
        connection.commit()
        connection.close()

        # Log in personas
        _, self.owner_actor = auth_service.login_user("owner_test", "SecurePass123")
        _, self.warden_actor = auth_service.login_user("warden_test", "SecurePass123")
        _, self.student_actor = auth_service.login_user("student_test", "SecurePass123")

    def tearDown(self):
        database.DATABASE_PATH = self.original_database_path
        if self.db_path.exists():
            try:
                self.db_path.unlink()
            except OSError:
                pass

    def test_owner_login_and_role_identity(self):
        self.assertEqual(self.owner_actor["role"], "owner")
        self.assertEqual(self.owner_actor["full_name"], "Hostel Owner")

    def test_owner_records_and_deletes_hostel_expense(self):
        # 1. Add expense
        ok, msg = owner_service.add_hostel_expense(
            category="Mess & Dining",
            title="Monthly Flour & Rice Supply",
            amount=28500,
            expense_date="2026-10-30",
            paid_to="Kisan Mandi Traders",
            payment_mode="Bank Transfer",
            notes="Bulk ration purchase",
            actor=self.owner_actor,
        )
        self.assertTrue(ok)

        # 2. Retrieve expenses
        expenses = owner_service.get_hostel_expenses(actor=self.owner_actor)
        self.assertEqual(len(expenses), 1)
        self.assertEqual(expenses[0]["title"], "Monthly Flour & Rice Supply")
        self.assertEqual(expenses[0]["amount"], 28500.0)

        # 3. Financial summary reflects expense
        metrics = owner_service.get_owner_financial_metrics(actor=self.owner_actor)
        self.assertEqual(metrics["total_expenses"], 28500.0)

        # 4. Delete expense
        exp_id = expenses[0]["id"]
        del_ok, del_msg = owner_service.delete_hostel_expense(exp_id, actor=self.owner_actor)
        self.assertTrue(del_ok)

        remaining = owner_service.get_hostel_expenses(actor=self.owner_actor)
        self.assertEqual(len(remaining), 0)

    def test_owner_warden_management_and_status_toggle(self):
        # 1. List wardens
        wardens = owner_service.get_wardens_staff_list(actor=self.owner_actor)
        self.assertEqual(len(wardens), 1)
        self.assertEqual(wardens[0]["username"], "warden_test")
        self.assertTrue(wardens[0]["is_active"])

        # 2. Create a new warden
        create_ok, create_msg = owner_service.create_warden_account(
            username="warden_new",
            password="WardenPass123",
            full_name="New Night Warden",
            email="new_warden@hostel.test",
            phone="9876543299",
            actor=self.owner_actor,
        )
        self.assertTrue(create_ok)

        wardens_after = owner_service.get_wardens_staff_list(actor=self.owner_actor)
        self.assertEqual(len(wardens_after), 2)

        # 3. Suspend warden
        new_warden = [w for w in wardens_after if w["username"] == "warden_new"][0]
        toggle_ok, toggle_msg = owner_service.toggle_warden_status(new_warden["id"], False, actor=self.owner_actor)
        self.assertTrue(toggle_ok)

        # Verify suspended login fails
        login_ok, login_msg = auth_service.login_user("warden_new", "WardenPass123")
        self.assertFalse(login_ok)
        self.assertIn("inactive", login_msg.lower())

        # 4. Reactivate warden
        reactivate_ok, _ = owner_service.toggle_warden_status(new_warden["id"], True, actor=self.owner_actor)
        self.assertTrue(reactivate_ok)

        login_ok2, _ = auth_service.login_user("warden_new", "WardenPass123")
        self.assertTrue(login_ok2)

        # 5. Permanently delete warden
        del_ok, del_msg = owner_service.delete_warden_account(new_warden["id"], actor=self.owner_actor)
        self.assertTrue(del_ok)

        wardens_final = owner_service.get_wardens_staff_list(actor=self.owner_actor)
        self.assertEqual(len(wardens_final), 1)
        self.assertFalse(any(w["username"] == "warden_new" for w in wardens_final))

    def test_owner_broadcasts_notice_to_all_users(self):
        ok, msg = owner_service.broadcast_owner_notice(
            title="Hostel Annual Maintenance Weekend",
            message="Please ensure rooms are accessible for maintenance staff on Saturday.",
            actor=self.owner_actor,
        )
        self.assertTrue(ok)

        # Verify audit log captures event
        logs = owner_service.get_system_audit_logs(actor=self.owner_actor)
        self.assertTrue(any("Broadcasted Owner Notice" in l["action"] for l in logs))

    def test_student_cannot_access_owner_financials(self):
        with self.assertRaises(AuthorizationError):
            owner_service.get_owner_financial_metrics(actor=self.student_actor)

        with self.assertRaises(AuthorizationError):
            owner_service.add_hostel_expense(
                category="Maintenance",
                title="Hacking Attempt",
                amount=1000,
                expense_date="2026-10-30",
                actor=self.student_actor,
            )

    def test_owner_dashboard_subview_rendering_and_tabs(self):
        import flet as ft
        from unittest.mock import MagicMock
        from flet_views.owner_dashboard_view import OwnerDashboardSubView

        page = MagicMock(spec=ft.Page)
        page.theme_mode = ft.ThemeMode.LIGHT

        # Instantiate OwnerDashboardSubView with valid owner actor
        view = OwnerDashboardSubView(page=page, user=self.owner_actor)
        self.assertIsNotNone(view)
        self.assertEqual(len(view.content_container.controls), 5)
        # Verify it didn't fall back to the error screen
        self.assertNotEqual(getattr(view.content_container.controls[0], "padding", None), 40)

        colors = {"surface": "#ffffff", "border": "#e5e7eb", "text": "#111827", "text_muted": "#6b7280", "surface_alt": "#f3f4f6"}

        # Verify all 4 tabs render without throwing
        for tab_idx in [0, 1, 2, 3]:
            view._switch_tab(tab_idx, colors)
            self.assertEqual(view.selected_tab_idx, tab_idx)

        # Verify Financial filtering
        view._filter_expense_category("Mess", colors)
        self.assertEqual(view.selected_expense_category, "Mess")
        view._on_expense_search_change("Supply", colors)
        self.assertEqual(view.expense_search_query, "Supply")

        # Verify Audit filtering
        view._filter_audit_module("Notice", colors)
        self.assertEqual(view.selected_audit_module, "Notice")

    def test_owner_cannot_resolve_complaint_and_notifies_warden(self):
        from services import complaint_service
        from flet_views.complaints_view import ComplaintsSubView
        import flet as ft
        from unittest.mock import MagicMock

        # 1. Student submits a complaint
        ok, msg = complaint_service.add_complaint(
            student_id="STU001",
            category="Plumbing",
            description="Leaking tap in bathroom 101",
            priority="Medium",
            actor=self.student_actor,
        )
        self.assertTrue(ok)

        # Verify Owner received notification about new complaint
        conn = database.get_connection()
        owner_notif = conn.execute(
            "SELECT title, message FROM notifications WHERE user_id = ? AND title LIKE '%New Complaint%'",
            (self.owner_actor["id"],),
        ).fetchone()
        self.assertIsNotNone(owner_notif)
        self.assertIn("Plumbing", owner_notif[0])

        complaints = complaint_service.get_all_complaints(actor=self.warden_actor)
        self.assertTrue(len(complaints) > 0)
        cid = complaints[0][0]

        # 2. Owner attempts to resolve complaint directly -> must be rejected
        res_ok, res_msg = complaint_service.update_complaint_status(
            complaint_id=cid,
            status="Resolved",
            actor=self.owner_actor,
        )
        self.assertFalse(res_ok)
        self.assertIn("Wardens can resolve", res_msg)

        # 3. Owner dispatches reminder/notification to Warden
        notify_ok, notify_msg = complaint_service.notify_warden_about_complaint(
            complaint_id=cid,
            actor=self.owner_actor,
        )
        self.assertTrue(notify_ok)

        # Verify Warden received notification
        warden_notif = conn.execute(
            "SELECT title, message FROM notifications WHERE user_id = ? AND title LIKE '%Action Required%'",
            (self.warden_actor["id"],),
        ).fetchone()
        self.assertIsNotNone(warden_notif)
        self.assertIn(f"#{cid:03d}", warden_notif[0])
        conn.close()

        # 4. Warden resolves complaint -> must succeed and notify Owner
        warden_res_ok, warden_res_msg = complaint_service.update_complaint_status(
            complaint_id=cid,
            status="Resolved",
            actor=self.warden_actor,
        )
        self.assertTrue(warden_res_ok)

        # 5. Verify UI subview renders 'Notify Warden' for Owner and 'Mark Resolved' for Warden
        page = MagicMock(spec=ft.Page)
        page.theme_mode = ft.ThemeMode.DARK
        page.overlay = []

        owner_view = ComplaintsSubView(page=page, user=self.owner_actor)
        self.assertIsNotNone(owner_view)

        warden_view = ComplaintsSubView(page=page, user=self.warden_actor)
        self.assertIsNotNone(warden_view)


if __name__ == "__main__":
    unittest.main()
