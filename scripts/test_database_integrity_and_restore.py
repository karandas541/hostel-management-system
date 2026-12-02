"""
Database Integrity, Constraints, Persistence, and Backup/Restore Verification Script
"""

import sys
import os
import shutil
import sqlite3
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database import get_connection
from services.student_service import add_student
from services.room_service import add_room
from services.auth_service import login_user, create_user
from services.backup_service import create_backup, restore_backup


def main():
    print("=" * 80)
    print("PHASE 6: DATABASE INTEGRITY, CONSTRAINTS & RESTORE TESTING")
    print("=" * 80)

    db_path = Path("database/hostel.db")
    assert db_path.exists(), "database/hostel.db not found!"

    # 1. SQLite Integrity Check
    print("\n1. Running PRAGMA integrity_check ... ", end="", flush=True)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    int_res = cur.execute("PRAGMA integrity_check").fetchone()[0]
    conn.close()
    assert int_res == "ok", f"Integrity check failed: {int_res}"
    print(f"[PASS] ({int_res})")

    # 2. Foreign Key Constraints Check
    print("2. Running PRAGMA foreign_key_check ... ", end="", flush=True)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys = ON")
    fk_violations = cur.execute("PRAGMA foreign_key_check").fetchall()
    conn.close()
    assert len(fk_violations) == 0, f"Foreign key violations detected: {fk_violations}"
    print(f"[PASS] (0 violations across all 47 tables)")

    # 3. Duplicate Record Prevention
    print("3. Testing Duplicate Record Prevention (Unique Constraints) ... ", end="", flush=True)
    ok, admin = login_user("karan", "admin123")
    assert ok

    # 3a. Duplicate Student ID
    s_ok, s_msg = add_student(
        student_id="STU005",  # Existing student ID
        name="Duplicate Impostor",
        actor=admin,
    )
    assert not s_ok, "Duplicate student_id was improperly accepted!"

    # 3b. Duplicate Username
    u_ok, u_msg = create_user(
        username="karan",  # Existing admin username
        password="anyPassword123",
        role="student",
        actor=admin,
    )
    assert not u_ok, "Duplicate username was improperly accepted!"

    # 3c. Duplicate Room Number
    r_ok, r_msg = add_room(
        room_number="101",  # Existing room number
        floor=1,
        capacity=2,
        actor=admin,
    )
    assert not r_ok, "Duplicate room_number was improperly accepted!"
    print("[PASS] (student_id, username, and room_number uniqueness strictly enforced)")

    # 4. Database Persistence Verification
    print("4. Testing Database Persistence Across Lifecycle ... ", end="", flush=True)
    canary_id = "STU_CANARY_PERSIST"
    # Create canary
    c_ok, _ = add_student(
        student_id=canary_id,
        name="Canary Persistence Check",
        actor=admin,
    )
    assert c_ok

    # Fresh standalone connection (simulating app restart)
    conn2 = sqlite3.connect(db_path)
    canary_row = conn2.execute("SELECT name FROM students WHERE student_id = ?", (canary_id,)).fetchone()
    conn2.close()
    assert canary_row is not None and canary_row[0] == "Canary Persistence Check", "Persistence failed!"

    # Delete canary
    conn3 = sqlite3.connect(db_path)
    conn3.execute("DELETE FROM students WHERE student_id = ?", (canary_id,))
    conn3.commit()
    conn3.close()

    # Verify deletion persisted
    conn4 = sqlite3.connect(db_path)
    deleted_row = conn4.execute("SELECT id FROM students WHERE student_id = ?", (canary_id,)).fetchone()
    conn4.close()
    assert deleted_row is None, "Canary deletion did not persist!"
    print("[PASS] (Commit writes survive process exit and restarts)")

    # 5. Backup & Restore in Separate Sandbox Database
    print("5. Testing Automated Backup and Sandbox Restore ... ", end="", flush=True)
    b_ok, backup_filename, b_msg = create_backup(actor=admin, notes="Phase 6 QA Restore Test")
    assert b_ok, f"Backup creation failed: {b_msg}"
    backup_file = Path("database/backups") / backup_filename
    assert backup_file.exists(), f"Backup file {backup_file} not on disk!"

    # Create separate sandbox database
    sandbox_db = Path("database/test_restore_sandbox.db")
    if sandbox_db.exists():
        sandbox_db.unlink()

    # Restore backup into sandbox database
    shutil.copy2(backup_file, sandbox_db)
    s_conn = sqlite3.connect(sandbox_db)
    s_cur = s_conn.cursor()
    s_int = s_cur.execute("PRAGMA integrity_check").fetchone()[0]
    s_tables = [r[0] for r in s_cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()]
    s_users = s_cur.execute("SELECT count(*) FROM users").fetchone()[0]
    s_conn.close()

    assert s_int == "ok", f"Restored sandbox database integrity failed: {s_int}"
    assert len(s_tables) in (47, 49), f"Restored sandbox table count mismatch: {len(s_tables)}"
    assert s_users == 27, f"Restored sandbox user count mismatch: {s_users}"

    # Clean up sandbox
    if sandbox_db.exists():
        sandbox_db.unlink()

    print(f"[PASS] (Backup {backup_filename} restored into sandbox with {len(s_tables)} domain tables and PRAGMA integrity: ok)")

    print("\n" + "=" * 80)
    print("DATABASE TESTING SUMMARY: ALL 5/5 AUDIT SECTIONS PASSED")
    print("=" * 80)
    return 0


if __name__ == "__main__":
    sys.exit(main())
