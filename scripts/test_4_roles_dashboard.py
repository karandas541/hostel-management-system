"""
Diagnostics script to reproduce dashboard loading errors for the 4 roles:
1. maintenance_supervisor (maint_supervisor)
2. receptionist (receptionist)
3. inventory_manager (inventory)
4. hr_manager (hr_manager)
"""

import sys
import os
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import traceback
import flet as ft
from services.auth_service import login_user
from flet_views.dashboard_view import DashboardView
from utils.role_access import get_menu_for_role


def test_role_dashboard(page: ft.Page, username, password, expected_role):
    print("=" * 70)
    print(f"TESTING ROLE DASHBOARD: {expected_role} (User: {username})")
    print("=" * 70)

    # 1. Login
    success, user = login_user(username, password)
    if not success or not isinstance(user, dict):
        print(f"[FAIL] Login failed: {user}")
        return False
    print(f"[OK] Authenticated: {user['username']} with role={user['role']}")

    # 2. Get menu
    menu = get_menu_for_role(user["role"])
    print(f"[OK] Menu items ({len(menu)}): {menu}")

    # 3. Instantiate DashboardView
    try:
        dv = DashboardView(page, user, on_logout=lambda: None)
        print(f"[OK] DashboardView instantiated successfully! Initial content: {type(dv.content_area.content).__name__}")
    except Exception as e:
        print(f"[FAIL] DashboardView initial load failed:")
        traceback.print_exc()
        return False

    # 4. Test loading every view in the role's menu
    all_views_ok = True
    for item in menu:
        try:
            print(f"  -> Testing view: '{item}' ... ", end="", flush=True)
            dv.load_view(item)
            content_type = type(dv.content_area.content).__name__
            print(f"OK ({content_type})")
        except Exception as e:
            print(f"FAILED!")
            print(f"     [ERROR] in view '{item}': {e}")
            traceback.print_exc()
            all_views_ok = False

    return all_views_ok


class MockPage:
    def __init__(self):
        self.theme_mode = ft.ThemeMode.LIGHT
        self.overlay = []
        self.snack_bar = None
        self.web = False
        self._dialogs = type("obj", (), {"controls": []})()
    def update(self):
        pass
    def show_dialog(self, dlg):
        self.overlay.append(dlg)
    def close_dialog(self):
        pass
    def launch_url(self, url):
        pass


def main():
    # Setup mock / test page
    page = MockPage()

    test_accounts = [
        ("maint_supervisor", "maint123", "maintenance_supervisor"),
        ("receptionist", "receptionist123", "receptionist"),
        ("inventory", "inventory123", "inventory_manager"),
        ("hr_manager", "hr_manager123", "hr_manager"),
    ]

    results = {}
    for user, pwd, role in test_accounts:
        res = test_role_dashboard(page, user, pwd, role)
        results[role] = res
        print()

    print("=" * 70)
    print("SUMMARY RESULTS FOR 4 ROLES:")
    print("=" * 70)
    all_passed = True
    for role, res in results.items():
        status = "PASSED" if res else "FAILED"
        print(f"  {role:26} : {status}")
        if not res:
            all_passed = False

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
