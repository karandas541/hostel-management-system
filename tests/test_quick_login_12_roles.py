"""Verification tests for Quick Login (12 ERP Dashboards) and production-mode security."""

from pathlib import Path
import unittest
from unittest.mock import patch
import flet as ft

import config
from database import get_connection
from flet_views.login_view import LoginView
from flet_views.dashboard_view import DashboardView
from utils.role_access import get_menu_for_role


class _MockPage:
    def __init__(self):
        self.theme_mode = ft.ThemeMode.LIGHT
        self.theme = None
        self.bgcolor = None
        self.overlay = []
        self.snack_bar = None
        self.controls = []
        self.web = False

    def update(self):
        pass

    def show_dialog(self, dlg):
        self.overlay.append(dlg)

    def close_dialog(self):
        pass

    def launch_url(self, url):
        pass


class TestQuickLogin12Roles(unittest.TestCase):
    def setUp(self):
        self.page = _MockPage()

    def test_01_quick_login_all_12_accounts_and_dashboards(self):
        """Click Quick Login for all 12 cards, verify auth, dashboard mount, and RBAC menu."""
        logged_in_users = []

        lv = LoginView(self.page, on_login_success=lambda u: logged_in_users.append(u))
        self.assertIsNotNone(lv.quick_login_panel, "Quick Login panel should be visible in dev mode")
        self.assertEqual(len(lv.quick_login_cards), 12, "All 12 ERP dashboard cards must be present")

        expected_roles = {
            "owner",
            "admin",
            "student",
            "accountant",
            "parent",
            "guard",
            "mess",
            "receptionist",
            "maintenance_supervisor",
            "housekeeping_manager",
            "hr_manager",
            "inventory_manager",
        }
        card_roles = {c["role"] for c in lv.quick_login_cards}
        self.assertEqual(card_roles, expected_roles)

        for idx, card in enumerate(lv.quick_login_cards):
            card["copy_user_fn"]()
            card["copy_pwd_fn"]()
            card["quick_login_fn"]()

            self.assertEqual(lv.username_input.value, card["username"])
            self.assertEqual(lv.password_input.value, card["password"])
            self.assertEqual(len(logged_in_users), idx + 1, f"Quick login failed for {card['username']}")

            user_data = logged_in_users[-1]
            self.assertEqual(user_data.get("role"), card["role"])
            self.assertTrue(user_data.get("session_token"))

            # Verify dashboard rendering and role RBAC menu
            dash = DashboardView(self.page, user_data, on_logout=lambda: None)
            self.assertIsNotNone(dash)
            expected_menu = get_menu_for_role(card["role"])
            self.assertTrue(len(expected_menu) > 0)

    def test_02_quick_login_failure_shows_error_and_manual_login_works(self):
        """Ensure authentication is never bypassed on bad passwords and manual login works."""
        logged_in = []
        lv = LoginView(self.page, on_login_success=lambda u: logged_in.append(u))

        lv._quick_login("owner", "wrong_password_123")
        self.assertEqual(len(logged_in), 0)
        self.assertTrue(lv.error_banner.visible)
        self.assertTrue(bool(lv.error_text.value))

        # Manual sign in with verified account still succeeds
        first_card = lv.quick_login_cards[0]
        lv.username_input.value = first_card["username"]
        lv.password_input.value = first_card["password"]
        lv._do_login(None)
        self.assertEqual(len(logged_in), 1)
        self.assertFalse(lv.error_banner.visible)

    def test_03_quick_login_hidden_in_production_mode(self):
        """Quick Login panel must be disabled and hidden when IS_PRODUCTION is True."""
        with patch.object(config, "IS_PRODUCTION", True):
            lv = LoginView(self.page, on_login_success=lambda u: None)
            self.assertIsNone(lv.quick_login_panel)
            self.assertEqual(len(lv.quick_login_cards), 0)

    def test_04_no_duplicate_usernames_and_no_plaintext_passwords_in_source(self):
        """Ensure DB has no duplicate demo usernames and source files hold no plaintext demo passwords."""
        demo_creds = [
            ("owner", "owner123"),
            ("karan", "admin123"),
            ("STU005", "student123"),
            ("accountant", "accountant123"),
            ("parent", "parent123"),
            ("guard", "guard123"),
            ("mess", "mess123"),
            ("receptionist", "receptionist123"),
            ("maint_supervisor", "maint123"),
            ("housekeeping", "housekeeping123"),
            ("hr_manager", "hr_manager123"),
            ("inventory", "inventory123"),
        ]
        conn = get_connection()
        try:
            for uname, _ in demo_creds:
                cnt = conn.execute(
                    "SELECT COUNT(*) FROM users WHERE LOWER(username) = LOWER(?);",
                    (uname,),
                ).fetchone()[0]
                self.assertEqual(cnt, 1, f"Duplicate or missing user row for {uname}: count={cnt}")
        finally:
            conn.close()

        for src_path in [
            Path("flet_views/login_view.py"),
            Path("utils/demo_accounts.py"),
            Path("config.py"),
        ]:
            txt = src_path.read_text(encoding="utf-8")
            for _, pwd in demo_creds:
                self.assertNotIn(pwd, txt, f"Plaintext password '{pwd}' found in {src_path}")


if __name__ == "__main__":
    unittest.main()
