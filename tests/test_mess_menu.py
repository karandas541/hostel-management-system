"""
Automated Test Suite for Mess Menu Management & Dining Service.
Tests weekly schedule inspection, RBAC for Owner & Warden updates,
rejection of unauthorized student edits, and subview rendering.
"""

import unittest
from pathlib import Path
from uuid import uuid4
import database
from services import auth_service, mess_service
from utils.security import hash_password
from utils.authorization import AuthorizationError


class MessMenuTests(unittest.TestCase):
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

    def test_default_weekly_mess_menu_contains_seven_days(self):
        menu = mess_service.get_weekly_mess_menu(actor=self.owner_actor)
        self.assertEqual(len(menu), 7)
        days = [item["day_of_week"] for item in menu]
        self.assertEqual(days, ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
        for item in menu:
            self.assertTrue(len(item["breakfast"]) > 0)
            self.assertTrue(len(item["lunch"]) > 0)
            self.assertTrue(len(item["snacks"]) > 0)
            self.assertTrue(len(item["dinner"]) > 0)

    def test_owner_can_update_mess_menu(self):
        ok, msg = mess_service.update_mess_menu_day(
            day_of_week="Monday",
            breakfast="Paneer Paratha & Filter Coffee",
            lunch="Chole Kulche, Jeera Rice, Boondi Raita",
            snacks="Veg Cutlet, Masala Chai",
            dinner="Dal Makhani, Butter Naan, Gulab Jamun",
            actor=self.owner_actor,
        )
        self.assertTrue(ok)

        # Inspect updated menu
        monday = mess_service.get_mess_menu_by_day("Monday", actor=self.student_actor)
        self.assertEqual(monday["breakfast"], "Paneer Paratha & Filter Coffee")
        self.assertEqual(monday["lunch"], "Chole Kulche, Jeera Rice, Boondi Raita")
        self.assertEqual(monday["dinner"], "Dal Makhani, Butter Naan, Gulab Jamun")

    def test_warden_can_update_mess_menu(self):
        ok, msg = mess_service.update_mess_menu_day(
            day_of_week="Wednesday",
            breakfast="Masala Omelette / Sprouts & Coffee",
            lunch="Rajma Chawal, Roti, Salad",
            snacks="Onion Pakora, Adrak Chai",
            dinner="Shahi Paneer, Pulao, Tandoori Roti",
            actor=self.warden_actor,
        )
        self.assertTrue(ok)

        wednesday = mess_service.get_mess_menu_by_day("Wednesday", actor=self.warden_actor)
        self.assertEqual(wednesday["breakfast"], "Masala Omelette / Sprouts & Coffee")
        self.assertEqual(wednesday["lunch"], "Rajma Chawal, Roti, Salad")

    def test_student_cannot_update_mess_menu(self):
        with self.assertRaises(AuthorizationError):
            mess_service.update_mess_menu_day(
                day_of_week="Friday",
                breakfast="Pizza",
                lunch="Burger",
                snacks="Fries",
                dinner="Ice Cream",
                actor=self.student_actor,
            )

    def test_broadcast_notice_creates_announcement_and_notification(self):
        ok, msg = mess_service.broadcast_mess_menu_notice("Sunday", actor=self.warden_actor)
        self.assertTrue(ok)

        conn = database.get_connection()
        ann = conn.execute("SELECT title, message FROM announcements WHERE title LIKE '%Sunday%'").fetchone()
        self.assertIsNotNone(ann)
        self.assertIn("Sunday", ann[0])

        notif = conn.execute("SELECT title FROM notifications WHERE user_id = ?", (self.student_actor["id"],)).fetchone()
        self.assertIsNotNone(notif)
        self.assertIn("Sunday", notif[0])
        conn.close()

    def test_reset_mess_menu_restores_defaults(self):
        # First modify Monday
        mess_service.update_mess_menu_day(
            day_of_week="Monday",
            breakfast="Custom Oats",
            lunch="Custom Salad",
            snacks="Custom Fruit",
            dinner="Custom Soup",
            actor=self.owner_actor,
        )
        mod_mon = mess_service.get_mess_menu_by_day("Monday", actor=self.owner_actor)
        self.assertEqual(mod_mon["breakfast"], "Custom Oats")

        # Now reset
        ok, msg = mess_service.reset_mess_menu_to_default(actor=self.owner_actor)
        self.assertTrue(ok)

        reset_mon = mess_service.get_mess_menu_by_day("Monday", actor=self.owner_actor)
        self.assertIn("Aloo Paratha", reset_mon["breakfast"])

    def test_mess_menu_subview_renders_for_owner_and_warden(self):
        import flet as ft
        from unittest.mock import MagicMock
        from flet_views.mess_menu_view import MessMenuSubView

        page = MagicMock(spec=ft.Page)
        page.theme_mode = ft.ThemeMode.LIGHT
        page.overlay = []

        # Render for Owner
        view_owner = MessMenuSubView(page=page, user=self.owner_actor)
        self.assertIsNotNone(view_owner)
        self.assertTrue(len(view_owner.content_container.controls) > 0)

        # Filter by specific day
        view_owner._set_day_filter("Tuesday")
        self.assertEqual(view_owner.selected_day, "Tuesday")

        # Render for Warden
        view_warden = MessMenuSubView(page=page, user=self.warden_actor)
        self.assertIsNotNone(view_warden)

        # Test opening dialogs
        view_owner._open_edit_dialog()
        view_owner._confirm_reset_dialog({"text": "#111827"})


if __name__ == "__main__":
    unittest.main()
