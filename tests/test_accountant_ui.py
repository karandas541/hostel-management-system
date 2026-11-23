"""UI and Permission Isolation Tests for Accountant Dashboard and Fee Views."""

import unittest
import flet as ft
from services.auth_service import login_user
from flet_views.accountant_dashboard_view import AccountantDashboardSubView
from flet_views.fees_view import FeesSubView
from flet_views.dashboard_view import DashboardView


class DummyPage:
    def __init__(self):
        self.theme_mode = ft.ThemeMode.LIGHT
        self.overlay = []
        self.snack_bar = None
    def update(self):
        pass
    def launch_url(self, url):
        pass


class AccountantUITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from services.auth_service import issue_session
        cls.admin = {"id": 1, "username": "karan", "role": "admin", "session_token": issue_session(1)}
        cls.owner = {"id": 14, "username": "owner", "role": "owner", "session_token": issue_session(14)}
        cls.accountant = {"id": 15, "username": "accountant", "role": "accountant", "session_token": issue_session(15)}
        cls.student = {"id": 3, "username": "STU005", "role": "student", "session_token": issue_session(3)}

    def test_accountant_dashboard_subview_renders(self):
        page = DummyPage()
        subview = AccountantDashboardSubView(page, self.accountant)
        self.assertIsNotNone(subview)
        self.assertGreaterEqual(len(subview.controls), 4)

        # Test switching tabs
        subview._on_switch_tab(1)
        self.assertEqual(subview.selected_tab_idx, 1)
        subview._on_switch_tab(2)
        self.assertEqual(subview.selected_tab_idx, 2)
        subview._on_switch_tab(0)
        self.assertEqual(subview.selected_tab_idx, 0)

    def test_fee_view_action_button_isolation_across_roles(self):
        page = DummyPage()

        # 1. Admin fee view
        admin_fees = FeesSubView(page, self.admin)
        header_admin = admin_fees.controls[0]
        assign_btn_admin = header_admin.controls[1]
        self.assertFalse(assign_btn_admin.visible, "Admin must NOT see Assign Fee button in Fees view.")

        # 2. Owner fee view
        owner_fees = FeesSubView(page, self.owner)
        header_owner = owner_fees.controls[0]
        assign_btn_owner = header_owner.controls[1]
        self.assertFalse(assign_btn_owner.visible, "Owner must NOT see Assign Fee button in Fees view.")

        # 3. Student fee view
        student_fees = FeesSubView(page, self.student)
        header_student = student_fees.controls[0]
        assign_btn_student = header_student.controls[1]
        self.assertFalse(assign_btn_student.visible, "Student must NOT see Assign Fee button in Fees view.")

        # 4. Accountant fee view
        acc_fees = FeesSubView(page, self.accountant)
        header_acc = acc_fees.controls[0]
        assign_btn_acc = header_acc.controls[1]
        self.assertTrue(assign_btn_acc.visible, "Accountant MUST see Assign Fee button in Fees view.")

    def test_dashboard_view_routes_accountant(self):
        page = DummyPage()
        dash = DashboardView(page, self.accountant, on_logout=lambda: None)
        dash.load_view("Dashboard")
        self.assertIsInstance(dash.content_area.content, AccountantDashboardSubView)


if __name__ == "__main__":
    unittest.main()
