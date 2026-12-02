"""
Comprehensive 12-Role Authentication, Navigation, and Permission Matrix Test
Validates all 12 roles across login, menu items, subview rendering, error checks, permissions, and logout.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import flet as ft
from services.auth_service import login_user
from flet_views.dashboard_view import DashboardView
from utils.role_access import get_menu_for_role
from utils.authorization import require_role, AuthorizationError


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


ROLES_CONFIG = [
    {"num": 1, "name": "Warden / Chief Admin", "username": "karan", "password": "admin123", "role": "admin"},
    {"num": 2, "name": "Owner / Director", "username": "owner", "password": "owner123", "role": "owner"},
    {"num": 3, "name": "Student Resident", "username": "STU005", "password": "student123", "role": "student"},
    {"num": 4, "name": "Finance / Accountant", "username": "accountant", "password": "accountant123", "role": "accountant"},
    {"num": 5, "name": "Parent / Guardian", "username": "parent", "password": "parent123", "role": "parent"},
    {"num": 6, "name": "Campus Security Guard", "username": "guard", "password": "guard123", "role": "guard"},
    {"num": 7, "name": "Mess & Catering Manager", "username": "mess", "password": "mess123", "role": "mess"},
    {"num": 8, "name": "Front Desk Receptionist", "username": "receptionist", "password": "receptionist123", "role": "receptionist"},
    {"num": 9, "name": "Maintenance Supervisor", "username": "maint_supervisor", "password": "maint123", "role": "maintenance_supervisor"},
    {"num": 10, "name": "Housekeeping Manager", "username": "housekeeping", "password": "housekeeping123", "role": "housekeeping_manager"},
    {"num": 11, "name": "Human Resources (HR)", "username": "hr_manager", "password": "hr_manager123", "role": "hr_manager"},
    {"num": 12, "name": "Inventory & Store Head", "username": "inventory", "password": "inventory123", "role": "inventory_manager"},
]


def test_role(page: MockPage, role_info: dict) -> dict:
    username = role_info["username"]
    password = role_info["password"]
    expected_role = role_info["role"]
    display_name = role_info["name"]
    result = {
        "role": expected_role,
        "name": display_name,
        "username": username,
        "auth_ok": False,
        "menu_items_total": 0,
        "menu_items_passed": 0,
        "subviews_checked": [],
        "errors": [],
        "permission_test_ok": False,
        "logout_ok": False,
    }

    # 1. Login
    auth_ok, user = login_user(username, password)
    if not auth_ok or not isinstance(user, dict):
        result["errors"].append(f"Login failed: {user}")
        return result
    if user.get("role") != expected_role:
        result["errors"].append(f"Role mismatch: expected {expected_role}, got {user.get('role')}")
        return result
    result["auth_ok"] = True

    # 2. Logout callback verification
    logged_out = [False]
    def on_logout():
        logged_out[0] = True

    # 3. Instantiate DashboardView
    try:
        dv = DashboardView(page, user, on_logout=on_logout)
    except Exception as e:
        result["errors"].append(f"DashboardView initialization failed: {e}")
        return result

    # 4. Trigger logout callback test
    dv.on_logout()
    result["logout_ok"] = logged_out[0]

    # 5. Menu Items Navigation
    menu = get_menu_for_role(user["role"])
    result["menu_items_total"] = len(menu)

    for item in menu:
        try:
            dv.load_view(item)
            content = dv.content_area.content
            c_type = type(content).__name__
            # Check for error text in content
            if c_type == "Text":
                val = getattr(content, "value", "")
                if "error" in val.lower() or "exception" in val.lower():
                    result["errors"].append(f"Error banner in view '{item}': {val}")
                    continue
            # If subview has inner tab_content_area (e.g. receptionist, hr, inventory, maintenance)
            if hasattr(content, "tab_content_area") and hasattr(content.tab_content_area, "content"):
                inner = content.tab_content_area.content
                if type(inner).__name__ == "Text":
                    val = getattr(inner, "value", "")
                    if "error" in val.lower() or "exception" in val.lower():
                        result["errors"].append(f"Inner error in view '{item}': {val}")
                        continue
            result["menu_items_passed"] += 1
            result["subviews_checked"].append(f"{item} ({c_type})")
        except Exception as e:
            result["errors"].append(f"Exception loading view '{item}': {e}")

    # 6. Negative Permission Test (RBAC validation)
    # Roles that inherit admin: owner, admin. They should be blocked from student-only calls.
    if expected_role in ("admin", "owner"):
        try:
            require_role(user, "student")
            result["errors"].append(f"RBAC failure: {expected_role} was permitted to execute student-only require_role")
        except AuthorizationError:
            result["permission_test_ok"] = True
    else:
        # Non-admin/owner roles should be blocked from admin-only calls
        try:
            require_role(user, "admin")
            result["errors"].append(f"RBAC failure: {expected_role} was permitted to execute admin require_role")
        except AuthorizationError:
            result["permission_test_ok"] = True

    return result


def main():
    print("=" * 80)
    print("PHASE 6: 12-ROLE AUTHENTICATION, NAVIGATION & RBAC AUDIT")
    print("=" * 80)
    page = MockPage()

    results = []
    all_passed = True
    for cfg in ROLES_CONFIG:
        print(f"Testing Role {cfg['num']:02d}/12: {cfg['name']} (@{cfg['username']}) ... ", end="", flush=True)
        res = test_role(page, cfg)
        results.append(res)
        if res["auth_ok"] and res["menu_items_passed"] == res["menu_items_total"] and res["permission_test_ok"] and res["logout_ok"] and not res["errors"]:
            print(f"[PASS] ({res['menu_items_passed']}/{res['menu_items_total']} views OK, RBAC verified)")
        else:
            all_passed = False
            print(f"[FAIL]")
            for err in res["errors"]:
                print(f"       -> {err}")

    print("\n" + "=" * 80)
    print("12-ROLE AUDIT MATRIX SUMMARY")
    print("=" * 80)
    print(f"{'Role #':<8} {'Display Name':<28} {'Role Code':<24} {'Views':<8} {'RBAC':<6} {'Logout':<6} {'Status'}")
    print("-" * 88)
    for i, r in enumerate(results, 1):
        status = "PASSED" if not r["errors"] and r["auth_ok"] and r["menu_items_passed"] == r["menu_items_total"] and r["permission_test_ok"] and r["logout_ok"] else "FAILED"
        views_str = f"{r['menu_items_passed']}/{r['menu_items_total']}"
        rbac_str = "OK" if r["permission_test_ok"] else "FAIL"
        logout_str = "OK" if r["logout_ok"] else "FAIL"
        print(f"{i:<8} {r['name']:<28} {r['role']:<24} {views_str:<8} {rbac_str:<6} {logout_str:<6} {status}")
    print("=" * 80)
    print(f"Overall Result: {'12/12 ROLES PASSED' if all_passed else 'FAILURES DETECTED'}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
