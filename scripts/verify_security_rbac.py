"""Security & RBAC Isolation Verification Script for Phase 5A Audit.
Tests role boundaries, unauthorized access attempts, and strict data isolation.
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.role_access import get_menu_for_role
from utils.authorization import AuthorizationError, issue_session
from services.auth_service import login_user
from services.fee_service import add_fee, make_payment, get_all_fees
from services.audit_service import get_audit_logs, get_audit_summary_stats
from services.backup_service import create_backup, restore_backup, list_backups
from services.search_service import global_search
from services.notification_service import get_user_notifications, broadcast_role_notification
from services.student_service import add_student

def run_security_audit():
    print("=" * 70)
    print(">> STARTING PHASE 5A SECURITY & RBAC ISOLATION AUDIT")
    print("=" * 70)

    # 1. Authenticate actors
    actors = {}
    users_info = [
        ("admin", "karan", "admin123"),
        ("student", "STU005", "student123"),
        ("owner", "owner", "owner123"),
        ("accountant", "accountant", "accountant123"),
        ("parent", "parent", "parent123"),
        ("guard", "guard", "guard123"),
        ("mess", "mess", "mess123"),
        ("receptionist", "receptionist", "receptionist123"),
        ("maintenance_supervisor", "maint_supervisor", "maint123"),
        ("housekeeping_manager", "housekeeping", "housekeeping123"),
        ("hr_manager", "hr_manager", "hr_manager123"),
        ("inventory_manager", "inventory", "inventory123"),
    ]

    for role_key, uname, pw in users_info:
        ok, user_data = login_user(uname, pw)
        assert ok, f"Failed login for {uname}"
        actors[role_key] = user_data

    admin = actors["admin"]
    owner = actors["owner"]
    student = actors["student"]
    parent = actors["parent"]
    accountant = actors["accountant"]
    guard = actors["guard"]
    mess = actors["mess"]

    checks = []

    # ── Test 1: Role-Based Navigation Menu Isolation ──
    print("\n[Check 1] Verifying Navigation Menu Scoping across Roles...")
    student_menu = get_menu_for_role("student")
    assert "Financial Management" not in student_menu
    assert "Staff Management" not in student_menu
    assert "Audit Trail" not in student_menu
    assert "Backup & Recovery" not in student_menu

    guard_menu = get_menu_for_role("guard")
    assert "Financial Management" not in guard_menu
    assert "Reports" not in guard_menu
    assert "Audit Trail" not in guard_menu

    accountant_menu = get_menu_for_role("accountant")
    assert "Audit Trail" not in accountant_menu
    assert "Backup & Recovery" not in accountant_menu

    checks.append(("Role Navigation Isolation", "PASS", "Students, Guards, and Accountants have strictly scoped menus"))
    print(" -> Result: PASS (Role menus properly restricted)")

    # ── Test 2: Unauthorized Financial Operations ──
    print("\n[Check 2] Testing Unauthorized Financial Actions (Student & Guard)...")
    try:
        add_fee("STU005", 5000, "2026-12-31", actor=student)
        assert False, "Student should not be able to add fees"
    except AuthorizationError:
        pass

    try:
        make_payment(1, 1000, "Cash", actor=guard)
        assert False, "Guard should not be able to record payments"
    except AuthorizationError:
        pass

    checks.append(("Financial Permissions", "PASS", "Students and Guards blocked from fee creation and payment processing"))
    print(" -> Result: PASS (Unauthorized financial operations blocked with AuthorizationError)")

    # ── Test 3: Central Audit Log Protection ──
    print("\n[Check 3] Testing Audit Log Protection (Student, Accountant, Guard)...")
    try:
        get_audit_logs(student)
        assert False, "Student should not access audit logs"
    except AuthorizationError:
        pass

    try:
        get_audit_logs(accountant)
        assert False, "Accountant should not access central audit logs"
    except AuthorizationError:
        pass

    try:
        get_audit_summary_stats(guard)
        assert False, "Guard should not access audit metrics"
    except AuthorizationError:
        pass

    # Admin and Owner CAN access
    admin_logs = get_audit_logs(admin, limit=5)
    assert isinstance(admin_logs, list)

    owner_logs = get_audit_logs(owner, limit=5)
    assert isinstance(owner_logs, list)

    checks.append(("Audit Log Protection", "PASS", "Only Admin and Owner can access central audit trail"))
    print(" -> Result: PASS (Central audit trail strictly restricted to Admin and Owner)")

    # ── Test 4: Database Backup & Restore Protection ──
    print("\n[Check 4] Testing Backup & Restore Permissions...")
    try:
        create_backup(student)
        assert False, "Student should not be able to create backups"
    except AuthorizationError:
        pass

    try:
        list_backups(guard)
        assert False, "Guard should not be able to list backups"
    except AuthorizationError:
        pass

    try:
        restore_backup("fake.db", accountant)
        assert False, "Accountant should not be able to restore backups"
    except AuthorizationError:
        pass

    checks.append(("Backup & Recovery Security", "PASS", "Only Admin and Owner can create, list, or restore backups"))
    print(" -> Result: PASS (Backup/Restore operations strictly restricted to Admin and Owner)")

    # ── Test 5: Notification & Record Isolation ──
    print("\n[Check 5] Testing Student & Parent Data Isolation...")
    # Student cannot read Guard's notifications
    try:
        get_user_notifications(guard["id"], actor=student)
        assert False, "Student should not read other users' notifications"
    except AuthorizationError:
        pass

    # Student searching Employees via Global Search returns 0
    emp_hits = global_search("karan", category="Employees", actor=student)
    assert len(emp_hits) == 0

    checks.append(("Data Isolation", "PASS", "Student cannot view other users' notifications or employee data"))
    print(" -> Result: PASS (Cross-user data isolation verified)")

    # ── Test 6: Broadcast Permissions ──
    print("\n[Check 6] Testing Broadcast Permissions (Student cannot broadcast)...")
    try:
        broadcast_role_notification("all", "Hack Announcement", "Test", actor=student)
        assert False, "Student should not be able to broadcast notifications"
    except AuthorizationError:
        pass

    checks.append(("Broadcast Security", "PASS", "Broadcast capability restricted to administrative roles"))
    print(" -> Result: PASS (Broadcast unauthorized attempts blocked)")

    print("\n" + "=" * 70)
    print(">> SECURITY & RBAC AUDIT SUMMARY:")
    for name, status, details in checks:
        print(f" - [{status}] {name}: {details}")
    print("=" * 70)

    return checks

if __name__ == "__main__":
    run_security_audit()
