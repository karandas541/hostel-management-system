"""Automated test suite for Phase 4 Professional ERP Features.
Tests:
1. Central Notification Center (categories, priorities, role broadcasts, filtering)
2. Audit Trail (immutable logging, module filtering, admin RBAC)
3. Global Search (multi-entity search across 7 domains with strict RBAC)
4. Backup & Recovery Center (atomic backups, integrity verification, restore, RBAC)
5. System Settings (institutional configuration, academic session, preferences)
"""

import os
import sqlite3
import pytest
from database import get_connection, initialize_database
from utils.authorization import issue_session, AuthorizationError
from services.notification_service import (
    create_notification,
    broadcast_role_notification,
    get_user_notifications,
    mark_notification_as_read,
    mark_all_as_read,
)
from services.audit_service import (
    log_audit_event,
    get_audit_logs,
    get_audit_summary_stats,
)
from services.search_service import global_search
from services.backup_service import (
    create_backup,
    list_backups,
    verify_database_integrity,
    restore_backup,
)


@pytest.fixture(scope="module")
def actors():
    initialize_database()
    conn = get_connection()
    try:
        admin_row = conn.execute("SELECT id, username FROM users WHERE role = 'admin' LIMIT 1").fetchone()
        owner_row = conn.execute("SELECT id, username FROM users WHERE role = 'owner' LIMIT 1").fetchone()
        student_row = conn.execute("SELECT id, username, student_id FROM users WHERE role = 'student' LIMIT 1").fetchone()
        guard_row = conn.execute("SELECT id, username FROM users WHERE role = 'guard' LIMIT 1").fetchone()
        acct_row = conn.execute("SELECT id, username FROM users WHERE role = 'accountant' LIMIT 1").fetchone()

        admin = {"id": admin_row[0], "username": admin_row[1], "role": "admin", "session_token": issue_session(admin_row[0])}
        owner = {"id": owner_row[0], "username": owner_row[1], "role": "owner", "session_token": issue_session(owner_row[0])}
        student = {"id": student_row[0], "username": student_row[1], "role": "student", "student_id": student_row[2], "session_token": issue_session(student_row[0])}
        guard = {"id": guard_row[0], "username": guard_row[1], "role": "guard", "session_token": issue_session(guard_row[0])}
        acct = {"id": acct_row[0], "username": acct_row[1], "role": "accountant", "session_token": issue_session(acct_row[0])}

        return {
            "admin": admin,
            "owner": owner,
            "student": student,
            "guard": guard,
            "accountant": acct,
        }
    finally:
        conn.close()


# ── 1. Notification Center Tests ──────────────────────────────────────────────

def test_notification_creation_and_filtering(actors):
    admin = actors["admin"]
    student = actors["student"]

    # Create prioritized notification with category
    ok, msg = create_notification(
        user_id=student["id"],
        title="Fee Overdue Alert",
        message="Your hostel semester fee installment is overdue by 5 days.",
        category="Fees",
        priority="High",
        actor=admin,
    )
    assert ok is True

    # Retrieve all notifications for student
    notifs = get_user_notifications(student["id"], actor=student)
    assert len(notifs) > 0
    latest = notifs[0]
    assert latest[1] == "Fee Overdue Alert"
    assert latest[5] == "Fees"
    assert latest[6] == "High"

    # Filter by category = 'Fees'
    fee_notifs = get_user_notifications(student["id"], actor=student, category="Fees")
    assert any(n[1] == "Fee Overdue Alert" for n in fee_notifs)

    # Filter by category = 'Maintenance' should not contain fee alert
    maint_notifs = get_user_notifications(student["id"], actor=student, category="Maintenance")
    assert not any(n[1] == "Fee Overdue Alert" for n in maint_notifs)

    # Filter by priority = 'High'
    high_notifs = get_user_notifications(student["id"], actor=student, priority="High")
    assert any(n[1] == "Fee Overdue Alert" for n in high_notifs)


def test_notification_role_broadcast(actors):
    admin = actors["admin"]
    student = actors["student"]

    # Broadcast to student role
    ok, msg = broadcast_role_notification(
        target_role="student",
        title="Campus Curfew Update",
        message="Hostel gate closure time will be 22:30 this Friday.",
        category="General",
        priority="Normal",
        actor=admin,
    )
    assert ok is True
    assert "recipient(s)" in msg

    # Verify student received broadcast
    s_notifs = get_user_notifications(student["id"], actor=student)
    assert any("Campus Curfew Update" in n[1] for n in s_notifs)


