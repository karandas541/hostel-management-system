"""Unit and integration tests for Parent Portal, Role Access & Welfare Dashboard."""

import unittest
import flet as ft
from database import initialize_database, get_connection
from services.auth_service import login_user
from services.parent_service import (
    get_parent_child_overview,
    get_child_attendance_records,
    get_child_leaves,
    get_child_fee_statements,
)
from services.attendance_service import get_all_attendance, get_today_attendance
from services.leave_service import get_all_leaves, get_leave_statistics
from utils.role_access import get_menu_for_role, is_parent, PARENT_MENU
from flet_views.parent_dashboard_view import ParentDashboardSubView


class DummyPage:
    def __init__(self):
        self.theme_mode = ft.ThemeMode.LIGHT
        self.dialog = None
        self.overlay = []

    def update(self):
        pass

    def show_dialog(self, dlg):
        self.dialog = dlg

    def close_dialog(self):
        self.dialog = None


class ParentPortalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        initialize_database()

    def test_parent_login_and_role_access(self):
        success, user = login_user("parent", "parent123")
        self.assertTrue(success, "Parent should be able to authenticate with default credentials")
        self.assertEqual(user["role"], "parent")
        self.assertEqual(user["student_id"], "STU005")
        self.assertTrue(is_parent("parent"))
        self.assertFalse(is_parent("student"))
        self.assertFalse(is_parent("admin"))
        self.assertFalse(is_parent("owner"))
        self.assertFalse(is_parent("accountant"))

        menu = get_menu_for_role("parent")
        self.assertEqual(menu, PARENT_MENU)
        self.assertIn("Dashboard", menu)
        self.assertIn("Attendance", menu)
        self.assertIn("Fees", menu)
        self.assertIn("Mess Menu", menu)
        self.assertIn("Notifications", menu)
        self.assertIn("Settings", menu)

    def test_parent_child_overview(self):
        _, parent_user = login_user("parent", "parent123")
        overview = get_parent_child_overview(parent_user)
        self.assertIsNotNone(overview)
        self.assertEqual(overview["student_id"], "STU005")
        self.assertIn("HARSHIT", overview["name"].upper())
        self.assertIn("current_status", overview)
        self.assertIn("status_color", overview)
        self.assertIn("attendance_rate", overview)
        self.assertIn("warden", overview)
        self.assertIn("phone", overview["warden"])

    def test_parent_attendance_and_leaves_telemetry(self):
        _, parent_user = login_user("parent", "parent123")
        
        # Test parent service helpers
        att_logs = get_child_attendance_records(parent_user, limit=10)
        self.assertIsInstance(att_logs, list)

        leaves = get_child_leaves(parent_user)
        self.assertIsInstance(leaves, list)

        # Test attendance service with parent actor
        all_att = get_all_attendance(actor=parent_user)
        self.assertIsInstance(all_att, list)
        for row in all_att:
            # row: (id, student_id, name, entry, exit, date, remarks)
            self.assertEqual(row[1], "STU005", "Parent must only see their child's attendance records")

        # Test leave service with parent actor
        all_lvs = get_all_leaves(actor=parent_user)
        self.assertIsInstance(all_lvs, list)
        for row in all_lvs:
            # row: l.id, s.student_id, ...
            self.assertEqual(row[1], "STU005", "Parent must only see their child's leaves")

        stats = get_leave_statistics(actor=parent_user)
        self.assertIn("total_leaves", stats)
        self.assertIn("on_leave", stats)

    def test_parent_fee_statements(self):
        _, parent_user = login_user("parent", "parent123")
        fee_data = get_child_fee_statements(parent_user)
        self.assertIn("invoices", fee_data)
        self.assertIn("receipts", fee_data)
        self.assertIsInstance(fee_data["receipts"], list)
        for r in fee_data["receipts"]:
            # r[3] is stu_code
            self.assertEqual(r[3], "STU005", "Receipts must strictly belong to the parent's child")

    def test_parent_dashboard_subview_ui(self):
        _, parent_user = login_user("parent", "parent123")
        dummy_page = DummyPage()
        view = ParentDashboardSubView(dummy_page, parent_user)

        self.assertIsNotNone(view.header_area.content)
        self.assertEqual(len(view.kpi_container.controls), 4)
        self.assertEqual(len(view.tab_header_row.controls), 5)

        # Tab switching test for all 5 tabs (Movement, Attendance/Mess, Fees, Alerts, Helpline)
        for tab_idx in range(5):
            view._on_switch_tab(tab_idx)
            self.assertEqual(view.selected_tab_idx, tab_idx)
            self.assertIsNotNone(view.tab_content_area.content)

    def test_parent_fees_and_notifications_subviews(self):
        from flet_views.fees_view import FeesSubView
        from flet_views.notifications_view import NotificationsSubView
        from services.notification_service import get_user_notifications, get_unread_count
        from services.fee_service import get_all_fees, get_unified_fee_records

        _, parent_user = login_user("parent", "parent123")
        dummy_page = DummyPage()

        # Fees subview test for parent
        fees_view = FeesSubView(dummy_page, parent_user)
        self.assertIsNotNone(fees_view.table_rows_container.controls)
        all_fees = get_all_fees(actor=parent_user)
        self.assertIsInstance(all_fees, list)
        unified = get_unified_fee_records(actor=parent_user)
        self.assertIsInstance(unified, list)

        # Notifications subview test for parent
        notif_view = NotificationsSubView(dummy_page, parent_user)
        self.assertIsNotNone(notif_view.list_container.controls)
        notifs = get_user_notifications(parent_user["id"], actor=parent_user)
        self.assertIsInstance(notifs, list)
        unread = get_unread_count(parent_user["id"], actor=parent_user)
        self.assertIsInstance(unread, int)


if __name__ == "__main__":
    unittest.main()
