import unittest
import flet as ft
from database import get_connection
from utils.authorization import issue_session

class MockPage:
    def __init__(self):
        self.theme_mode = ft.ThemeMode.LIGHT
        self.overlay = []
        self.snack_bar = None
        self.web = True
    def update(self):
        pass
    def show_dialog(self, dlg):
        self.overlay.append(dlg)
    def close_dialog(self):
        pass
    def launch_url(self, url):
        pass

class TestAllDashboardsRendering(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        conn = get_connection()
        cls.users = {}
        for role, uname in [('admin', 'karan'), ('accountant', 'accountant'), ('parent', 'parent'), ('guard', 'guard'), ('owner', 'owner'), ('mess', 'mess')]:
            r = conn.execute("SELECT id, username, role, full_name FROM users WHERE username = ?", (uname,)).fetchone()
            if r:
                u = {"id": r[0], "username": r[1], "role": r[2], "full_name": r[3]}
                u["session_token"] = issue_session(u["id"])
                cls.users[role] = u

    def setUp(self):
        self.page = MockPage()

    def test_warden_admin_dashboard_and_subviews(self):
        u = self.users.get('admin')
        self.assertIsNotNone(u)

        # 1. Main Dashboard
        from flet_views.dashboard_view import DashboardView
        dash = DashboardView(self.page, u, on_logout=lambda: None)
        self.assertIsNotNone(dash)

        # 2. Students SubView
        from flet_views.students_view import StudentsSubView
        stu_view = StudentsSubView(self.page, u)
        self.assertIsNotNone(stu_view)

        # 3. Fees SubView
        from flet_views.fees_view import FeesSubView
        fee_view = FeesSubView(self.page, u)
        self.assertIsNotNone(fee_view)

        # 4. Attendance SubView
        from flet_views.attendance_view import AttendanceSubView
        att_view = AttendanceSubView(self.page, u)
        self.assertIsNotNone(att_view)

        # 5. Complaints SubView
        from flet_views.complaints_view import ComplaintsSubView
        comp_view = ComplaintsSubView(self.page, u)
        self.assertIsNotNone(comp_view)

        # 6. Rooms SubView
        from flet_views.rooms_view import RoomsSubView
        room_view = RoomsSubView(self.page, u)
        self.assertIsNotNone(room_view)

        # 7. Mess Menu View
        from flet_views.mess_menu_view import MessMenuSubView
        mess_view = MessMenuSubView(self.page, u)
        self.assertIsNotNone(mess_view)

        # 8. Notifications SubView
        from flet_views.notifications_view import NotificationsSubView
        notif_view = NotificationsSubView(self.page, u)
        self.assertIsNotNone(notif_view)

        # 9. Reports SubView
        from flet_views.reports_view import ReportsSubView
        rep_view = ReportsSubView(self.page, u)
        self.assertIsNotNone(rep_view)

    def test_parent_dashboard_and_subviews(self):
        u = self.users.get('parent')
        self.assertIsNotNone(u)

        from flet_views.parent_dashboard_view import ParentDashboardSubView
        pd = ParentDashboardSubView(self.page, u)
        self.assertIsNotNone(pd)

        # Test switching all 5 tabs in parent dashboard
        for i in range(5):
            pd._on_switch_tab(i)

        # Test attendance view for parent
        from flet_views.attendance_view import AttendanceSubView
        att_view = AttendanceSubView(self.page, u)
        self.assertIsNotNone(att_view)

        # Test fees view for parent
        from flet_views.fees_view import FeesSubView
        fee_view = FeesSubView(self.page, u)
        self.assertIsNotNone(fee_view)

    def test_accountant_dashboard_and_subviews(self):
        u = self.users.get('accountant')
        self.assertIsNotNone(u)

        from flet_views.accountant_dashboard_view import AccountantDashboardSubView
        ad = AccountantDashboardSubView(self.page, u)
        self.assertIsNotNone(ad)

        # Test switching all 3 tabs in accountant dashboard
        for i in range(3):
            ad._on_switch_tab(i)

        # Test fees view for accountant
        from flet_views.fees_view import FeesSubView
        fee_view = FeesSubView(self.page, u)
        self.assertIsNotNone(fee_view)

        # Test student view for accountant
        from flet_views.students_view import StudentsSubView
        stu_view = StudentsSubView(self.page, u)
        self.assertIsNotNone(stu_view)

    def test_guard_dashboard_all_tabs(self):
        u = self.users.get('guard')
        self.assertIsNotNone(u)

        from flet_views.guard_dashboard_view import GuardDashboardSubView
        gd = GuardDashboardSubView(self.page, u)
        self.assertIsNotNone(gd)

        # Test switching all 5 tabs in guard dashboard
        for i in range(5):
            gd._on_switch_tab(i)

    def test_owner_dashboard_all_tabs(self):
        u = self.users.get('owner')
        self.assertIsNotNone(u)

        from flet_views.owner_dashboard_view import OwnerDashboardSubView
        od = OwnerDashboardSubView(self.page, u)
        self.assertIsNotNone(od)

        from flet_views.theme import get_colors
        colors = get_colors(False)
        for i in range(5):
            od._switch_tab(i, colors)

    def test_mess_dashboard_all_tabs(self):
        u = self.users.get('mess')
        self.assertIsNotNone(u)

        from flet_views.mess_dashboard_view import MessDashboardSubView
        md = MessDashboardSubView(self.page, u)
        self.assertIsNotNone(md)

        for i in range(6):
            md._switch_tab(i)

        from flet_views.dashboard_view import DashboardView
        d_view = DashboardView(self.page, u, on_logout=lambda: None)
        self.assertIsNotNone(d_view.content_area.content)

        # Verify Notifications view loads cleanly without permission errors for Mess Manager
        from flet_views.notifications_view import NotificationsSubView
        notif_view = NotificationsSubView(self.page, u)
        self.assertIsNotNone(notif_view)
        # Should not have error in controls
        for ctrl in notif_view.list_container.controls:
            if isinstance(ctrl, ft.Text) and "Error loading notifications" in ctrl.value:
                self.fail(f"Notifications showed error: {ctrl.value}")

        # Verify Settings view loads cleanly
        from flet_views.settings_view import SettingsSubView
        sett_view = SettingsSubView(self.page, u)
        self.assertIsNotNone(sett_view)

if __name__ == '__main__':
    unittest.main()
