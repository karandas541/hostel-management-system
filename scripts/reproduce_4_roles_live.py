"""
Live test running inside a real Flet page session to test show_dashboard for all 4 roles.
"""

import sys
import os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import flet as ft
from services.auth_service import login_user
from flet_views.dashboard_view import DashboardView
from flet_views.theme import get_colors


def main(page: ft.Page):
    print("Real Flet session initialized! Testing 4 roles:", flush=True)
    test_accounts = [
        ("maint_supervisor", "maint123", "maintenance_supervisor"),
        ("receptionist", "receptionist123", "receptionist"),
        ("inventory", "inventory123", "inventory_manager"),
        ("hr_manager", "hr_manager123", "hr_manager"),
    ]

    for user, pwd, role in test_accounts:
        print(f"\n--- Testing {role} ({user}) ---", flush=True)
        success, user_data = login_user(user, pwd)
        assert success, f"Login failed for {user}"

        try:
            page.controls.clear()
            page.bgcolor = get_colors(is_dark=page.theme_mode == ft.ThemeMode.DARK)["page"]
            dashboard = DashboardView(page, user_data, on_logout=lambda: None)
            page.controls.append(dashboard)
            page.update()
            print(f"[SUCCESS] DashboardView loaded and rendered for {role}!", flush=True)
        except Exception as e:
            print(f"[FAILURE] Failed for {role}: {e}", flush=True)
            import traceback
            traceback.print_exc()

    print("\nAll 4 live role tests finished!", flush=True)
    os._exit(0)


if __name__ == "__main__":
    from main import _configure_flet_view_path
    _configure_flet_view_path()
    ft.run(main)
