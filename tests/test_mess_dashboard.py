"""Comprehensive test suite for Mess & Dining Management Dashboard and Owner Access."""

import unittest
import flet as ft
from database import get_connection
from utils.authorization import issue_session
from services.mess_service import (
    get_mess_dashboard_stats,
    get_mess_inventory,
    add_mess_inventory_item,
    update_mess_inventory_stock,
    delete_mess_inventory_item,
    get_mess_feedback_list,
    get_special_diets_list,
    add_special_diet,
    get_mess_staff_shifts,
    update_mess_menu_day,
    reset_mess_menu_to_default,
    broadcast_mess_menu_notice,
)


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


class TestMessDashboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        conn = get_connection()
        cls.users = {}
        for role, uname in [
            ("admin", "karan"),
            ("owner", "owner"),
            ("mess", "mess"),
            ("student", "STU005"),
        ]:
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

    def test_mess_user_exists_and_credentials(self):
        mess_u = self.users.get("mess")
        self.assertIsNotNone(mess_u)
        self.assertEqual(mess_u["role"], "mess")

    def test_mess_dashboard_stats_accessible_by_mess_and_owner(self):
        for role in ["mess", "owner", "admin"]:
            user = self.users.get(role)
            stats = get_mess_dashboard_stats(actor=user)
            self.assertIn("total_students", stats)
            self.assertIn("on_leave_count", stats)
            self.assertIn("expected_diners", stats)
            self.assertIn("total_items_count", stats)
            self.assertIn("low_stock_count", stats)
            self.assertIn("special_diets_count", stats)
            self.assertIn("avg_rating", stats)
            self.assertGreaterEqual(stats["expected_diners"], 0)

    def test_mess_inventory_crud_by_mess_and_owner(self):
        mess_user = self.users.get("mess")
        owner_user = self.users.get("owner")

        # 1. Add item by mess manager
        ok, msg = add_mess_inventory_item(
            item_name="Basmati Rice Special",
            category="Grains & Pulses",
            current_stock=120.0,
            unit="kg",
            min_threshold=30.0,
            cost_per_unit=65.0,
            supplier_name="Kisan Food Traders",
            actor=mess_user,
        )
        self.assertTrue(ok)

        # 2. Read inventory list
        items = get_mess_inventory(actor=mess_user)
        created = next((i for i in items if i["item_name"] == "Basmati Rice Special"), None)
        self.assertIsNotNone(created)
        item_id = created["id"]

        # 3. Update stock by owner
        ok_upd, msg_upd = update_mess_inventory_stock(
            item_id=item_id,
            new_stock=170.0,
            actor=owner_user,
        )
        self.assertTrue(ok_upd)

        # 4. Delete item by owner
        ok_del, msg_del = delete_mess_inventory_item(item_id=item_id, actor=owner_user)
        self.assertTrue(ok_del)

    def test_student_cannot_modify_mess_inventory(self):
        student_user = self.users.get("student")
        with self.assertRaises(PermissionError):
            add_mess_inventory_item(
                item_name="Illegal Item",
                category="Spices",
                current_stock=10.0,
                unit="kg",
                min_threshold=2.0,
                actor=student_user,
            )

    def test_special_diet_and_feedback(self):
        mess_user = self.users.get("mess")
        owner_user = self.users.get("owner")

        # Special diets
        diets = get_special_diets_list(actor=mess_user)
        self.assertIsInstance(diets, list)

        ok_diet, msg_diet = add_special_diet(
            student_id="STU005",
            student_name="Nitin Rawat",
            room_number="102",
            diet_type="No Onion No Garlic",
            reason="Religious Vow",
            start_date="2026-11-20",
            end_date="2026-11-30",
            actor=mess_user,
        )
        self.assertTrue(ok_diet)

        # Feedback
        feedbacks = get_mess_feedback_list(actor=owner_user)
        self.assertIsInstance(feedbacks, list)

        # Staff shifts
        shifts = get_mess_staff_shifts(actor=mess_user)
        self.assertIsInstance(shifts, list)
        self.assertGreater(len(shifts), 0)

    def test_weekly_menu_management(self):
        owner_user = self.users.get("owner")
        mess_user = self.users.get("mess")

        # Update Monday breakfast
        ok, msg = update_mess_menu_day(
            day_of_week="Monday",
            breakfast="Aloo Paratha, Curd & Masala Chai",
            lunch="Dal Makhani, Rice, Roti, Salad",
            snacks="Veg Cutlet, Tea",
            dinner="Mix Veg, Roti, Rice, Kheer",
            actor=mess_user,
        )
        self.assertTrue(ok)

        # Broadcast notice by owner
        ok_b, msg_b = broadcast_mess_menu_notice(
            day_of_week="Monday",
            actor=owner_user,
        )
        self.assertTrue(ok_b)

    def test_mess_dashboard_subview_rendering(self):
        mess_user = self.users.get("mess")
        from flet_views.mess_dashboard_view import MessDashboardSubView

        subview = MessDashboardSubView(self.page, mess_user)
        self.assertIsNotNone(subview)

        # Switch across all 6 tabs
        for tab_idx in range(6):
            subview._switch_tab(tab_idx)
            self.assertEqual(subview.active_tab, tab_idx)
            # Verify the active tab container has active INDIGO_600 color
            active_btn = subview.tab_bar.controls[tab_idx]
            self.assertEqual(active_btn.bgcolor, ft.Colors.INDIGO_600)
            # Verify other tab containers do NOT have INDIGO_600 color
            for other_idx in range(6):
                if other_idx != tab_idx:
                    self.assertNotEqual(subview.tab_bar.controls[other_idx].bgcolor, ft.Colors.INDIGO_600)

    def test_mess_user_notifications_and_settings(self):
        mess_user = self.users.get("mess")
        from services.notification_service import (
            get_user_notifications,
            get_unread_count,
            mark_all_as_read,
        )

        # 1. Fetch notifications for mess manager
        notifs = get_user_notifications(mess_user["id"], actor=mess_user)
        self.assertIsInstance(notifs, list)

        # 2. Unread count
        count = get_unread_count(mess_user["id"], actor=mess_user)
        self.assertIsInstance(count, int)

        # 3. Mark all as read
        ok, msg = mark_all_as_read(mess_user["id"], actor=mess_user)
        self.assertTrue(ok)

    def test_mess_dashboard_dialog_openers(self):
        mess_user = self.users.get("mess")
        from flet_views.mess_dashboard_view import MessDashboardSubView

        subview = MessDashboardSubView(self.page, mess_user)
        self.assertIsNotNone(subview)

        # Verify all dialog openers run cleanly without throwing exceptions
        subview._open_edit_day_dialog("Monday")
        subview._open_add_inventory_dialog()
        subview._open_update_stock_dialog(1, "Atta", 20.0)
        subview._confirm_delete_inventory(1, "Atta")
        subview._open_broadcast_dialog()
        subview._open_add_special_diet_dialog()
        subview._confirm_reset_menu()

    def test_owner_dashboard_mess_integration(self):
        owner_user = self.users.get("owner")
        from flet_views.owner_dashboard_view import OwnerDashboardSubView

        owner_dash = OwnerDashboardSubView(self.page, owner_user, mode="dashboard")
        self.assertIsNotNone(owner_dash)

        # Dashboard View routing
        from flet_views.dashboard_view import DashboardView

        d_view = DashboardView(self.page, owner_user, on_logout=lambda: None)
        d_view.load_view("Mess Menu")
        self.assertIsNotNone(d_view.content_area.content)

    def test_mess_sidebar_menu_routing(self):
        mess_user = self.users.get("mess")
        from flet_views.dashboard_view import DashboardView
        from utils.role_access import get_menu_for_role

        menu = get_menu_for_role("mess")
        self.assertIn("Dashboard", menu)
        self.assertIn("Mess Menu", menu)
        self.assertIn("Grocery & Pantry Stock", menu)
        self.assertIn("Meal Headcount & Diets", menu)
        self.assertIn("Dining Reviews & Quality", menu)
        self.assertIn("Kitchen Staff Shifts", menu)

        d_view = DashboardView(self.page, mess_user, on_logout=lambda: None)
        for route_name in [
            "Dashboard",
            "Mess Menu",
            "Grocery & Pantry Stock",
            "Meal Headcount & Diets",
            "Dining Reviews & Quality",
            "Kitchen Staff Shifts",
            "Notifications",
            "Settings",
        ]:
            d_view.load_view(route_name)
            self.assertIsNotNone(d_view.content_area.content)


if __name__ == "__main__":
    unittest.main()
