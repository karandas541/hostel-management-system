"""Database Backup, Integrity, and Recovery Service.
Enforces RBAC: Only admin and owner can initiate backups, verify integrity, or restore databases.
Uses atomic SQLite backup API to guarantee crash-safe operations.
"""

import os
import sqlite3
from datetime import datetime
from database import DATABASE_PATH, get_connection
from utils.authorization import require_role
from services.audit_service import log_audit_event
import config

BACKUP_DIR = str(config.BACKUP_DIR)


def create_backup(actor: dict, notes: str = "") -> tuple[bool, str, str]:
    """Create a verified SQLite database backup in database/backups/."""
    require_role(actor, "admin", "owner")
    os.makedirs(BACKUP_DIR, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"hostel_backup_{timestamp}.db"
    dest_path = os.path.join(BACKUP_DIR, filename)

    source_conn = get_connection()
    try:
        dest_conn = sqlite3.connect(dest_path)
        try:
            source_conn.backup(dest_conn)
        finally:
            dest_conn.close()

        # Verify integrity of newly created backup
        verify_conn = sqlite3.connect(dest_path)
        try:
            int_check = verify_conn.execute("PRAGMA integrity_check").fetchone()[0]
            if int_check != "ok":
                if os.path.exists(dest_path):
                    os.remove(dest_path)
                return False, "", f"Backup failed verification: {int_check}"
        finally:
            verify_conn.close()

        # Audit event
        log_audit_event(
            actor=actor,
            action="Database Backup Created",
            module="Backup",
            details=f"Backup file: {filename}. Notes: {notes or 'Manual backup'}",
        )
        return True, filename, f"Backup {filename} created successfully."
    except Exception as e:
        if os.path.exists(dest_path):
            try:
                os.remove(dest_path)
            except OSError:
                pass
        return False, "", f"Failed to create backup: {e}"
    finally:
        source_conn.close()


def list_backups(actor: dict) -> list[dict]:
    """List available database backups with size and modification date."""
    require_role(actor, "admin", "owner")
    if not os.path.exists(BACKUP_DIR):
        return []

    backups = []
    for f in os.listdir(BACKUP_DIR):
        if f.endswith(".db"):
            fp = os.path.join(BACKUP_DIR, f)
            stat = os.stat(fp)
            size_kb = round(stat.st_size / 1024, 1)
            size_mb = round(stat.st_size / (1024 * 1024), 2)
            mtime = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            backups.append({
                "filename": f,
                "size_mb": size_mb,
                "size_kb": size_kb,
                "created_at": mtime,
                "path": fp,
            })

    backups.sort(key=lambda x: x["created_at"], reverse=True)
    return backups


def verify_database_integrity(db_path: str = None, actor: dict = None) -> tuple[bool, dict]:
    """Run full SQLite integrity check, foreign key check, and table count."""
    if actor:
        require_role(actor, "admin", "owner")

    target_path = str(db_path or DATABASE_PATH)
    if not os.path.exists(target_path):
        return False, {"error": "Target database file does not exist."}

    conn = sqlite3.connect(target_path)
    try:
        integrity_row = conn.execute("PRAGMA integrity_check").fetchone()
        integrity_status = integrity_row[0] if integrity_row else "unknown"

        fk_errors = conn.execute("PRAGMA foreign_key_check").fetchall()
        tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        indexes = conn.execute("SELECT name FROM sqlite_master WHERE type='index'").fetchall()

        is_healthy = (integrity_status == "ok") and (len(fk_errors) == 0)

        return is_healthy, {
            "status": "Healthy" if is_healthy else "Issues Detected",
            "integrity_check": integrity_status,
            "foreign_key_violations": len(fk_errors),
            "table_count": len(tables),
            "index_count": len(indexes),
            "db_path": target_path,
        }
    except Exception as e:
        return False, {"error": str(e)}
    finally:
        conn.close()


def restore_backup(backup_filename: str, actor: dict) -> tuple[bool, str]:
    """
    Safely restore database from a backup file.
    Creates an automatic pre-restore safety backup first.
    """
    require_role(actor, "admin", "owner")

    src_path = os.path.join(BACKUP_DIR, backup_filename)
    if not os.path.exists(src_path):
        return False, f"Backup file {backup_filename} not found."

    # Step 1: Verify the backup file itself before touching live DB
    is_valid, diag = verify_database_integrity(src_path)
    if not is_valid:
        return False, f"Target backup failed integrity check: {diag.get('integrity_check', 'Corrupted')}"

    # Step 2: Take automatic pre-restore safety snapshot
    safe_ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    safety_name = f"hostel_pre_restore_safety_{safe_ts}.db"
    safety_path = os.path.join(BACKUP_DIR, safety_name)

    live_conn = get_connection()
    try:
        safe_conn = sqlite3.connect(safety_path)
        try:
            live_conn.backup(safe_conn)
        finally:
            safe_conn.close()
    finally:
        live_conn.close()

    # Step 3: Perform atomic SQLite restore from backup into live database
    backup_conn = sqlite3.connect(src_path)
    target_conn = get_connection()
    try:
        backup_conn.backup(target_conn)
        target_conn.commit()
    except Exception as e:
        return False, f"Database restore failed: {e}"
    finally:
        backup_conn.close()
        target_conn.close()

    # Step 4: Verify live database after restore
    post_check, _ = verify_database_integrity()
    if not post_check:
        return False, "Database restored but post-verification reported warnings."

    log_audit_event(
        actor=actor,
        action="Database Restored",
        module="Backup",
        details=f"Restored from {backup_filename}. Safety snapshot saved as {safety_name}.",
    )
    return True, f"Successfully restored database from {backup_filename}. Safety snapshot created: {safety_name}."