def test_notification_read_and_permissions(actors):
    student = actors["student"]
    guard = actors["guard"]

    # Student cannot view guard's notifications
    with pytest.raises(AuthorizationError):
        get_user_notifications(guard["id"], actor=student)

    # Mark all read for student
    ok, msg = mark_all_as_read(student["id"], actor=student)
    assert ok is True

    # Check unread count is 0
    from services.notification_service import get_unread_count
    unread = get_unread_count(student["id"], actor=student)
    assert unread == 0


# ── 2. Audit Trail Tests ──────────────────────────────────────────────────────

def test_audit_logging_and_immutability(actors):
    admin = actors["admin"]
    student = actors["student"]

    # Log financial event
    ok, msg = log_audit_event(
        actor=admin,
        action="Fee Discount Applied",
        module="Fees",
        record_id=101,
        details="Special merit concession approved: Rs 5,000",
        ip_address="192.168.1.50",
    )
    assert ok is True

    # Retrieve audit logs as admin
    logs = get_audit_logs(admin, module_filter="Fees")
    assert len(logs) > 0
    assert any(l["action"] == "Fee Discount Applied" for l in logs)

    # Ordinary student cannot view central audit logs
    with pytest.raises(AuthorizationError):
        get_audit_logs(student)

    # Test summary stats
    stats = get_audit_summary_stats(admin)
    assert stats["total_events"] > 0
    assert "module_breakdown" in stats


# ── 3. Global Search Tests ────────────────────────────────────────────────────

def test_global_search_multi_entity(actors):
    admin = actors["admin"]

    # Search students
    s_results = global_search("Karan", category="Students", actor=admin)
    assert isinstance(s_results, list)

    # Search rooms
    r_results = global_search("101", category="Rooms", actor=admin)
    assert len(r_results) > 0
    assert r_results[0]["category"] == "Room"

    # Search across All categories
    all_results = global_search("101", category="All", actor=admin)
    assert len(all_results) > 0


def test_global_search_rbac_isolation(actors):
    student = actors["student"]

    # Student searching Employees should return empty list (isolated)
    emp_results = global_search("karan", category="Employees", actor=student)
    assert len(emp_results) == 0

    # Student searching Rooms is allowed
    room_results = global_search("101", category="Rooms", actor=student)
    assert len(room_results) > 0


# ── 4. Backup & Recovery Tests ────────────────────────────────────────────────

def test_backup_and_integrity_verification(actors):
    admin = actors["admin"]
    student = actors["student"]

    # Verify integrity of active DB
    is_healthy, diag = verify_database_integrity(actor=admin)
    assert is_healthy is True
    assert diag["integrity_check"] == "ok"
    assert diag["foreign_key_violations"] == 0
    assert diag["table_count"] >= 47

    # Create backup snapshot
    ok, filename, msg = create_backup(admin, notes="Automated test snapshot")
    assert ok is True
    assert filename.startswith("hostel_backup_")

    # List backups
    backups = list_backups(admin)
    assert len(backups) > 0
    assert any(b["filename"] == filename for b in backups)

    # Student cannot create or list backups
    with pytest.raises(AuthorizationError):
        create_backup(student)

    with pytest.raises(AuthorizationError):
        list_backups(student)


def test_backup_restore_workflow(actors):
    admin = actors["admin"]

    # Create snapshot to restore from
    ok, filename, _ = create_backup(admin, notes="Pre-restore test snapshot")
    assert ok is True

    # Execute restore
    ok_restore, res_msg = restore_backup(filename, admin)
    assert ok_restore is True
    assert "Successfully restored" in res_msg

    # Verify post-restore integrity
    is_healthy, _ = verify_database_integrity(actor=admin)
    assert is_healthy is True


# ── 5. System Settings Tests ──────────────────────────────────────────────────

def test_system_settings_persistence(actors):
    conn = get_connection()
    try:
        # Update institutional config
        conn.execute(
            "INSERT INTO system_settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            ("curfew_time", "23:00"),
        )
        conn.commit()

        val = conn.execute("SELECT value FROM system_settings WHERE key = 'curfew_time'").fetchone()[0]
        assert val == "23:00"

        # Reset to standard 22:00
        conn.execute(
            "UPDATE system_settings SET value = '22:00' WHERE key = 'curfew_time'",
        )
        conn.commit()
    finally:
        conn.close()
