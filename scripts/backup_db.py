"""Production SQLite Hot-Backup Utility for Hostel Management System.

Uses SQLite's native connection.backup() API to perform a non-blocking,
online snapshot of the live database without disrupting active web users.
"""

import os
import sys
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

# Add project root to sys.path so config can be imported
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config


def create_hot_backup(dest_dir: Path = None, retain_count: int = 7) -> Path:
    """Create a verified, timestamped hot backup of the SQLite database."""
    source_db_path = Path(config.DATABASE_PATH)
    if not source_db_path.exists():
        raise FileNotFoundError(f"Source database not found at {source_db_path}")

    target_dir = Path(dest_dir or config.BACKUP_DIR)
    target_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    backup_file_path = target_dir / f"hostel_backup_{timestamp}.db"

    print(f"[*] Initiating SQLite online hot-backup from: {source_db_path}")
    print(f"[*] Target backup destination: {backup_file_path}")

    # 1. Connect to live database with timeout
    source_conn = sqlite3.connect(source_db_path, timeout=30.0)

    try:
        # 2. Connect to destination backup file
        dest_conn = sqlite3.connect(backup_file_path)

        try:
            # 3. Perform native atomic online backup
            with dest_conn:
                source_conn.backup(dest_conn, pages=250)
            print("[+] Online backup transfer completed successfully.")
        finally:
            dest_conn.close()

        # 4. Perform integrity check on the newly created backup
        verify_conn = sqlite3.connect(backup_file_path)
        try:
            cursor = verify_conn.cursor()
            result = cursor.execute("PRAGMA integrity_check;").fetchone()
            if result and result[0].lower() == "ok":
                print(f"[+] Backup integrity check PASSED: {result[0]}")
            else:
                raise RuntimeError(f"Backup integrity check failed: {result}")
        finally:
            verify_conn.close()

        # 5. Report backup size
        size_bytes = backup_file_path.stat().st_size
        size_kb = size_bytes / 1024
        print(f"[+] Verified backup created: {backup_file_path.name} ({size_kb:.1f} KB)")

        # 6. Apply retention policy (prune older backups)
        existing_backups = sorted(
            target_dir.glob("hostel_backup_*.db"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if len(existing_backups) > retain_count:
            to_remove = existing_backups[retain_count:]
            for old_backup in to_remove:
                try:
                    old_backup.unlink()
                    print(f"[*] Pruned old backup per retention policy: {old_backup.name}")
                except Exception as prune_err:
                    print(f"[!] Warning: Could not remove old backup {old_backup}: {prune_err}")

        return backup_file_path

    finally:
        source_conn.close()


if __name__ == "__main__":
    try:
        backup_path = create_hot_backup()
        print(f"\n[SUCCESS] Hot-backup ready at: {backup_path}")
    except Exception as exc:
        print(f"\n[ERROR] Backup failed: {exc}", file=sys.stderr)
        sys.exit(1)
